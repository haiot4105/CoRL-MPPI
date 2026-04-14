import copy
import os
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pytest

import manavlib.io.xml_io as xml_io
from manavlib.common import params as ma_params

from mppi_rl.params import MPPIRLParams, MPPIRLOldParams
from run.utils.dyn_models import get_dynamics
from run.utils.experiment import Experiment
from run.utils.unc_exp_params import UncertaintyExperimentParams
from run.utils.visualize import create_image


ma_params.ExperimentParams = UncertaintyExperimentParams

ROOT_DIR = Path(__file__).resolve().parents[2]
TASKS_DIR = ROOT_DIR / "experiments" / "test" / "tasks"
CONFIGS_DIR = ROOT_DIR / "experiments" / "test" / "tasks"
IMAGE_DIR = ROOT_DIR / "experiments" / "test" / "img"

# Базовый список можно расширять прямо в файле.
DEFAULT_CONFIG_PATHS = [
    CONFIGS_DIR / "division" / "simple_mppi_config.xml",
    CONFIGS_DIR / "division" / "n_step_mppi_config.xml",
    CONFIGS_DIR / "division" / "corl_mppi_config.xml",
]

FULL_PARITY = os.getenv("MPPI_RL_FULL_PARITY", "0") == "1"
ENABLE_SCENARIO_PARITY = os.getenv("MPPI_RL_ENABLE_SCENARIO", "1") == "1"
SAVE_IMAGES = os.getenv("MPPI_RL_SAVE_IMAGES", "1") == "1"
PARITY_ATOL = float(os.getenv("MPPI_RL_PARITY_ATOL", "1e-16"))
TASK_IDS = [2, 10, 50] if FULL_PARITY else [10]

# 0 => использовать всех агентов из task-файла.
AGENTS_LIMIT = int(os.getenv("MPPI_RL_AGENTS_LIMIT", "0"))


def _resolve_weights_path(raw_path: str, base_dir: Path) -> str:
    path = Path(raw_path)
    if path.is_absolute() and path.exists():
        return str(path)

    candidate = (base_dir / raw_path).resolve()
    if candidate.exists():
        return str(candidate)

    candidate = (ROOT_DIR / "src" / "weights" / path.name).resolve()
    return str(candidate)


def _resolve_config_path(raw_path: str) -> Path:
    path = Path(raw_path)
    if path.is_absolute() and path.exists():
        return path

    candidates = [
        (ROOT_DIR / raw_path).resolve(),
        (CONFIGS_DIR / raw_path).resolve(),
        (CONFIGS_DIR / "division" / raw_path).resolve(),
    ]
    for candidate in candidates:
        if candidate.exists():
            return candidate

    raise FileNotFoundError(f"Cannot resolve config path: {raw_path}")


def _collect_config_paths() -> list[Path]:
    raw = os.getenv("MPPI_RL_CONFIGS", "").strip()
    if not raw:
        return DEFAULT_CONFIG_PATHS

    return [
        _resolve_config_path(item.strip()) for item in raw.split(",") if item.strip()
    ]


def _case_id(case: tuple[Path, int]) -> str:
    config_path, task_id = case
    return f"{config_path.stem}-task{task_id}"


