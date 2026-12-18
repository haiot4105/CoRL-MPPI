#include "mppi_orca_nstep_controller.hpp"
#include "adjust_distribution.hpp"
#include "mppi_orca_controller.hpp"
#include "orca_lines.hpp"
#include "xtensor/xbuilder.hpp"
#include "xtensor/xmath.hpp"
#include "xtensor/xrandom.hpp"
#include "xtensor/xslice.hpp"
#include "xtensor/xtensor_forward.hpp"
#include <algorithm>
#include <array>
#include <cmath>
#include <cstddef>
#include <limits>
#include <stdexcept>
#include <xtensor-blas/xlinalg.hpp>
#include <xtensor/xview.hpp>

namespace mppirl {

MPPINStepController::MPPINStepController(size_t a_id)
    : MPPIORCAController(a_id) {}

void MPPINStepController::setAgentParams(
    const std::shared_ptr<BaseAgentParams> &ag_params) {
    MPPIORCAController::setAgentParams(ag_params);
}

void MPPINStepController::setAlgParams(
    const std::shared_ptr<BaseAlgParams> &alg_params) {
    MPPIORCAController::setAlgParams(alg_params);
    auto mppi_nstep_params =
        std::dynamic_pointer_cast<MPPINStepParams>(alg_params);
    fallback_control = mppi_nstep_params->fallback_control;
    guide_constraints_steps_horizon =
        mppi_nstep_params->guide_constraints_steps_horizon;
    safe_constraints_steps_horizon =
        mppi_nstep_params->safe_constraints_steps_horizon;
    safe_constraints_batch_size =
        mppi_nstep_params->safe_constraints_batch_size;
}

void MPPINStepController::computeConstraints() {
    safe_constraints_num =
        std::min(safe_constraints_max_num, overall_neighbors_num);
    if (safe_constraints_steps_horizon == 0)
        return;

    // Fixed BVC: a * (x - x_0) + b * (y - y_0) + c <= 0.
    safe_constraints = xt::zeros<double>({safe_constraints_num, size_t{3}});
    for (size_t j = 0; j < safe_constraints_num; ++j) {
        const double dx = curr_neighbors_states(j, 0) - curr_initial_state(0);
        const double dy = curr_neighbors_states(j, 1) - curr_initial_state(1);
        const double distance = std::hypot(dx, dy);
        const double buffer =
            0.5 * (agent_size + curr_neighbors_sizes(j)) + rad_eps;

        if (distance > 0.0) {
            safe_constraints(j, 0) = dx / distance;
            safe_constraints(j, 1) = dy / distance;
        }
        safe_constraints(j, 2) = buffer - 0.5 * distance;
    }
}

void MPPINStepController::computeNStepConstraints(
    const ORCAParams &base_orca_params, size_t neighbors_num, size_t steps_num,
    xt::xtensor<double, 3> &out_constraints, size_t &out_constraints_num) {
    auto curr_orca_params = base_orca_params;

    out_constraints_num = curr_constraints.shape(0);

    if (steps_num == 0) {
        return;
    }

    xt::view(out_constraints, 0, xt::range(0, out_constraints_num)) =
        xt::view(curr_constraints, xt::all());

    for (size_t t = 1; t < steps_num; ++t) {
        curr_orca_params.time_boundary =
            base_orca_params.time_boundary * static_cast<double>(t + 1);
        xt::view(out_constraints, t, xt::range(0, out_constraints_num)) =
            mppirl::computeLinearConstraintsForState(
                curr_initial_state, curr_initial_vel, curr_neighbors_states,
                curr_neighbors_vel, curr_neighbors_sizes, curr_orca_params);
    }
}

void MPPINStepController::computeControlStepConstraints(
    const xt::xtensor<double, 1> &state,
    const xt::xtensor<double, 2> &in_constraints,
    const size_t &in_constraints_num, xt::xtensor<double, 2> &out_control_coefs,
    xt::xtensor<double, 1> &out_control_bounds) {
    if (!dyn_model || (typeid(*dyn_model) != typeid(DiffDrive) &&
                       typeid(*dyn_model) != typeid(CarLike))) {
        throw std::logic_error(
            "Unsupported dynamics type for N-step constraints");
    }

    // a * (x_t - x_0 + dt * v_x) + b * (y_t - y_0 + dt * v_y) + c <= 0.
    out_control_coefs.fill(0.0);
    const double dx    = (state(0) - curr_initial_state(0)) / dt;
    const double dy    = (state(1) - curr_initial_state(1)) / dt;
    const double theta = state(2);
    for (size_t j = 0; j < in_constraints_num; ++j) {
        const double a          = in_constraints(j, 0);
        const double b          = in_constraints(j, 1);
        const double c          = in_constraints(j, 2);
        out_control_coefs(j, 0) = a * std::cos(theta) + b * std::sin(theta);
        out_control_bounds(j)   = -c / dt - a * dx - b * dy;
    }
}

double MPPINStepController::computeControlNoiseMCMargin(
    const size_t &step, const xt::xtensor<double, 2> &control_coefs,
    xt::xtensor<double, 1> &control_bounds) {

    xt::xtensor<double, 2> noise;
    for (size_t time_step = 0; time_step < step; ++time_step) {
        noise = xt::random::randn<double>(
            {safe_constraints_batch_size, dyn_model->controlDim()}, 0, 1, eng);
        noise *= control_noise_std;
        xt::view(sampled_controls_to_check, xt::all(), time_step, xt::all()) =
            xt::view(control_sequence, time_step, xt::all()) + noise;
        dyn_model->stepBatch(generated_trajectories_to_check,
                             sampled_controls_to_check, time_step, dt);
    }

    auto random_states =
        xt::view(generated_trajectories_to_check, xt::all(), step);

    noise = xt::random::randn<double>(
        {safe_constraints_batch_size, dyn_model->controlDim()}, 0, 1, eng);
    noise *= control_noise_std;

    xt::xtensor<double, 1> f_nom =
        dyn_model->f(xt::view(main_trajectory, step));
    xt::xtensor<double, 2> g_nom =
        dyn_model->g(xt::view(main_trajectory, step), dt);

    const xt::xtensor<double, 2> df = dyn_model->fBatch(random_states) - f_nom;

    const xt::xtensor<double, 3> gx = dyn_model->gBatch(random_states, dt);

    const xt::xtensor<double, 2> limits = dyn_model->getLimits();

    const std::size_t control_dim = dyn_model->controlDim();
    double r_next                 = 0.0;

    for (std::size_t k = 0; k < noise.shape(0); ++k) {

        std::array<double, 2> lower = {df(k, 0), df(k, 1)};
        std::array<double, 2> upper = lower;

        for (std::size_t j = 0; j < control_dim; ++j) {
            const double u_min                     = limits(j, 0);
            const double u_max                     = limits(j, 1);
            const double eps                       = noise(k, j);
            const std::array<double, 4> candidates = {
                u_min, u_max, std::clamp(u_min - eps, u_min, u_max),
                std::clamp(u_max - eps, u_min, u_max)};

            std::array<double, 2> term_min;
            std::array<double, 2> term_max;
            term_min.fill(std::numeric_limits<double>::infinity());
            term_max.fill(-std::numeric_limits<double>::infinity());

            for (const double u : candidates) {
                const double applied = std::clamp(u + eps, u_min, u_max);

                for (std::size_t s = 0; s < 2; ++s) {
                    const double term = gx(k, s, j) * applied - g_nom(s, j) * u;

                    term_min[s] = std::min(term_min[s], term);
                    term_max[s] = std::max(term_max[s], term);
                }
            }

            for (std::size_t s = 0; s < 2; ++s) {
                lower[s] += term_min[s];
                upper[s] += term_max[s];
            }
        }

        const double max_abs_x =
            std::max(std::abs(lower[0]), std::abs(upper[0]));

        const double max_abs_y =
            std::max(std::abs(lower[1]), std::abs(upper[1]));

        r_next = std::max(r_next, std::hypot(max_abs_x, max_abs_y));
    }

    for (size_t j = 0; j < control_bounds.size(); ++j) {
        const double a = safe_constraints(j, 0);
        const double b = safe_constraints(j, 1);

        control_bounds(j) -= std::hypot(a, b) * r_next / dt;
    }
    return r_next;
}

void MPPINStepController::updateSamplingParameters() {}

void MPPINStepController::computeBVCControlStepConstraints(
    const xt::xtensor<double, 1> &state, const size_t &step,
    xt::xtensor<double, 2> &out_control_coefs,
    xt::xtensor<double, 1> &out_control_bounds) {
    if (!dyn_model || (typeid(*dyn_model) != typeid(DiffDrive) &&
                       typeid(*dyn_model) != typeid(CarLike))) {
        throw std::logic_error(
            "Unsupported dynamics type for N-step constraints");
    }

    out_control_coefs.fill(0.0);
    const double heading_x = std::cos(state(2));
    const double heading_y = std::sin(state(2));

    size_t guide_constraints_max_num = overall_neighbors_num;
    // std::min(safe_constraints_max_num, overall_neighbors_num);
    for (size_t j = 0; j < guide_constraints_max_num; ++j) {
        const double dx       = neighbors_traj(j, step, 0) - state(0);
        const double dy       = neighbors_traj(j, step, 1) - state(1);
        const double distance = std::hypot(dx, dy);
        const double buffer =
            0.5 * (agent_size + curr_neighbors_sizes(j)) + rad_eps;

        if (distance == 0.0) {
            out_control_bounds(j) = -buffer / dt;
            continue;
        }
        out_control_coefs(j, 0) = (dx * heading_x + dy * heading_y) / distance;
        out_control_bounds(j)   = (0.5 * distance - buffer) / dt;
        // if (step == 0 && control_noise_accounting) {
        //     out_control_bounds(j) +=
        //         control_noise_k_alpha *
        //         std::abs(out_control_coefs(j, 0) * control_noise_std(0));
        // }
    }
}

void MPPINStepController::updateTrajectory() {

    size_t guide_constraints_max_num = overall_neighbors_num;
    // std::min(safe_constraints_max_num, overall_neighbors_num);
    xt::xtensor<double, 2> control_coefs =
        xt::zeros<double>({guide_constraints_max_num, dyn_model->controlDim()});
    xt::xtensor<double, 1> control_bounds =
        xt::zeros<double>({guide_constraints_max_num});

    xt::xtensor<bool, 1> stopped = xt::zeros<bool>({batch_size});

    for (size_t t = 0; t < time_steps - 1; ++t) {

        if (t < guide_constraints_steps_horizon) {
            if (t == 0) {
                computeBVCControlStepConstraints(curr_initial_state, t,
                                                 control_coefs, control_bounds);
            }
            for (size_t b = 0; b < batch_size; ++b) {
                if (t > 0) {
                    computeBVCControlStepConstraints(
                        xt::view(generated_trajectories, b, t), t,
                        control_coefs, control_bounds);
                }
                xt::xtensor<double, 1> control =
                    xt::view(sampled_controls, b, t);

                xt::xtensor<double, 1> before_control = control;
                bool feasible = project(control, control_coefs, control_bounds);
                xt::view(sampled_controls, b, t) = control;
            }
        }
        dyn_model->stepBatch(generated_trajectories, sampled_controls, t, dt);
    }
}

bool MPPINStepController::project(
    xt::xtensor<double, 1> &control,
    const xt::xtensor<double, 2> &control_coefs,
    const xt::xtensor<double, 1> &control_bounds) {

    const xt::xtensor<double, 2> limits = dyn_model->getLimits();
    double lower                        = limits(0, 0);
    double upper                        = limits(0, 1);
    bool feasible                       = true;
    for (size_t j = 0; j < control_bounds.size(); ++j) {
        const double a = control_coefs(j, 0);
        const double b = control_bounds(j);
        if (!std::isfinite(a) || !std::isfinite(b)) {
            feasible = false;
            break;
        }
        if (a > 0.0)
            upper = std::min(upper, b / a);
        else if (a < 0.0)
            lower = std::max(lower, b / a);
        else if (b < 0.0)
            feasible = false;
    }
    control(0) = feasible && lower <= upper
                     ? std::clamp(control(0), lower, upper)
                     : fallback_control(0);

    return feasible && lower <= upper;
}

void MPPINStepController::updateControlSequence() {
    MPPIORCAController::updateControlSequence();
    if (safe_constraints_steps_horizon == 0)
        return;

    xt::xtensor<double, 2> control_coefs =
        xt::zeros<double>({safe_constraints_num, dyn_model->controlDim()});
    xt::xtensor<double, 1> control_bounds =
        xt::zeros<double>({safe_constraints_num});

    generated_trajectories_to_check = xt::zeros<double>(
        {safe_constraints_batch_size, safe_constraints_steps_horizon,
         dyn_model->stateDim()});

    sampled_controls_to_check = xt::zeros<double>(
        {safe_constraints_batch_size, safe_constraints_steps_horizon,
         dyn_model->controlDim()});

    xt::view(generated_trajectories_to_check, xt::all(), 0,
             xt::range(0, dyn_model->stateDim())) =
        xt::view(curr_initial_state, xt::range(0, dyn_model->stateDim()));

    main_trajectory = xt::zeros<double>({time_steps, dyn_model->stateDim()});
    xt::view(main_trajectory, 0) =
        xt::view(curr_initial_state, xt::range(0, dyn_model->stateDim()));

    bool feasible = true;
    for (size_t t = 0; t < safe_constraints_steps_horizon; ++t) {

        xt::xtensor<double, 1> control = xt::view(control_sequence, t);
        // if (t > 0) {
            computeControlStepConstraints(
                xt::view(main_trajectory, t), safe_constraints,
                safe_constraints_num, control_coefs, control_bounds);
            if (control_noise_accounting) {
                computeControlNoiseMCMargin(t, control_coefs, control_bounds);
            }
            feasible = project(control, control_coefs, control_bounds);
        // }

        xt::view(control_sequence, t)    = control;
        xt::view(main_trajectory, t + 1) = dyn_model->step(
            xt::view(main_trajectory, t), xt::view(control_sequence, t), dt);
    }
}

void MPPINStepController::limitControl() {

    xt::xtensor<double, 2> limits;
    auto current_pos  = xt::view(curr_initial_state, xt::range(0, 2));
    auto goal_pos     = xt::view(curr_goal_state, xt::range(0, 2));
    auto goal_vec     = goal_pos - current_pos;
    auto dist_to_goal = xt::linalg::norm(goal_vec, 2);
    auto model_limits = dyn_model->getLimits();
    if (dist_to_goal < control_limits_relax_radius) {
        limits = model_limits;
    } else {
        limits = control_limits;
    }

    for (size_t i = 0; i < dyn_model->controlDim(); ++i) {
        auto new_control =
            xt::clip(xt::view(sampled_controls, xt::all(), xt::all(), i),
                     limits[{i, static_cast<size_t>(0)}],
                     limits[{i, static_cast<size_t>(1)}]);
        xt::view(sampled_controls, xt::all(), xt::all(), i) = new_control;
    }
}

} // namespace mppirl
