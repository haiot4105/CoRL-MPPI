from __future__ import annotations

import argparse
import copy
import datetime
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, Iterable, List, Mapping, MutableMapping, Optional, Tuple
from urllib.parse import urlparse

import numpy as np
import numpy.typing as npt
import optuna
from optuna.storages import JournalStorage
from optuna.storages.journal import JournalFileBackend
import yaml

import manavlib.io.xml_io as xml_io
from manavlib.common import params as ma_params
from manavlib.common.params import BaseAlgParams, ExperimentParams, BaseAgentParams

from ..utils.dyn_models import BaseDyn, get_dynamics
from ..utils.exp_results import ExperimentResults
from ..utils.experiment import Experiment
from ..utils.unc_exp_params import UncertaintyExperimentParams


ma_params.ExperimentParams = UncertaintyExperimentParams

EXPERIMENTS_ROOT = Path(__file__).resolve().parents[2]
REPO_ROOT = EXPERIMENTS_ROOT.parent
WEIGHTS_ROOT = (REPO_ROOT / "src" / "weights").resolve()


@dataclass(frozen=True)
class ScenarioSpec:
    path: str
    tasks: List[int]
    retry: int


LoadedScenario = Tuple[
    npt.NDArray,
    npt.NDArray,
    int,
    List[ma_params.BaseAgentParams],
    List[BaseDyn],
    float,
    float,
]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Universal Optuna tuning runner configured via YAML + XML."
    )
    parser.add_argument(
        "config",
        type=str,
        help="Path to YAML tuning config.",
    )
    return parser.parse_args()


def compute_travel_dists(
    start_states: npt.NDArray, goal_states: npt.NDArray
) -> Tuple[float, float]:
    diff = goal_states[:, :2] - start_states[:, :2]
    dists = np.linalg.norm(diff, axis=-1)
    return np.max(dists), np.sum(dists)


def resolve_path(path_value: str, config_dir: Path) -> Path:
    path = Path(path_value)
    if path.is_absolute():
        return path
    config_relative = (config_dir / path).resolve()
    if config_relative.exists():
        return config_relative
    experiments_relative = (EXPERIMENTS_ROOT / path).resolve()
    if experiments_relative.exists():
        return experiments_relative
    return config_relative


def ensure_uncertainty_exp_params(
    exp_params: ExperimentParams,
) -> UncertaintyExperimentParams:
    if isinstance(exp_params, UncertaintyExperimentParams):
        return exp_params

    unc_exp_params = UncertaintyExperimentParams()
    for key, value in exp_params.__dict__.items():
        setattr(unc_exp_params, key, value)
    return unc_exp_params


def apply_overrides(target: Any, overrides: Mapping[str, Any], *, context: str) -> None:
    for key, value in overrides.items():
        if not hasattr(target, key):
            raise KeyError(f"Unknown {context} field '{key}'")
        setattr(target, key, normalize_override_value(value))


def normalize_override_value(value: Any) -> Any:
    if isinstance(value, list):
        return np.array(value, dtype=np.float64)
    return value


def coerce_param_value(current_value: Any, new_value: Any) -> Any:
    if isinstance(current_value, np.ndarray):
        return np.array(new_value, dtype=np.float64)
    if isinstance(current_value, bool):
        return bool(new_value)
    if isinstance(current_value, int) and not isinstance(current_value, bool):
        return int(new_value)
    if isinstance(current_value, float):
        return float(new_value)
    return new_value


def resolve_weights_path(alg_params: BaseAlgParams, xml_path: Path) -> None:
    weights_path = getattr(alg_params, "rl_weights_path", None)
    if not weights_path:
        return

    weights = Path(str(weights_path))
    candidates = []
    if weights.is_absolute():
        candidates.append(weights)
    else:
        candidates.append((xml_path.parent / weights).resolve())
        candidates.append((WEIGHTS_ROOT / weights).resolve())

    for candidate in candidates:
        if candidate.exists():
            alg_params.rl_weights_path = str(candidate)
            return

    raise FileNotFoundError(
        f"Unable to resolve rl_weights_path '{weights_path}' from XML '{xml_path}'"
    )


def load_tuning_config(config_path: str) -> Tuple[Dict[str, Any], Path]:
    yaml_path = Path(config_path).resolve()
    with yaml_path.open("r", encoding="utf-8") as fh:
        config = yaml.safe_load(fh)
    if not isinstance(config, dict):
        raise ValueError("YAML tuning config must contain a mapping at the top level")
    return config, yaml_path