def _load_case(task_id: int, old_config_path: Path):
    task_path = TASKS_DIR / f"{task_id}_task.xml"
    _, start_states, goal_states, agents_params = xml_io.read_xml_agents(str(task_path))

    available_agents = len(agents_params)
    agents_num = (
        available_agents if AGENTS_LIMIT <= 0 else min(AGENTS_LIMIT, available_agents)
    )

    start_states = start_states[:agents_num]
    goal_states = goal_states[:agents_num]
    agents_params = agents_params[:agents_num]

    old_exp_params, old_alg_params = xml_io.read_xml_config(str(old_config_path))

    new_exp_params = copy.deepcopy(old_exp_params)
    new_alg_params = MPPIRLParams()
    for key, value in old_alg_params.__dict__.items():
        if hasattr(new_alg_params, key):
            setattr(new_alg_params, key, copy.deepcopy(value))

    assert isinstance(old_alg_params, MPPIRLOldParams)
    old_alg_params.weights_path = _resolve_weights_path(
        old_alg_params.weights_path, old_config_path.parent
    )

    assert isinstance(new_alg_params, MPPIRLParams)
    new_alg_params.weights_path = _resolve_weights_path(
        new_alg_params.weights_path, old_config_path.parent
    )

    if not FULL_PARITY:
        old_alg_params.batch_size = 128
        new_alg_params.batch_size = 128
        old_exp_params.max_steps = 80
        new_exp_params.max_steps = 80

    old_models = [
        get_dynamics(agents_params[i])(agents_params[i]) for i in range(agents_num)
    ]
    new_models = [
        get_dynamics(agents_params[i])(agents_params[i]) for i in range(agents_num)
    ]

    return {
        "agents_num": agents_num,
        "start_states": start_states,
        "goal_states": goal_states,
        "agents_params": agents_params,
        "old_exp_params": old_exp_params,
        "new_exp_params": new_exp_params,
        "old_alg_params": old_alg_params,
        "new_alg_params": new_alg_params,
        "old_models": old_models,
        "new_models": new_models,
    }


def _build_experiment(case, use_old: bool, save_logs: bool):
    return Experiment(
        case["start_states"],
        case["goal_states"],
        case["agents_num"],
        copy.deepcopy(case["agents_params"]),
        copy.deepcopy(case["old_alg_params"] if use_old else case["new_alg_params"]),
        copy.deepcopy(case["old_exp_params"] if use_old else case["new_exp_params"]),
        case["old_models"] if use_old else case["new_models"],
        save_logs=save_logs,
        save_traj_lines=False,
        use_seed=True,
    )


def _save_static_trajectory_image(
    log_np: np.ndarray,
    goal_states: np.ndarray,
    exp_params,
    agents_params,
    out_path: Path,
    title: str,
):
    IMAGE_DIR.mkdir(parents=True, exist_ok=True)
    fig = create_image(
        log_np,
        goal_states,
        exp_params,
        agents_params,
        dpi=220,
        show_y=True,
        show_vel=False,
        title=title,
    )
    fig.savefig(out_path, bbox_inches="tight")
    plt.close(fig)


