from typing import Tuple
import numpy.typing as npt
import numpy as np
import os
import time
from typing import List, Optional

from manavlib.common.params import BaseAlgParams, BaseAgentParams
from manavlib.common.params import ExperimentParams
from concurrent.futures import ThreadPoolExecutor
import copy

from .dyn_models import BaseDyn
from .integrate import get_integrator
from .get_controller import get_controller_type
from .unc_exp_params import UncertaintyExperimentParams
from .exp_results import ExperimentResults
from .travel_steps import total_travel_steps



class Experiment:
    def __init__(
        self,
        start_states: npt.NDArray,
        goal_states: npt.NDArray,
        agents_num: int,
        agents_params: List[BaseAgentParams],
        alg_params: BaseAlgParams,
        exp_params: ExperimentParams,
        dyn_models: List[BaseDyn],
        save_logs: bool = True,
        save_traj_lines: bool = False,
        use_seed: bool = False,
    ):
        self.start_states = start_states
        self.goal_states = goal_states
        self.agents_num = agents_num
        self.agents_params = agents_params
        self.alg_params = alg_params
        if isinstance(exp_params, UncertaintyExperimentParams):
            self.exp_params = exp_params
        else:
            self.exp_params = UncertaintyExperimentParams()
            for key, value in exp_params.__dict__.items():
                self.exp_params.__dict__[key] = value
        self.dyn_models = dyn_models
        self.save_logs = save_logs
        self.save_traj_lines = save_traj_lines
        self.use_seed = use_seed

    def _initialize(self):
        self.seed = self.exp_params.seed
        self.rng = np.random.default_rng(self.seed)
        self.goals_xy = np.array(
            [self.goal_states[a_id, 0:2] for a_id in range(self.agents_num)]
        )

        self.max_sim_steps = self.exp_params.max_steps
        self.dt = self.exp_params.timestep
        self.xy_goal_tolerance = self.exp_params.xy_goal_tolerance
        self._integrate = get_integrator(
            self.exp_params.integrator, self.exp_params.euler_substeps
        )
        self.agents_sizes = np.array(
            [self.agents_params[a_id].size for a_id in range(self.agents_num)]
        )
        self.agents_r_vis = np.array(
            [self.agents_params[a_id].r_vis for a_id in range(self.agents_num)]
        )

        if self.use_seed:
            self.controllers = [
                get_controller_type(self.alg_params)(self.exp_params.seed + a_id)
                for a_id in range(self.agents_num)
            ]
        else:
            self.controllers = [
                get_controller_type(self.alg_params)(a_id)
                for a_id in range(self.agents_num)
            ]

        for a_id in range(self.agents_num):
            self.controllers[a_id].set_agent_params(self.agents_params[a_id])
            self.controllers[a_id].set_alg_params(self.alg_params)

        self.agents_states = self.start_states.copy()
        self.prev_agents_states = self.start_states.copy()

        self.new_controls = np.zeros((self.agents_num, 2), dtype=np.float64)

        self.agents_done = np.zeros(self.agents_num, dtype=np.bool)
        self.all_at_goals = False
        self.agent_done_steps = np.zeros(self.agents_num, dtype=np.int32)
        self.flowtime = 0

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
        self.jiggle = 0.0
        self.t_start = time.time()

    def _compute_jiggle(self):
        curr_vels = self.agents_states[:, 3:5]
        prev_vels = self.prev_agents_states[:, 3:5]
        dot = np.sum(curr_vels * prev_vels, axis=-1)

        curr_spped = np.linalg.norm(curr_vels, axis=-1)
        prev_speed = np.linalg.norm(prev_vels, axis=-1)
        sign = np.ones_like(curr_spped)
        sign[dot < 0.0] = -1

        diff = prev_speed - sign * curr_spped
        diff[diff < 0.0] = 0
        self.jiggle += np.sum(diff)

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
        self.neighbours_states = neighbours_states[
            :, np.array([True, True, False, True, True])
        ]

        self.neighbours_sizes = self.agents_sizes[neighbours_id]

        self.curr_state[0:3] = self.rng.normal(
            self.curr_state[0:3], self.exp_params.noise_in_pos_std
        )
        self.curr_state[3:5] = self.rng.normal(
            self.curr_state[3:5], self.exp_params.noise_in_vel_std
        )
        self.goal_state = self.rng.normal(
            self.goal_state, self.exp_params.noise_in_goal_std
        )

        for n_id in range(len(self.neighbours_states)):
            self.neighbours_states[n_id, 0:2] = self.rng.normal(
                self.neighbours_states[n_id, 0:2],
                self.exp_params.noise_in_neigh_pos_std,
            )
            self.neighbours_states[n_id, 2:4] = self.rng.normal(
                self.neighbours_states[n_id, 2:4],
                self.exp_params.noise_in_neigh_vel_std,
            )

        distances = np.linalg.norm(
            self.agents_states[a_id, 0:2] - self.neighbours_states[:, 0:2], axis=1
        )

        dist_inds = distances.argsort().astype(np.int32)
        self.neighbours_states = self.neighbours_states[dist_inds]

    def _compute_obs_batch(self):
        N = self.agents_num
        K = N - 1

        states = self.agents_states
        goals = self.goal_states
        sizes = self.agents_sizes

        curr = states[:, 0:5].copy()
        goal = goals[:, 0:3].copy()

        curr[:, 0:3] = self.rng.normal(curr[:, 0:3], self.exp_params.noise_in_pos_std)
        curr[:, 3:5] = self.rng.normal(curr[:, 3:5], self.exp_params.noise_in_vel_std)
        goal[:] = self.rng.normal(goal, self.exp_params.noise_in_goal_std)

        pos = states[:, 0:2]
        diff = pos[:, None, :] - pos[None, :, :]
        dist2 = np.einsum("ijk,ijk->ij", diff, diff, optimize=True)
        np.fill_diagonal(dist2, np.inf)
        idx_part = np.argpartition(dist2, K, axis=1)[:, :K]
        row_inds = np.arange(N)[:, None]
        dsel = dist2[row_inds, idx_part]
        order_in_k = np.argsort(dsel, axis=1, stable=True)
        neigh_idx = idx_part[row_inds, order_in_k]
        cols = np.array([0, 1, 3, 4], dtype=int)
        neigh_states = states[neigh_idx[:, :K]][:, :, cols]
        neigh_sizes = sizes[neigh_idx[:, :K]]
        neigh_states[:, :, 0:2] = self.rng.normal(
            neigh_states[:, :, 0:2], self.exp_params.noise_in_neigh_pos_std
        )
        neigh_states[:, :, 2:4] = self.rng.normal(
            neigh_states[:, :, 2:4], self.exp_params.noise_in_neigh_vel_std
        )
        self.curr_batch = curr
        self.goal_batch = goal
        self.neigh_batch = neigh_states
        self.neigh_sizes_batch = neigh_sizes

    def _as_input(self, x, dtype=np.float64):
        return np.ascontiguousarray(x, dtype=dtype)

    def _compute_one(self, i, controller, curr_i, neigh_i, nsizes_i, goal_i, want_logs):
        u = controller.next_step(curr_i, neigh_i, nsizes_i, goal_i)
        return i, u

    def _compute_actions_threaded(self):
        want_logs = bool(self.save_logs and self.save_traj_lines)
        max_workers = min(self.agents_num, os.cpu_count() or 1)
        with ThreadPoolExecutor(max_workers=max_workers) as ex:
            results = list(
                ex.map(
                    self._compute_one,
                    range(self.agents_num),
                    self.controllers,
                    self.curr_batch,
                    self.neigh_batch,
                    self.neigh_sizes_batch,
                    self.goal_batch,
                    [want_logs] * self.agents_num,
                )
            )
        for i, u in results:
            # if i == 2:
            #     print(self.agents_states[0])
            #     print(i, u)
            self.new_controls[i] = u
            if self.save_logs and self.save_traj_lines:
                main_traj = copy.deepcopy(
                    self.controllers[i].get_main_trajectory()[::3, 0:2]
                )
                rollouts = copy.deepcopy(
                    self.controllers[i].get_rollout_trajectories()[::30, ::3, 0:2]
                )
                
                # rollouts = copy.deepcopy(
                #     self.controllers[i].get_rollout_trajectories()[::1, ::3, 0:2]
                # )
                
                main_traj_expanded = np.expand_dims(main_traj, axis=0)
                self.step_traj.append(
                    np.concatenate([main_traj_expanded, rollouts], axis=0)
                )

    def _compute_action(self, a_id):

        self.new_controls[a_id] = self.controllers[a_id].next_step(
            self.curr_state,
            self.neighbours_states,
            self.neighbours_sizes,
            self.goal_state,
        )

        if self.save_logs and self.save_traj_lines:
            main_traj = self.controllers[a_id].get_main_trajectory()
            rollouts = self.controllers[a_id].get_rollout_trajectories()
            main_traj_expanded = np.expand_dims(main_traj, axis=0)
            self.step_traj.append(
                np.concatenate([main_traj_expanded, rollouts], axis=0)
            )

    def _apply_controls(self):
        self.prev_agents_states = self.agents_states.copy()
        for a_id in range(self.agents_num):
            new_state = self._integrate(
                self.dyn_models[a_id],
                self.agents_states[a_id, 0:3],
                self.new_controls[a_id],
                self.dt,
                self.rng,
            )
            self.agents_states[a_id, 3:5] = (
                new_state[0:2] - self.agents_states[a_id, 0:2]
            ) / self.dt
            self.agents_states[a_id, 0:3] = new_state.copy()

    def _update_logs(self):
        self.t_curr = time.time() - self.t_start
        self._compute_jiggle()
        self._check_collisions()
        self._compute_reached()
        self._compute_flowtime()
        self._check_done()
        self.steps += 1
        if self.save_logs:
            self.log_state.append(self.agents_states.copy())
            if self.save_traj_lines:
                self.log_traj.append(self.step_traj.copy())
                self.step_traj = []

    def _compute_reached(self):
        diff = self.agents_states[:, 0:2] - self.goals_xy
        dist2 = np.einsum("ij,ij->i", diff, diff)
        self.reached = (dist2 <= self.xy_goal_tolerance ** 2)

    def _compute_flowtime(self):
        newly_done = self.reached & (~self.agents_done)
        if np.any(newly_done):
            self.agent_done_steps[newly_done] = self.steps + 1

    def _check_collisions(self):
        for a1 in range(self.agents_num):
            for a2 in range(self.agents_num):
                if a1 == a2:
                    continue
                dist = np.linalg.norm(
                    self.agents_states[a1, 0:2] - self.agents_states[a2, 0:2]
                )
                coll_dist = self.agents_sizes[a1] + self.agents_sizes[a2]
                if dist < coll_dist:
                    self.collisions += 1

    def _check_done(self):
        if self.all_at_goals:
            self.agents_done = self.reached
            self.done = bool(np.all(self.reached))
        else:
            self.agents_done |= self.reached
            self.done = bool(np.all(self.agents_done))

    def _check_stop(self) -> bool:
        return self.collisions > 0 or self.done
        # return self.done

    def _get_result(
        self,
    ) -> ExperimentResults:
        incomplete = self.agent_done_steps == 0
        if np.any(incomplete):
            self.agent_done_steps[incomplete] = self.steps
        self.flowtime = int(np.sum(self.agent_done_steps))

        max_speeds = []
        for i in range(self.agents_num):
            assert hasattr(self.agents_params[i], 'v_max')
            max_speeds.append(getattr(self.agents_params[i], 'v_max', None))
        travel_steps = total_travel_steps(self.start_states[0:self.agents_num, 0:2], self.goals_xy[0:self.agents_num, 0:2], np.array(max_speeds), self.dt)
        results = ExperimentResults(
            seed=self.seed,
            success = self.done,
            collisions=self.collisions,
            steps=self.steps,
            sim_time=self.t_curr,
            jiggle=self.jiggle / (self.steps * self.agents_num),
            travel_delay=self.flowtime-travel_steps,
            flowtime=self.flowtime,
            log_state=self.log_state,
            log_mppi_traj=self.log_traj
        )
        return results

    def start(
        self,
    ) -> ExperimentResults:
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

    def start_threaded(
        self,
    ) -> ExperimentResults:
        self._initialize()
        self._initialize_logs()

        for iter in range(self.max_sim_steps):
            self._compute_obs_batch()
            self._compute_actions_threaded()
            self._apply_controls()
            self._update_logs()
            if self._check_stop():
                break

        return self._get_result()