def parse_scenarios(
    raw_scenarios: Iterable[Mapping[str, Any]], config_dir: Path
) -> List[ScenarioSpec]:
    scenarios: List[ScenarioSpec] = []
    for raw in raw_scenarios:
        if "path" not in raw or "tasks" not in raw:
            raise ValueError("Each scenario must contain 'path' and 'tasks'")

        resolved_path = resolve_path(str(raw["path"]), config_dir)
        tasks = [int(task_id) for task_id in raw["tasks"]]
        retry = int(raw.get("retry", 1))
        scenarios.append(
            ScenarioSpec(
                path=str(resolved_path),
                tasks=tasks,
                retry=retry,
            )
        )
    return scenarios


def preload_scenarios(
    scenarios: List[ScenarioSpec],
) -> Dict[str, Dict[int, LoadedScenario]]:
    
    loaded_scenarios: Dict[str, Dict[int, LoadedScenario]] = {}
    for scenario_spec in scenarios:
        scenario_data: Dict[int, LoadedScenario] = {}
        for task_id in scenario_spec.tasks:
            task_path = os.path.join(scenario_spec.path, f"{task_id}_task.xml")
            _, start_states, goal_states, agents_params = xml_io.read_xml_agents(
                task_path
            )
            agents_num = start_states.shape[0]
            agent_models = [
                get_dynamics(agents_params[idx])(agents_params[idx])
                for idx in range(agents_num)
            ]
            max_dist, sum_dist = compute_travel_dists(start_states, goal_states)
            scenario_data[task_id] = (
                start_states,
                goal_states,
                agents_num,
                agents_params,
                agent_models,
                max_dist,
                sum_dist,
            )

        loaded_scenarios[scenario_spec.path] = scenario_data

    return loaded_scenarios


def compute_score(results: ExperimentResults, sum_dist: float) -> float:
    if results.collisions > 0:
        return 10_000_000.0
    if not results.success:
        return 1_000_000.0
    return max(0.0, float(results.travel_delay / sum_dist))


def eval_on_scenario(
    start_states: npt.NDArray,
    goal_states: npt.NDArray,
    agents_num: int,
    agent_models: List[BaseDyn],
    agents_params: List[BaseAgentParams],
    alg_params: BaseAlgParams,
    exp_params: ExperimentParams,
    sum_dist: float,
) -> Tuple[float, ExperimentResults]:
    experiment = Experiment(
        start_states,
        goal_states,
        agents_num,
        copy.copy(agents_params),
        copy.copy(alg_params),
        copy.copy(exp_params),
        agent_models,
        False,
        False,
        True,
    )
    results = experiment.start_threaded()
    return compute_score(results, sum_dist), results


def suggest_value(
    trial: optuna.trial.Trial,
    name: str,
    spec: Mapping[str, Any],
) -> Any:
    param_type = str(spec.get("type", "float"))

    if param_type == "float":
        return trial.suggest_float(
            name,
            float(spec["low"]),
            float(spec["high"]),
            log=bool(spec.get("log", False)),
            step=spec.get("step"),
        )
    if param_type == "int":
        return trial.suggest_int(
            name,
            int(spec["low"]),
            int(spec["high"]),
            step=int(spec.get("step", 1)),
            log=bool(spec.get("log", False)),
        )
    if param_type == "categorical":
        choices = list(spec["choices"])
        return trial.suggest_categorical(name, choices)
    if param_type == "fixed":
        return spec["value"]

    raise ValueError(f"Unsupported search space type '{param_type}' for '{name}'")


def build_trial_alg_params(
    trial: optuna.trial.Trial,
    base_alg_params: BaseAlgParams,
    search_space: Mapping[str, Mapping[str, Any]],
    algorithm_overrides: Mapping[str, Any],
) -> BaseAlgParams:
    alg_params = copy.copy(base_alg_params)

    if algorithm_overrides:
        apply_overrides(alg_params, algorithm_overrides, context="algorithm override")

    for param_name, spec in search_space.items():
        if not hasattr(alg_params, param_name):
            raise KeyError(f"Unknown algorithm field '{param_name}' in search_space")
        trial_value = suggest_value(trial, param_name, spec)
        current_value = getattr(alg_params, param_name)
        setattr(alg_params, param_name, coerce_param_value(current_value, trial_value))

    return alg_params


