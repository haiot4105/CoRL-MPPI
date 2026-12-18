from manavlib.common.params import (
    ExperimentParams,
    BaseAlgParams,
    BaseAgentParams,
    DiffDriveAgentParams,
)
import numpy.typing as npt
import numpy as np

from ._mppi_rl import (
    _BaseAgentParams,
    _DiffDriveAgentParams,
    _BaseAlgParams,
    _RLParams,
    _MPPIORCAParams,
    _MPPINStepParams,
    _MPPIRLParams,
    _CarLikeAgentParams
)


def _python_cpp_types(obj_type):
    types = {
        BaseAgentParams: _BaseAgentParams,
        DiffDriveAgentParams: _DiffDriveAgentParams,
        UncertaintyDiffDriveAgentParams: _DiffDriveAgentParams,
        CarLikeAgentParams: _CarLikeAgentParams,
        UncertaintyCarLikeAgentParams: _CarLikeAgentParams,
        BaseAlgParams: _BaseAlgParams,
        RLParams: _RLParams,
        MPPIORCAParams: _MPPIORCAParams,
        MPPINStepParams: _MPPINStepParams,
        MPPIRLParams: _MPPIRLParams,
    }
    return types[obj_type]


def convert_params_python_cpp(params):
    new_type = _python_cpp_types(type(params))
    new_params = new_type()

    for key, value in params.__dict__.items():
        if hasattr(new_params, key):
            setattr(new_params, key, value)

    return new_params


class UncertaintyDiffDriveAgentParams(DiffDriveAgentParams):
    model_name = "unc_diff_drive"

    def __init__(self):
        super().__init__()
        self.control_noise_std = np.zeros(0, np.float64)


class CarLikeAgentParams(BaseAgentParams):
    model_name = "car_like"

    def __init__(self):
        super().__init__()
        self.v_max: float = 0.0
        self.v_min: float = 0.0
        self.phi_max: float = 0.0
        self.phi_min: float = 0.0
        self.wheel_base: float = 0.0
        self.width: float = 0.0
        self.length: float = 0.0


class UncertaintyCarLikeAgentParams(CarLikeAgentParams):
    model_name = "unc_car_like"

    def __init__(self):
        super().__init__()
        self.control_noise_std = np.zeros(0, np.float64)


class SynchronizationParams(BaseAlgParams):
    alg_name = "synchronization"


class ConstParams(BaseAlgParams):
    alg_name = "const"

    def __init__(self):
        self.control: npt.NDArray = np.zeros(0)


class RLParams(BaseAlgParams):
    alg_name = "rl"

    def __init__(self):
        self.rad_eps: float = 0.0
        self.weights_path: str = ""
        self.window: float = 0.0


class RLParamsPython(BaseAlgParams):
    alg_name = "rl_python"

    def __init__(self):
        self.rad_eps: float = 0.0
        self.weights_path: str = ""
        self.window: float = 0.0


class MPPIORCAParams(BaseAlgParams):
    alg_name = "mppi_orca"

    def __init__(self):
        self.batch_size: int = 0
        self.time_steps: int = 0
        self.sample_mean: npt.NDArray = np.zeros(0)
        self.sample_cov: npt.NDArray = np.zeros(0)
        self.control_limits: npt.NDArray = np.zeros(0)
        self.control_limits_relax_radius: float = 2.0
        self.initial_values: npt.NDArray = np.zeros(0)
        self.dt: float = 0.0
        self.mppi_lambda: float = 0.0
        self.mppi_gamma: float = 0.0
        self.mppi_enable_control_cost: bool = False
        self.control_noise_std: npt.NDArray = np.zeros(0)
        self.rad_eps: float = 0.0
        self.ma_dist_decay: float = 5.0
        self.ma_steps_stride: int = 3
        self.ma_av_dist_weight: float = 0.0
        self.ma_min_dist_weight: float = 0.0
        self.ma_side_weight: float = 0.0
        self.ma_collision_weight: float = 0.0
        self.ma_ignore_radius: float = 0.0
        self.ma_near_goal_radius: float = 0.0
        self.ma_near_goal_steps_horizon: int = 0
        self.max_neighbors_num: int = 0
        self.goal_weight: float = 0.0
        self.goal_steps_stride: int = 3
        self.decreased_goal_multiplier: float = 0.0
        self.decreased_goal_enter_radius: float = 0.3
        self.decreased_goal_exit_radius: float = 0.4
        self.decreased_goal_neighbor_radius: float = 0.9
        self.terminal_weight: float = 0.0
        self.velocity_weight: float = 10.0
        self.velocity_reference_speed: float = 1.0
        self.velocity_disable_radius: float = 0.5
        self.velocity_steps_stride: int = 3
        self.goal_lookahead_distance: float = 0.0
        self.goal_lookahead_disable_radius: float = 0.0
        self.smpl_adj_use_chebyshev: bool = False
        self.smpl_adj_std_distance_weight: float = 0.01
        self.smpl_adj_limits_multiplier: float = 50.0
        self.exclude_unsafe: bool = False
        self.safe_constraints_max_num: int = 0
        self.orca_time_boundary: float = 0.0
        self.orca_responsibility_factor: float = 0.0
        self.orca_opt_zero_vel: bool = True
        self.orca_ignore_radius: float = 0.0
        self.smpl_adj_k_alpha: float = 0.0
        self.control_noise_k_alpha: float = 0.0
        self.control_noise_accounting: bool = False
        self.jiggle_steps_horizon: int = 0
        self.jiggle_disable_radius: float = 0.0
        self.jiggle_weight: float = 0.0
        self.jiggle_speed_threshold: float = 0.01
        self.jiggle_angle_threshold: float = float(np.deg2rad(150.0))


class MPPINStepParams(MPPIORCAParams):
    alg_name = "mppi_n_step"

    def __init__(self):
        super().__init__()
        self.guide_constraints_steps_horizon: int = 0
        self.safe_constraints_steps_horizon: int = 0
        self.safe_constraints_batch_size: int = 2000
        self.fallback_control: npt.NDArray = np.zeros(2, dtype=np.float64)


class MPPIRLParams(MPPINStepParams):
    alg_name = "mppi_rl"

    def __init__(self):
        super().__init__()
        self.rl_sample_fraction: float = 0.0
        self.rl_weights_path: str = ""
        self.rl_obs_window: float = 0.0
