import os

import gymnasium
import numpy as np
from gymnasium.spaces import Box
from flax import struct
import dataclasses
from glob import glob
from collections import defaultdict
from typing import Sequence


from camar import camar_v0
from camar.wrappers import GymnaxWrapper
import jax
import jax.numpy as jnp
import torch
from camar.utils import State
from flax import struct
from jax import Array
from jax.typing import ArrayLike

from sample_factory.utils.utils import log


def _allocate_num_envs_with_proportions(total_num_envs: int, proportions: Sequence[float]):
    total_num_envs = int(total_num_envs)
    weights = [float(p) for p in proportions]
    assert len(weights) > 0, "num_envs_proportions must be non-empty"
    assert all(p >= 0.0 for p in weights), "num_envs_proportions values must be non-negative"

    weight_sum = sum(weights)
    assert weight_sum > 0.0, "sum(num_envs_proportions) must be > 0"

    raw_alloc = [total_num_envs * (w / weight_sum) for w in weights]
    base_alloc = [int(x) for x in raw_alloc]
    remainder = total_num_envs - sum(base_alloc)

    # Largest remainder allocation with deterministic tie-breaking by index.
    fractional = [(raw - base, idx) for idx, (raw, base) in enumerate(zip(raw_alloc, base_alloc))]
    fractional.sort(key=lambda t: (-t[0], t[1]))
    for _, idx in fractional[:remainder]:
        base_alloc[idx] += 1

    return base_alloc


def _resolve_num_envs_per_config(num_envs, yaml_num_envs, num_configs: int, num_envs_proportions=False):
    if num_envs is not None:
        if isinstance(num_envs, (list, tuple)):
            assert len(num_envs) == num_configs, (
                f"num_envs list length {len(num_envs)} must equal number of env configs {num_configs}"
            )
            assert not num_envs_proportions, (
                "num_envs_proportions=True is supported only when num_envs is an int total"
            )
            return [int(n) for n in num_envs]

        total = int(num_envs)
        if bool(num_envs_proportions):
            assert all(n is not None for n in yaml_num_envs), (
                "num_envs_proportions=True requires `num_envs` to be set in every env config YAML"
            )
            return _allocate_num_envs_with_proportions(total, [int(n) for n in yaml_num_envs])

        # Distribute total `num_envs` across configs without dropping remainder.
        # This makes small values like num_envs=1 behave sensibly when multiple
        # configs are provided (e.g. [1, 0, 0, ...]) instead of producing total=0.
        per, remainder = divmod(total, num_configs)
        return [per + (1 if i < remainder else 0) for i in range(num_configs)]

    assert not bool(num_envs_proportions), (
        "num_envs_proportions=True requires num_envs to be set as an int total"
    )
    assert all(n is not None for n in yaml_num_envs), (
        "num_envs must be set either as cfg argument or in every env config YAML"
    )
    return [int(n) for n in yaml_num_envs]

@struct.dataclass
class ExtendedState:
    env_state: State
    # stay2reset: ArrayLike
    on_goal_steps: ArrayLike

    def __getattr__(self, name):
        if hasattr(self.env_state, name):
            return getattr(self.env_state, name)
        elif hasattr(super(), name):
            return super().__getattr__(self, name)
        else:
            raise AttributeError(name)

class GymWrapper(GymnaxWrapper):
    def __init__(self, env):
        self._env = env

    def reset(self, key):
        obs, env_state = self._env.reset(key)
        state = ExtendedState(
            env_state=env_state,
            on_goal_steps=env_state.on_goal.astype(jnp.int32),
        )
        return obs, state

    def step(self, key, state, action):
        old_on_goal = state.on_goal
        obs, env_state, reward, done, info = self._env.step(key, state.env_state, action)
        on_goal_steps = jnp.where(jnp.logical_and(old_on_goal, env_state.on_goal), state.on_goal_steps + 1, state.on_goal_steps) # (num_agents, )
        on_goal_steps = jnp.where(env_state.on_goal, on_goal_steps, 0) # (num_agents, )
        terminated4 = on_goal_steps >= self._env.stay2terminate # (num_agents, )
        terminated4 = jnp.full(shape=terminated4.shape, fill_value=terminated4.all(axis=0))

        state = state.replace(
            env_state=env_state,
            on_goal_steps=on_goal_steps,
        )

        terminated = state.on_goal # (num_agents, )
        true_terminated = terminated.all(axis=0)
        true_terminated = jnp.full(shape=terminated.shape, fill_value=true_terminated)
        truncated = jnp.full(shape=(self._env.num_agents, ), fill_value=state.step >= self._env.max_steps) # (num_agents, )
        ######
        terminated2 = jnp.full(shape=terminated.shape, fill_value=False)
        # truncated2 = truncated | true_terminated
        truncated2 = truncated
        ######
        terminated3 = jnp.full(shape=terminated.shape, fill_value=False)
        truncated3 = jnp.full(shape=truncated.shape, fill_value=False)
        ######
        # return obs, state, reward, terminated, truncated, info
        # return obs, state, reward, true_terminated, truncated, info
        # return obs, state, reward, terminated2, truncated2, info
        return obs, state, reward, terminated4, truncated2, info


