import jax
import jax.numpy as jnp

from .base import base_map


class circle_cont(base_map):
    def __init__(
        self,
        num_agents=8,
        circle_rad=0.7,
        agent_rad=0.03,
        goal_rad=None,
        borders=False,
    ):
        self._num_agents = num_agents
        self.circle_rad = circle_rad

        self._agent_rad = agent_rad
        self._goal_rad = goal_rad

        super().__init__()
        self.borders = borders

        self.angles = jnp.linspace(
            0, 2 * jnp.pi, self.num_agents, dtype=jnp.float32, endpoint=False
        )

        if self.borders:
            num_width = int(self.width // (self.landmark_rad * 2)) + 1
            num_height = int(self.height // (self.landmark_rad * 2)) + 1
            self.landmark_pos = self.get_border_landmarks(
                self.height, self.width, num_width, num_height
            )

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
    def homogeneous_goals(self):
        return True

    @property
    def homogeneous_landmarks(self):
        return True

    @property
    def height(self):
        if self.borders:
            return self.circle_rad * 2 + self.agent_rad * 4 + self.landmark_rad * 6
        else:
            return self.circle_rad * 2 + self.agent_rad * 4 + self.landmark_rad * 6

    @property
    def width(self):
        return self.height

    @property
    def num_agents(self):
        return self._num_agents

    @property
    def num_landmarks(self):
        return self._num_landmarks

    def reset(self, key):
        key_angle_0, key_permutation = jax.random.split(key, 2)

        angle_0 = jnp.pi * jax.random.uniform(
            key_angle_0, (1,), minval=0.0, maxval=2.0, dtype=jnp.float32
        )
        agent_angles = angle_0 + jax.random.permutation(
            key_permutation, self.angles
        )  # (num_agents, )
        goal_angles = agent_angles + jnp.pi

        agent_pos = self.circle_rad * jnp.stack(
            (jnp.cos(agent_angles), jnp.sin(agent_angles)), axis=-1
        )
        goal_pos = self.circle_rad * jnp.stack((jnp.cos(goal_angles), jnp.sin(goal_angles)), axis=-1)

        sizes = self.generate_sizes(key)

        return key, self.landmark_pos, agent_pos, goal_pos, sizes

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
