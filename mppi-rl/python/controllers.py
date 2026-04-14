from typing import Optional
import numpy as np
import numpy.typing as npt
from manavlib.common.params import (
    BaseAgentParams,
    BaseAlgParams,
    DiffDriveAgentParams,
)
import onnxruntime as ort
from collections import namedtuple
from .params import *
import os

from ._mppi_rl import (
    _BaseAgentParams,
    _DiffDriveAgentParams,
    _BaseAlgParams,
    _RLParams,
    _IController,
    _MPPIRLControllerOld,
    _MPPIORCAController,
    _MPPIRLController,
    _RLController,
)


class BaseController:
    def __init__(self, a_id: int):
        self.a_id = a_id

    def _call_cpp_or_default(self, method_name: str, default_factory):
        if hasattr(self, "cpp_controller") and hasattr(self.cpp_controller, method_name):
            return getattr(self.cpp_controller, method_name)()
        return default_factory()

    def set_agent_params(self, agent_params: BaseAgentParams):
        raise NotImplementedError

    def set_alg_params(self, alg_params: BaseAlgParams):
        raise NotImplementedError

    def next_step(
        self,
        curr_state: npt.NDArray,
        neighbours_states: npt.NDArray,
        neighbours_sizes: npt.NDArray,
        goal_state: npt.NDArray,
    ) -> npt.NDArray:
        raise NotImplementedError


class SynchronizationController(BaseController):

    def __init__(self, a_id: int):
        super().__init__(a_id)
        self.agent_params: DiffDriveAgentParams = DiffDriveAgentParams()
        self.t = 0

    def set_agent_params(self, agent_params: DiffDriveAgentParams):
        self.agent_params = agent_params

    def set_alg_params(self, alg_params: SynchronizationParams):
        pass

    def next_step(
        self,
        curr_state: npt.NDArray,
        neighbours_states: npt.NDArray,
        neighbours_sizes: npt.NDArray,
        goal_state: npt.NDArray,
    ) -> npt.NDArray:

        v = self.agent_params.v_max
        w = self.agent_params.w_max

        linear_speed = v * np.cos(0.05 * self.t)
        angular_speed = w * np.cos(0.1 * self.t)

        self.t += 1

        return np.array([linear_speed, angular_speed], dtype=np.float64)


class ConstController(BaseController):

    def __init__(self, a_id: int):
        super().__init__(a_id)
        self.control: npt.NDArray = np.zeros(0)

    def set_agent_params(self, agent_params: BaseAgentParams):
        pass

    def set_alg_params(self, alg_params: ConstParams):
        self.control = alg_params.control

    def next_step(
        self,
        curr_state: npt.NDArray,
        neighbours_states: npt.NDArray,
        neighbours_sizes: npt.NDArray,
        goal_state: npt.NDArray,
    ) -> npt.NDArray:

        return self.control


class RLController(BaseController):

    def __init__(self, a_id: int):
        super().__init__(a_id)
        self.cpp_controller = _RLController(a_id)

    def set_agent_params(self, agent_params: BaseAgentParams):
        agent_params_cpp = convert_params_python_cpp(agent_params)
        self.cpp_controller.set_agent_params(agent_params_cpp)

    def set_alg_params(self, alg_params: RLParams):
        alg_params_cpp = convert_params_python_cpp(alg_params)
        self.cpp_controller.set_alg_params(alg_params_cpp)

    def next_step(
        self,
        curr_state: npt.NDArray,
        neighbours_states: npt.NDArray,
        neighbours_sizes: npt.NDArray,
        goal_state: npt.NDArray,
    ) -> npt.NDArray:

        return self.cpp_controller.next_step(
            curr_state, neighbours_states, neighbours_sizes, goal_state
        )
    

