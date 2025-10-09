import gymnasium
from gymnasium.spaces import Discrete, Box, Dict
from flax import struct
import dataclasses
from glob import glob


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

        ##########
        terminated5 = on_goal_steps >= self._env.stay2terminate # (num_agents, )
        ##########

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
        return obs, state, reward, terminated5, truncated2, info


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


class SFCamarEnv(gymnasium.Env):
    metadata = {'render.modes': []} # there is no such rendering in camar that sample factory can handle

    def __init__(self, env_configs, num_envs, seed, stay2reset=None):
        self.num_envs = num_envs
        self.seed = seed

        _envs = []

        num_envs_per_env, remainder = divmod(self.num_envs, len(env_configs))
        if remainder > 0:
            self.num_envs -= remainder
            log(f"Remainder {remainder} of {self.num_envs} envs, total number of envs is {self.num_envs}")


        for env_config in env_configs:
            _env = camar_v0(**env_config)
            #########################
            _env.stay2terminate = 3
            #########################
            _env = GymWrapper(_env)
            _env = AutoResetGymWrapper(_env, num_envs=num_envs_per_env)
            _envs.append(_env)

        self._env = MergeEnvsWrapper(_envs)

        self.num_agents = self._env.num_agents * self.num_envs
        self.is_multiagent = True

        self.observation_space = Box(-1, 1, shape=(self._env.observation_size, ))
        # self.observation_space = Dict({
        #     "obs": Box(-1, 1, shape=(self._env.observation_size, ))
        # })

        self.action_space = Box(-1, 1, shape=(self._env.action_size, ))

        self._setup()

        log.debug(f"{num_envs_per_env=}")
        log.debug("list of map_generators:\n{}".format("\n".join(map(lambda x: str(x.map_generator), self._env.envs))))

    def _setup(self):
        self.reset_fn = jax.jit(self._env.reset)
        self.step_fn = jax.jit(self._env.step)
        # self.reset_fn = self._env.reset
        # self.step_fn = self._env.step

        self._key = jax.random.key(self.seed)
        self._state = None

    def reset(self, seed=None, **kwargs):
        # update key or init new
        if seed is not None:
            self._key = jax.random.key(seed)

        key, self._key = jax.random.split(self._key)

        obs, state = self.reset_fn(self._key)
        self._state = state

        obs = torch.utils.dlpack.from_dlpack(jax.dlpack.to_dlpack(obs))

        obs = obs.reshape(-1, self._env.observation_size) # flatten all parallel envs and agents

        return obs, {}
        # return [dict(obs=obs[:, i, :]) for i in range(self.num_agents)], {}

    def step(self, actions):
        # update key (no init new key)
        key, self._key = jax.random.split(self._key)

        actions = jax.dlpack.from_dlpack(torch.utils.dlpack.to_dlpack(actions.contiguous()))
        actions = actions.reshape(self.num_envs, self._env.num_agents, self._env.action_size)

        obs, state, reward, terminated, truncated, info = self.step_fn(self._key, self._state, actions)

        done = jnp.logical_or(terminated.all(axis=1), truncated.all(axis=1)) # (num_envs, )
        SR = self._state.on_goal[done].mean() # (, )
        FT = self._state.time_to_reach_goal[done].sum(axis=1).mean(axis=0) # (, )
        MS = self._state.time_to_reach_goal[done].max(axis=1).mean(axis=0) # (, )
        CO = 1 - (self._state.num_collisions / self._state.step[:, None])[done].mean()  # (, )

        if done.any():

            info["SR"] = float(SR)
            info["FT"] = float(FT)
            info["MS"] = float(MS)
            info["CO"] = float(CO)

        obs = torch.utils.dlpack.from_dlpack(jax.dlpack.to_dlpack(obs))
        reward = torch.utils.dlpack.from_dlpack(jax.dlpack.to_dlpack(reward))
        terminated = torch.utils.dlpack.from_dlpack(jax.dlpack.to_dlpack(terminated))
        truncated = torch.utils.dlpack.from_dlpack(jax.dlpack.to_dlpack(truncated))

        obs = obs.reshape(-1, self._env.observation_size)
        reward = reward.reshape(-1)
        terminated = terminated.reshape(-1)
        truncated = truncated.reshape(-1)

        self._state = state

        return obs, reward, terminated, truncated, info

def sf_make_camar_env(full_env_name, cfg=None, _env_config=None, render_mode=None):
    config_folder_path = cfg.config_folder_path

    env_configs = []

    import yaml
    for config_path in glob(f"{config_folder_path}/*.yaml"):
        with open(config_path, "r") as f:
            env_config = yaml.safe_load(f)
        env_configs.append(env_config)

    num_envs = cfg.num_envs
    seed = cfg.env_seed

    return SFCamarEnv(env_configs, num_envs, seed)
