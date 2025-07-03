import sys
sys.path.append('../../')

from manavlib.gen.grid import create_empty_grid
from  manavlib.gen.segments import build_segments_from_grid
from manavlib.gen.agents import create_random_empty_instance

import manavlib.io.new_xml_io as new_xml_io
# import new_format_xml
from manavlib.gen.params import ExperimentParams, DiffDriveAgentParams




agents_num = 25
tasks_num = 100

target_dir = "/home/sadergachev/Documents/projects/multi-agent-nav/exp/mppi-ca/16-02-2024/random-empty-scenario-heter"

cell_size = 1.0
x_size = (0, 40 * cell_size)
y_size = (0, 40 * cell_size)


max_steps = 1000



agents_sizes = [0.2, 0.5]
v_maxs = [1.0, 3.0]
w_maxs = [2.0, 6.0]

# agent_radius = 0.3

default_agent_params = DiffDriveAgentParams()
default_agent_params.r_vis = 30.0
default_agent_params.v_max = 1.0
default_agent_params.v_min = -0.01
default_agent_params.w_max = 2.0
default_agent_params.w_min = -2.0
default_agent_params.size = 0.3

dt = 0.1
xy_goal_delta = 0.3

height, width, occupancy_grid = create_empty_grid(x_size, y_size, cell_size)
segments = build_segments_from_grid(occupancy_grid, cell_size)


for task_id in range(tasks_num):
    

    new_xml_file_name = target_dir + "/new-xml/" + str(task_id) + "_task.xml"
    old_xml_file_name = target_dir + "/old-xml/" + str(task_id) + "_task.xml"

    # orca_params = ORCADDParams()
    exp_params = ExperimentParams()

    # exp_params.default_agent_radius = agent_radius
    # exp_params.default_r_vis = r_vis
    # exp_params.default_agent_dyn_model = default_agent_dyn_model
    
    exp_params.timestep = dt
    exp_params.xy_goal_tolerance = xy_goal_delta
    exp_params.max_steps = max_steps
    
    # orca_params.default_max_num = 10
    # orca_params.default_time_horizon = 10.0 
    # orca_params.default_obst_time_horizon = 10.0

    # orca_params.breakingties = 0
    # orca_params.allowsqueeze = False
    # orca_params.cutcorners = False
    # orca_params.hweight = 1.0
    # orca_params.search_type = alg_params.STRAIGHT_LINE_PATHPLANNING
    # orca_params.r_eps = 0.05
    agents_params = []
    for a_id in range(agents_num):
        agent_params = DiffDriveAgentParams()
        agent_params.r_vis = default_agent_params.r_vis
        agent_params.size = agents_sizes[a_id % len(agents_sizes)]
        agent_params.v_max = v_maxs[a_id % len(v_maxs)]
        agent_params.v_min = default_agent_params.v_min
        agent_params.w_max = w_maxs[a_id % len(w_maxs)]
        agent_params.w_min = -w_maxs[a_id % len(w_maxs)]
        agents_params.append(agent_params)



    st_states, gl_states = create_random_empty_instance(agents_num, y_size[1] // cell_size, x_size[1] // cell_size, cell_size)
    new_xml_io.create_agents_file(new_xml_file_name, st_states, gl_states, default_agent_params, exp_params, agents_params)
    # old_format_xml.create_task_file(old_xml_file_name, st_states, gl_states, orca_params, exp_params ,occupancy_grid, cell_size, segments)


new_xml_io.create_map_file(target_dir + "/new-xml/map.xml", occupancy_grid, cell_size, segments)
