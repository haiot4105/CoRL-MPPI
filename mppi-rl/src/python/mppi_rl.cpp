#include <pybind11/iostream.h>
#include <pybind11/pybind11.h>
#define FORCE_IMPORT_ARRAY
#include "../../include/icontroller.hpp"
#include "../../include/mppi_rl_controller.hpp"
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
		.def_readwrite("rad_eps", &mppirl::RLParams::rad_eps)
		.def_readwrite("weights_path", &mppirl::RLParams::weights_path)
		.def_readwrite("max_obs", &mppirl::RLParams::max_obs);

	py::class_<mppirl::MPPIRLParams, mppirl::BaseAlgParams,
			   std::shared_ptr<mppirl::MPPIRLParams>>(m, "_MPPIRLParams")
		.def(py::init<>())
		.def_readwrite("batch_size", &mppirl::MPPIRLParams::batch_size)
		.def_readwrite("time_steps", &mppirl::MPPIRLParams::time_steps)
		.def_readwrite("sample_mean", &mppirl::MPPIRLParams::sample_mean)
		.def_readwrite("sample_cov", &mppirl::MPPIRLParams::sample_cov)
		.def_readwrite("control_limits", &mppirl::MPPIRLParams::control_limits)
		.def_readwrite("initial_values", &mppirl::MPPIRLParams::initial_values)
		.def_readwrite("dt", &mppirl::MPPIRLParams::dt)
		.def_readwrite("mppi_lambda", &mppirl::MPPIRLParams::mppi_lambda)
		.def_readwrite("mppi_gamma", &mppirl::MPPIRLParams::mppi_gamma)
		.def_readwrite("control_noise_std", &mppirl::MPPIRLParams::control_noise_std)
		.def_readwrite("rad_eps", &mppirl::MPPIRLParams::rad_eps)
		.def_readwrite("use_ma_cost", &mppirl::MPPIRLParams::use_ma_cost)
		.def_readwrite("ma_dist_weight", &mppirl::MPPIRLParams::ma_dist_weight)
		.def_readwrite("ma_collision_value",
					   &mppirl::MPPIRLParams::ma_collision_value)
		.def_readwrite("ma_dist_threshold",
					   &mppirl::MPPIRLParams::ma_dist_threshold)
		.def_readwrite("ma_close_to_goal_dist",
					   &mppirl::MPPIRLParams::ma_close_to_goal_dist)
		.def_readwrite("ma_close_to_goal_ts",
					   &mppirl::MPPIRLParams::ma_close_to_goal_ts)
		.def_readwrite("max_neighbors_num",
					   &mppirl::MPPIRLParams::max_neighbors_num)
		.def_readwrite("dist_to_goal_weight",
					   &mppirl::MPPIRLParams::dist_to_goal_weight)
		.def_readwrite("terminal_weight",
					   &mppirl::MPPIRLParams::terminal_weight)
		.def_readwrite("velocity_weight",
					   &mppirl::MPPIRLParams::velocity_weight)
		.def_readwrite("velocity_close_to_goal_dist",
					   &mppirl::MPPIRLParams::velocity_close_to_goal_dist)
		.def_readwrite("linear_velocity_weight",
					   &mppirl::MPPIRLParams::linear_velocity_weight)
		.def_readwrite("linear_velocity_close_to_goal_dist",
					   &mppirl::MPPIRLParams::linear_velocity_close_to_goal_dist)
		.def_readwrite("terminal_lookahead_distance",
					   &mppirl::MPPIRLParams::terminal_lookahead_distance)
		.def_readwrite("rl_percent", &mppirl::MPPIRLParams::rl_percent)
		.def_readwrite("weights_path", &mppirl::MPPIRLParams::weights_path)
		.def_readwrite("max_obs", &mppirl::MPPIRLParams::max_obs)
		.def_readwrite("use_chebyshev_rl", &mppirl::MPPIRLParams::use_chebyshev_rl)
		.def_readwrite("use_chebyshev_mppi", &mppirl::MPPIRLParams::use_chebyshev_mppi)
		.def_readwrite("use_orca", &mppirl::MPPIRLParams::use_orca)
		.def_readwrite("exclude_trajectories", &mppirl::MPPIRLParams::exclude_trajectories)
		.def_readwrite("orca_time_boundary",
					   &mppirl::MPPIRLParams::orca_time_boundary)
		.def_readwrite("orca_responsibility_factor",
					   &mppirl::MPPIRLParams::orca_responsibility_factor)
		.def_readwrite("orca_opt_zero_vel",
					   &mppirl::MPPIRLParams::orca_opt_zero_vel)
		.def_readwrite("orca_ignore_radius",
					   &mppirl::MPPIRLParams::orca_ignore_radius)
		.def_readwrite("k_alpha", &mppirl::MPPIRLParams::k_alpha)
		.def_readwrite("k_alpha2", &mppirl::MPPIRLParams::k_alpha2)
		.def_readwrite("constraints_max_time", &mppirl::MPPIRLParams::constraints_max_time)
		.def_readwrite("noise_in_control", &mppirl::MPPIRLParams::noise_in_control);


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

	py::class_<mppirl::MPPIRLController, mppirl::IController,
			   std::shared_ptr<mppirl::MPPIRLController>>(m,
														  "_MPPIRLController")
		.def(py::init<size_t>(), py::arg("agent_id"))
		.def("next_step", &mppirl::MPPIRLController::nextStep, py::call_guard<py::gil_scoped_release>())
		.def("set_agent_params", &mppirl::MPPIRLController::setAgentParams)
		.def("set_alg_params", &mppirl::MPPIRLController::setAlgParams)
		.def("reset", &mppirl::MPPIRLController::reset)
		.def("get_main_trajectory",
			 &mppirl::MPPIRLController::getMainTrajectory)
		.def("get_rollout_trajectories",
			 &mppirl::MPPIRLController::getRolloutTrajectories);

	m.def("get_observation", &mppirl::getObservation,
		  "Coverts controller input to RL observation");
}