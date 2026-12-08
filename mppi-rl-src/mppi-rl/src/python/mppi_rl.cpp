#include <pybind11/iostream.h>
#include <pybind11/pybind11.h>
#define FORCE_IMPORT_ARRAY
#include "../../include/icontroller.hpp"
#include "../../include/mppi_orca_controller.hpp"
#include "../../include/mppi_orca_nstep_controller.hpp"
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

    py::class_<mppirl::CarLikeAgentParams, mppirl::BaseAgentParams,
               std::shared_ptr<mppirl::CarLikeAgentParams>>(
        m, "_CarLikeAgentParams")
        .def(py::init<>())
        .def_readwrite("v_max", &mppirl::CarLikeAgentParams::v_max)
        .def_readwrite("v_min", &mppirl::CarLikeAgentParams::v_min)
        .def_readwrite("phi_max", &mppirl::CarLikeAgentParams::phi_max)
        .def_readwrite("phi_min", &mppirl::CarLikeAgentParams::phi_min)
        .def_readwrite("wheel_base", &mppirl::CarLikeAgentParams::wheel_base)
        .def_readwrite("width", &mppirl::CarLikeAgentParams::width)
        .def_readwrite("length", &mppirl::CarLikeAgentParams::length);

    py::class_<mppirl::BaseAlgParams, std::shared_ptr<mppirl::BaseAlgParams>>(
        m, "_BaseAlgParams")
        .def(py::init<>());

    py::class_<mppirl::RLParams, mppirl::BaseAlgParams,
               std::shared_ptr<mppirl::RLParams>>(m, "_RLParams")
        .def(py::init<>())
        .def_readwrite("rad_eps", &mppirl::RLParams::rad_eps)
        .def_readwrite("window", &mppirl::RLParams::window)
        .def_readwrite("weights_path", &mppirl::RLParams::weights_path);

    py::class_<mppirl::MPPIORCAParams, mppirl::BaseAlgParams,
               std::shared_ptr<mppirl::MPPIORCAParams>>(m, "_MPPIORCAParams")
        .def(py::init<>())
        .def_readwrite("batch_size", &mppirl::MPPIORCAParams::batch_size)
        .def_readwrite("time_steps", &mppirl::MPPIORCAParams::time_steps)
        .def_readwrite("sample_mean", &mppirl::MPPIORCAParams::sample_mean)
        .def_readwrite("sample_cov", &mppirl::MPPIORCAParams::sample_cov)
        .def_readwrite("control_limits",
                       &mppirl::MPPIORCAParams::control_limits)
        .def_readwrite("initial_values",
                       &mppirl::MPPIORCAParams::initial_values)
        .def_readwrite("dt", &mppirl::MPPIORCAParams::dt)
        .def_readwrite("mppi_lambda", &mppirl::MPPIORCAParams::mppi_lambda)
        .def_readwrite("mppi_gamma", &mppirl::MPPIORCAParams::mppi_gamma)
        .def_readwrite("control_noise_std",
                       &mppirl::MPPIORCAParams::control_noise_std)
        .def_readwrite("rad_eps", &mppirl::MPPIORCAParams::rad_eps)
        .def_readwrite("use_ma_cost", &mppirl::MPPIORCAParams::use_ma_cost)
        .def_readwrite("ma_dist_weight",
                       &mppirl::MPPIORCAParams::ma_dist_weight)
        .def_readwrite("ma_av_dist_weight",
                       &mppirl::MPPIORCAParams::ma_av_dist_weight)
        .def_readwrite("ma_side_weight",
                       &mppirl::MPPIORCAParams::ma_side_weight)
        .def_readwrite("ma_collision_value",
                       &mppirl::MPPIORCAParams::ma_collision_value)
        .def_readwrite("ma_dist_threshold",
                       &mppirl::MPPIORCAParams::ma_dist_threshold)
        .def_readwrite("ma_side_dist_threshold",
                       &mppirl::MPPIORCAParams::ma_side_dist_threshold)
        .def_readwrite("ma_close_to_goal_dist",
                       &mppirl::MPPIORCAParams::ma_close_to_goal_dist)
        .def_readwrite("ma_close_to_goal_ts",
                       &mppirl::MPPIORCAParams::ma_close_to_goal_ts)
        .def_readwrite("max_neighbors_num",
                       &mppirl::MPPIORCAParams::max_neighbors_num)
        .def_readwrite("dist_to_goal_weight",
                       &mppirl::MPPIORCAParams::dist_to_goal_weight)
        .def_readwrite("near_goal_distance_weight_decreased",
                       &mppirl::MPPIORCAParams::near_goal_distance_weight_decreased)
        .def_readwrite("near_goal_enter_distance",
                       &mppirl::MPPIORCAParams::near_goal_enter_distance)
        .def_readwrite("near_goal_exit_distance",
                       &mppirl::MPPIORCAParams::near_goal_exit_distance)
        .def_readwrite("near_goal_neighbor_distance",
                       &mppirl::MPPIORCAParams::near_goal_neighbor_distance)
        .def_readwrite("terminal_weight",
                       &mppirl::MPPIORCAParams::terminal_weight)
        .def_readwrite("lookahead_distance",
                       &mppirl::MPPIORCAParams::lookahead_distance)
        .def_readwrite("use_chebyshev_mppi",
                       &mppirl::MPPIORCAParams::use_chebyshev_mppi)
        .def_readwrite("exclude_trajectories",
                       &mppirl::MPPIORCAParams::exclude_trajectories)
        .def_readwrite("orca_time_boundary",
                       &mppirl::MPPIORCAParams::orca_time_boundary)
        .def_readwrite("orca_responsibility_factor",
                       &mppirl::MPPIORCAParams::orca_responsibility_factor)
        .def_readwrite("orca_opt_zero_vel",
                       &mppirl::MPPIORCAParams::orca_opt_zero_vel)
        .def_readwrite("orca_ignore_radius",
                       &mppirl::MPPIORCAParams::orca_ignore_radius)
        .def_readwrite("k_alpha", &mppirl::MPPIORCAParams::k_alpha)
        .def_readwrite("k_alpha2", &mppirl::MPPIORCAParams::k_alpha2)
        .def_readwrite("noise_in_control",
                       &mppirl::MPPIORCAParams::noise_in_control)
        .def_readwrite("jiggle_weight", &mppirl::MPPIORCAParams::jiggle_weight)
        .def_readwrite("jiggle_close_to_goal_dist",
                       &mppirl::MPPIORCAParams::jiggle_close_to_goal_dist)
        .def_readwrite("jiggle_cost_max_time",
                       &mppirl::MPPIORCAParams::jiggle_cost_max_time)
        .def_readwrite("lookahead_close_to_goal_dist",
                       &mppirl::MPPIORCAParams::lookahead_close_to_goal_dist);

    py::class_<mppirl::MPPINStepParams, mppirl::MPPIORCAParams,
               std::shared_ptr<mppirl::MPPINStepParams>>(m, "_MPPINStepParams")
        .def(py::init<>())
        .def_readwrite("constraints_max_time", &mppirl::MPPINStepParams::constraints_max_time)
        .def_readwrite("safe_constraints_batch_size", &mppirl::MPPINStepParams::safe_constraints_batch_size)
        .def_readwrite("infeasible_control", &mppirl::MPPINStepParams::infeasible_control);

    py::class_<mppirl::MPPIRLParams, mppirl::MPPINStepParams,
               std::shared_ptr<mppirl::MPPIRLParams>>(m, "_MPPIRLParams")
        .def(py::init<>())
        .def_readwrite("rl_percent", &mppirl::MPPIRLParams::rl_percent)
        .def_readwrite("weights_path", &mppirl::MPPIRLParams::weights_path)
        .def_readwrite("window", &mppirl::MPPIRLParams::window)
        .def_readwrite("use_chebyshev_rl",
                       &mppirl::MPPIRLParams::use_chebyshev_rl);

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

    py::class_<mppirl::MPPIORCAController, mppirl::IController,
               std::shared_ptr<mppirl::MPPIORCAController>>(
        m, "_MPPIORCAController")
        .def(py::init<size_t>(), py::arg("agent_id"))
        .def("next_step", &mppirl::MPPIORCAController::nextStep,
             py::call_guard<py::gil_scoped_release>())
        .def("set_agent_params", &mppirl::MPPIORCAController::setAgentParams)
        .def("set_alg_params", &mppirl::MPPIORCAController::setAlgParams)
        .def("reset", &mppirl::MPPIORCAController::reset)
        .def("get_main_trajectory",
             &mppirl::MPPIORCAController::getMainTrajectory)
        .def("get_rollout_trajectories",
             &mppirl::MPPIORCAController::getRolloutTrajectories);

    py::class_<mppirl::MPPINStepController, mppirl::MPPIORCAController,
               std::shared_ptr<mppirl::MPPINStepController>>(m, "_MPPINStepController")
        .def(py::init<size_t>(), py::arg("agent_id"))
        .def("next_step", &mppirl::MPPINStepController::nextStep,
             py::call_guard<py::gil_scoped_release>())
        .def("set_agent_params", &mppirl::MPPINStepController::setAgentParams)
        .def("set_alg_params", &mppirl::MPPINStepController::setAlgParams)
        .def("reset", &mppirl::MPPINStepController::reset)
        .def("get_main_trajectory", &mppirl::MPPINStepController::getMainTrajectory)
        .def("get_rollout_trajectories", &mppirl::MPPINStepController::getRolloutTrajectories);


    py::class_<mppirl::MPPIRLController, mppirl::MPPINStepController,
               std::shared_ptr<mppirl::MPPIRLController>>(m,
                                                          "_MPPIRLController")
        .def(py::init<size_t>(), py::arg("agent_id"))
        .def("next_step", &mppirl::MPPIRLController::nextStep,
             py::call_guard<py::gil_scoped_release>())
        .def("set_agent_params", &mppirl::MPPIRLController::setAgentParams)
        .def("set_alg_params", &mppirl::MPPIRLController::setAlgParams)
        .def("reset", &mppirl::MPPIRLController::reset)
        .def("get_main_trajectory",
             &mppirl::MPPIRLController::getMainTrajectory)
        .def("get_rollout_trajectories",
             &mppirl::MPPIRLController::getRolloutTrajectories);

    m.def("get_observation", &mppirl::getObservation,
          "Coverts controller input to RL observation");
    m.def("get_observation_enc", &mppirl::getObservationEnc,
          "Converts controller input to encoder RL observation");
}
