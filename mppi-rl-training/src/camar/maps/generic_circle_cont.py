import jax
import jax.numpy as jnp

from .base import base_map


class generic_circle_cont(base_map):
    def __init__(
        self,
        num_agents_per_line=4,
        num_corridors=2,
        num_lines=4,
        first_line_start_range=[3.0, 4.0],
        line_spacing_range=[1.5, 2.5],
        agent_spacing_range=[1.5, 2.5],
        mirror_target=True,
        agent_rad=0.3,
        goal_rad=None,
    ):
        assert num_corridors > 1, "num_corridors must be greater than 1"

        self._num_agents = num_agents_per_line * num_corridors * num_lines
        self._agent_rad = agent_rad
        self._goal_rad = goal_rad

        super().__init__()

        self.num_agents_per_line = num_agents_per_line
        self.num_corridors = num_corridors
        self.num_lines = num_lines
        self.first_line_start_range = first_line_start_range
        self.line_spacing_range = line_spacing_range
        self.agent_spacing_range = agent_spacing_range
        self.mirror_target = mirror_target

        self.angles = jnp.linspace(0, 2 * jnp.pi, num_corridors, dtype=jnp.float32, endpoint=False)

        polygon_angle = jnp.pi * (self.num_corridors - 2) / self.num_corridors
        add_length = agent_spacing_range[1] / jnp.sin(polygon_angle / 2)

        self.max_line_length = self.agent_spacing_range[1] * (self.num_agents_per_line - 1)
        if self.num_corridors > 2:
            self.max_line_length += add_length * 2
        else:
            self.max_line_length += self.agent_rad * 2

        self.apothem = self.max_line_length / (2 * jnp.tan(jnp.pi / self.num_corridors))

        self.landmark_pos = jnp.empty((0, 2))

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
        longest = self.apothem + self.first_line_start_range[1] + self.line_spacing_range[1] * (self.num_lines - 1) + self.agent_rad

        return 2 * ((self.max_line_length / 2) ** 2 + longest ** 2) ** 0.5

    @property
    def width(self):
        return self.height

    @property
    def num_agents(self):
        return self._num_agents

    @property
    def num_landmarks(self):
        return 0

    def reset(self, key):
        key_angle_start, key_corridor_angles, key_corridor, key_line_starts = jax.random.split(key, 4)

        angle_start = jnp.pi * jax.random.uniform(
            key_angle_start, (1,), minval=0.0, maxval=2.0, dtype=jnp.float32
        )
        corridor_angles = jax.random.permutation(
            key_corridor_angles,
            self.angles
        )  # (num_corridors, )
        corridor_angles += angle_start

        keys_corridor = jax.random.split(key_corridor, self.num_corridors)

        line_starts = jax.random.uniform(
            key_line_starts,
            (self.num_corridors,),
            minval=self.first_line_start_range[0],
            maxval=self.first_line_start_range[1],
            dtype=jnp.float32
        )
        line_starts += self.apothem

        agent_pos, goal_pos = jax.vmap(self.generate_corridor)(keys_corridor, line_starts, corridor_angles) # (num_corridors, num_lines * num_agents_per_line, 2)
        agent_pos = agent_pos.reshape(self.num_agents, 2)
        goal_pos = goal_pos.reshape(self.num_agents, 2)

        sizes = self.generate_sizes(key)

        return key, self.landmark_pos, agent_pos, goal_pos, sizes


    def generate_corridor(self, key, line_start, angle):
        key_line_spacing, key_agent_spacing = jax.random.split(key, 2)
        line_spacing = jax.random.uniform(
            key=key_line_spacing,
            shape=(self.num_lines - 1,),
            minval=self.line_spacing_range[0],
            maxval=self.line_spacing_range[1],
            dtype=jnp.float32
        )
        line_x_pos = jnp.cumsum(jnp.r_[line_start, line_spacing])

        keys_agent_spacing = jax.random.split(key_agent_spacing, self.num_lines)

        agent_pos, goal_pos = jax.vmap(self.generate_line)(keys_agent_spacing, line_x_pos) # (num_lines, num_agents_per_line, 2)

        agent_pos = agent_pos.reshape(self.num_agents_per_line * self.num_lines, 2)
        goal_pos = goal_pos.reshape(self.num_agents_per_line * self.num_lines, 2)

        agent_pos = self.rotate(agent_pos, angle)
        goal_pos = self.rotate(goal_pos, angle)

        return agent_pos, goal_pos

    def generate_line(self, key_agent_spacing, x_pos):
        """generate y positions of agents with fixed x pos"""

        agent_x_pos = jnp.full((self.num_agents_per_line, ), x_pos, dtype=jnp.float32)

        agent_spacing = jax.random.uniform(
            key_agent_spacing, (self.num_agents_per_line - 1,), minval=self.agent_spacing_range[0], maxval=self.agent_spacing_range[1], dtype=jnp.float32
        )
        agent_y_pos = jnp.r_[0, jnp.cumsum(agent_spacing)] # place first agent at 0
        agent_y_pos -= agent_y_pos[-1] / 2 # center the agents

        agent_pos = jnp.stack([agent_x_pos, agent_y_pos], axis=-1)

        goal_x_pos = jnp.full((self.num_agents_per_line, ), - x_pos, dtype=jnp.float32)

        if self.mirror_target:
            goal_y_pos = - agent_y_pos
        else:
            goal_y_pos = agent_y_pos

        goal_pos = jnp.stack([goal_x_pos, goal_y_pos], axis=-1)

        return agent_pos, goal_pos

    @staticmethod
    def rotate(pos, angle):
        x = pos[:, 0]
        y = pos[:, 1]
        new_x = x * jnp.cos(angle) - y * jnp.sin(angle)
        new_y = x * jnp.sin(angle) + y * jnp.cos(angle)
        return jnp.stack([new_x, new_y], axis=-1)
