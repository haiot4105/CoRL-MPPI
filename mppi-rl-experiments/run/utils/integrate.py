from typing import Callable, Optional
from cv2 import add
import numpy.typing as npt
import numpy as np
from .dyn_models import BaseDyn
from functools import partial


def get_integrator(
    intg_type: str, substeps: int = 1
) -> Callable[[BaseDyn, npt.NDArray, npt.NDArray, float, np.random.Generator, bool], npt.NDArray]:
    if intg_type == "euler" or (intg_type == "euler_substeps" and substeps == 1):
        return euler_integrate
    elif intg_type == "euler_substeps":
        if substeps <= 0:
            raise ValueError("Euler substeps parameter must be possitive number")
        else:
            return partial(euler_substep_integrate, substeps=substeps)
    elif intg_type == "rk4":
        return rk4_integrate
    else:
        raise NotImplementedError


def euler_integrate(
    dyn_model: BaseDyn,
    state: npt.NDArray,
    control: npt.NDArray,
    dt: float,
    rng: np.random.Generator,
    add_uncertainty: bool=True
) -> npt.NDArray:
    if add_uncertainty:
        control += dyn_model.control_uncertainty(rng)
    return state + dt * (
        dyn_model.state_shift(state) + dyn_model.dynamic_model(state, control)
    )


def euler_substep_integrate(
    dyn_model: BaseDyn,
    state: npt.NDArray,
    control: npt.NDArray,
    dt: float,
    rng: np.random.Generator,
    add_uncertainty: bool=True,
    substeps: int = 1,
) -> npt.NDArray:
    h = dt / substeps
    new_state = state.copy()
    if add_uncertainty:
        control += dyn_model.control_uncertainty(rng)
    
    for _ in range(substeps):
        delta = dyn_model.dynamic_model(new_state[0:3], control)
        shift = dyn_model.state_shift(new_state[0:3])
        new_state = new_state + h * (shift + delta)

    return new_state


def rk4_integrate(
    dyn_model: BaseDyn,
    state: npt.NDArray,
    control: npt.NDArray,
    dt: float,
    rng: np.random.Generator,
    add_uncertainty: bool=True
) -> npt.NDArray:
    if add_uncertainty:
        control += dyn_model.control_uncertainty(rng)

    def _dynamics(state):
        return dyn_model.state_shift(state) + dyn_model.dynamic_model(state, control)

    k1 = _dynamics(state)
    k2 = _dynamics(state + 0.5 * dt * k1)
    k3 = _dynamics(state + 0.5 * dt * k2)
    k4 = _dynamics(state + dt * k3)
    new_state = state + (dt / 6.0) * (k1 + 2 * k2 + 2 * k3 + k4)
    return new_state
