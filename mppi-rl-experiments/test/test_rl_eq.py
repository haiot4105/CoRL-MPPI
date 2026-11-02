import pytest
import numpy as np
import os
import copy
from datetime import timedelta
from pathlib import Path
from datetime import datetime



import manavlib.io.xml_io as xml_io
from manavlib.common import params as ma_params
from mppi_rl.params import *
from mppi_rl.controllers import *

# import sys
# sys.path.append('../run')

from run.utils.dyn_models import get_dynamics
from run.utils.visualize import *
from run.utils.experiment import Experiment
from run.utils.unc_exp_params import UncertaintyExperimentParams

ma_params.ExperimentParams = UncertaintyExperimentParams



AGENTS_NUM = 10
TASK_ID = 10
TASK_DIR = "./test/tasks/"
RL_CONFIG_NAME = "rl_config"
RL_PY_CONFIG_NAME = "rl_python_config"
WEIGHTS_DIR = Path(__file__).resolve().parents[2] / "src" / "weights"


@pytest.fixture(scope="module")
def experiments():
    task_path = os.path.join(TASK_DIR, f"{TASK_ID}_task.xml")
    default_agent_params, start_states, goal_states, agents_params = xml_io.read_xml_agents(task_path)
    start_states = start_states[:AGENTS_NUM]
    goal_states = goal_states[:AGENTS_NUM]
    agents_params = agents_params[:AGENTS_NUM]

    # Динамика агентов
    agent_models = [get_dynamics(agents_params[i])(agents_params[i]) for i in range(AGENTS_NUM)]

    # Загрузка конфигов
    rl_config_path = os.path.join(TASK_DIR, f"{RL_CONFIG_NAME}.xml")
    rl_py_config_path = os.path.join(TASK_DIR, f"{RL_PY_CONFIG_NAME}.xml")
    rl_exp_params, rl_alg_params = xml_io.read_xml_config(rl_config_path)
    rl_py_exp_params, rl_py_alg_params = xml_io.read_xml_config(rl_py_config_path)


    weights_path = WEIGHTS_DIR / rl_alg_params.weights_path
    assert weights_path.exists(), "Weights file does not exist!"
    rl_alg_params.weights_path = str(weights_path.absolute())

    weights_path = WEIGHTS_DIR / rl_py_alg_params.weights_path
    assert weights_path.exists(), "Weights file does not exist!"
    rl_py_alg_params.weights_path = str(weights_path.absolute())

    # Создание экспериментов
    ma_params.ExperimentParams = UncertaintyExperimentParams
    rl_experiment = Experiment(
        start_states, goal_states, AGENTS_NUM,
        copy.deepcopy(agents_params),
        copy.deepcopy(rl_alg_params),
        copy.deepcopy(rl_exp_params),
        agent_models, True, False
    )
    rl_py_experiment = Experiment(
        start_states, goal_states, AGENTS_NUM,
        copy.deepcopy(agents_params),
        copy.deepcopy(rl_py_alg_params),
        copy.deepcopy(rl_py_exp_params),
        agent_models, True, False
    )
    return {
        "rl": (rl_experiment, rl_exp_params),
        "py": (rl_py_experiment, rl_py_exp_params),
        "goal_states": goal_states,
        "agents_params": agents_params
    }

def run_and_log(experiment: Experiment, name, goal_states, exp_params, agents_params, img_path):
    results = experiment.start_threaded()
    log_np = np.stack(results.log_state, axis=0)
    td_h_m_s = str(timedelta(seconds=results.sim_time)).split(":")
    
    print(f"[{name}] Success:", results.success)
    print(f"[{name}] Collisions:", results.collisions)
    print(f"[{name}] Steps:", results.steps)
    print(f"[{name}] Time: {td_h_m_s[1]} m : {float(td_h_m_s[2]):.2f}s")
    print(f"[{name}] Time per agent's step:", results.sim_time / (AGENTS_NUM * results.steps))

    fig = create_image(log_np, goal_states, exp_params, agents_params, show_vel=True, show_y=True, dpi=300, title=name)

    fig.savefig(img_path, bbox_inches='tight')

    return log_np

def test_cpp_python_equivalence(experiments):
    rl_experiment, rl_exp_params = experiments["rl"]
    rl_py_experiment, rl_py_exp_params = experiments["py"]
    goal_states = experiments["goal_states"]
    agents_params = experiments["agents_params"]

    today = datetime.now()
    now_day_time = today.strftime("%d_%m_%Y_%H_%M_%S")
    rl_log_np = run_and_log(rl_experiment, "RL ONNX (C++)", goal_states, rl_exp_params, agents_params, f"./img/rl_cpp_trajectories_{now_day_time}.svg")
    rl_py_log_np = run_and_log(rl_py_experiment, "RL ONNX (Python)", goal_states, rl_py_exp_params, agents_params, f"./img/rl_py_trajectories_{now_day_time}.svg")

    assert rl_log_np.shape == rl_py_log_np.shape
    assert np.allclose(rl_log_np, rl_py_log_np, atol=1e-3)