class MPPIRLControllerOld(BaseController):

    def __init__(self, a_id: int):
        super().__init__(a_id)
        self.cpp_controller = _MPPIRLControllerOld(a_id)

    def set_agent_params(self, agent_params: BaseAgentParams):
        agent_params_cpp = convert_params_python_cpp(agent_params)
        self.cpp_controller.set_agent_params(agent_params_cpp)

    def set_alg_params(self, alg_params: MPPIRLOldParams):
        alg_params_cpp = convert_params_python_cpp(alg_params)
        self.cpp_controller.set_alg_params(alg_params_cpp)

    def next_step(
        self,
        curr_state: npt.NDArray,
        neighbours_states: npt.NDArray,
        neighbours_sizes: npt.NDArray,
        goal_state: npt.NDArray,
    ) -> npt.NDArray:

        return self.cpp_controller.next_step(
            curr_state, neighbours_states, neighbours_sizes, goal_state
        )
    
    def get_main_trajectory(self):
        return self.cpp_controller.get_main_trajectory()
    
    def get_rollout_trajectories(self):
        return self.cpp_controller.get_rollout_trajectories()

    def get_last_linear_constraints(self):
        return self._call_cpp_or_default(
            "get_last_linear_constraints",
            lambda: np.zeros((0, 0), dtype=np.float64),
        )

    def get_last_lp_input_mean(self):
        return self._call_cpp_or_default(
            "get_last_lp_input_mean",
            lambda: np.zeros((0,), dtype=np.float64),
        )

    def get_last_lp_input_std(self):
        return self._call_cpp_or_default(
            "get_last_lp_input_std",
            lambda: np.zeros((0,), dtype=np.float64),
        )

    def get_last_lp_output_mean(self):
        return self._call_cpp_or_default(
            "get_last_lp_output_mean",
            lambda: np.zeros((0,), dtype=np.float64),
        )

    def get_last_lp_output_std(self):
        return self._call_cpp_or_default(
            "get_last_lp_output_std",
            lambda: np.zeros((0,), dtype=np.float64),
        )

    def get_last_lp_feasible(self):
        return self._call_cpp_or_default(
            "get_last_lp_feasible",
            lambda: np.bool_(False),
        )

    def get_lp_input_means_trace(self):
        return self._call_cpp_or_default(
            "get_lp_input_means_trace",
            lambda: np.zeros((0, 0), dtype=np.float64),
        )

    def get_lp_input_stds_trace(self):
        return self._call_cpp_or_default(
            "get_lp_input_stds_trace",
            lambda: np.zeros((0, 0), dtype=np.float64),
        )

    def get_lp_output_means_trace(self):
        return self._call_cpp_or_default(
            "get_lp_output_means_trace",
            lambda: np.zeros((0, 0), dtype=np.float64),
        )

    def get_lp_output_stds_trace(self):
        return self._call_cpp_or_default(
            "get_lp_output_stds_trace",
            lambda: np.zeros((0, 0), dtype=np.float64),
        )

    def get_lp_feasible_trace(self):
        return self._call_cpp_or_default(
            "get_lp_feasible_trace",
            lambda: np.zeros((0,), dtype=np.bool_),
        )

    def get_rl_means_trace(self):
        return self._call_cpp_or_default(
            "get_rl_means_trace",
            lambda: np.zeros((0, 0), dtype=np.float64),
        )

    def get_rl_stds_trace(self):
        return self._call_cpp_or_default(
            "get_rl_stds_trace",
            lambda: np.zeros((0, 0), dtype=np.float64),
        )

    def get_rl_rnn_outputs_trace(self):
        return self._call_cpp_or_default(
            "get_rl_rnn_outputs_trace",
            lambda: np.zeros((0, 0), dtype=np.float32),
        )

    def get_costs_after_running(self):
        return self._call_cpp_or_default(
            "get_costs_after_running",
            lambda: np.zeros((0,), dtype=np.float64),
        )

    def get_costs_after_terminal(self):
        return self._call_cpp_or_default(
            "get_costs_after_terminal",
            lambda: np.zeros((0,), dtype=np.float64),
        )

    def get_costs_after_control(self):
        return self._call_cpp_or_default(
            "get_costs_after_control",
            lambda: np.zeros((0,), dtype=np.float64),
        )

    def get_costs_final(self):
        return self._call_cpp_or_default(
            "get_costs_final",
            lambda: np.zeros((0,), dtype=np.float64),
        )

    def get_result_control_sequence(self):
        return self._call_cpp_or_default(
            "get_result_control_sequence",
            lambda: np.zeros((0, 0), dtype=np.float64),
        )

    def get_result_control_sequence_std(self):
        return self._call_cpp_or_default(
            "get_result_control_sequence_std",
            lambda: np.zeros((0, 0), dtype=np.float64),
        )
    
    