def make_objective(
    scenarios: List[ScenarioSpec],
    loaded_data: Dict[str, Dict[int, LoadedScenario]],
    exp_params: UncertaintyExperimentParams,
    base_alg_params: BaseAlgParams,
    search_space: Mapping[str, Mapping[str, Any]],
    algorithm_overrides: Mapping[str, Any],
) -> Any:
    total_experiments = sum(len(spec.tasks) * spec.retry for spec in scenarios)

    def objective(trial: optuna.trial.Trial) -> float:
        warm_start = trial.user_attrs.get("warm_start", False)
        score_full = 0.0
        success_rate = 0.0
        avg_makespan = 0.0
        avg_flowtime = 0.0
        avg_delay = 0.0
        avg_makespan_dist = 0.0
        avg_collisions = 0.0
        avg_jiggle = 0.0
        count = 0

        alg_params = build_trial_alg_params(
            trial,
            base_alg_params,
            search_space,
            algorithm_overrides,
        )
        max_seeds = 0
        for scenario_spec in scenarios:
            if max_seeds < scenario_spec.retry:
                max_seeds = scenario_spec.retry

        for seed in range(max_seeds):
            for scenario_spec in scenarios:
                if seed >= scenario_spec.retry:
                    continue
                for task_id in scenario_spec.tasks:
                    (
                        start_states,
                        goal_states,
                        agents_num,
                        agents_params,
                        agent_models,
                        max_dist,
                        sum_dist,
                    ) = loaded_data[scenario_spec.path][task_id]


                    curr_exp_params = copy.copy(exp_params)
                    curr_exp_params.seed = seed
                    score, results = eval_on_scenario(
                        start_states,
                        goal_states,
                        agents_num,
                        agent_models,
                        agents_params,
                        alg_params,
                        curr_exp_params,
                        sum_dist,
                    )
                    success_rate += results.success
                    avg_collisions += results.collisions
                    avg_makespan += results.steps
                    avg_flowtime += results.flowtime
                    avg_delay += results.travel_delay
                    avg_makespan_dist += results.steps / max_dist
                    avg_jiggle += results.jiggle

                    count += 1
                    score_full += score

                    intermediate_score = score_full / count
                    trial.report(intermediate_score, step=count)
                    if not warm_start:
                        if count < total_experiments:
                            try:
                                best_completed_score = trial.study.best_value
                            except ValueError:
                                best_completed_score = None

                            # All remaining scores are at least zero.
                            optimistic_score = score_full / total_experiments
                            if (
                                best_completed_score is not None
                                and optimistic_score > best_completed_score
                            ):
                                trial.set_user_attr("pruned_reason", "optimistic_bound")
                                trial.set_user_attr("pruned_at_step", count)
                                trial.set_user_attr(
                                    "pruned_intermediate_score", intermediate_score
                                )
                                trial.set_user_attr(
                                    "pruned_optimistic_score", optimistic_score
                                )
                                trial.set_user_attr(
                                    "pruned_best_score", best_completed_score
                                )
                                raise optuna.TrialPruned(
                                    "Optimistic final score exceeds the best completed score"
                                )

                        if trial.should_prune():
                            trial.set_user_attr("pruned_at_step", count)
                            trial.set_user_attr(
                                "pruned_intermediate_score", intermediate_score
                            )
                            raise optuna.TrialPruned()

        success_rate /= count
        avg_collisions /= count
        avg_makespan /= count
        avg_flowtime /= count
        avg_delay /= count
        avg_makespan_dist /= count
        avg_jiggle /= count

        trial.set_user_attr("success_rate", success_rate)
        trial.set_user_attr("avg_collisions", avg_collisions)
        trial.set_user_attr("avg_makespan", avg_makespan)
        trial.set_user_attr("avg_flowtime", avg_flowtime)
        trial.set_user_attr("avg_delay", avg_delay)
        trial.set_user_attr("avg_makespan_dist", avg_makespan_dist)
        trial.set_user_attr("avg_jiggle", avg_jiggle)

        return score_full / count

    return objective


def build_sampler(study_cfg: Mapping[str, Any]) -> optuna.samplers.BaseSampler:
    sampler_cfg = study_cfg.get("sampler", {})
    sampler_type = str(sampler_cfg.get("type", "tpe")).lower()

    if sampler_type != "tpe":
        raise ValueError(f"Unsupported sampler type '{sampler_type}'")

    return optuna.samplers.TPESampler(
        seed=sampler_cfg.get("seed"),
        multivariate=bool(sampler_cfg.get("multivariate", True)),
        n_startup_trials=int(sampler_cfg.get("n_startup_trials", 10)),
        constant_liar=bool(sampler_cfg.get("constant_liar", True)),
    )


def build_pruner(study_cfg: Mapping[str, Any]) -> optuna.pruners.BasePruner:
    pruner_cfg = study_cfg.get("pruner", {})
    pruner_type = str(pruner_cfg.get("type", "successive_halving")).lower()

    if pruner_type == "none":
        return optuna.pruners.NopPruner()
    if pruner_type == "successive_halving":
        return optuna.pruners.SuccessiveHalvingPruner(
            min_resource=pruner_cfg.get("min_resource", "auto"),
            reduction_factor=int(pruner_cfg.get("reduction_factor", 4)),
            min_early_stopping_rate=int(pruner_cfg.get("min_early_stopping_rate", 0)),
        )
    if pruner_type == "percentile":
        return optuna.pruners.PercentilePruner(
            percentile=pruner_cfg.get("percentile", 25.0),
            n_warmup_steps=int(pruner_cfg.get("n_warmup_steps", 7)),
            interval_steps=int(pruner_cfg.get("interval_steps", 7)),
        )

    raise ValueError(f"Unsupported pruner type '{pruner_type}'")


