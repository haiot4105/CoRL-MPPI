import numpy as np
import pytest
from mppi_rl import get_observation 
from mppi_rl.controllers import RLControllerPython
from mppi_rl.params import BaseAgentParams, RLParams

from hypothesis import given, settings, strategies as st
from hypothesis.strategies import composite
from hypothesis.extra.numpy import arrays



@composite
def observation_inputs(draw):
    num_neigh = draw(st.integers(min_value=2, max_value=20))
    size = draw(st.floats(min_value=0.1, max_value=5.0))
    r_vis = draw(st.floats(min_value=2 * size+1.0, max_value=30.0))
    curr_state = draw(arrays(np.float64, 5, elements=st.floats(-100, 100)))
    goal_state = draw(arrays(np.float64, 5, elements=st.floats(-100, 100)))
    curr_x, curr_y = curr_state[0], curr_state[1]
    dists = draw(arrays(np.float64, num_neigh, elements=st.floats(min_value=2*size, max_value=r_vis)))
    angles = draw(arrays(np.float64, num_neigh, elements=st.floats(min_value=-np.pi, max_value=np.pi)))
    dx = dists * np.cos(angles)
    dy = dists * np.sin(angles)
    neigh_x = curr_x + dx
    neigh_y = curr_y + dy
    rest = draw(arrays(np.float64, (num_neigh, 2), elements=st.floats(-5, 5)))
    neighbours_states = np.concatenate([
        neigh_x.reshape(-1, 1),
        neigh_y.reshape(-1, 1),
        rest
    ], axis=1)
    neighbours_sizes = draw(arrays(np.float64, num_neigh, elements=st.floats(0.1, 5.0)))
    return size, r_vis, curr_state, goal_state, neighbours_states, neighbours_sizes


@settings(max_examples=1000) 
@given(observation_inputs())
def test_obs_random(inputs):
    size, r_vis, curr_state, goal_state, neighbours_states, neighbours_sizes = inputs
    ctrl = RLControllerPython(0)
    ag_params = BaseAgentParams()
    ag_params.size = size
    ag_params.r_vis = r_vis

    rl_params = RLParams()
    rl_params.rad_eps = 0.0
    rl_params.weights_path = "./weights/policy1.onnx"
    rl_params.max_obs = 2

    ctrl.set_agent_params(ag_params)
    ctrl.set_alg_params(rl_params)


    obs_py = ctrl._get_obs(curr_state, neighbours_states, neighbours_sizes, goal_state).reshape(-1)
    obs_cpp = get_observation(curr_state, neighbours_states, neighbours_sizes, goal_state, rl_params.max_obs, ctrl.window, ctrl.scale)


    print("py:", obs_py, "cpp:", obs_cpp)
    
    assert obs_py.shape == obs_cpp.shape
    assert np.allclose(obs_py, obs_cpp, atol=1e-6), f"Mismatch:\npy={obs_py}\ncpp={obs_cpp}"