class AutoResetGymWrapper(GymnaxWrapper):
    def __init__(self, env: GymWrapper, num_envs: int):
        self._env = env
        self.num_envs = num_envs

        self.reset_fn = jax.vmap(self._env.reset)
        self.step_fn = jax.vmap(self._env.step)

    def reset(self, key):
        key, _key = jax.random.split(key)
        keys = jax.random.split(_key, self.num_envs)
        obs, state = self.reset_fn(keys)
        return obs, state

    def step(self, key, state, action):
        key_step, key_reset = jax.random.split(key)
        keys_step = jax.random.split(key_step, self.num_envs)
        keys_reset = jax.random.split(key_reset, self.num_envs)

        obs_st, state_st, reward, terminated, truncated, info = self.step_fn(keys_step, state, action)
        to_reset = jnp.logical_or(terminated, truncated) # (num_envs, num_agents, )
        to_reset = to_reset.all(axis=1) # (num_envs, )

        obs_re, state_re = self.reset_fn(keys_reset)

        def auto_reset(to_reset, state_re, state_st, obs_re, obs_st):
            state = jax.tree.map(
                lambda x, y: jnp.where(jnp.expand_dims(to_reset, range(1, x.ndim)), x, y),
                state_re,
                state_st,
            )
            obs = jnp.where(to_reset[:, None, None], obs_re, obs_st)

            return obs, state

        obs, state = auto_reset(to_reset, state_re, state_st, obs_re, obs_st)

        return obs, state, reward, terminated, truncated, info

class MergeEnvsWrapper:
    def __init__(self, envs):
        self.envs = envs
        self.num_different_envs = len(envs)

        num_agents = self.envs[0].num_agents
        assert all(map(lambda x: x.num_agents == num_agents, self.envs)), "All env configs must have the same number of agents"

        num_landmarks = self.envs[0].num_landmarks
        assert all(map(lambda x: x.num_landmarks == num_landmarks, self.envs)), "All env configs must have the same number of landmarks"

        action_size = self.envs[0].action_size
        assert all(map(lambda x: x.action_size == action_size, self.envs)), "All env configs must have the same action size"

        observation_size = self.envs[0].observation_size
        assert all(map(lambda x: x.observation_size == observation_size, self.envs)), "All env configs must have the same observation size"

        self._create_state_class()

    @property
    def num_agents(self):
        return self.envs[0].num_agents

    @property
    def num_envs(self):
        return sum(env.num_envs for env in self.envs)

    @property
    def action_size(self):
        return self.envs[0].action_size

    @property
    def observation_size(self):
        return self.envs[0].observation_size

    def _create_state_class(self, ):
        fields = []
        for i in range(self.num_different_envs):
            fields.append((f"env_{i}_state", State))

        MergeState = dataclasses.make_dataclass(
            "MergeState",
            fields,
            frozen=False,
            init=False,
        )

        def __getattr__(instance, name):
            values = []
            for i in range(self.num_different_envs):
                env_state_attr = f"env_{i}_state"
                if hasattr(instance, env_state_attr):
                    env_state = getattr(instance, env_state_attr)
                    if hasattr(env_state, name):
                        values.append(getattr(env_state, name))

            return jnp.concatenate(values, axis=0) # concatenate across parallel envs (do work only for arrays)

        def create(cls, state_s):
            values = {}
            for i in range(self.num_different_envs):
                values[f"env_{i}_state"] = state_s[i]
            return cls(**values)

        MergeState.__getattr__ = __getattr__
        MergeState.create = classmethod(create)

        self._state_class = struct.dataclass(MergeState)

    @property
    def state_class(self):
        return self._state_class

    def reset(self, key):
        obs_s = []
        state_s = []
        for i in range(self.num_different_envs):
            obs, state = self.envs[i].reset(key)
            obs_s.append(obs)
            state_s.append(state)

        merge_state = self.state_class.create(state_s)
        return jnp.concatenate(obs_s, axis=0), merge_state

    def step(self, key, state, action):
        obs_s = []
        state_s = []
        reward_s = []
        terminated_s = []
        truncated_s = []
        for i in range(self.num_different_envs):
            action_i = action[i*self.envs[i].num_envs:(i+1)*self.envs[i].num_envs, :, :]
            state_i = getattr(state, f"env_{i}_state")
            obs, new_state_i, reward, terminated, truncated, info = self.envs[i].step(key, state_i, action_i)
            obs_s.append(obs)
            state_s.append(new_state_i)
            reward_s.append(reward)
            terminated_s.append(terminated)
            truncated_s.append(truncated)

        obs = jnp.concatenate(obs_s, axis=0)
        merge_state = self.state_class.create(state_s)
        reward = jnp.concatenate(reward_s, axis=0)
        terminated = jnp.concatenate(terminated_s, axis=0)
        truncated = jnp.concatenate(truncated_s, axis=0)
        return obs, merge_state, reward, terminated, truncated, info