class MPPIORCAController(BaseController):

    def __init__(self, a_id: int):
        super().__init__(a_id)
        self.cpp_controller = _MPPIORCAController(a_id)

    def set_agent_params(self, agent_params: BaseAgentParams):
        agent_params_cpp = convert_params_python_cpp(agent_params)
        self.cpp_controller.set_agent_params(agent_params_cpp)

    def set_alg_params(self, alg_params: MPPIORCAParams):
        alg_params_cpp = convert_params_python_cpp(alg_params)
        self.cpp_controller.set_alg_params(alg_params_cpp)

    def next_step(
        self,
        curr_state: npt.NDArray,
        neighbours_states: npt.NDArray,
        neighbours_sizes: npt.NDArray,
        goal_state: npt.NDArray,
    ) -> npt.NDArray:

        return self.cpp_controller.next_step(
            curr_state, neighbours_states, neighbours_sizes, goal_state
        )
    
    def get_main_trajectory(self):
        return self.cpp_controller.get_main_trajectory()
    
    def get_rollout_trajectories(self):
        return self.cpp_controller.get_rollout_trajectories()

    def get_last_linear_constraints(self):
        return self._call_cpp_or_default(
            "get_last_linear_constraints",
            lambda: np.zeros((0, 0), dtype=np.float64),
        )

    def get_last_lp_input_mean(self):
        return self._call_cpp_or_default(
            "get_last_lp_input_mean",
            lambda: np.zeros((0,), dtype=np.float64),
        )

    def get_last_lp_input_std(self):
        return self._call_cpp_or_default(
            "get_last_lp_input_std",
            lambda: np.zeros((0,), dtype=np.float64),
        )

    def get_last_lp_output_mean(self):
        return self._call_cpp_or_default(
            "get_last_lp_output_mean",
            lambda: np.zeros((0,), dtype=np.float64),
        )

    def get_last_lp_output_std(self):
        return self._call_cpp_or_default(
            "get_last_lp_output_std",
            lambda: np.zeros((0,), dtype=np.float64),
        )

    def get_last_lp_feasible(self):
        return self._call_cpp_or_default(
            "get_last_lp_feasible",
            lambda: np.bool_(False),
        )

    def get_lp_input_means_trace(self):
        return self._call_cpp_or_default(
            "get_lp_input_means_trace",
            lambda: np.zeros((0, 0), dtype=np.float64),
        )

    def get_lp_input_stds_trace(self):
        return self._call_cpp_or_default(
            "get_lp_input_stds_trace",
            lambda: np.zeros((0, 0), dtype=np.float64),
        )

    def get_lp_output_means_trace(self):
        return self._call_cpp_or_default(
            "get_lp_output_means_trace",
            lambda: np.zeros((0, 0), dtype=np.float64),
        )

    def get_lp_output_stds_trace(self):
        return self._call_cpp_or_default(
            "get_lp_output_stds_trace",
            lambda: np.zeros((0, 0), dtype=np.float64),
        )

    def get_lp_feasible_trace(self):
        return self._call_cpp_or_default(
            "get_lp_feasible_trace",
            lambda: np.zeros((0,), dtype=np.bool_),
        )

    def get_costs_after_running(self):
        return self._call_cpp_or_default(
            "get_costs_after_running",
            lambda: np.zeros((0,), dtype=np.float64),
        )

    def get_costs_after_terminal(self):
        return self._call_cpp_or_default(
            "get_costs_after_terminal",
            lambda: np.zeros((0,), dtype=np.float64),
        )

    def get_costs_after_control(self):
        return self._call_cpp_or_default(
            "get_costs_after_control",
            lambda: np.zeros((0,), dtype=np.float64),
        )

    def get_costs_final(self):
        return self._call_cpp_or_default(
            "get_costs_final",
            lambda: np.zeros((0,), dtype=np.float64),
        )

    def get_result_control_sequence(self):
        return self._call_cpp_or_default(
            "get_result_control_sequence",
            lambda: np.zeros((0, 0), dtype=np.float64),
        )

    def get_result_control_sequence_std(self):
        return self._call_cpp_or_default(
            "get_result_control_sequence_std",
            lambda: np.zeros((0, 0), dtype=np.float64),
        )


class MPPIRLController(MPPIORCAController):

    def __init__(self, a_id: int):
        super().__init__(a_id)
        self.cpp_controller = _MPPIRLController(a_id)

    def set_agent_params(self, agent_params: BaseAgentParams):
        agent_params_cpp = convert_params_python_cpp(agent_params)
        self.cpp_controller.set_agent_params(agent_params_cpp)

    def set_alg_params(self, alg_params: MPPIRLParams):
        alg_params_cpp = convert_params_python_cpp(alg_params)
        self.cpp_controller.set_alg_params(alg_params_cpp)

    def next_step(
        self,
        curr_state: npt.NDArray,
        neighbours_states: npt.NDArray,
        neighbours_sizes: npt.NDArray,
        goal_state: npt.NDArray,
    ) -> npt.NDArray:

        return self.cpp_controller.next_step(
            curr_state, neighbours_states, neighbours_sizes, goal_state
        )
    
    def get_main_trajectory(self):
        return self.cpp_controller.get_main_trajectory()
    
    def get_rollout_trajectories(self):
        return self.cpp_controller.get_rollout_trajectories()

    def get_rl_means_trace(self):
        return self._call_cpp_or_default(
            "get_rl_means_trace",
            lambda: np.zeros((0, 0), dtype=np.float64),
        )

    def get_rl_stds_trace(self):
        return self._call_cpp_or_default(
            "get_rl_stds_trace",
            lambda: np.zeros((0, 0), dtype=np.float64),
        )

    def get_rl_rnn_outputs_trace(self):
        return self._call_cpp_or_default(
            "get_rl_rnn_outputs_trace",
            lambda: np.zeros((0, 0), dtype=np.float32),
        )

    
    
    
    
    
    
    


