from typing import Tuple
import numpy.typing as npt
import numpy as np
import os
import time
import sys
from os.path import dirname
from typing import List, Optional
from dyn_models import *
from manavlib.common.params import BaseAlgParams, BaseAgentParams
from manavlib.common import params as ma_params
from functools import partial
from mppi_rl.controllers import *


def _euler_integrate(dyn_model: BaseDyn, state, control, dt) -> npt.NDArray:
    return state + dt * (dyn_model.state_shift(state) + dyn_model.dynamic_model(state, control))


def _euler_substep_integrate(dyn_model: BaseDyn, state, control, dt, substeps) -> npt.NDArray:
    h = dt / substeps
    new_state = state.copy()

    for _ in range(substeps):
        delta = dyn_model.dynamic_model(new_state[0:3], control)
        shift = dyn_model.state_shift(new_state[0:3])
        new_state = new_state + h * (shift + delta)

    return new_state


def _rk4_integrate(dyn_model: BaseDyn, state, control, dt) -> npt.NDArray:

    def dynamics(state):
        return dyn_model.state_shift(state) + dyn_model.dynamic_model(state, control)

    k1 = dynamics(state)
    k2 = dynamics(state + 0.5 * dt * k1)
    k3 = dynamics(state + 0.5 * dt * k2)
    k4 = dynamics(state + dt * k3)
    new_state = state + (dt / 6.0) * (k1 + 2 * k2 + 2 * k3 + k4)
    return new_state


class UncertaintyExperimentParams(ma_params.ExperimentParams):
    def __init__(self) -> None:
        super().__init__()
        self.seed = 0
        self.integrator: str = ""  # may be 'euler', 'euler_substeps' or 'rk4'
        self.euler_substeps: int = 0
        self.noise_in_pos_std: npt.NDArray = np.zeros(0, dtype=np.float64)
        self.noise_in_vel_std: npt.NDArray = np.zeros(0, dtype=np.float64)
        self.noise_in_goal_std: npt.NDArray = np.zeros(0, dtype=np.float64)
        self.noise_in_neigh_pos_std: npt.NDArray = np.zeros(0, dtype=np.float64)
        self.noise_in_neigh_vel_std: npt.NDArray = np.zeros(0, dtype=np.float64)


