from typing import Dict, Tuple, List, Optional
import numpy as np
import numpy.typing as npt
import os
import copy
import optuna
import manavlib.io.xml_io as xml_io
from manavlib.common import params as ma_params
from manavlib.common.params import ExperimentParams
from mppi_rl.params import MPPIORCAParams, MPPIRLOldParams

import pathlib
import sys

from ..utils.experiment import Experiment
from ..utils.unc_exp_params import UncertaintyExperimentParams
from ..utils.dyn_models import BaseDyn, get_dynamics
from ..utils.exp_results import ExperimentResults

import datetime

ma_params.ExperimentParams = UncertaintyExperimentParams


SCENARIOS = {
    "./tasks/corridor-scenario-unc": ([9, 12], 5),
    "./tasks/circle-scenario-unc": ([15, 45, 50], 5),
    "./tasks/mesh-dense-scenario-unc": ([20, 25, 30, 35], 5),
    "./tasks/circle-layered-scenarios-unc": ([2, 3], 5),
}

# SCENARIOS = {
#     "./tasks/circle-scenario-unc": ([5], 2),
#     "./tasks/mesh-dense-scenario-unc": ([0], 2),
#     "./tasks/corridor-scenario-unc": ([4], 2),
# }

WEIGHTS_PATH = (pathlib.Path(__file__).parent.parent.parent.parent / "src" / "weights").resolve()

# SCENARIOS = {
#     "./tasks/circle-scenario-unc": ([5, 10], 10),
#     "./tasks/mesh-scenario-unc/dense": ([0, 1, 2, 3], 10),
# }

# SCENARIOS = {
#     "./tasks/circle-scenario-unc": ([4], 3),
#     "./tasks/mesh-scenario-unc/dense": ([0], 3),
# }


def compute_travel_dists(start_states: npt.NDArray, goal_states: npt.NDArray) -> Tuple[float, float]:
    diff = goal_states - start_states
    dists = np.linalg.norm(diff, axis=-1)
    return np.max(dists), np.sum(dists)


def preload_scenarios(
    scenarios: Dict[str, Tuple[List[int], int]],
) -> Dict[
    str,
    Dict[
        int,
        Tuple[
            npt.NDArray,
            npt.NDArray,
            int,
            List[ma_params.BaseAgentParams],
            List[BaseDyn],
            float,
            float
        ],
    ],
]:
    loaded_scenarios = dict()
    for scenario_path, scenario_launch_params in scenarios.items():
        tasks, retry = scenario_launch_params
        scenario = dict()
        for task_id in tasks:
            task_path = os.path.join(scenario_path, f"{task_id}_task.xml")
            default_agent_params, start_states, goal_states, agents_params = (
                xml_io.read_xml_agents(task_path)
            )
            agents_num = start_states.shape[0]
            agent_models = [
                get_dynamics(agents_params[i])(agents_params[i])
                for i in range(agents_num)
            ]
            max_dist, sum_dist = compute_travel_dists(start_states, goal_states)
            scenario[task_id] = (
                start_states,
                goal_states,
                agents_num,
                agents_params,
                agent_models,
                max_dist,
                sum_dist
            )

        loaded_scenarios[scenario_path] = scenario
    return loaded_scenarios


def suggest_params(trial: optuna.trial.Trial):

    params = MPPIRLOldParams()
    params.batch_size = 1500
    params.time_steps = 30
    params.sample_mean = np.array([0.0, 0.0])
    params.sample_cov = np.array([[0.1, 0.0], [0.0, 0.81]])
    params.control_limits = np.array([[-1.0, 1.0], [-2.0, 2.0]])
    params.initial_values = np.array([0.0, 0.0])
    params.dt = 0.1
    params.mppi_lambda = 1.25
    params.mppi_gamma = 0.000001
    params.control_noise_std = np.array([0.32, 0.9])
    params.rad_eps = 0.01
    params.use_ma_cost = True




    params.ma_side_dist_threshold = 3.0
    params.ma_dist_threshold = 1.0
    params.ma_close_to_goal_dist = 0.5
    params.ma_close_to_goal_ts = 3
    params.max_neighbors_num = 5

    params.lookahead_distance = 5.0
    params.lookahead_close_to_goal_dist = 0.3

    params.use_chebyshev_mppi = True
    params.use_chebyshev_rl = False
    params.exclude_trajectories = True
    params.orca_time_boundary = 0.11
    params.orca_responsibility_factor = 0.5
    params.orca_opt_zero_vel = True
    params.orca_ignore_radius = 1.0
    params.k_alpha = -3.0
    params.k_alpha2 = -2.4
    params.noise_in_control = True
    params.rl_percent = 0.5
    params.weights_path = str(WEIGHTS_PATH / "mlspace_social_v5_latest.onnx")
    params.max_obs = 5
    params.constraints_max_time = 3
    params.window = 10.0
    params.jiggle_cost_max_time = 0
    params.jiggle_close_to_goal_dist = 1.0

    params.ma_dist_weight = trial.suggest_float(
        "ma_dist_weight", 0.1, 500.0, log=True
    )

    params.ma_av_dist_weight = trial.suggest_float(
        "ma_av_dist_weight", 0.1, 500.0, log=True
    )

    params.ma_side_weight = trial.suggest_float(
        "ma_side_weight", 5.0, 500.0, log=True
    )

    params.ma_collision_value = trial.suggest_float(
        "ma_collision_value", 10.0, 100000, log=True
    )
    params.dist_to_goal_weight = trial.suggest_float(
        "dist_to_goal_weight", 0.1, 500.0, log=True
    )
    params.terminal_weight = trial.suggest_float(
        "terminal_weight", 0.1, 500.0, log=True
    )

    params.jiggle_weight = trial.suggest_float(
        "jiggle_weight", 0.1, 500.0, log=True
    )

    return params


