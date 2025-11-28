# from grid import create_empty_grid
# from segments import build_segments_from_grid
# from agents import create_circle_instance, create_grid_instance
# import old_format_xml
# import new_format_xml
# from alg_params import ORCAParams, ORCADDParams, ExperimentParams, DiffDriveParams
# import alg_params


# from grid import create_empty_grid
# from segments import build_segments_from_grid
# from agents import create_random_empty_instance
# import old_format_xml
# import new_format_xml
# from alg_params import ORCAParams, ORCADDParams, ExperimentParams, DiffDriveParams
# import alg_params


import os
import manavlib.io.xml_io as xml_io
import manavlib.gen.tasks as gen_tasks
import manavlib.gen.maps as gen_maps
import manavlib.gen.polygon as gen_polygon
from manavlib.common.params import DiffDriveAgentParams, BaseAlgParams, ExperimentParams
import numpy as np


AGENTS_NUMS = [4, 9, 16, 25]

TASKS_PER_AGENT_NUM = 10

X_SIZE = (0, 40)
Y_SIZE = (0, 40)
CELL_SIZE = 1.0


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

DENSITIES = {"super-dense": 4 * 0.3, "dense": 5 * 0.3, "middle": 6.5 * 0.3, "sparse": 8 * 0.3}

target_dir = "./generated-tasks/mesh-scenario/"
os.makedirs(target_dir, exist_ok=True)

for density in DENSITIES:
    curr_target_dir = os.path.join(target_dir, density)
    os.makedirs(curr_target_dir, exist_ok=True)

task_id = 0

for agents_num in AGENTS_NUMS:
    shuffles = set()
    task_in_num = 0
    while task_in_num < TASKS_PER_AGENT_NUM:

        start_states, goal_states, goal_ids = gen_tasks.create_mesh_instance(
            agents_num, 1.0, (0, 0)
        )
        if goal_ids.tobytes() in shuffles:
            continue
        
        task_in_num+=1
        shuffles.add(goal_ids.tobytes())
        
        for density in DENSITIES:
            curr_target_dir = os.path.join(target_dir, density)
            curr_start_states = start_states * DENSITIES[density]
            curr_start_states[:, 0:2] += 2 * DEFAULT_AGENT_PARAMS.size

            curr_goal_states = goal_states * DENSITIES[density]
            curr_goal_states[:, 0:2] += 2 * DEFAULT_AGENT_PARAMS.size
            
            
            task_path = os.path.join(curr_target_dir, f'{task_id}_task.xml')
            xml_io.create_agents_file(task_path, curr_start_states, curr_goal_states, DEFAULT_AGENT_PARAMS)
    
        task_id += 1


# for task_id in range(TASKS_NUM):
#     task_path = os.path.join(target_dir, f'{task_id}_task.xml')
#     start_states, goal_states = gen_tasks.create_random_empty_instance(AGENTS_NUM, Y_SIZE[1] // CELL_SIZE, X_SIZE[1] // CELL_SIZE, CELL_SIZE)


# xml_io.create_agents_file(task_path, start_states, goal_states, DEFAULT_AGENT_PARAMS)


config_path = os.path.join(target_dir, f"base_config.xml")
base_alg_params = BaseAlgParams()
xml_io.create_config_file(config_path, base_alg_params, EXPERIMENT_PARAMS)


h, w, occupancy_grid = gen_maps.create_empty_grid(X_SIZE, Y_SIZE, CELL_SIZE)
polygon_obstacles = gen_polygon.compute_poligons(occupancy_grid, CELL_SIZE)
map_path = os.path.join(target_dir, f"map.xml")
xml_io.create_map_file(map_path, occupancy_grid, CELL_SIZE, polygon_obstacles)
