from manavlib.common.params import (
    ExperimentParams,
    BaseAlgParams,
    DiffDriveAgentParams,
)
import numpy as np
import numpy.typing as npt

class CarLikeAgentParams(DiffDriveAgentParams):
    model_name = "car_like"
    def __init__(self):
        super().__init__()
        self.dist_between_axles: float = 0.0


class UncertaintyDiffDriveAgentParams(DiffDriveAgentParams):
    model_name = "unc_diff_drive"

    def __init__(self):
        super().__init__()
        self.control_noise_std: npt.NDArray  = np.zeros(
            0, np.float64
        )

