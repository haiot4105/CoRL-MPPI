#include <pybind11/iostream.h>
#include <pybind11/pybind11.h>
#define FORCE_IMPORT_ARRAY
#include "../../include/icontroller.hpp"
#include "../../include/params.hpp"
#include "../../include/rl_controller.hpp"
#include "../../include/utils.hpp"

#include <xtensor-python/pytensor.hpp>

namespace py = pybind11;

PYBIND11_MODULE(_mppi_rl, m) {
	xt::import_numpy();

	py::class_<mppirl::BaseAgentParams,
			   std::shared_ptr<mppirl::BaseAgentParams>>(m, "_BaseAgentParams")
		.def(py::init<>())
		.def_readwrite("size", &mppirl::BaseAgentParams::size)
		.def_readwrite("r_vis", &mppirl::BaseAgentParams::r_vis);

	py::class_<mppirl::DiffDriveAgentParams, mppirl::BaseAgentParams,
			   std::shared_ptr<mppirl::DiffDriveAgentParams>>(
		m, "_DiffDriveAgentParams")
		.def(py::init<>())
		.def_readwrite("v_max", &mppirl::DiffDriveAgentParams::v_max)
		.def_readwrite("v_min", &mppirl::DiffDriveAgentParams::v_min)
		.def_readwrite("w_max", &mppirl::DiffDriveAgentParams::w_max)
		.def_readwrite("w_min", &mppirl::DiffDriveAgentParams::w_min);

	py::class_<mppirl::BaseAlgParams, std::shared_ptr<mppirl::BaseAlgParams>>(
		m, "_BaseAlgParams")
		.def(py::init<>());

	py::class_<mppirl::RLParams, mppirl::BaseAlgParams,
			   std::shared_ptr<mppirl::RLParams>>(m, "_RLParams")
		.def(py::init<>())
		.def_readwrite("weights_path", &mppirl::RLParams::weights_path)
		.def_readwrite("max_obs", &mppirl::RLParams::max_obs);

	py::class_<mppirl::IController, std::shared_ptr<mppirl::IController>>(
		m, "_IController")
		.def("next_step", &mppirl::IController::nextStep)
		.def("set_agent_params", &mppirl::IController::setAgentParams)
		.def("set_alg_params", &mppirl::IController::setAlgParams)
		.def("reset", &mppirl::IController::reset);

	py::class_<mppirl::RLController, mppirl::IController,
			   std::shared_ptr<mppirl::RLController>>(m, "_RLController")
		.def(py::init<size_t>(), py::arg("agent_id"))
		.def("next_step", &mppirl::RLController::nextStep)
		.def("set_agent_params", &mppirl::RLController::setAgentParams)
		.def("set_alg_params", &mppirl::RLController::setAlgParams)
		.def("reset", &mppirl::RLController::reset);

	m.def("get_observation", &mppirl::getObservation,
		  "Coverts controller input to RL observation");
}