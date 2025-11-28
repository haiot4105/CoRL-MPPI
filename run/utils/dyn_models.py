from __future__ import annotations

import numpy as np
from manavlib.common.params import BaseAgentParams, DiffDriveAgentParams
from mppi_rl.params import UncertaintyDiffDriveAgentParams
from typing import Optional, TypeVar, Type
import numpy.typing as npt

def get_dynamics(agent_params: BaseAgentParams) -> type[BaseDyn]:
    if agent_params.model_name == DiffDriveAgentParams.model_name:
        return DiffDriveDyn
    if agent_params.model_name == UncertaintyDiffDriveAgentParams.model_name:
        return UncertaintyDiffDriveDyn
    else:
        return BaseDyn


class BaseDyn:
    def __init__(self, agent_params: BaseAgentParams):
        pass
    
    def control_uncertainty(self, rng: np.random.Generator) -> npt.NDArray:
        raise NotImplementedError

    def dynamic_model(self, state: npt.NDArray, control: npt.NDArray) -> npt.NDArray:
        raise NotImplementedError

    def state_shift(self, state: npt.NDArray) -> npt.NDArray:
        raise NotImplementedError


class DiffDriveDyn(BaseDyn):

    def control_uncertainty(self, rng: np.random.Generator) -> npt.NDArray:
        return np.zeros(2, dtype=np.float64)

    def __init__(self, agent_params: DiffDriveAgentParams):
        self.v_max = agent_params.v_max
        self.v_min = agent_params.v_min
        self.w_max = agent_params.w_max
        self.w_min = agent_params.w_min

    def dynamic_model(self, state: npt.NDArray, control: npt.NDArray):
        theta = np.float64(state[2])
        v = np.clip(np.float64(control[0]), self.v_min, self.v_max)
        w = np.clip(np.float64(control[1]), self.w_min, self.w_max)
        dx = v * np.cos(theta, dtype=np.float64)
        dy = v * np.sin(theta, dtype=np.float64)
        dtheta = w
        return np.array([dx, dy, dtheta])

    def state_shift(self, state: npt.NDArray):
        return np.zeros_like(state)


class UncertaintyDiffDriveDyn(DiffDriveDyn):

    def control_uncertainty(self, rng: np.random.Generator) -> npt.NDArray:
        return rng.normal(np.zeros(2, dtype=np.float64), self.control_noise_std)

    def __init__(self, agent_params: UncertaintyDiffDriveAgentParams):
        super().__init__(agent_params)
        self.control_noise_std = agent_params.control_noise_std

    def dynamic_model(self, state: npt.NDArray, control: npt.NDArray) -> npt.NDArray:
        return super().dynamic_model(state, control)

    def state_shift(self, state: npt.NDArray) -> npt.NDArray:
        return super().state_shift(state)
