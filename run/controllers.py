from typing import Optional
import numpy as np
import numpy.typing as npt
from manavlib.common.params import BaseAgentParams, BaseAlgParams, DiffDriveAgentParams
import onnxruntime as ort
from collections import namedtuple



def get_controller_type(alg_params: BaseAlgParams) -> type:
    if alg_params.alg_name == "base":
        return BaseController
    if alg_params.alg_name == "rl-base":
        return RLBaseController
    if alg_params.alg_name == "synchronization":
        return SynchronizationController
    if alg_params.alg_name == "const":
        return ConstController
    else:
        return BaseController


class BaseController:
    def __init__(self, a_id: int):
        self.a_id = a_id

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


State = namedtuple("State", ["agent_pos", "agent_vel", "goal_pos", "agent_angle"])

class SynchronizationParams(BaseAlgParams):
    alg_name = "synchronization"



class SynchronizationController(BaseController):
    
    def __init__(self, a_id: int):
        self.a_id = a_id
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
    

class ConstParams(BaseAlgParams):
    alg_name = "const"

    def __init__(self):
        self.control: npt.NDArray = np.zeros(0)


class ConstController(BaseController):
    
    def __init__(self, a_id: int):
        self.a_id = a_id
        self.agent_params: DiffDriveAgentParams = DiffDriveAgentParams()
        self.control: npt.NDArray = np.zeros(0)


    def set_agent_params(self, agent_params: DiffDriveAgentParams):
        self.agent_params = agent_params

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



class RLBaseParams(BaseAlgParams):
    alg_name = "rl-base"

class RLBaseController(BaseController):
    
    def __init__(self, a_id: int):
        self.a_id = a_id
        self.max_obs = 2
        self.session = ort.InferenceSession("../weights/policy_onnx2_v1.onnx", providers=["CPUExecutionProvider"])
        self.scale = None

    def set_agent_params(self, agent_params: BaseAgentParams):
        self.scale = 0.03 / agent_params.size
        self.window = agent_params.r_vis * self.scale

    def set_alg_params(self, alg_params: RLBaseParams):
        pass

    def next_step(
        self,
        curr_state: npt.NDArray,
        neighbours_states: npt.NDArray,
        neighbours_sizes: npt.NDArray,
        goal_state: npt.NDArray,
    ) -> npt.NDArray:
        agent_pos = np.concatenate((curr_state[None, 0:2], neighbours_states[:, 0:2]))
        agent_vel = np.concatenate((curr_state[None, 3:], neighbours_states[:, 2:]))
        angle = (curr_state[2] + np.pi) % (2 * np.pi) - np.pi
        state = State(
            agent_pos = agent_pos * self.scale,
            agent_vel = agent_vel * self.scale,
            goal_pos = goal_state[0:2] * self.scale,
            agent_angle = angle,
        )
        obs = self._get_obs(state)
        
        assert obs.shape == (1, self.max_obs * 2 + 2)
        obs = obs.reshape(1, 1, self.max_obs * 2 + 2)
        obs = obs.astype(np.float32)
        output = self.session.run(None, {"agents_observation": obs})
        agents_loc = output[0]
        agents_scale = output[1]
        action = agents_loc.reshape(-1)
        linear_speed = np.clip(action[0], a_min=-1, a_max=1)
        angular_speed = np.clip(2.0 * action[1], a_min=-2.0, a_max=2.0)

        return np.array([linear_speed, angular_speed], dtype=np.float64)
    
    
    def _get_obs(self, state: State):
        agent_pos = state.agent_pos
        goal_pos = state.goal_pos
        ego_agent_pos = agent_pos[:, :] - agent_pos[0, :]
        dists = np.linalg.norm(ego_agent_pos, axis=1)
        nearest_ids = np.argsort(dists)[1:self.max_obs + 1]
        nearest_dists = dists[nearest_ids]
        nearest_ego_agent_pos = ego_agent_pos[nearest_ids]
        nearest_angles = np.arctan2(nearest_ego_agent_pos[:, 1], nearest_ego_agent_pos[:, 0]) 
        nearest_angles = nearest_angles - state.agent_angle
        nearest_angles = np.remainder(nearest_angles + np.pi, 2 * np.pi) - np.pi
        nearest_angles = np.where(nearest_dists < self.window, nearest_angles / np.pi, 1.0).reshape(self.max_obs, 1) 
        nearest_dists = np.where(nearest_dists < self.window, nearest_dists / self.window, 1.0).reshape(self.max_obs, 1)
        obs = np.concatenate((nearest_dists, nearest_angles), axis=-1).reshape(-1) # (num_agents, self.max_obs * 2)
        ego_goal = goal_pos - agent_pos[0] 
        goal_dist = np.linalg.norm(ego_goal) 
        goal_dist_norm = np.where(goal_dist < self.window, goal_dist / self.window, 1.0).reshape(1)
        angle2goal = np.arctan2(ego_goal[1], ego_goal[0]).reshape(1)
        angle2goal = np.remainder(angle2goal - state.agent_angle + np.pi, 2 * np.pi) - np.pi
        obs = np.concatenate((goal_dist_norm, angle2goal / np.pi, obs), axis=0) # (num_agents, 1 + 1 + self.max_obs * 2)
        return obs.reshape(1, -1)
