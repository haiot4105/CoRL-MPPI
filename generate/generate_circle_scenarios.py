import os
import manavlib.io.xml_io as xml_io
import manavlib.gen.tasks as gen_tasks
import manavlib.gen.maps as gen_maps
import manavlib.gen.polygon as gen_polygon
from manavlib.common.params import DiffDriveAgentParams, BaseAlgParams, ExperimentParams
import numpy as np


AGENTS_NUM_FROM = 2
AGENTS_NUM_STEP = 1
AGENTS_NUM_TO = 50

X_SIZE = (0, 20)
Y_SIZE = (0, 20)
CELL_SIZE = 1.0
CIRC_R = 7.0
CIRC_CENTER = (10, 10)

DEFAULT_AGENT_PARAMS = DiffDriveAgentParams()
DEFAULT_AGENT_PARAMS.r_vis = 30.0
DEFAULT_AGENT_PARAMS.size = 0.3
DEFAULT_AGENT_PARAMS.v_max = 1.0
DEFAULT_AGENT_PARAMS.v_min = -1.0
DEFAULT_AGENT_PARAMS.w_max = 2.0
DEFAULT_AGENT_PARAMS.w_min = -2.0

EXPERIMENT_PARAMS = ExperimentParams()
EXPERIMENT_PARAMS.max_steps = 1000
EXPERIMENT_PARAMS.timestep = 0.1
EXPERIMENT_PARAMS.xy_goal_tolerance = 0.3


target_dir = "./generated-tasks/circle-scenario/"
os.makedirs(target_dir, exist_ok=True)


for agents_num in range(AGENTS_NUM_FROM, AGENTS_NUM_TO+1, AGENTS_NUM_STEP):
    task_path = os.path.join(target_dir, f'{agents_num}_task.xml')
    start_states, goal_states = gen_tasks.create_circle_instance(CIRC_CENTER, CIRC_R, agents_num)

    xml_io.create_agents_file(task_path, start_states, goal_states, DEFAULT_AGENT_PARAMS)


config_path = os.path.join(target_dir, f'base_config.xml')
base_alg_params = BaseAlgParams()
xml_io.create_config_file(config_path, base_alg_params, EXPERIMENT_PARAMS)


h, w, occupancy_grid = gen_maps.create_empty_grid(X_SIZE, Y_SIZE, CELL_SIZE)
polygon_obstacles = gen_polygon.compute_poligons(occupancy_grid, CELL_SIZE)
map_path = os.path.join(target_dir, f'map.xml')
xml_io.create_map_file(map_path, occupancy_grid, CELL_SIZE, polygon_obstacles)



