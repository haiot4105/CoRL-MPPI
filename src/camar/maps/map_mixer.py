from typing import Optional

import jax
import jax.numpy as jnp

from .base import base_map
from .circle_cont import circle_cont
from .mesh_grid import mesh_grid


class map_mixer(base_map):
    def __init__(
        self,
        map_generators: list[base_map] = [
            circle_cont(num_agents=2, borders=True),
            circle_cont(num_agents=4, borders=True),
            circle_cont(num_agents=8, borders=True),
            circle_cont(num_agents=16, borders=True),
            circle_cont(num_agents=32, borders=True),
            mesh_grid(num_rows=2, num_cols=2, cell_size=0.12, borders=True),
            mesh_grid(num_rows=3, num_cols=3, cell_size=0.12, borders=True),
            mesh_grid(num_rows=4, num_cols=4, cell_size=0.12, borders=True),
            mesh_grid(num_rows=5, num_cols=5, cell_size=0.12, borders=True),
        ],
        num_rows: Optional[int] = None,
    ):
        self.map_generators = map_generators
        N = len(self.map_generators)

        self._landmark_rad = self.map_generators[0].landmark_rad
        assert all(
            map_generator.landmark_rad == self._landmark_rad
            for map_generator in self.map_generators
        )

        self._agent_rad = self.map_generators[0].agent_rad
        assert all(
            map_generator.agent_rad == self._agent_rad
            for map_generator in self.map_generators
        )

        self._goal_rad = self.map_generators[0].goal_rad
        assert all(
            map_generator.goal_rad == self._goal_rad
            for map_generator in self.map_generators
        )

        self.heights = jnp.array(
            [map_generator.height for map_generator in self.map_generators]
        )
        self.widths = jnp.array(
            [map_generator.width for map_generator in self.map_generators]
        )

        if num_rows is None:
            num_rows = jnp.ceil(jnp.sqrt(N)).astype(jnp.int32)

        self.num_rows = num_rows
        self.num_cols = int(jnp.ceil(N / num_rows))

        self.cell_width = jnp.max(self.widths)
        self.cell_height = jnp.max(self.heights)

        map_idx = jnp.arange(N)

        row_idx, col_idx = jnp.divmod(map_idx, self.num_cols)

        cx = col_idx * self.cell_width - (self.num_cols / 2 - 0.5) * self.cell_width
        cy = row_idx * self.cell_height - (self.num_rows / 2 - 0.5) * self.cell_height

        self.grid = jnp.stack((cx, cy), axis=-1)

    @property
    def landmark_rad(self):
        return max(map_generator.landmark_rad for map_generator in self.map_generators)

    @property
    def agent_rad(self):
        return self._agent_rad

    @property
    def goal_rad(self):
        return self._goal_rad

    @property
    def height(self):
        return self.num_rows * self.cell_height

    @property
    def width(self):
        return self.num_cols * self.cell_width

    @property
    def num_landmarks(self):
        return sum(map_generator.num_landmarks for map_generator in self.map_generators)

    @property
    def num_agents(self):
        return sum(map_generator.num_agents for map_generator in self.map_generators)

    def reset(self, key):
        keys = list(jax.random.split(key, len(self.map_generators)))
        out = jax.tree.map(
            lambda map_generator, key: map_generator.reset(key),
            self.map_generators,
            keys,
        )

        goal_keys = jnp.stack(list(map(lambda x: x[0], out)))
        landmark_pos = jnp.concatenate(
            list(map(lambda out, grid: out[1] + grid, out, self.grid)), axis=0
        )
        agent_pos = jnp.concatenate(
            list(map(lambda out, grid: out[2] + grid, out, self.grid)), axis=0
        )
        goal_pos = jnp.concatenate(
            list(map(lambda out, grid: out[3] + grid, out, self.grid)), axis=0
        )

        return goal_keys, landmark_pos, agent_pos, goal_pos
