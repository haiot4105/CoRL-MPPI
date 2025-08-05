from manavlib.common.params import ExperimentParams, BaseAlgParams, BaseAgentParams, DiffDriveAgentParams
import numpy.typing as npt
import numpy as np

from ._mppi_rl import _BaseAgentParams, _DiffDriveAgentParams, _BaseAlgParams, _RLParams


def _python_cpp_types(obj_type):
    types = {
        BaseAgentParams : _BaseAgentParams,
        DiffDriveAgentParams : _DiffDriveAgentParams,
        BaseAlgParams : _BaseAlgParams,
        RLParams : _RLParams
    }
    return types[obj_type]

def convert_params_python_cpp(params):
    new_type = _python_cpp_types(type(params))
    new_params = new_type()

    for key, value in params.__dict__.items():
        setattr(new_params, key, value)
    
    return new_params




class SynchronizationParams(BaseAlgParams):
    alg_name = "synchronization"


class ConstParams(BaseAlgParams):
    alg_name = "const"

    def __init__(self):
        self.control: npt.NDArray = np.zeros(0)


class RLParams(BaseAlgParams):
    alg_name = "rl"

    def __init__(self):
        self.weights_path: str = ""
        self.max_obs: int = 0


class RLParamsPython(BaseAlgParams):
    alg_name = "rl-python"

    def __init__(self):
        self.weights_path: str = ""
        self.max_obs: int = 0
