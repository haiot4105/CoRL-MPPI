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
    _MPPIRLOldParams,
    _MPPIORCAParams,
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
        MPPIRLOldParams: _MPPIRLOldParams,
        MPPIORCAParams: _MPPIORCAParams,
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
        self.max_obs: int = 0
        self.window: float = 0.0


class RLParamsPython(BaseAlgParams):
    alg_name = "rl_python"

    def __init__(self):
        self.rad_eps: float = 0.0
        self.weights_path: str = ""
        self.max_obs: int = 0
        self.window: float = 0.0


class MPPIRLOldParams(BaseAlgParams):
    alg_name = "mppi_rl_old"

    def __init__(self):
        self.batch_size: int = 0
        self.time_steps: int = 0
        self.sample_mean: npt.NDArray = np.zeros(0)
        self.sample_cov: npt.NDArray = np.zeros(0)
        self.control_limits: npt.NDArray = np.zeros(0)
        self.initial_values: npt.NDArray = np.zeros(0)
        self.dt: float = 0.0
        self.mppi_lambda: float = 0.0
        self.mppi_gamma: float = 0.0
        self.control_noise_std: npt.NDArray = np.zeros(0)
        self.rad_eps: float = 0.0
        self.use_ma_cost: bool = False
        self.ma_av_dist_weight: float = 0.0
        self.ma_dist_weight: float = 0.0
        self.ma_side_weight: float = 0.0
        self.ma_collision_value: float = 0.0
        self.ma_dist_threshold: float = 0.0
        self.ma_side_dist_threshold: float = 0.0
        self.ma_close_to_goal_dist: float = 0.0
        self.ma_close_to_goal_ts: int = 0
        self.max_neighbors_num: int = 0
        self.dist_to_goal_weight: float = 0.0
        self.terminal_weight: float = 0.0
        self.lookahead_distance: float = 0.0
        self.lookahead_close_to_goal_dist: float = 0.0
        self.rl_percent: float = 0.0
        self.weights_path: str = ""
        self.max_obs: int = 0
        self.use_chebyshev_mppi: bool = False
        self.use_chebyshev_rl: bool = False
        self.exclude_trajectories: bool = False
        self.orca_time_boundary: float = 0.0
        self.orca_responsibility_factor: float = 0.0
        self.orca_opt_zero_vel: bool = True
        self.orca_ignore_radius: float = 0.0
        self.k_alpha: float = 0.0
        self.k_alpha2: float = 0.0
        self.constraints_max_time: int = 0
        self.noise_in_control: bool = False
        self.window: float = 0.0
        self.jiggle_cost_max_time: int = 0
        self.jiggle_close_to_goal_dist: float = 0.0
        self.jiggle_weight: float = 0.0


class MPPIORCAParams(BaseAlgParams):
    alg_name = "mppi_orca"

    def __init__(self):
        self.batch_size: int = 0
        self.time_steps: int = 0
        self.sample_mean: npt.NDArray = np.zeros(0)
        self.sample_cov: npt.NDArray = np.zeros(0)
        self.control_limits: npt.NDArray = np.zeros(0)
        self.initial_values: npt.NDArray = np.zeros(0)
        self.dt: float = 0.0
        self.mppi_lambda: float = 0.0
        self.mppi_gamma: float = 0.0
        self.control_noise_std: npt.NDArray = np.zeros(0)
        self.rad_eps: float = 0.0
        self.use_ma_cost: bool = False
        self.ma_av_dist_weight: float = 0.0
        self.ma_dist_weight: float = 0.0
        self.ma_side_weight: float = 0.0
        self.ma_collision_value: float = 0.0
        self.ma_dist_threshold: float = 0.0
        self.ma_side_dist_threshold: float = 0.0
        self.ma_close_to_goal_dist: float = 0.0
        self.ma_close_to_goal_ts: int = 0
        self.max_neighbors_num: int = 0
        self.dist_to_goal_weight: float = 0.0
        self.terminal_weight: float = 0.0
        self.lookahead_distance: float = 0.0
        self.lookahead_close_to_goal_dist: float = 0.0
        self.use_chebyshev_mppi: bool = False
        self.exclude_trajectories: bool = False
        self.orca_time_boundary: float = 0.0
        self.orca_responsibility_factor: float = 0.0
        self.orca_opt_zero_vel: bool = True
        self.orca_ignore_radius: float = 0.0
        self.k_alpha: float = 0.0
        self.k_alpha2: float = 0.0
        self.noise_in_control: bool = False
        self.jiggle_cost_max_time: int = 0
        self.jiggle_close_to_goal_dist: float = 0.0
        self.jiggle_weight: float = 0.0


class MPPIRLParams(MPPIORCAParams):
    alg_name = "mppi_rl"

    def __init__(self):
        super().__init__()
        self.rl_percent: float = 0.0
        self.weights_path: str = ""
        self.max_obs: int = 0
        self.constraints_max_time: int = 0
        self.window: float = 0.0
        self.use_chebyshev_rl: bool = False
