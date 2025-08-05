import numpy as np
from manavlib.common.params import BaseAgentParams, DiffDriveAgentParams
from typing import Optional
import numpy.typing as npt


def get_dynamics(agent_params: BaseAgentParams) -> type:
    if agent_params.model_name == DiffDriveAgentParams.model_name:
        return DiffDriveDyn
    else:
        return BaseDyn


class BaseDyn:
    def __init__(self, agent_params: BaseAgentParams):
        pass

    def dynamic_model(self, state: npt.NDArray, control: npt.NDArray)-> npt.NDArray:
        raise NotImplementedError

    def state_shift(self, state: npt.NDArray) -> npt.NDArray:
        raise NotImplementedError


class DiffDriveDyn(BaseDyn):

    def __init__(self, agent_params: DiffDriveAgentParams):
        self.v_max = agent_params.v_max
        self.v_min = agent_params.v_min
        self.w_max = agent_params.w_max
        self.w_min = agent_params.w_min

    def dynamic_model(self, state, control):
        theta = np.float64(state[2])
        v = np.clip(np.float64(control[0]), self.v_min, self.v_max)
        w = np.clip(np.float64(control[1]), self.w_min, self.w_max)
        dx = v * np.cos(theta, dtype=np.float64)
        dy = v * np.sin(theta, dtype=np.float64)
        dtheta = w
        return np.array([dx, dy, dtheta])

    def state_shift(self, state):
        return np.zeros_like(state)