def _assert_controller_debug_parity(old_ctrl, new_ctrl):
    np.testing.assert_allclose(
        old_ctrl.get_last_linear_constraints(),
        new_ctrl.get_last_linear_constraints(),
        atol=PARITY_ATOL,
        rtol=0.0,
    )

    np.testing.assert_allclose(
        old_ctrl.get_last_lp_input_mean(),
        new_ctrl.get_last_lp_input_mean(),
        atol=PARITY_ATOL,
        rtol=0.0,
    )
    np.testing.assert_allclose(
        old_ctrl.get_last_lp_input_std(),
        new_ctrl.get_last_lp_input_std(),
        atol=PARITY_ATOL,
        rtol=0.0,
    )
    np.testing.assert_allclose(
        old_ctrl.get_last_lp_output_mean(),
        new_ctrl.get_last_lp_output_mean(),
        atol=PARITY_ATOL,
        rtol=0.0,
    )
    np.testing.assert_allclose(
        old_ctrl.get_last_lp_output_std(),
        new_ctrl.get_last_lp_output_std(),
        atol=PARITY_ATOL,
        rtol=0.0,
    )
    assert old_ctrl.get_last_lp_feasible() == new_ctrl.get_last_lp_feasible()

    np.testing.assert_allclose(
        old_ctrl.get_costs_after_running(),
        new_ctrl.get_costs_after_running(),
        atol=PARITY_ATOL,
        rtol=0.0,
    )
    np.testing.assert_allclose(
        old_ctrl.get_costs_after_terminal(),
        new_ctrl.get_costs_after_terminal(),
        atol=PARITY_ATOL,
        rtol=0.0,
    )
    np.testing.assert_allclose(
        old_ctrl.get_costs_after_control(),
        new_ctrl.get_costs_after_control(),
        atol=PARITY_ATOL,
        rtol=0.0,
    )
    np.testing.assert_allclose(
        old_ctrl.get_costs_final(),
        new_ctrl.get_costs_final(),
        atol=PARITY_ATOL,
        rtol=0.0,
    )

    np.testing.assert_allclose(
        old_ctrl.get_result_control_sequence()[1:],
        new_ctrl.get_result_control_sequence()[0:-1],
        atol=PARITY_ATOL,
        rtol=0.0,
    )
    np.testing.assert_allclose(
        old_ctrl.get_result_control_sequence_std(),
        new_ctrl.get_result_control_sequence_std(),
        atol=PARITY_ATOL,
        rtol=0.0,
    )

    np.testing.assert_allclose(
        old_ctrl.get_lp_input_means_trace(),
        new_ctrl.get_lp_input_means_trace(),
        atol=PARITY_ATOL,
        rtol=0.0,
    )
    np.testing.assert_allclose(
        old_ctrl.get_lp_input_stds_trace(),
        new_ctrl.get_lp_input_stds_trace(),
        atol=PARITY_ATOL,
        rtol=0.0,
    )
    np.testing.assert_allclose(
        old_ctrl.get_lp_output_means_trace(),
        new_ctrl.get_lp_output_means_trace(),
        atol=PARITY_ATOL,
        rtol=0.0,
    )
    np.testing.assert_allclose(
        old_ctrl.get_lp_output_stds_trace(),
        new_ctrl.get_lp_output_stds_trace(),
        atol=PARITY_ATOL,
        rtol=0.0,
    )
    np.testing.assert_array_equal(
        old_ctrl.get_lp_feasible_trace(),
        new_ctrl.get_lp_feasible_trace(),
    )
    np.testing.assert_allclose(
        old_ctrl.get_rl_means_trace(),
        new_ctrl.get_rl_means_trace(),
        atol=PARITY_ATOL,
        rtol=0.0,
    )
    np.testing.assert_allclose(
        old_ctrl.get_rl_stds_trace(),
        new_ctrl.get_rl_stds_trace(),
        atol=PARITY_ATOL,
        rtol=0.0,
    )
    np.testing.assert_allclose(
        old_ctrl.get_rl_rnn_outputs_trace(),
        new_ctrl.get_rl_rnn_outputs_trace(),
        atol=PARITY_ATOL,
        rtol=0.0,
    )


def _add_step_context(step_idx: int, message: str) -> str:
    return f"[step={step_idx}] {message}"


CONFIG_PATHS = _collect_config_paths()
TEST_CASES = [
    (config_path, task_id) for config_path in CONFIG_PATHS for task_id in TASK_IDS
]


