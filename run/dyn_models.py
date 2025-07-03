import numpy as np
from agent_params import UncertaintyDiffDriveAgentParams, CarLikeAgentParams
from manavlib.common.params import *
from typing import Optional


def get_dynamics(agent_params: BaseAgentParams) -> Optional[type]:
    if agent_params.model_name == DiffDriveAgentParams.model_name:
        return DiffDriveDyn
    elif agent_params.model_name == CarLikeAgentParams.model_name:
        return CarLikeDyn
    elif agent_params.model_name == UncertaintyDiffDriveAgentParams.model_name:
        return UncertaintyDiffDriveDyn
    else:
        return None


class BaseDyn:
    def __init__(self, agent_params):
        pass

    def dynamic_model(self, state, control, dt):
        pass

    def state_shift(self, state, dt):
        pass


class DiffDriveDyn(BaseDyn):

    def __init__(self, agent_params: DiffDriveAgentParams):
        self.v_max = agent_params.v_max
        self.v_min = agent_params.v_min
        self.w_max = agent_params.w_max
        self.w_min = agent_params.w_min

    def dynamic_model(self, state, control, dt):
        dt = np.float64(dt)
        theta = np.float64(state[2])
        v = np.clip(np.float64(control[0]), self.v_min, self.v_max)
        w = np.clip(np.float64(control[1]), self.w_min, self.w_max)
        dx = v * np.cos(theta, dtype=np.float64) * dt
        dy = v * np.sin(theta, dtype=np.float64) * dt
        dtheta = w * dt
        return np.array([dx, dy, dtheta])

    def state_shift(self, state, dt):
        return state


class UncertaintyDiffDriveDyn(DiffDriveDyn):

    def __init__(self, agent_params: UncertaintyDiffDriveAgentParams):
        super().__init__(agent_params)
        self.control_noise_std = agent_params.control_noise_std

    def dynamic_model(self, state, control, dt):
        # noise = np.random.normal(control, self.control_noise_std)
        # control = control + noise

        control = np.random.normal(control, self.control_noise_std)
        return super().dynamic_model(state, control, dt)

    def state_shift(self, state, dt):
        return super().state_shift(state, dt)


class CarLikeDyn(BaseDyn):

    def __init__(self, agent_params: CarLikeAgentParams):
        self.dist_between_axles = agent_params.dist_between_axles
        self.inv_l = np.float64(1.0) / np.float64(self.dist_between_axles)

    def dynamic_model(self, state, control, dt):
        dt = np.float64(dt)
        theta = np.float64(state[2])
        v = np.float64(control[0])
        phi = np.float64(control[1])
        dx = v * np.cos(theta, dtype=np.float64) * dt
        dy = v * np.sin(theta, dtype=np.float64) * dt
        dtheta = (v * self.inv_l * np.tan(phi, dtype=np.float64)) * dt

        return np.array([dx, dy, dtheta])

    def state_shift(self, state, dt):
        return state
