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


# agents_num_from = 2
# agents_num_step = 1
# agents_num_to = 15

# target_dir = "/home/sadergachev/Documents/projects/multi-agent-nav/exp/mppi-ca/08-08-2023/grid-scenario/"

# x_size = (0, 20)
# y_size = (0, 20)
# cell_size = 1.0


# max_steps = 1000

# agent_radius = 0.3

# default_agent_dyn_model = DiffDriveParams()
# r_vis = 30.0
# default_agent_dyn_model.v_max = 1.0
# default_agent_dyn_model.v_min = -0.01
# default_agent_dyn_model.w_max = 2.0
# default_agent_dyn_model.w_min = -2.0

# dt = 0.1
# xy_goal_delta = 0.3

# height, width, occupancy_grid = create_empty_grid(x_size, y_size, cell_size)
# print(occupancy_grid)
# segments = build_segments_from_grid(occupancy_grid, cell_size)

# tasks_per_agent_num = 10


# task_id = 0

# for agents_num in (4, 9, 16):
#     for task_in_num in range(tasks_per_agent_num):
#         grid_h = int(agents_num ** 0.5)
#         distance_between = agent_radius * 5
#         offset_x = (x_size[1]-x_size[0]) / 2 - ((grid_h - 1) * distance_between / 2 + agent_radius  )
#         offset_y = (y_size[1]-y_size[0]) / 2 - ((grid_h - 1) * distance_between / 2 + agent_radius  )

#         new_xml_file_name = target_dir + "/new-xml/" + str(task_id) + "_task.xml"
#         old_xml_file_name = target_dir + "/old-xml/" + str(task_id) + "_task.xml"

#         orca_params = ORCADDParams()
#         exp_params = ExperimentParams()

#         exp_params.default_agent_radius = agent_radius
#         exp_params.default_r_vis = r_vis
#         exp_params.default_agent_dyn_model = default_agent_dyn_model

#         exp_params.timestep = dt
#         exp_params.xy_goal_tolerance = xy_goal_delta
#         exp_params.max_steps = max_steps

#         orca_params.default_max_num = 10
#         orca_params.default_time_horizon = 10.0
#         orca_params.default_obst_time_horizon = 10.0

#         orca_params.breakingties = 0
#         orca_params.allowsqueeze = False
#         orca_params.cutcorners = False
#         orca_params.hweight = 1.0
#         orca_params.search_type = alg_params.STRAIGHT_LINE_PATHPLANNING
#         orca_params.r_eps = 0.05

#         st_states, gl_states = create_grid_instance(agents_num, distance_between , (offset_x, offset_y))
#         new_format_xml.create_agents_file(new_xml_file_name, st_states, gl_states, exp_params)
#         old_format_xml.create_task_file(old_xml_file_name, st_states, gl_states, orca_params, exp_params ,occupancy_grid, cell_size, segments)
#         task_id += 1

# new_format_xml.create_map_file(target_dir + "/new-xml/map.xml", occupancy_grid, cell_size, segments)