class Experiment:
    def __init__(
        self,
        start_states: npt.NDArray,
        goal_states: npt.NDArray,
        agents_num: int,
        agents_params: List[BaseAgentParams],
        alg_params: BaseAlgParams,
        exp_params: UncertaintyExperimentParams,
        dyn_models: List[BaseDyn],
        save_logs: bool = True,
        save_traj_lines: bool = False,
    ):
        self.start_states = start_states
        self.goal_states = goal_states
        self.agents_num = agents_num
        self.agents_params = agents_params
        self.alg_params = alg_params
        self.exp_params = exp_params
        self.dyn_models = dyn_models
        self.save_logs = save_logs
        self.save_traj_lines = save_traj_lines

    def _initialize(self):
        seed = self.exp_params.seed
        if seed < 0:
            seed = int.from_bytes(os.urandom(4), byteorder="little")
        np.random.seed(seed)

        self.max_sim_steps = self.exp_params.max_steps
        self.dt = self.exp_params.timestep
        self.xy_goal_tolerance = self.exp_params.xy_goal_tolerance

        if self.exp_params.integrator == "euler" or (self.exp_params.integrator == "euler_substeps" and self.exp_params.euler_substeps == 1):
            self._integrate = _euler_integrate
        elif self.exp_params.integrator == "euler_substeps":
            if self.exp_params.euler_substeps <= 0:
                print("Euler substeps parameter must be possitive number")
                exit(-1)
            else:
                self._integrate = partial(_euler_substep_integrate, substeps=self.exp_params.euler_substeps)
        elif self.exp_params.integrator == "rk4":
            self._integrate = _rk4_integrate

        self.agents_sizes = np.array([self.agents_params[a_id].size for a_id in range(self.agents_num)])
        self.agents_r_vis = np.array([self.agents_params[a_id].r_vis for a_id in range(self.agents_num)])

        self.controllers = [get_controller_type(self.alg_params)(a_id) for a_id in range(self.agents_num)]

        for a_id in range(self.agents_num):
            self.controllers[a_id].set_agent_params(self.agents_params[a_id])
            self.controllers[a_id].set_alg_params(self.alg_params)

        self.agents_states = self.start_states.copy()
        self.new_controls = np.zeros((self.agents_num, 2), dtype=np.float64)

    def _initialize_logs(self):
        self.collisions = 0
        self.steps = 0
        self.t_curr = 0.0
        self.done = False
        self.log_state: List = list()
        self.log_traj: List = list()
        self.step_traj: List = list()
        if self.save_logs:
            self.log_state = [self.start_states]

        if self.save_logs and self.save_traj_lines:
            self.log_traj = []
            self.step_traj = []
        self.t_start = time.time()

    def _get_neighbors(self, a_id):
        # TODO: Implement using C++ and kd-tree.
        neighbors_ids = set(range(self.agents_num))
        neighbors_ids.remove(a_id)
        return list(neighbors_ids)

    def _compute_obs(self, a_id):
        self.curr_state = self.agents_states[a_id, 0:5]
        self.goal_state = self.goal_states[a_id, 0:3]

        neighbours_id = self._get_neighbors(a_id)
        neighbours_states = self.agents_states[neighbours_id]
        self.neighbours_states = neighbours_states[:, np.array([True, True, False, True, True])]

        self.neighbours_sizes = self.agents_sizes[neighbours_id]

        self.curr_state[0:3] = np.random.normal(self.curr_state[0:3], self.exp_params.noise_in_pos_std)
        self.curr_state[3:5] = np.random.normal(self.curr_state[3:5], self.exp_params.noise_in_vel_std)
        self.goal_state = np.random.normal(self.goal_state, self.exp_params.noise_in_goal_std)

        for n_id in range(len(self.neighbours_states)):
            self.neighbours_states[n_id, 0:2] = np.random.normal(
                self.neighbours_states[n_id, 0:2],
                self.exp_params.noise_in_neigh_pos_std,
            )
            self.neighbours_states[n_id, 2:4] = np.random.normal(
                self.neighbours_states[n_id, 2:4],
                self.exp_params.noise_in_neigh_vel_std,
            )

    def _compute_action(self, a_id):
        # TODO: add traj save
        # self.new_controls[a_id], traj, cov = self.controllers[a_id].next_step(
        #     self.curr_state,
        #     self.neighbours_states,
        #     self.neighbours_sizes,
        #     self.goal_state,
        # )

        traj = None
        cov = None
        self.new_controls[a_id] = self.controllers[a_id].next_step(
            self.curr_state,
            self.neighbours_states,
            self.neighbours_sizes,
            self.goal_state,
        )

        if self.save_logs and self.save_traj_lines:
            self.step_traj.append((traj, cov))

    def _apply_controls(self):
        for a_id in range(self.agents_num):
            new_state = self._integrate(self.dyn_models[a_id], self.agents_states[a_id, 0:3], self.new_controls[a_id], self.dt)
            self.agents_states[a_id, 3:5] = (new_state[0:2] - self.agents_states[a_id, 0:2]) / self.dt
            self.agents_states[a_id, 0:3] = new_state.copy()

    def _update_logs(self):
        self.t_curr = time.time() - self.t_start
        self._check_collisions()
        self._check_done()
        self.steps += 1
        if self.save_logs:
            self.log_state.append(self.agents_states.copy())
            if self.save_traj_lines:
                self.log_traj.append(self.step_traj.copy())
                self.step_traj = []

    def _check_collisions(self):
        for a1 in range(self.agents_num):
            for a2 in range(self.agents_num):
                if a1 == a2:
                    continue
                dist = np.linalg.norm(self.agents_states[a1, 0:2] - self.agents_states[a2, 0:2])
                coll_dist = self.agents_sizes[a1] + self.agents_sizes[a2]
                if dist < coll_dist:
                    self.collisions += 1

    def _check_done(self):
        done = True
        for a_id in range(self.agents_num):
            dist_to_goal = np.linalg.norm(self.agents_states[a_id, 0:2] - self.goal_states[a_id, 0:2])
            if dist_to_goal > self.xy_goal_tolerance:
                done = False
                break
        self.done = done

    def _check_stop(self) -> bool:
        return self.collisions > 0 or self.done

    def _get_result(
        self,
    ) -> Tuple[bool, int, int, float, Optional[List], Optional[List]]:
        return (
            self.done,
            self.collisions,
            self.steps,
            self.t_curr,
            self.log_state,
            self.log_traj,
        )

    def start(self) -> Tuple[bool, int, int, float, Optional[List], Optional[List]]:
        self._initialize()
        self._initialize_logs()

        for iter in range(self.max_sim_steps):
            for a_id in range(self.agents_num):
                self._compute_obs(a_id)
                self._compute_action(a_id)
            self._apply_controls()
            self._update_logs()
            if self._check_stop():
                break

        return self._get_result()