def resolve_storage_url(storage_url: Optional[str], config_dir: Path) -> Optional[str]:
    if storage_url is None:
        return None

    parsed = urlparse(storage_url)
    if parsed.scheme != "sqlite":
        return storage_url

    raw_path = storage_url.removeprefix("sqlite:///")
    storage_path = Path(raw_path)
    if not storage_path.is_absolute():
        storage_path = (config_dir / storage_path).resolve()
    storage_path.parent.mkdir(parents=True, exist_ok=True)
    return f"sqlite:///{storage_path}"

def build_storage(storage_url, config_dir):
    if storage_url and storage_url.startswith("journal:///"):
        path = Path(storage_url.removeprefix("journal:///"))
        if not path.is_absolute():
            path = (config_dir / path).resolve()
        path.parent.mkdir(parents=True, exist_ok=True)

        return JournalStorage(JournalFileBackend(str(path)))

    return resolve_storage_url(storage_url, config_dir)

def build_study_name(study_cfg: Mapping[str, Any], alg_params: BaseAlgParams) -> str:
    name_prefix = study_cfg.get("name_prefix", f"{alg_params.alg_name}_tuning")
    timestamp = datetime.datetime.now().strftime("%d_%m_%Y_%H_%M_%S")
    return f"{name_prefix}_{timestamp}"


def validate_config(config: MutableMapping[str, Any]) -> None:
    required_top_level = ["xml_config", "scenarios", "study"]
    for field in required_top_level:
        if field not in config:
            raise ValueError(f"Missing required config field '{field}'")

    if "search_space" not in config:
        config["search_space"] = {}


def run_tuning(config_path: str, *, callbacks=None, trial_interval=None, on_interval=None) -> optuna.Study:
    """Run one study, optionally pausing between blocks of trials for evaluation."""
    config, yaml_path = load_tuning_config(config_path)
    validate_config(config)

    config_dir = yaml_path.parent
    xml_path = resolve_path(str(config["xml_config"]), config_dir)
    exp_params, base_alg_params = xml_io.read_xml_config(str(xml_path))
    if isinstance(base_alg_params, list):
        raise ValueError("Tuning runner expects exactly one <algorithm> in XML config")

    resolve_weights_path(base_alg_params, xml_path)
    exp_params = ensure_uncertainty_exp_params(exp_params)

    experiment_overrides = config.get("experiment_overrides", {})
    algorithm_overrides = config.get("algorithm_overrides", {})
    if experiment_overrides:
        apply_overrides(exp_params, experiment_overrides, context="experiment override")

    scenarios = parse_scenarios(config["scenarios"], config_dir)
    loaded_data = preload_scenarios(scenarios)

    study_cfg = config["study"]
    search_space = config.get("search_space", {})
    objective = make_objective(
        scenarios,
        loaded_data,
        exp_params,
        base_alg_params,
        search_space,
        algorithm_overrides,
    )

    storage = build_storage(study_cfg.get("storage"), config_dir)
    study = optuna.create_study(
        direction=str(study_cfg.get("direction", "minimize")),
        sampler=build_sampler(study_cfg),
        storage=storage,
        pruner=build_pruner(study_cfg),
        study_name=build_study_name(study_cfg, base_alg_params),
        load_if_exists=bool(study_cfg.get("load_if_exists", True)),
    )
    if study_cfg.get("warm_start", False):
        initial_guess = {
            name: getattr(base_alg_params, name)
            for name, spec in search_space.items()
            if spec.get("type") != "fixed"
        }
        study.enqueue_trial(
            initial_guess,
            user_attrs={"warm_start": True},
            skip_if_exists=True,
        )

    total = int(study_cfg.get("n_trials", 100))
    interval = total if trial_interval is None else trial_interval
    for start in range(0, total, interval):
        # Wait for all parallel trials in this block, including pruned trials.
        count = min(interval, total - start)
        study.optimize(
            objective,
            n_trials=count,
            n_jobs=int(study_cfg.get("n_jobs", 1)),
            callbacks=callbacks,
        )
        if start + count < total and on_interval is not None:
            on_interval(study, start + count)
    print("Best:", study.best_params, study.best_value)
    return study


def main() -> None:
    run_tuning(parse_args().config)


if __name__ == "__main__":
    main()