@pytest.mark.parametrize(
    ("config_path", "task_id"),
    TEST_CASES,
    ids=[_case_id(c) for c in TEST_CASES],
)
def test_mppi_rl_old_vs_new_step_parity(config_path: Path, task_id: int):
    case = _load_case(task_id, config_path)
    old_exp = _build_experiment(case, use_old=True, save_logs=False)
    new_exp = _build_experiment(case, use_old=False, save_logs=False)

    old_exp._initialize()
    new_exp._initialize()
    old_exp._initialize_logs()
    new_exp._initialize_logs()

    max_steps = min(old_exp.max_sim_steps, new_exp.max_sim_steps)
    for step_idx in range(max_steps):
        try:
            old_exp._compute_obs_batch()
            new_exp._compute_obs_batch()

            np.testing.assert_allclose(
                old_exp.curr_batch,
                new_exp.curr_batch,
                atol=PARITY_ATOL,
                rtol=0.0,
            )
            np.testing.assert_allclose(
                old_exp.goal_batch,
                new_exp.goal_batch,
                atol=PARITY_ATOL,
                rtol=0.0,
            )
            np.testing.assert_allclose(
                old_exp.neigh_batch,
                new_exp.neigh_batch,
                atol=PARITY_ATOL,
                rtol=0.0,
            )
            np.testing.assert_allclose(
                old_exp.neigh_sizes_batch,
                new_exp.neigh_sizes_batch,
                atol=PARITY_ATOL,
                rtol=0.0,
            )

            old_exp._compute_actions_threaded()
            new_exp._compute_actions_threaded()

            for a_id in range(case["agents_num"]):
                try:
                    _assert_controller_debug_parity(
                        old_exp.controllers[a_id],
                        new_exp.controllers[a_id],
                    )
                except AssertionError as exc:
                    raise AssertionError(
                        _add_step_context(
                            step_idx,
                            f"controller debug parity failed for agent {a_id}: {exc}",
                        )
                    ) from exc

            np.testing.assert_allclose(
                old_exp.new_controls,
                new_exp.new_controls,
                atol=PARITY_ATOL,
                rtol=0.0,
            )

            old_exp._apply_controls()
            new_exp._apply_controls()

            np.testing.assert_allclose(
                old_exp.agents_states,
                new_exp.agents_states,
                atol=PARITY_ATOL,
                rtol=0.0,
            )

            old_exp._update_logs()
            new_exp._update_logs()

            assert old_exp._check_stop() == new_exp._check_stop()
            if old_exp._check_stop():
                break
        except AssertionError as exc:
            raise AssertionError(
                _add_step_context(
                    step_idx,
                    f"step parity failed for config={config_path.name}, task_id={task_id}: {exc}",
                )
            ) from exc


@pytest.mark.skipif(not ENABLE_SCENARIO_PARITY, reason="Scenario parity disabled")
@pytest.mark.parametrize(
    ("config_path", "task_id"),
    TEST_CASES,
    ids=[_case_id(c) for c in TEST_CASES],
)
def test_mppi_rl_old_vs_new_scenario_parity(config_path: Path, task_id: int):
    case = _load_case(task_id, config_path)
    old_exp = _build_experiment(case, use_old=True, save_logs=True)
    new_exp = _build_experiment(case, use_old=False, save_logs=True)

    old_results = old_exp.start_threaded()
    new_results = new_exp.start_threaded()

    assert old_results.log_state is not None and new_results.log_state is not None
    old_log = np.stack(old_results.log_state, axis=0)
    new_log = np.stack(new_results.log_state, axis=0)

    if SAVE_IMAGES:
        base_name = f"{config_path.stem}_task{task_id}_n{case['agents_num']}"
        _save_static_trajectory_image(
            old_log,
            case["goal_states"],
            case["old_exp_params"],
            case["agents_params"],
            IMAGE_DIR / f"{base_name}_old.svg",
            f"OLD {config_path.stem} task={task_id} n={case['agents_num']}",
        )
        _save_static_trajectory_image(
            new_log,
            case["goal_states"],
            case["new_exp_params"],
            case["agents_params"],
            IMAGE_DIR / f"{base_name}_new.svg",
            f"NEW {config_path.stem} task={task_id} n={case['agents_num']}",
        )

    assert old_results.success == new_results.success
    assert old_results.collisions == new_results.collisions
    assert old_results.steps == new_results.steps
    assert old_results.flowtime == new_results.flowtime
    assert old_results.jiggle == new_results.jiggle
    assert old_results.travel_delay == new_results.travel_delay

    print(
        "old: ",
        old_results.success,
        old_results.collisions,
        old_results.steps,
        old_results.flowtime,
        old_results.jiggle,
        old_results.travel_delay,
    )
    print(
        "new: ",
        new_results.success,
        new_results.collisions,
        new_results.steps,
        new_results.flowtime,
        new_results.jiggle,
        new_results.travel_delay,
    )

    assert old_log.shape == new_log.shape
    np.testing.assert_allclose(old_log, new_log, atol=PARITY_ATOL, rtol=0.0)
