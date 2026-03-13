from typing import Dict, Tuple, List, Optional
import numpy as np
import numpy.typing as npt
import os
import copy
import optuna

import manavlib.io.xml_io as xml_io
from manavlib.common import params as ma_params
from manavlib.common.params import ExperimentParams
from mppi_rl.params import MPPIRLParams

from ..utils.experiment import Experiment
from ..utils.unc_exp_params import UncertaintyExperimentParams
from ..utils.dyn_models import BaseDyn, get_dynamics
from ..utils.exp_results import ExperimentResults

import datetime

ma_params.ExperimentParams = UncertaintyExperimentParams


SCENARIOS = {
    "./tasks/circle-scenario-unc": ([5, 20, 35], 10),
    "./tasks/mesh-scenario-unc/dense": ([0, 1, 2, 3, 20, 21, 22, 23], 10),
}

# SCENARIOS = {
#     "./tasks/circle-scenario-unc": ([5, 10], 10),
#     "./tasks/mesh-scenario-unc/dense": ([0, 1, 2, 3], 10),
# }

# SCENARIOS = {
#     "./tasks/circle-scenario-unc": ([4], 3),
#     "./tasks/mesh-scenario-unc/dense": ([0], 3),
# }


def compute_max_dist(start_states: npt.NDArray, goal_states: npt.NDArray) -> float:
    diff = goal_states - start_states
    dists = np.linalg.norm(diff, axis=-1)
    return np.max(dists)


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
            max_dist = compute_max_dist(start_states, goal_states)
            scenario[task_id] = (
                start_states,
                goal_states,
                agents_num,
                agents_params,
                agent_models,
                max_dist,
            )

        loaded_scenarios[scenario_path] = scenario
    return loaded_scenarios


def suggest_params(trial: optuna.trial.Trial):

    params = MPPIRLParams()
    params.batch_size = 1000
    params.time_steps = 30
    params.sample_mean = np.array([0.0, 0.0])
    params.sample_cov = np.array([[0.15, 0.0], [0.0, 0.6]])
    params.control_limits = np.array([[-1.0, 1.0], [-2.0, 2.0]])
    params.initial_values = np.array([0.0, 0.0])
    params.dt = 0.1
    params.mppi_lambda = trial.suggest_categorical(
        "mppi_lambda", [0.25, 0.5, 1.0, 5.0, 10.0, 15.0, 20.0, 25.0]
    )
    params.mppi_gamma = 0.000001
    params.control_noise_std = np.array([0.3, 0.8])
    params.rad_eps = 0.01
    params.use_ma_cost = True
    params.ma_dist_threshold = 2.0
    params.ma_close_to_goal_dist = 0.5
    params.ma_close_to_goal_ts = 3
    params.max_neighbors_num = 5
    params.terminal_lookahead_distance = 5.0
    params.velocity_close_to_goal_dist = 0.5
    params.linear_velocity_close_to_goal_dist = 0.5
    params.rl_percent = 0.0
    params.weights_path = ""
    params.max_obs = 0
    params.use_chebyshev_rl = True
    params.use_chebyshev_mppi = True
    params.use_orca = True
    params.exclude_trajectories = True
    params.orca_time_boundary = 0.11
    params.orca_responsibility_factor = 0.5
    params.orca_opt_zero_vel = True
    params.orca_ignore_radius = 1.0
    params.k_alpha = -3.0
    params.k_alpha2 = -3.0
    params.constraints_max_time = 1
    params.noise_in_control = True

    params.ma_dist_weight = trial.suggest_float("ma_dist_weight", 1.0, 100.0, log=True)
    params.ma_collision_value = trial.suggest_float(
        "ma_collision_value", 10000, 1000000, log=True
    )
    params.dist_to_goal_weight = trial.suggest_float(
        "dist_to_goal_weight", 10.0, 100.0, log=True
    )
    params.terminal_weight = trial.suggest_float(
        "terminal_weight", 0.1, 10000.0, log=True
    )
    params.velocity_weight = trial.suggest_float(
        "velocity_weight", 0.01, 15.0, log=True
    )
    params.linear_velocity_weight = trial.suggest_float(
        "linear_velocity_weight", 0.1, 10000.0, log=True
    )

    return params


def compute_score(
    results: ExperimentResults,
    max_dist,
) -> float:
    if not results.success or results.collisions > 0:
        return 1_000_000.0
    return float(results.steps / max_dist) + 50.0 * results.jiggle


def eval_on_scenario(
    start_states: npt.NDArray,
    goal_states: npt.NDArray,
    agents_num: int,
    agent_models: List[BaseDyn],
    agents_params: List[ma_params.BaseAgentParams],
    alg_params: ma_params.BaseAlgParams,
    exp_params: ExperimentParams,
    max_dist: float,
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
    return (
        compute_score(results, max_dist),
        results
    )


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
            ],
        ],
    ],
    exp_params: ExperimentParams,
):

    def objective(trial: optuna.trial.Trial) -> float:
        score_full = 0.0
        success_rate = 0.0
        avg_makespan = 0.0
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
                    )
                    success_rate += results.success
                    avg_collisions += results.collisions
                    avg_makespan += results.steps
                    avg_makespan_dist += results.steps / max_dist
                    avg_jiggle += results.jiggle

                    count += 1
                    score_full += score

        success_rate /= count
        avg_collisions /= count
        avg_makespan /= count
        avg_makespan_dist /= count
        avg_jiggle /= count

        trial.set_user_attr("success_rate", success_rate)
        trial.set_user_attr("avg_collisions", avg_collisions)
        trial.set_user_attr("avg_makespan", avg_makespan)
        trial.set_user_attr("avg_makespan_dist", avg_makespan_dist)
        trial.set_user_attr("avg_jiggle", avg_jiggle)

        return score_full

    return objective


if __name__ == "__main__":

    loaded_data = preload_scenarios(SCENARIOS)
    exp_params, _ = xml_io.read_xml_config("./run/tuning/tun_exp_config.xml")
    exp_params.max_steps = 700
    objective = make_objective(SCENARIOS, loaded_data, exp_params)

    sampler = optuna.samplers.TPESampler(
        seed=10, multivariate=False, n_startup_trials=30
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
        study_name="mppi_lambda_tuning",
        load_if_exists=True,
    )
    study.optimize(objective, n_trials=1000, n_jobs=3)
    print("Best:", study.best_params, study.best_value)