class MergeEnvsAgentDimWrapper:
    def __init__(self, envs):
        self.envs = envs
        self.num_different_envs = len(envs)
        assert self.num_different_envs > 0, "At least one env is required"

        num_envs = self.envs[0].num_envs
        assert all(map(lambda x: x.num_envs == num_envs, self.envs)), "All env configs must have the same number of parallel envs"

        num_landmarks = self.envs[0].num_landmarks
        assert all(map(lambda x: x.num_landmarks == num_landmarks, self.envs)), "All env configs must have the same number of landmarks"

        action_size = self.envs[0].action_size
        assert all(map(lambda x: x.action_size == action_size, self.envs)), "All env configs must have the same action size"

        observation_size = self.envs[0].observation_size
        assert all(map(lambda x: x.observation_size == observation_size, self.envs)), "All env configs must have the same observation size"

        self._agents_per_env = [env.num_agents for env in self.envs]
        offsets = [0]
        for num_agents_i in self._agents_per_env:
            offsets.append(offsets[-1] + num_agents_i)
        self._agent_offsets = offsets

        self._create_state_class()

    @property
    def num_agents(self):
        return sum(self._agents_per_env)

    @property
    def num_envs(self):
        return self.envs[0].num_envs

    @property
    def num_landmarks(self):
        return self.envs[0].num_landmarks

    @property
    def action_size(self):
        return self.envs[0].action_size

    @property
    def observation_size(self):
        return self.envs[0].observation_size

    def _create_state_class(self):
        fields = []
        for i in range(self.num_different_envs):
            fields.append((f"env_{i}_state", State))

        MergeStateAgentDim = dataclasses.make_dataclass(
            "MergeStateAgentDim",
            fields,
            frozen=False,
            init=False,
        )

        def __getattr__(instance, name):
            values = []
            for i in range(self.num_different_envs):
                env_state_attr = f"env_{i}_state"
                if not hasattr(instance, env_state_attr):
                    raise AttributeError(name)
                env_state = getattr(instance, env_state_attr)
                if not hasattr(env_state, name):
                    raise AttributeError(name)
                values.append(getattr(env_state, name))

            first = values[0]
            if not hasattr(first, "ndim") or not hasattr(first, "shape") or first.ndim < 2:
                raise AttributeError(name)

            for value in values[1:]:
                if not hasattr(value, "ndim") or not hasattr(value, "shape") or value.ndim < 2:
                    raise AttributeError(name)
                if value.shape[0] != first.shape[0] or value.shape[2:] != first.shape[2:]:
                    raise AttributeError(name)

            return jnp.concatenate(values, axis=1)

        def create(cls, state_s):
            values = {}
            for i in range(self.num_different_envs):
                values[f"env_{i}_state"] = state_s[i]
            return cls(**values)

        MergeStateAgentDim.__getattr__ = __getattr__
        MergeStateAgentDim.create = classmethod(create)

        self._state_class = struct.dataclass(MergeStateAgentDim)

    @property
    def state_class(self):
        return self._state_class

    def reset(self, key):
        obs_s = []
        state_s = []
        for i in range(self.num_different_envs):
            obs, state = self.envs[i].reset(key)
            obs_s.append(obs)
            state_s.append(state)

        merge_state = self.state_class.create(state_s)
        return jnp.concatenate(obs_s, axis=1), merge_state

    def step(self, key, state, action):
        obs_s = []
        state_s = []
        reward_s = []
        terminated_s = []
        truncated_s = []
        info = {}
        for i in range(self.num_different_envs):
            agent_start = self._agent_offsets[i]
            agent_end = self._agent_offsets[i + 1]
            action_i = action[:, agent_start:agent_end, :]
            state_i = getattr(state, f"env_{i}_state")
            obs, new_state_i, reward, terminated, truncated, info = self.envs[i].step(key, state_i, action_i)
            obs_s.append(obs)
            state_s.append(new_state_i)
            reward_s.append(reward)
            terminated_s.append(terminated)
            truncated_s.append(truncated)

        obs = jnp.concatenate(obs_s, axis=1)
        merge_state = self.state_class.create(state_s)
        reward = jnp.concatenate(reward_s, axis=1)
        terminated = jnp.concatenate(terminated_s, axis=1)
        truncated = jnp.concatenate(truncated_s, axis=1)
        return obs, merge_state, reward, terminated, truncated, info