def compute_score(
    results: ExperimentResults,
    sum_dist: float
) -> float:
    if results.collisions > 0:
        return 10_000_000.0
    if not results.success:
        return 1_000_000.0
    return float(results.travel_delay / (sum_dist))


def eval_on_scenario(
    start_states: npt.NDArray,
    goal_states: npt.NDArray,
    agents_num: int,
    agent_models: List[BaseDyn],
    agents_params: List[ma_params.BaseAgentParams],
    alg_params: ma_params.BaseAlgParams,
    exp_params: ExperimentParams,
    max_dist: float,
    sum_dist: float
):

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


def make_objective(
    scenarios: Dict[str, Tuple[List[int], int]],
    loaded_data: Dict[
        str,
        Dict[
            int,
            Tuple[
                npt.NDArray,
                npt.NDArray,
                int,
                List[ma_params.BaseAgentParams],
                List[BaseDyn],
                float,
                float,
            ],
        ],
    ],
    exp_params: ExperimentParams,
):

    def objective(trial: optuna.trial.Trial) -> float:
        score_full = 0.0
        success_rate = 0.0
        avg_makespan = 0.0
        avg_flowtime = 0.0
        avg_delay = 0.0
        avg_makespan_dist = 0.0
        avg_collisions = 0.0
        avg_jiggle = 0.0
        count = 0
        for scenario_path, scenario_launch_params in scenarios.items():
            tasks, retry = scenario_launch_params
            for task_id in tasks:
                (
                    start_states,
                    goal_states,
                    agents_num,
                    agents_params,
                    agent_models,
                    max_dist,
                    sum_dist
                ) = loaded_data[scenario_path][task_id]
                alg_params = suggest_params(trial)

                for i in range(retry):
                    exp_params.seed = i  # type: ignore[attr-defined]
                    score, results = eval_on_scenario(
                        start_states,
                        goal_states,
                        agents_num,
                        agent_models,
                        agents_params,
                        alg_params,
                        exp_params,
                        max_dist,
                        sum_dist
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
                    if trial.should_prune():
                        trial.set_user_attr("pruned_at_step", count)
                        trial.set_user_attr("pruned_intermediate_score", intermediate_score)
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

        return score_full

    return objective


if __name__ == "__main__":

    loaded_data = preload_scenarios(SCENARIOS)
    exp_params, _ = xml_io.read_xml_config("./run/tuning/tun_exp_config.xml")
    objective = make_objective(SCENARIOS, loaded_data, exp_params)

    sampler = optuna.samplers.TPESampler(
        seed=10, multivariate=True, n_startup_trials=10, constant_liar=True
    )

    today = datetime.datetime.now()
    now_day_time = today.strftime("%d_%m_%Y_%H_%M_%S")
    storage_url = f"sqlite:///run/tuning/mppi_optuna.db"
    print(storage_url)
    study = optuna.create_study(
        direction="minimize",
        sampler=sampler,
        storage=storage_url,
        pruner=optuna.pruners.SuccessiveHalvingPruner(),
        study_name=f"corl_mppi_tuning_{now_day_time}",
        load_if_exists=True,
    )
    study.optimize(objective, n_trials=500, n_jobs=3)
    print("Best:", study.best_params, study.best_value)
