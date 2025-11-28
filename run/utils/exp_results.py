from typing import Optional, List
from attr import dataclass
import numpy.typing as npt


@dataclass
class ExperimentResults:
    success: bool
    collisions: int
    steps: int
    sim_time: float
    jiggle: float
    log_state: Optional[List[npt.NDArray]]
    log_mppi_traj: Optional[List[List[npt.NDArray]]]
    