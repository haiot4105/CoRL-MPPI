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
        .def_readwrite("control_limits_relax_radius",
                       &mppirl::MPPIORCAParams::control_limits_relax_radius)
        .def_readwrite("initial_values",
                       &mppirl::MPPIORCAParams::initial_values)
        .def_readwrite("dt", &mppirl::MPPIORCAParams::dt)
        .def_readwrite("mppi_lambda", &mppirl::MPPIORCAParams::mppi_lambda)
        .def_readwrite("mppi_gamma", &mppirl::MPPIORCAParams::mppi_gamma)
        .def_readwrite("mppi_enable_control_cost",
                       &mppirl::MPPIORCAParams::mppi_enable_control_cost)
        .def_readwrite("control_noise_std",
                       &mppirl::MPPIORCAParams::control_noise_std)
        .def_readwrite("rad_eps", &mppirl::MPPIORCAParams::rad_eps)
        .def_readwrite("ma_dist_decay", &mppirl::MPPIORCAParams::ma_dist_decay)
        .def_readwrite("ma_steps_stride",
                       &mppirl::MPPIORCAParams::ma_steps_stride)
        .def_readwrite("ma_min_dist_weight",
                       &mppirl::MPPIORCAParams::ma_min_dist_weight)
        .def_readwrite("ma_av_dist_weight",
                       &mppirl::MPPIORCAParams::ma_av_dist_weight)
        .def_readwrite("ma_side_weight",
                       &mppirl::MPPIORCAParams::ma_side_weight)
        .def_readwrite("ma_collision_weight",
                       &mppirl::MPPIORCAParams::ma_collision_weight)
        .def_readwrite("ma_ignore_radius",
                       &mppirl::MPPIORCAParams::ma_ignore_radius)
        .def_readwrite("ma_near_goal_radius",
                       &mppirl::MPPIORCAParams::ma_near_goal_radius)
        .def_readwrite("ma_near_goal_steps_horizon",
                       &mppirl::MPPIORCAParams::ma_near_goal_steps_horizon)
        .def_readwrite("max_neighbors_num",
                       &mppirl::MPPIORCAParams::max_neighbors_num)
        .def_readwrite("goal_weight", &mppirl::MPPIORCAParams::goal_weight)
        .def_readwrite("goal_steps_stride",
                       &mppirl::MPPIORCAParams::goal_steps_stride)
        .def_readwrite("decreased_goal_multiplier",
                       &mppirl::MPPIORCAParams::decreased_goal_multiplier)
        .def_readwrite("decreased_goal_enter_radius",
                       &mppirl::MPPIORCAParams::decreased_goal_enter_radius)
        .def_readwrite("decreased_goal_exit_radius",
                       &mppirl::MPPIORCAParams::decreased_goal_exit_radius)
        .def_readwrite("decreased_goal_neighbor_radius",
                       &mppirl::MPPIORCAParams::decreased_goal_neighbor_radius)
        .def_readwrite("terminal_weight",
                       &mppirl::MPPIORCAParams::terminal_weight)
        .def_readwrite("velocity_weight",
                       &mppirl::MPPIORCAParams::velocity_weight)
        .def_readwrite("velocity_reference_speed",
                       &mppirl::MPPIORCAParams::velocity_reference_speed)
        .def_readwrite("velocity_disable_radius",
                       &mppirl::MPPIORCAParams::velocity_disable_radius)
        .def_readwrite("velocity_steps_stride",
                       &mppirl::MPPIORCAParams::velocity_steps_stride)
        .def_readwrite("goal_lookahead_distance",
                       &mppirl::MPPIORCAParams::goal_lookahead_distance)
        .def_readwrite("smpl_adj_use_chebyshev",
                       &mppirl::MPPIORCAParams::smpl_adj_use_chebyshev)
        .def_readwrite("smpl_adj_std_distance_weight",
                       &mppirl::MPPIORCAParams::smpl_adj_std_distance_weight)
        .def_readwrite("smpl_adj_limits_multiplier",
                       &mppirl::MPPIORCAParams::smpl_adj_limits_multiplier)
        .def_readwrite("exclude_unsafe",
                       &mppirl::MPPIORCAParams::exclude_unsafe)
        .def_readwrite("safe_constraints_max_num",
                       &mppirl::MPPIORCAParams::safe_constraints_max_num)
        .def_readwrite("orca_time_boundary",
                       &mppirl::MPPIORCAParams::orca_time_boundary)
        .def_readwrite("orca_responsibility_factor",
                       &mppirl::MPPIORCAParams::orca_responsibility_factor)
        .def_readwrite("orca_opt_zero_vel",
                       &mppirl::MPPIORCAParams::orca_opt_zero_vel)
        .def_readwrite("orca_ignore_radius",
                       &mppirl::MPPIORCAParams::orca_ignore_radius)
        .def_readwrite("smpl_adj_k_alpha",
                       &mppirl::MPPIORCAParams::smpl_adj_k_alpha)
        .def_readwrite("control_noise_k_alpha",
                       &mppirl::MPPIORCAParams::control_noise_k_alpha)
        .def_readwrite("control_noise_accounting",
                       &mppirl::MPPIORCAParams::control_noise_accounting)
        .def_readwrite("jiggle_weight", &mppirl::MPPIORCAParams::jiggle_weight)
        .def_readwrite("jiggle_disable_radius",
                       &mppirl::MPPIORCAParams::jiggle_disable_radius)
        .def_readwrite("jiggle_steps_horizon",
                       &mppirl::MPPIORCAParams::jiggle_steps_horizon)
        .def_readwrite("jiggle_speed_threshold",
                       &mppirl::MPPIORCAParams::jiggle_speed_threshold)
        .def_readwrite("jiggle_angle_threshold",
                       &mppirl::MPPIORCAParams::jiggle_angle_threshold)
        .def_readwrite("goal_lookahead_disable_radius",
                       &mppirl::MPPIORCAParams::goal_lookahead_disable_radius);

    py::class_<mppirl::MPPINStepParams, mppirl::MPPIORCAParams,
               std::shared_ptr<mppirl::MPPINStepParams>>(m, "_MPPINStepParams")
        .def(py::init<>())
        .def_readwrite(
            "guide_constraints_steps_horizon",
            &mppirl::MPPINStepParams::guide_constraints_steps_horizon)
        .def_readwrite("safe_constraints_steps_horizon",
                       &mppirl::MPPINStepParams::safe_constraints_steps_horizon)
        .def_readwrite("safe_constraints_batch_size",
                       &mppirl::MPPINStepParams::safe_constraints_batch_size)
        .def_readwrite("fallback_control",
                       &mppirl::MPPINStepParams::fallback_control);

    py::class_<mppirl::MPPIRLParams, mppirl::MPPINStepParams,
               std::shared_ptr<mppirl::MPPIRLParams>>(m, "_MPPIRLParams")
        .def(py::init<>())
        .def_readwrite("rl_sample_fraction",
                       &mppirl::MPPIRLParams::rl_sample_fraction)
        .def_readwrite("rl_weights_path",
                       &mppirl::MPPIRLParams::rl_weights_path)
        .def_readwrite("rl_obs_window", &mppirl::MPPIRLParams::rl_obs_window);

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
               std::shared_ptr<mppirl::MPPINStepController>>(
        m, "_MPPINStepController")
        .def(py::init<size_t>(), py::arg("agent_id"))
        .def("next_step", &mppirl::MPPINStepController::nextStep,
             py::call_guard<py::gil_scoped_release>())
        .def("set_agent_params", &mppirl::MPPINStepController::setAgentParams)
        .def("set_alg_params", &mppirl::MPPINStepController::setAlgParams)
        .def("reset", &mppirl::MPPINStepController::reset)
        .def("get_main_trajectory",
             &mppirl::MPPINStepController::getMainTrajectory)
        .def("get_rollout_trajectories",
             &mppirl::MPPINStepController::getRolloutTrajectories);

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

    // m.def("get_observation", &mppirl::getObservation,
    //       "Coverts controller input to RL observation");
    m.def(
        "get_observation_enc",
        [](const xt::xtensor<double, 1> &state,
           const xt::xtensor<double, 2> &neighbors_states,
           const xt::xtensor<double, 1> &neighbors_sizes,
           const xt::xtensor<double, 1> &goal, int64_t max_obs, double window,
           double scale) {
            const auto n = static_cast<std::size_t>(max_obs);

            xt::xtensor<float, 1> ego = xt::empty<float>({std::size_t{2}});

            xt::xtensor<float, 2> neighbors =
                xt::empty<float>({n, std::size_t{2}});

            xt::xtensor<float, 1> neighbor_mask = xt::empty<float>({n});

            mppirl::getObservationEnc(state, neighbors_states, neighbors_sizes,
                                      goal, max_obs, window, scale, ego,
                                      neighbors, neighbor_mask);

            return std::make_tuple(std::move(ego), std::move(neighbors),
                                   std::move(neighbor_mask));
        },
        "Converts controller input to encoder RL observation");

    m.def("get_observation", [](const xt::xtensor<double, 1> &state,
                                const xt::xtensor<double, 2> &neighbors_states,
                                const xt::xtensor<double, 1> &neighbors_sizes,
                                const xt::xtensor<double, 1> &goal, int max_obs,
                                double window, double scale) {
        xt::xtensor<float, 1> out =
            xt::empty<float>({static_cast<std::size_t>(2 + 2 * max_obs)});

        mppirl::getObservation(state, neighbors_states, neighbors_sizes, goal,
                               max_obs, window, scale, out);

        return out;
    });
}