class MergeEnvsWrapper2:
    def __init__(self, envs):
        self.envs = envs
        self.num_different_envs = len(envs)
        assert self.num_different_envs > 0, "At least one env is required"

        num_landmarks = self.envs[0].num_landmarks
        assert all(map(lambda x: x.num_landmarks == num_landmarks, self.envs)), "All env configs must have the same number of landmarks"

        action_size = self.envs[0].action_size
        assert all(map(lambda x: x.action_size == action_size, self.envs)), "All env configs must have the same action size"

        observation_size = self.envs[0].observation_size
        assert all(map(lambda x: x.observation_size == observation_size, self.envs)), "All env configs must have the same observation size"

        self._num_envs_per_env = [env.num_envs for env in self.envs]
        self._num_agents_per_env = [env.num_agents for env in self.envs]

        self._create_state_class()
        self._create_io_classes()

    def _make_container(self, name, field_type):
        fields = []
        for i in range(self.num_different_envs):
            fields.append((f"env_{i}", field_type))

        container_class = dataclasses.make_dataclass(
            name,
            fields,
            frozen=False,
            init=False,
        )

        def create(cls, values):
            kwargs = {}
            for i in range(self.num_different_envs):
                kwargs[f"env_{i}"] = values[i]
            return cls(**kwargs)

        container_class.create = classmethod(create)
        return struct.dataclass(container_class)

    def _create_state_class(self):
        self._state_class = self._make_container("MergeState2", State)

    def _create_io_classes(self):
        self._action_class = self._make_container("MergeAction2", ArrayLike)
        self._obs_class = self._make_container("MergeObs2", ArrayLike)
        self._reward_class = self._make_container("MergeReward2", ArrayLike)
        self._terminated_class = self._make_container("MergeTerminated2", ArrayLike)
        self._truncated_class = self._make_container("MergeTruncated2", ArrayLike)

    @property
    def num_envs_per_env(self):
        return self._num_envs_per_env

    @property
    def num_agents_per_env(self):
        return self._num_agents_per_env

    @property
    def num_landmarks(self):
        return self.envs[0].num_landmarks

    @property
    def action_size(self):
        return self.envs[0].action_size

    @property
    def observation_size(self):
        return self.envs[0].observation_size

    @property
    def state_class(self):
        return self._state_class

    @property
    def action_class(self):
        return self._action_class

    @property
    def obs_class(self):
        return self._obs_class

    @property
    def reward_class(self):
        return self._reward_class

    @property
    def terminated_class(self):
        return self._terminated_class

    @property
    def truncated_class(self):
        return self._truncated_class

    def reset(self, key):
        obs_s = []
        state_s = []
        for i in range(self.num_different_envs):
            obs_i, state_i = self.envs[i].reset(key)
            obs_s.append(obs_i)
            state_s.append(state_i)
        return self.obs_class.create(obs_s), self.state_class.create(state_s)

    def step(self, key, state, action):
        obs_s = []
        state_s = []
        reward_s = []
        term_s = []
        trunc_s = []
        info = {}
        for i in range(self.num_different_envs):
            action_i = getattr(action, f"env_{i}")
            state_i = getattr(state, f"env_{i}")
            obs_i, new_state_i, reward_i, term_i, trunc_i, info = self.envs[i].step(key, state_i, action_i)
            obs_s.append(obs_i)
            state_s.append(new_state_i)
            reward_s.append(reward_i)
            term_s.append(term_i)
            trunc_s.append(trunc_i)

        return (
            self.obs_class.create(obs_s),
            self.state_class.create(state_s),
            self.reward_class.create(reward_s),
            self.terminated_class.create(term_s),
            self.truncated_class.create(trunc_s),
            info,
        )


