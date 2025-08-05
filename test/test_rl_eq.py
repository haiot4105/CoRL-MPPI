# import numpy as np
# from sys import float_info
# import os
# import sys
# import copy
# from datetime import timedelta
# import manavlib.io.xml_io as xml_io
# from manavlib.common import params as ma_params
# from mppi_rl.params import *
# from mppi_rl.controllers import *

# sys.path.append('../run')

# from dyn_models import get_dynamics
# from visualize import *
# import utils

# ma_params.ExperimentParams = utils.UncertaintyExperimentParams
# EPS = float_info.epsilon



# AGENTS_NUM = 50
# TASK_ID = 50
# TASK_DIR = "./tasks/"
# RL_CONFIG_NAME = "rl_config"
# RL_PY_CONFIG_NAME =  "rl_python_config"

# task_path = os.path.join(TASK_DIR, f"{TASK_ID}_task.xml")
# default_agent_params, start_states, goal_states, agents_params = xml_io.read_xml_agents(task_path)


# agent_models = [
#     get_dynamics(agents_params[i])(agents_params[i]) for i in range(AGENTS_NUM)
# ]

# start_states = start_states[:AGENTS_NUM]
# goal_states = goal_states[:AGENTS_NUM]
# agents_params = agents_params[:AGENTS_NUM]



# rl_config_path = os.path.join(TASK_DIR, f"{RL_CONFIG_NAME}.xml")
# rl_py_config_path = os.path.join(TASK_DIR, f"{RL_PY_CONFIG_NAME}.xml")

# rl_exp_params, rl_alg_params = xml_io.read_xml_config(rl_config_path)
# rl_py_exp_params, rl_py_alg_params = xml_io.read_xml_config(rl_py_config_path)




# rl_experiment = utils.Experiment(
#     start_states,
#     goal_states,
#     AGENTS_NUM,
#     copy.copy(agents_params),
#     copy.copy(rl_alg_params),
#     copy.copy(rl_exp_params),
#     agent_models,
#     True,
#     False,
# )
# rl_py_experiment = utils.Experiment(
#     start_states,
#     goal_states,
#     AGENTS_NUM,
#     copy.copy(agents_params),
#     copy.copy(rl_py_alg_params),
#     copy.copy(rl_py_exp_params),
#     agent_models,
#     True,
#     False,
# )

# rl_results = rl_experiment.start()
# rl_py_results = rl_py_experiment.start()


# success, collisions, steps, t_dur, log_state, log_traj = rl_results
# rl_log_np = np.stack(log_state, axis=0)
# td_h_m_s = str(timedelta(seconds=t_dur)).split(":")

# print("Success:", success)
# print("Collisions:", collisions)
# print("Steps:", steps)
# print(f"Time: {td_h_m_s[1]} m : {td_h_m_s[2]:.2}s")
# print("Time per agent's step:", t_dur / (AGENTS_NUM * steps))

# success, collisions, steps, t_dur, log_state, log_traj = rl_py_results
# rl_py_log_np = np.stack(log_state, axis=0)
# td_h_m_s = str(timedelta(seconds=t_dur)).split(":")

# print("Success:", success)
# print("Collisions:", collisions)
# print("Steps:", steps)
# print(f"Time: {td_h_m_s[1]} m : {td_h_m_s[2]:.2}s")
# print("Time per agent's step:", t_dur / (AGENTS_NUM * steps))


# fig = create_image(rl_log_np, goal_states, rl_exp_params, agents_params, show_vel=True, show_y=True, dpi=300)
# fig.savefig("./img/rl_trajectories.svg", bbox_inches='tight')


# fig = create_image(rl_py_log_np, goal_states, rl_py_exp_params, agents_params, show_vel=True, show_y=True, dpi=300)
# fig.savefig("./img/rl_py_trajectories.svg", bbox_inches='tight')


# assert rl_log_np.shape == rl_py_log_np.shape
# assert np.allclose(rl_log_np, rl_py_log_np, atol=1e-6), f"Mismatch:\npy={rl_log_np}\ncpp={rl_py_log_np}"




import pytest
import numpy as np
from sys import float_info
import os
import copy
from datetime import timedelta

import manavlib.io.xml_io as xml_io
from manavlib.common import params as ma_params
from mppi_rl.params import *
from mppi_rl.controllers import *

import sys
sys.path.append('../run')

from dyn_models import get_dynamics
from visualize import *
import utils

ma_params.ExperimentParams = utils.UncertaintyExperimentParams


# Настройка констант
AGENTS_NUM = 10
TASK_ID = 10
TASK_DIR = "./tasks/"
RL_CONFIG_NAME = "rl_config"
RL_PY_CONFIG_NAME = "rl_python_config"

@pytest.fixture(scope="module")
def experiments():
    # Загрузка начальных параметров агентов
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

    # Создание экспериментов
    ma_params.ExperimentParams = utils.UncertaintyExperimentParams
    rl_experiment = utils.Experiment(
        start_states, goal_states, AGENTS_NUM,
        copy.deepcopy(agents_params),
        copy.deepcopy(rl_alg_params),
        copy.deepcopy(rl_exp_params),
        agent_models, True, False
    )
    rl_py_experiment = utils.Experiment(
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

def run_and_log(experiment, name, goal_states, exp_params, agents_params, img_path):
    results = experiment.start()
    success, collisions, steps, t_dur, log_state, log_traj = results
    log_np = np.stack(log_state, axis=0)
    td_h_m_s = str(timedelta(seconds=t_dur)).split(":")
    
    print(f"[{name}] Success:", success)
    print(f"[{name}] Collisions:", collisions)
    print(f"[{name}] Steps:", steps)
    print(f"[{name}] Time: {td_h_m_s[1]} m : {float(td_h_m_s[2]):.2f}s")
    print(f"[{name}] Time per agent's step:", t_dur / (AGENTS_NUM * steps))

    fig = create_image(log_np, goal_states, exp_params, agents_params, show_vel=True, show_y=True, dpi=300, title=name)

    fig.savefig(img_path, bbox_inches='tight')

    return log_np

def test_cpp_python_equivalence(experiments):
    rl_experiment, rl_exp_params = experiments["rl"]
    rl_py_experiment, rl_py_exp_params = experiments["py"]
    goal_states = experiments["goal_states"]
    agents_params = experiments["agents_params"]

    rl_log_np = run_and_log(rl_experiment, "RL ONNX (C++)", goal_states, rl_exp_params, agents_params, "./img/rl_cpp_trajectories.svg")
    rl_py_log_np = run_and_log(rl_py_experiment, "RL ONNX (Python)", goal_states, rl_py_exp_params, agents_params, "./img/rl_py_trajectories.svg")

    assert rl_log_np.shape == rl_py_log_np.shape
    assert np.allclose(rl_log_np, rl_py_log_np, atol=1e-6)