class RLControllerPython(BaseController):

    def __init__(self, a_id: int):
        self.a_id = a_id
        self.max_obs = None
        self.scale = None
        self.session = None
        self.window = None
        self.size = 0.0
        self.rad_eps = 0.0
        self.r_vis = 0.0


    def set_agent_params(self, agent_params: BaseAgentParams):
        self.size = agent_params.size
        self.r_vis = agent_params.r_vis
        self.scale = 0.03 / (self.size + self.rad_eps)


    def set_alg_params(self, alg_params: RLParams):
        cwd = os.getcwd()
        self.session = ort.InferenceSession(
            alg_params.weights_path, providers=["CPUExecutionProvider"]
        )
        self.max_obs = alg_params.max_obs
        self.rnn_states_size = self.session.get_inputs()[1].shape[1]
        self.rnn_states = np.zeros((1, self.rnn_states_size), dtype=np.float32)
        self.rad_eps = alg_params.rad_eps
        self.scale = 0.03 / (self.size + self.rad_eps)
        self.window = alg_params.window * self.scale

    def next_step(
        self,
        curr_state: npt.NDArray,
        neighbours_states: npt.NDArray,
        neighbours_sizes: npt.NDArray,
        goal_state: npt.NDArray,
    ) -> npt.NDArray:

        obs = self._get_obs(
            curr_state, neighbours_states, neighbours_sizes, goal_state
        )

        assert obs.shape == (1, self.max_obs * 2 + 2)
        obs = obs.astype(np.float32)
        ort_input = {
            "obs": obs[0, :].reshape(1, 2 + 2 * self.max_obs).astype(np.float32),
            "rnn_states": self.rnn_states.reshape(1, self.rnn_states_size).astype(np.float32)
        }

        output = self.session.run(None, ort_input)

        output_means, output_stddevs, output_rnn_state = output
        action = output_means[0].reshape(-1)
        linear_speed = np.clip(action[0], a_min=-1, a_max=1)
        angular_speed = np.clip(2.0 * action[1], a_min=-2.0, a_max=2.0)

        self.rnn_states = output_rnn_state
        return np.array([linear_speed, angular_speed], dtype=np.float64)

    def _get_obs(
        self,
        curr_state: npt.NDArray,
        neighbours_states: npt.NDArray,
        neighbours_sizes: npt.NDArray,
        goal_state: npt.NDArray,
    ):
        agent_pos = (
            np.concatenate((curr_state[None, 0:2], neighbours_states[:, 0:2]))
            * self.scale
        )
        agent_vel = (
            np.concatenate((curr_state[None, 3:], neighbours_states[:, 2:]))
            * self.scale
        )

        agent_angle = (curr_state[2] + np.pi) % (2 * np.pi) - np.pi
        goal_pos = goal_state[0:2] * self.scale
        ego_agent_pos = agent_pos[:, :] - agent_pos[0, :]
        dists = np.round(np.linalg.norm(ego_agent_pos, axis=1), 10)

        nearest_ids = np.argsort(dists, kind="stable")[1 : self.max_obs + 1]
        nearest_dists = dists[nearest_ids]

        nearest_ego_agent_pos = ego_agent_pos[nearest_ids]

        nearest_angles = np.arctan2(
            nearest_ego_agent_pos[:, 1], nearest_ego_agent_pos[:, 0]
        )
        nearest_angles = nearest_angles - agent_angle

        nearest_angles = np.remainder(nearest_angles + np.pi, 2 * np.pi) - np.pi
        
        cond = (nearest_dists < self.window) & (np.abs(nearest_dists - self.window) > 1e-10)
        nearest_angles = np.where(cond , nearest_angles / np.pi, 1.0).reshape(self.max_obs, 1)
        nearest_dists = np.where(cond, nearest_dists / self.window, 1.0).reshape(self.max_obs, 1)
        
        obs = np.concatenate((nearest_dists, nearest_angles), axis=-1).reshape(
            -1
        )
        ego_goal = goal_pos - agent_pos[0]
        goal_dist = np.linalg.norm(ego_goal)
        goal_dist_norm = np.where(
            goal_dist < self.window, goal_dist / self.window, 1.0
        ).reshape(1)
        angle2goal = np.arctan2(ego_goal[1], ego_goal[0]).reshape(1)
        angle2goal = (
            np.remainder(angle2goal - agent_angle + np.pi, 2 * np.pi) - np.pi
        )
        obs = np.concatenate((goal_dist_norm, angle2goal / np.pi, obs), axis=0)
        return obs.reshape(1, -1)
