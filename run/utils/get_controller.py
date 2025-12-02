from manavlib.common.params import BaseAlgParams
from mppi_rl.controllers import (
    BaseController,
    RLController,
    MPPIRLController,
    RLControllerPython,
    SynchronizationController,
    ConstController,
    MPPIRLControllerOld,
    MPPIORCAController,
)
from mppi_rl.params import (
    RLParams,
    MPPIRLParams,
    RLParamsPython,
    SynchronizationParams,
    ConstParams,
    MPPIRLOldParams,
    MPPIORCAParams,
)


def get_controller_type(alg_params: BaseAlgParams) -> type:
    controllers = {
        BaseAlgParams.alg_name: BaseController,
        RLParams.alg_name: RLController,
        MPPIRLOldParams.alg_name: MPPIRLControllerOld,
        MPPIORCAParams.alg_name: MPPIORCAController,
        MPPIRLParams.alg_name: MPPIRLController,
        RLParamsPython.alg_name: RLControllerPython,
        SynchronizationParams.alg_name: SynchronizationController,
        ConstParams.alg_name: ConstController,
    }
    return controllers[alg_params.alg_name]
