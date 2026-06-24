from typing import Type

import jax.numpy as jnp
from flax import struct
from jax.typing import ArrayLike

from .base import BaseDynamic, PhysicalState


@struct.dataclass
class SimpleCarState(PhysicalState):
    agent_pos: ArrayLike  # (num_agents, 2)
    agent_vel: ArrayLike  # (num_agents, 2)
    agent_angle: ArrayLike  # (num_agents, 1)

    @classmethod
    def create(cls, key: ArrayLike, agent_pos: ArrayLike, agent_angle: ArrayLike) -> "SimpleCarState":
        num_agents = agent_pos.shape[0]
        return cls(
            agent_pos=agent_pos,
            agent_vel=jnp.zeros((num_agents, 2)),
            agent_angle=agent_angle,
        )

class SimpleCarDynamic(BaseDynamic):
    def __init__(
        self,
        linear_speed_max: float = 1.0,
        linear_speed_min: float = -1.0,
        wheel_angle_max: float = jnp.pi / 4,
        wheel_angle_min: float = - jnp.pi / 4,
        mass: float = 1.0,
        dt: float = 0.01,
        wheel_length: float = 1.0,
        use_collisions: bool = True,
    ):
        self.linear_speed_max = linear_speed_max
        self.linear_speed_min = linear_speed_min
        assert linear_speed_max >= linear_speed_min, "linear_speed_max must be greater than linear_speed_min"

        self.linear_speed_accel = (linear_speed_max - linear_speed_min) / 2  # action space is [-1, 1]

        self.wheel_angle_max = wheel_angle_max
        self.wheel_angle_min = wheel_angle_min
        assert wheel_angle_max >= wheel_angle_min, (
            "wheel_angle_max must be greater than wheel_angle_min"
        )

        self.wheel_length = wheel_length

        self.wheel_angle_accel = (wheel_angle_max - wheel_angle_min) / 2  # action space is [-1, 1]

        self.mass = mass
        self._dt = dt

        self.use_collisions = use_collisions

    @property
    def action_size(self) -> int:
        return 2

    @property
    def dt(self) -> float:
        return self._dt

    @property
    def state_class(self) -> Type[SimpleCarState]:
        return SimpleCarState

    def integrate(
        self,
        key: ArrayLike,
        force: ArrayLike,
        physical_state: SimpleCarState,
        actions: ArrayLike,
    ) -> SimpleCarState:
        linear_speed = (
            self.linear_speed_accel * (actions[:, 0] + 1) + self.linear_speed_min
        )  # ≈[-1; 1] -> ≈[linear_speed_min; linear_speed_max]
        wheel_angle = (
            self.wheel_angle_accel * (actions[:, 1] + 1) + self.wheel_angle_min
        )  # ≈[-1; 1] -> ≈[wheel_angle_min; wheel_angle_max]

        linear_speed = jnp.clip(
            linear_speed, min=self.linear_speed_min, max=self.linear_speed_max
        )  # (num_agents, )

        wheel_angle = jnp.clip(
            wheel_angle, min=self.wheel_angle_min, max=self.wheel_angle_max
        )  # (num_agents, )

        pos = physical_state.agent_pos  # (num_agents, 2)
        angle = physical_state.agent_angle  # (num_agents, 1)

        vel_x = linear_speed[:, None] * jnp.cos(angle)  # (num_agents, 1)
        vel_y = linear_speed[:, None] * jnp.sin(angle)  # (num_agents, 1)

        vel = jnp.concatenate((vel_x, vel_y), axis=-1)  # (num_agents, 2)

        if self.use_collisions:
            vel += (force / self.mass) * self.dt

        pos += vel * self.dt  # (num_agents, 2)
        angle += linear_speed[:, None] / self.wheel_length * jnp.tan(wheel_angle[:, None]) * self.dt  # (num_agents, 1)

        physical_state = physical_state.replace(
            agent_pos=pos,
            agent_angle=jnp.remainder(angle + jnp.pi, 2 * jnp.pi) - jnp.pi,  # [-pi; pi]
            agent_vel=vel,
        )

        return physical_state