class SFCamarEnv(gymnasium.Env):
    metadata = {'render.modes': []}

    def __init__(
        self,
        env_configs,
        num_envs=None,
        seed=None,
        stay2reset=None,
        stay2terminate=10,
        on_goal_coef=0.2,
        collision_coef=1.0,
        pos_shaping_factor=0.5,
        social_coef=1.0,
        personal_space_coef=2.0,
        num_envs_proportions=None,
    ):
        log.debug(f"{stay2terminate=}")
        log.debug(f"{pos_shaping_factor=}")
        log.debug(f"{on_goal_coef=}")
        log.debug(f"{collision_coef=}")
        log.debug(f"{social_coef=}")
        log.debug(f"{personal_space_coef=}")

        self.seed = seed

        config_names = [cfg.get("__config_name", f"config_{i}") for i, cfg in enumerate(env_configs)]
        yaml_num_envs = [cfg.pop("num_envs", None) for cfg in env_configs]
        num_configs = len(env_configs)
        num_envs_per_config = _resolve_num_envs_per_config(
            num_envs=num_envs,
            yaml_num_envs=yaml_num_envs,
            num_configs=num_configs,
            num_envs_proportions=num_envs_proportions,
        )

        source = "cfg argument" if num_envs is not None else "yaml configs (key `num_envs`)"
        log.debug(f"num_envs source: {source}")
        log.debug(f"num_envs_per_config (training will use): {num_envs_per_config}")
        log.debug(f"sum(num_envs_per_config) = {sum(num_envs_per_config)}")
        if bool(num_envs_proportions):
            log.debug("num_envs_proportions=True, inferred YAML weights from `num_envs` keys")
        log.debug(
            "config allocation order (config_name, num_envs): "
            f"{list(zip(config_names, num_envs_per_config))}"
        )

        # Allow 0-env configs (from distribution) but skip constructing wrappers for them.
        # This keeps every runtime array batched as [N, ...] for the actually-instantiated
        # envs, including the N=1 case.
        filtered = [(cfg, n) for cfg, n in zip(env_configs, num_envs_per_config) if int(n) > 0]
        if len(filtered) < len(env_configs):
            dropped = [
                i for i, n in enumerate(num_envs_per_config) if int(n) <= 0
            ]
            log.debug(
                "Filtering out configs with non-positive num_envs: "
                f"indices={dropped}, num_envs_per_config={num_envs_per_config}"
            )
        assert len(filtered) > 0, (
            "sum(num_envs_per_config) must be > 0; got num_envs_per_config="
            f"{num_envs_per_config} for {num_configs} configs"
        )

        env_configs, num_envs_per_config = zip(*filtered)
        env_configs = list(env_configs)
        num_envs_per_config = [int(n) for n in num_envs_per_config]
        self._all_simple_car_dynamic = all(
            env_config.get("dynamic") == "SimpleCarDynamic" for env_config in env_configs
        )

        self.num_envs = sum(num_envs_per_config)

        envs = []
        for env_config, n_envs_i in zip(env_configs, num_envs_per_config):
            env_config.pop("__config_name", None)
            env_config["pos_shaping_factor"] = env_config.get("pos_shaping_factor", pos_shaping_factor)
            env_config["on_goal_coef"] = env_config.get("on_goal_coef", on_goal_coef)
            env_config["collision_coef"] = env_config.get("collision_coef", collision_coef)
            env_config["social_coef"] = env_config.get("social_coef", social_coef)
            env_config["personal_space_coef"] = env_config.get("personal_space_coef", personal_space_coef)

            _env = camar_v0(**env_config)

            #########################
            _env.stay2terminate = stay2terminate
            #########################
            _env = GymWrapper(_env)
            _env = AutoResetGymWrapper(_env, num_envs=n_envs_i)
            envs.append(_env)

        self._wrapper = MergeEnvsWrapper2(envs)

        self._num_envs_per_env = self._wrapper.num_envs_per_env
        self._num_agents_per_env = self._wrapper.num_agents_per_env
        self._per_env_flat_sizes = [
            ne * na for ne, na in zip(self._num_envs_per_env, self._num_agents_per_env)
        ]

        self._observation_size = self._wrapper.observation_size
        self._action_size = self._wrapper.action_size

        self.num_agents = sum(self._per_env_flat_sizes)
        self.is_multiagent = True

        self._max_obs = self._wrapper.envs[0]._env._env.max_obs

        self.observation_space = Box(-1, 1, shape=(self._observation_size, ))

        if self._all_simple_car_dynamic:
            action_low = -np.ones((self._action_size,), dtype=np.float32)
            action_high = np.ones((self._action_size,), dtype=np.float32)
            action_low[0] = -0.2
            self.action_space = Box(low=action_low, high=action_high, dtype=np.float32)
            log.debug(f"detected simple car dynamic, action_space: {self.action_space}")
        else:
            self.action_space = Box(-1, 1, shape=(self._action_size, ), dtype=np.float32)
            log.debug(f"no simple car dynamic, action_space: {self.action_space}")

        self._setup()

        log.debug(f"num_envs_per_config={self._num_envs_per_env}")
        log.debug(
            "envs (num_envs, num_agents): "
            f"{list(zip(self._num_envs_per_env, self._num_agents_per_env))}"
        )
        log.debug(f"total flat agents (num_agents): {self.num_agents}")
        log.debug(
            "list of map_generators:\n{}".format(
                "\n".join(str(e.map_generator) for e in self._wrapper.envs)
            )
        )

    def _setup(self):
        self._reset_fn = jax.jit(self._wrapper.reset)
        self._step_fn = jax.jit(self._wrapper.step)
        self._state = None

        self._key = jax.random.key(self.seed)

    def reset(self, seed=None, **kwargs):
        if seed is not None:
            self._key = jax.random.key(seed)

        key, self._key = jax.random.split(self._key)

        obs_packed, self._state = self._reset_fn(key)

        all_obs = []
        for i in range(self._wrapper.num_different_envs):
            obs_i_jax = getattr(obs_packed, f"env_{i}")
            obs_i = torch.utils.dlpack.from_dlpack(jax.dlpack.to_dlpack(obs_i_jax))
            all_obs.append(obs_i.reshape(-1, self._observation_size))

        obs = torch.cat(all_obs, dim=0)

        return obs, {}

    def step(self, actions):
        key, self._key = jax.random.split(self._key)

        actions_list = []
        flat_offset = 0
        for ne_i, na_i, flat_size in zip(
            self._num_envs_per_env,
            self._num_agents_per_env,
            self._per_env_flat_sizes,
        ):
            actions_flat_i = actions[flat_offset:flat_offset + flat_size]
            actions_2d_i = actions_flat_i.reshape(ne_i * na_i, self._action_size)
            if isinstance(actions_2d_i, torch.Tensor):
                # Import as 2D to avoid JAX DLPack singleton-layout ambiguity for 3D tensors,
                # then reshape in JAX.
                actions_jax_i = jax.dlpack.from_dlpack(torch.utils.dlpack.to_dlpack(actions_2d_i.contiguous()))
            else:
                actions_jax_i = jnp.asarray(np.ascontiguousarray(actions_2d_i))
            actions_jax_i = actions_jax_i.reshape((ne_i, na_i, self._action_size))
            actions_list.append(actions_jax_i)
            flat_offset += flat_size

        action_packed = self._wrapper.action_class.create(actions_list)
        old_state = self._state
        obs_packed, new_state, reward_packed, term_packed, trunc_packed, info = self._step_fn(
            key, old_state, action_packed,
        )
        self._state = new_state

        all_obs = []
        all_reward = []
        all_terminated = []
        all_truncated = []

        on_goal_pool = []
        t2g_sum_pool = []
        t2g_max_pool = []
        co_pool = []
        any_done = False

        for i in range(self._wrapper.num_different_envs):
            obs_i_jax = getattr(obs_packed, f"env_{i}")
            reward_i_jax = getattr(reward_packed, f"env_{i}")
            term_i_jax = getattr(term_packed, f"env_{i}")
            trunc_i_jax = getattr(trunc_packed, f"env_{i}")

            obs_i = torch.utils.dlpack.from_dlpack(jax.dlpack.to_dlpack(obs_i_jax))
            reward_i = torch.utils.dlpack.from_dlpack(jax.dlpack.to_dlpack(reward_i_jax))
            terminated_i = torch.utils.dlpack.from_dlpack(jax.dlpack.to_dlpack(term_i_jax))
            truncated_i = torch.utils.dlpack.from_dlpack(jax.dlpack.to_dlpack(trunc_i_jax))

            all_obs.append(obs_i.reshape(-1, self._observation_size))
            all_reward.append(reward_i.reshape(-1))
            all_terminated.append(terminated_i.reshape(-1))
            all_truncated.append(truncated_i.reshape(-1))

            done_i = jnp.logical_or(term_i_jax.all(axis=1), trunc_i_jax.all(axis=1))
            if bool(done_i.any()):
                any_done = True
                old_state_i = getattr(old_state, f"env_{i}")
                on_goal_pool.append(old_state_i.on_goal[done_i].reshape(-1))
                t2g = old_state_i.time_to_reach_goal[done_i]
                t2g_sum_pool.append(t2g.sum(axis=1))
                t2g_max_pool.append(t2g.max(axis=1))
                num_col = old_state_i.num_collisions[done_i]
                step_val = old_state_i.step[done_i, None]
                co_pool.append((num_col / step_val).reshape(-1))

        if info is None:
            info = {}

        if any_done:
            on_goal_all = jnp.concatenate(on_goal_pool)
            t2g_sum_all = jnp.concatenate(t2g_sum_pool)
            t2g_max_all = jnp.concatenate(t2g_max_pool)
            co_all = jnp.concatenate(co_pool)
            info["SR"] = float(on_goal_all.mean())
            info["FT"] = float(t2g_sum_all.mean())
            info["MS"] = float(t2g_max_all.mean())
            info["CO"] = float(1 - co_all.mean())

        obs = torch.cat(all_obs, dim=0)
        reward = torch.cat(all_reward, dim=0)
        terminated = torch.cat(all_terminated, dim=0).bool()
        truncated = torch.cat(all_truncated, dim=0).bool()

        return obs, reward, terminated, truncated, info

def sf_make_camar_env(full_env_name, cfg=None, _env_config=None, render_mode=None):
    config_folder_path = cfg.config_folder_path

    env_configs = []

    import yaml
    config_paths = sorted(glob(f"{config_folder_path}/*.yaml"))
    assert len(config_paths) > 0, f"no yaml configs found in {config_folder_path}"

    for config_path in config_paths:
        with open(config_path, "r") as f:
            env_config = yaml.safe_load(f)
        env_config["__config_name"] = os.path.basename(config_path)
        env_configs.append(env_config)

    num_envs = cfg.num_envs
    num_envs_proportions = getattr(cfg, "num_envs_proportions", None)
    seed = cfg.env_seed

    env = SFCamarEnv(
        env_configs,
        num_envs,
        seed,
        stay2terminate=cfg.stay2terminate,
        on_goal_coef=cfg.on_goal_coef,
        collision_coef=cfg.collision_coef,
        pos_shaping_factor=cfg.pos_shaping_factor,
        social_coef=cfg.social_coef,
        personal_space_coef=cfg.personal_space_coef,
        num_envs_proportions=num_envs_proportions,
    )

    return env
