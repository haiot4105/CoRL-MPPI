import numpy.typing as npt
import numpy as np
from manavlib.common import params as ma_params
from sqlalchemy import false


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
        self.disable_noise_in_control_near_goal: bool = False
        self.disable_noise_speed_threshold: float = 0.0
        
    def __str__(self) -> str:
        return str(self.__dict__)