import numpy as np
from hypothesis import given, settings, strategies as st
from hypothesis.extra.numpy import arrays
from hypothesis.strategies import composite

from mppi_rl import get_observation, get_observation_enc
from mppi_rl.controllers import RLControllerPython
from mppi_rl.params import BaseAgentParams


FLOATS = st.floats(
    min_value=-100.0,
    max_value=100.0,
    allow_nan=False,
    allow_infinity=False,
    width=64,
)


def make_python_controller(size, r_vis, max_obs):
    ctrl = RLControllerPython(0)
    ag_params = BaseAgentParams()
    ag_params.size = size
    ag_params.r_vis = r_vis
    ctrl.set_agent_params(ag_params)
    ctrl.window = r_vis * ctrl.scale
    ctrl.max_obs = max_obs
    return ctrl


@composite
def observation_inputs(draw, *, need_min_agents=False):
    max_obs = draw(st.integers(min_value=3, max_value=10))
    min_agents = max_obs if need_min_agents else 0
    num_neigh = draw(st.integers(min_value=min_agents, max_value=50))
    size = draw(
        st.floats(
            min_value=0.1,
            max_value=5.0,
            allow_nan=False,
            allow_infinity=False,
            width=64,
        )
    )
    r_vis = draw(
        st.floats(
            min_value=2 * size + 1.0,
            max_value=30.0,
            allow_nan=False,
            allow_infinity=False,
            width=64,
        )
    )

    curr_state = draw(arrays(np.float64, 5, elements=FLOATS))
    goal_state = draw(arrays(np.float64, 5, elements=FLOATS))

    dists = draw(
        arrays(
            np.float64,
            num_neigh,
            elements=st.floats(
                min_value=2 * size,
                max_value=5 * r_vis,
                allow_nan=False,
                allow_infinity=False,
                width=64,
            ),
        )
    )
    angles = draw(
        arrays(
            np.float64,
            num_neigh,
            elements=st.floats(
                min_value=-np.pi,
                max_value=np.pi,
                allow_nan=False,
                allow_infinity=False,
                width=64,
            ),
        )
    )

    neigh_x = curr_state[0] + dists * np.cos(angles)
    neigh_y = curr_state[1] + dists * np.sin(angles)
    rest = draw(arrays(np.float64, (num_neigh, 2), elements=FLOATS))
    neighbours_states = np.concatenate(
        [neigh_x.reshape(-1, 1), neigh_y.reshape(-1, 1), rest],
        axis=1,
    )
    neighbours_sizes = draw(
        arrays(
            np.float64,
            num_neigh,
            elements=st.floats(
                min_value=0.1,
                max_value=5.0,
                allow_nan=False,
                allow_infinity=False,
                width=64,
            ),
        )
    )

    return (
        max_obs,
        size,
        r_vis,
        curr_state,
        goal_state,
        neighbours_states,
        neighbours_sizes,
    )


@settings(max_examples=500, deadline=None)
@given(observation_inputs(need_min_agents=True))
def test_flat_observation_matches_python_controller(inputs):
    (
        max_obs,
        size,
        r_vis,
        curr_state,
        goal_state,
        neighbours_states,
        neighbours_sizes,
    ) = inputs
    ctrl = make_python_controller(size, r_vis, max_obs)

    obs_py = ctrl._get_obs(
        curr_state, neighbours_states, neighbours_sizes, goal_state
    ).reshape(-1)
    obs_cpp = get_observation(
        curr_state,
        neighbours_states,
        neighbours_sizes,
        goal_state,
        ctrl.max_obs,
        ctrl.window,
        ctrl.scale,
    )

    assert obs_py.shape == obs_cpp.shape
    assert np.allclose(obs_py, obs_cpp, atol=1e-6), (
        f"Mismatch:\npy={obs_py}\ncpp={obs_cpp}"
    )


@settings(max_examples=500, deadline=None)
@given(observation_inputs())
def test_encoder_observation_matches_python_controller(inputs):
    (
        max_obs,
        size,
        r_vis,
        curr_state,
        goal_state,
        neighbours_states,
        neighbours_sizes,
    ) = inputs
    ctrl = make_python_controller(size, r_vis, max_obs)

    obs_py = ctrl._get_obs_enc(
        curr_state, neighbours_states, neighbours_sizes, goal_state
    )
    ego_cpp, neighbours_cpp, neighbour_mask_cpp = get_observation_enc(
        curr_state,
        neighbours_states,
        neighbours_sizes,
        goal_state,
        ctrl.max_obs,
        ctrl.window,
        ctrl.scale,
    )
    
    ego_cpp = np.asarray(ego_cpp).reshape(1, 2)
    neighbours_cpp = np.asarray(neighbours_cpp).reshape(1, ctrl.max_obs, 2)
    neighbour_mask_cpp = np.asarray(neighbour_mask_cpp).reshape(1, ctrl.max_obs)


    assert np.allclose(obs_py["ego"], ego_cpp, atol=1e-6)
    assert np.allclose(obs_py["neighbors"], neighbours_cpp, atol=1e-6)
    assert np.allclose(obs_py["neighbor_mask"], neighbour_mask_cpp, atol=1e-6)

