import jax
import jax.numpy as jnp
from jax import Array
from jax.typing import ArrayLike

from .base import base_map
from typing import Optional


class mesh_grid(base_map):
    def __init__(
        self,
        num_rows: int = 2,
        num_cols: int = 2,
        agent_rad: float = 0.12,
        goal_rad: Optional[float] = None,
        cell_size: float = 0.12,
        borders: bool = False,
    ) -> base_map:
        self.num_rows = num_rows
        self.num_cols = num_cols
        self._num_agents = num_rows * num_cols
        self._agent_rad = agent_rad
        self._goal_rad = goal_rad

        self._height = num_rows * cell_size
        self._width = num_cols * cell_size

        super().__init__()

        half_width = self._width / 2
        half_height = self._height / 2

        x_coords = jnp.linspace(
            -half_width + cell_size / 2,  # start
            half_width - cell_size / 2,  # end
            num_rows,  # map num_rows
        )
        y_coords = jnp.linspace(
            -half_height + cell_size / 2,  # start
            half_height - cell_size / 2,  # end
            num_cols,  # map num_cols
        )

        # coordinates for sampling
        self.map_coordinates = jnp.stack(
            jnp.meshgrid(x_coords, y_coords), axis=-1
        ).reshape(-1, 2)  # cell centers of the whole map

        self._height = self._height + self.agent_rad * 4 + self.landmark_rad * 4
        self._width = self._width + self.agent_rad * 4 + self.landmark_rad * 4

        if borders:
            num_width = int(self._width // (self.landmark_rad * 2))
            num_height = int(self._height // (self.landmark_rad * 2))
            self.landmark_pos = self.get_border_landmarks(
                self._height, self._width, num_width, num_height
            )
            self._height = self._height + self.landmark_rad * 2
            self._width = self._width + self.landmark_rad * 2

            self._num_landmarks = self.landmark_pos.shape[0]
        else:
            self.landmark_pos = jnp.empty((0, 2))
            self._num_landmarks = 0


    def setup_rad(self):
        self.agent_rad = self._agent_rad
        self.landmark_rad = self.agent_rad * 3
        self.goal_rad = self._goal_rad or self.agent_rad / 2.5

    @property
    def homogeneous_agents(self):
        return True

    @property
    def homogeneous_landmarks(self):
        return True

    @property
    def homogeneous_goals(self):
        return True

    @property
    def num_agents(self):
        return self._num_agents

    @property
    def num_landmarks(self):
        return self._num_landmarks

    @property
    def height(self):
        return self._height

    @property
    def width(self):
        return self._width

    def reset(self, key: ArrayLike) -> tuple[Array, Array, Array, Array]:
        key_agent, key_goal = jax.random.split(key, 2)
        agent_pos = jax.random.permutation(key_agent, self.map_coordinates)
        goal_pos = jax.random.permutation(key_goal, self.map_coordinates)

        sizes = self.generate_sizes(key)

        return key_goal, self.landmark_pos, agent_pos, goal_pos, sizes

    @staticmethod
    def get_border_landmarks(height, width, num_height, num_width):
        top_wall = jnp.stack(
            (
                jnp.linspace(
                    -width / 2,  # start
                    width / 2,  # end
                    num_width,  # num points
                    endpoint=False,
                ),
                jnp.full(
                    (num_width,),
                    height / 2,
                ),
            ),
            axis=-1,
        )
        right_wall = jnp.stack(
            (
                jnp.full(
                    (num_height,),
                    width / 2,
                ),
                jnp.linspace(
                    height / 2,  # start
                    -height / 2,  # end
                    num_height,  # num points
                    endpoint=False,
                ),
            ),
            axis=-1,
        )
        bottom_wall = jnp.stack(
            (
                jnp.linspace(
                    width / 2,  # start
                    -width / 2,  # end
                    num_width,  # num points
                    endpoint=False,
                ),
                jnp.full(
                    (num_width,),
                    -height / 2,
                ),
            ),
            axis=-1,
        )
        left_wall = jnp.stack(
            (
                jnp.full(
                    (num_height,),
                    -width / 2,
                ),
                jnp.linspace(
                    -height / 2,  # start
                    height / 2,  # end
                    num_height,  # num points
                    endpoint=False,
                ),
            ),
            axis=-1,
        )

        return jnp.concatenate((top_wall, right_wall, bottom_wall, left_wall), axis=0)
