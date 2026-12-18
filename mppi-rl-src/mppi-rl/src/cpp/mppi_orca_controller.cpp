#include "mppi_orca_controller.hpp"
#include "adjust_distribution.hpp"
#include "params.hpp"
#include "xtensor/xbroadcast.hpp"
#include "xtensor/xbuilder.hpp"
#include "xtensor/xoperation.hpp"
#include "xtensor/xreducer.hpp"
#include "xtensor/xslice.hpp"
#include "xtensor/xtensor_forward.hpp"

#include <array>
#include <chrono>
#include <cmath>
#include <cstddef>
#include <iomanip>
#include <limits>
#include <numeric>
#include <sstream>
#include <string>
#include <tuple>
#include <unistd.h>
#include <vector>

#include <algorithm>
#include <xtensor-blas/xlinalg.hpp>
#include <xtensor/xarray.hpp>
#include <xtensor/xfixed.hpp>
#include <xtensor/xio.hpp>
#include <xtensor/xmath.hpp>
#include <xtensor/xrandom.hpp>
#include <xtensor/xvectorize.hpp>
#include <xtensor/xview.hpp>

namespace mppirl {

MPPIORCAController::MPPIORCAController(size_t a_id)
    : mppirl::IController(a_id) {

    eng                = xt::random::default_engine_type(a_id);
    dyn_model          = std::make_shared<BaseDynamics>();
    initial_values     = xt::zeros<double>({0});
    sample_std         = xt::zeros<double>({0, 0});
    curr_initial_state = xt::zeros<double>({0});
    batch_size         = 1;
    time_steps         = 1;
    max_neighbors_num  = 1;
}

auto MPPIORCAController::nextStep(
    const xt::xtensor<double, 1> &curr_state,
    const xt::xtensor<double, 2> &neighbors_states,
    const xt::xtensor<double, 1> &neighbors_sizes,
    const xt::xtensor<double, 1> &goal_state) -> xt::xtensor<double, 1> {

    resetTrajectories();
    setStates(curr_state, goal_state);
    setNeighbors(neighbors_states, neighbors_sizes);
    propagateNeighboursTrajectories();
    computeConstraints();
    updateSamplingParameters();
    generateSamples();
    updateControl();
    limitControl();
    updateTrajectory();
    computeRunningCosts();
    computeTerminalCosts();
    excludeUnsafeTrajectories();
    updateControlSequence();
    auto result = getCurrentControl();
    shiftControlSequence();
    return result;
}

void MPPIORCAController::reset() {
    resetTrajectories();
    resetControlSeq();
    resetSamples();
    resetNeighborsTrajectories();
}

xt::xtensor<double, 2> MPPIORCAController::getMainTrajectory() {
    computeMainTrajectory();
    return main_trajectory;
}

xt::xtensor<double, 3> MPPIORCAController::getRolloutTrajectories() {
    return generated_trajectories;
    // return neighbors_traj;
}

void MPPIORCAController::resetTrajectories() {

    generated_trajectories.resize(
        {batch_size, time_steps, dyn_model->stateDim()});
    traj_costs.resize({batch_size});
    traj_costs.fill(0.0);

    excluded_traj.resize({batch_size});
    excluded_traj.fill(false);
    excluded_traj_count = 0;

    control_sequence_std.resize({time_steps - 1, dyn_model->controlDim()});

    control_sequence_std =
        xt::broadcast(xt::diagonal(sample_std), control_sequence_std.shape());
}

void MPPIORCAController::computeConstraints() {

    curr_constraints = mppirl::computeLinearConstraintsForState(
        curr_initial_state, curr_initial_vel, curr_neighbors_states,
        curr_neighbors_vel, curr_neighbors_sizes + rad_eps, orca_params);
}

void MPPIORCAController::updateSamplingParameters() {

    bool feasible = false;
    xt::xtensor<double, 1> new_mean, new_std;
    auto prev_mean = xt::eval(xt::view(control_sequence, 0, xt::all()));
    auto prev_std  = xt::eval(xt::view(control_sequence_std, 0, xt::all()));

    std::tie(feasible, new_mean, new_std) = computeNewDistribution(
        agent_id, curr_initial_state, prev_mean, prev_std, curr_constraints,
        dyn_model->getLimits(), control_noise_std, control_noise_accounting,
        smpl_adj_k_alpha, control_noise_k_alpha, smpl_adj_use_chebyshev,
        smpl_adj_std_distance_weight, smpl_adj_limits_multiplier);

    xt::view(control_sequence, 0, xt::all())     = new_mean;
    xt::view(control_sequence_std, 0, xt::all()) = new_std;
}

void MPPIORCAController::shiftControlSequence() {
    using namespace xt::placeholders;
    xt::view(control_sequence, xt::range(0, time_steps - 1), xt::all()) =
        xt::view(control_sequence, xt::range(1, time_steps), xt::all());
    xt::view(control_sequence, -1, xt::all()) = initial_values;
}

void MPPIORCAController::resetControlSeq() {
    control_sequence =
        xt::empty<double>({time_steps - 1, dyn_model->controlDim()});
    xt::view(control_sequence, xt::all(), xt::all()) = initial_values;
}

void MPPIORCAController::resetSamples() {
    samples = xt::zeros<double>(
        {batch_size, time_steps - 1, dyn_model->controlDim()});
    sampled_controls = xt::zeros<double>(
        {batch_size, time_steps - 1, dyn_model->controlDim()});
}

void MPPIORCAController::generateSamples() {

    samples = xt::random::randn<double>(
        {batch_size, time_steps - 1, dyn_model->controlDim()}, 0, 1, eng);

    auto mppi_stds_broadcasted = xt::expand_dims(control_sequence_std, 0);

    xt::view(samples, xt::all(), xt::all(), xt::all()) =
        xt::view(samples, xt::all(), xt::all(), xt::all()) *
        mppi_stds_broadcasted;
}

void MPPIORCAController::updateControl() {
    xt::view(sampled_controls, xt::all(), xt::all(), xt::all()) =
        xt::view(samples, xt::all(), xt::all(), xt::all()) + control_sequence;
}

void MPPIORCAController::limitControl() {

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
        double cl_min  = control_limits[{i, static_cast<size_t>(0)}];
        double cl_max  = control_limits[{i, static_cast<size_t>(1)}];
        auto curr_mean = xt::view(control_sequence, 0, xt::all());
        xt::xtensor<double, 1> new_control;

        if (curr_mean[i] < cl_min or curr_mean[i] > cl_max) {
            new_control = xt::clip(xt::view(sampled_controls, xt::all(), 0, i),
                                   model_limits[{i, static_cast<size_t>(0)}],
                                   model_limits[{i, static_cast<size_t>(1)}]);
        } else {
            new_control = xt::clip(xt::view(sampled_controls, xt::all(), 0, i),
                                   limits[{i, static_cast<size_t>(0)}],
                                   limits[{i, static_cast<size_t>(1)}]);
        }

        xt::view(sampled_controls, xt::all(), 0, i) = new_control;
    }

    for (size_t i = 0; i < dyn_model->controlDim(); ++i) {
        auto new_control =
            xt::clip(xt::view(sampled_controls, xt::all(), xt::range(1, time_steps - 1), i),
                     limits[{i, static_cast<size_t>(0)}],
                     limits[{i, static_cast<size_t>(1)}]);
        xt::view(sampled_controls, xt::all(), xt::range(1, time_steps - 1), i) =
            new_control;
    }
}

void MPPIORCAController::updateTrajectory() {

    for (size_t time_step = 0; time_step < time_steps - 1; ++time_step) {
        dyn_model->stepBatch(generated_trajectories, sampled_controls,
                             time_step, dt);
    }
}

void MPPIORCAController::computeRunningCosts() {

    goalCost();
    velocityCost();
    multiAgentCost();
    jiggleCost();

    if (mppi_enable_control_cost)
        controlCost();
}

void MPPIORCAController::controlCost() {
    auto inv_sigma = 1.0 / xt::square(control_noise_std);
    auto term1     = xt::sum(xt::square(sampled_controls) * inv_sigma, {1, 2});
    auto term2 = 2.0 * xt::sum(sampled_controls * samples * inv_sigma, {1, 2});
    auto orig_var = xt::square(control_noise_std);

    xt::xtensor<double, 1> term3 = xt::zeros<double>({batch_size});

    auto mppi_new_var      = xt::square(control_sequence_std);
    auto mppi_new_var_safe = xt::maximum(mppi_new_var, 1e-10);
    auto mppi_factor       = 1.0 - (orig_var / mppi_new_var_safe);

    auto mppi_samples = xt::view(samples, xt::all(), xt::all(), xt::all());

    auto mppi_term3 =
        xt::sum((xt::square(mppi_samples) * inv_sigma) * mppi_factor, {1, 2});

    xt::view(term3, xt::all()) = mppi_term3;

    traj_costs +=
        (0.5 * mppi_gamma * (term1 + term2)) + (0.5 * mppi_lambda * term3);
}

void MPPIORCAController::goalCost() {

    auto current_pos  = xt::view(curr_initial_state, xt::range(0, 2));
    auto goal_pos     = xt::view(curr_goal_state, xt::range(0, 2));
    auto goal_vec     = goal_pos - current_pos;
    auto dist_to_goal = xt::linalg::norm(goal_vec, 2);

    double closes_agent_dist = std::numeric_limits<double>::infinity();
    if (curr_neighbors_states.shape(0) > 0) {
        auto closes_agent_pos =
            xt::view(curr_neighbors_states, 0, xt::range(0, 2));
        closes_agent_dist = xt::linalg::norm(closes_agent_pos - current_pos, 2);
    }

    goal_weight_real = robot_goes_to_goal ? goal_weight : decreased_goal_weight;

    if (robot_goes_to_goal and dist_to_goal < decreased_goal_enter_radius and
        closes_agent_dist < decreased_goal_neighbor_radius) {
        robot_goes_to_goal = false;
        goal_weight_real   = decreased_goal_weight;
    } else if (not robot_goes_to_goal and
               ((dist_to_goal >= decreased_goal_exit_radius) or
                (closes_agent_dist > decreased_goal_neighbor_radius))) {
        robot_goes_to_goal = true;
        goal_weight_real   = goal_weight;
    }

    if (goal_weight_real == 0.0)
        return;

    constexpr double eps = 1e-12;

    auto goal_p  = xt::view(curr_goal_state, xt::range(0, 2));
    auto start_p = xt::view(curr_initial_state, xt::range(0, 2));

    auto too_far           = dist_to_goal > goal_lookahead_disable_radius;
    auto dist_to_goal_safe = std::max(dist_to_goal, eps);
    auto goal_vec_norm     = goal_vec / dist_to_goal_safe;
    auto lookahead_pos     = start_p + goal_lookahead_distance * goal_vec_norm;
    xt::xtensor<double, 1> target_pos;
    if (too_far) {
        target_pos = lookahead_pos;
    } else {
        target_pos = goal_pos;
    }

    auto pos_btp              = view(generated_trajectories, xt::all(),
                                     xt::range(0, _, goal_steps_stride), xt::range(0, 2));
    size_t steps_into_account = pos_btp.shape(1);

    auto target_btp =
        xt::view(target_pos, xt::newaxis(), xt::newaxis(), xt::all());
    auto diff_btp = target_btp - pos_btp;
    auto dists_bt = xt::minimum(xt::sqrt(xt::sum(xt::square(diff_btp), {2})) /
                                    (2 * goal_lookahead_distance),
                                1);
    auto cost_b   = xt::sum(dists_bt, {1}, xt::evaluation_strategy::immediate) /
                  steps_into_account;
    traj_costs += goal_weight_real * cost_b;
}

void MPPIORCAController::velocityCost() {
    if (velocity_weight == 0.0 || time_steps < 2)
        return;

    auto start_p = xt::view(curr_initial_state, xt::range(0, 2));
    auto goal_p  = xt::view(curr_goal_state, xt::range(0, 2));
    if (xt::linalg::norm(goal_p - start_p, 2) <= velocity_disable_radius)
        return;

    // Skip t = 0: displacement and elapsed time are both zero there.
    auto pos_btp = xt::view(generated_trajectories, xt::all(),
                            xt::range(1, time_steps, velocity_steps_stride),
                            xt::range(0, 2));
    const size_t steps_into_account = pos_btp.shape(1);
    const xt::xtensor<double, 1> max_distance_t =
        xt::arange<double>(1, time_steps, velocity_steps_stride) * dt *
        velocity_reference_speed;

    auto distance_bt = xt::sqrt(xt::sum(xt::square(pos_btp - start_p), {2}));

    auto cost_bt = 1.0 - xt::clip(distance_bt / max_distance_t, 0.0, 1.0);

    auto cost_b = xt::sum(cost_bt, {1}, xt::evaluation_strategy::immediate) /
                  static_cast<double>(steps_into_account);
    traj_costs += velocity_weight * cost_b;
}

void MPPIORCAController::jiggleCost() {
    if (jiggle_weight == 0.0)
        return;

    auto goal_pos    = xt::view(curr_goal_state, xt::range(0, 2));
    auto current_pos = xt::view(curr_initial_state, xt::range(0, 2));
    auto dist        = xt::linalg::norm(current_pos - goal_pos, 2);
    if (dist < jiggle_disable_radius) {
        return;
    }

    auto pos_xy_btp = xt::view(generated_trajectories, xt::all(), xt::all(),
                               xt::range(0, dyn_model->positionDim()));

    const size_t velocity_steps    = jiggle_steps_horizon + 1;
    xt::xtensor<double, 3> vel_btp = xt::empty<double>(
        {batch_size, velocity_steps, dyn_model->positionDim()});
    xt::view(vel_btp, xt::all(), 0, xt::all()) =
        xt::view(curr_initial_vel, xt::all());

    xt::view(vel_btp, xt::all(), xt::range(1, velocity_steps), xt::all()) =
        (xt::view(pos_xy_btp, xt::all(), xt::range(1, velocity_steps),
                  xt::all()) -
         xt::view(pos_xy_btp, xt::all(), xt::range(0, velocity_steps - 1),
                  xt::all())) /
        dt;

    size_t steps_into_account = jiggle_steps_horizon;

    auto curr_vels_btp = xt::view(
        vel_btp, xt::all(), xt::range(1, steps_into_account + 1), xt::all());
    auto prev_vels_btp = xt::view(vel_btp, xt::all(),
                                  xt::range(0, steps_into_account), xt::all());
    auto dot_bt        = xt::sum(curr_vels_btp * prev_vels_btp, {-1});
    const double direction_cos_threshold = std::cos(jiggle_angle_threshold);

    auto curr_speed_bt = xt::sqrt(xt::sum(xt::square(curr_vels_btp), {-1}));

    auto prev_speed_bt = xt::sqrt(xt::sum(xt::square(prev_vels_btp), {-1}));
    auto reverse_bt =
        (curr_speed_bt > jiggle_speed_threshold) &
        (prev_speed_bt > jiggle_speed_threshold) &
        (dot_bt < direction_cos_threshold * curr_speed_bt * prev_speed_bt);

    auto reverse_cost_bt = xt::where(reverse_bt, 1.0, 0.0);

    auto reverse_cost_b =
        xt::sum(reverse_cost_bt, {1}, xt::evaluation_strategy::immediate) /
        static_cast<double>(steps_into_account);

    traj_costs += jiggle_weight * reverse_cost_b;
}

void MPPIORCAController::computeTerminalCosts() { commonTerminalCost(); }

void MPPIORCAController::commonTerminalCost() {
    if (terminal_weight == 0.0)
        return;

    constexpr double eps = 1e-12;

    auto goal_xy  = xt::view(curr_goal_state, xt::range(0, 2));
    auto start_xy = xt::view(curr_initial_state, xt::range(0, 2));
    auto last_xy =
        xt::view(generated_trajectories, xt::all(), -1, xt::range(0, 2));
    auto gvec   = goal_xy - start_xy;
    double glen = xt::sqrt(xt::sum(xt::square(gvec)))();

    bool too_far = glen > goal_lookahead_disable_radius;

    auto gden             = std::max(glen, eps);
    auto ghat             = gvec / gden;
    auto lookahead_target = start_xy + goal_lookahead_distance * ghat;
    xt::xtensor<double, 1> target_xy;
    if (too_far) {
        target_xy = lookahead_target;
    } else {
        target_xy = goal_xy;
    }

    auto cost_b =
        xt::minimum(xt::sqrt(xt::sum(xt::square(last_xy - target_xy), {1})) /
                        (2 * goal_lookahead_distance),
                    1);
    traj_costs += terminal_weight * cost_b;
}

void MPPIORCAController::updateControlSequence() {

    if (excluded_traj_count == batch_size) {
        control_sequence =
            xt::empty<double>({time_steps - 1, dyn_model->controlDim()});
        xt::view(control_sequence, xt::all(), xt::all()) = initial_values;
        return;
    }

    traj_costs = xt::where(excluded_traj, std::numeric_limits<double>::max(),
                           traj_costs);

    auto beta = xt::amin(traj_costs, xt::evaluation_strategy::immediate);
    auto unnormalized_weights =
        xt::eval(xt::exp((-1. / mppi_lambda) * (traj_costs - beta)));
    const double eta = xt::sum(unnormalized_weights + 1e-10)();
    auto weights     = xt::eval(unnormalized_weights / eta);

    control_sequence =
        xt::sum(xt::view(weights, xt::all(), xt::newaxis(), xt::newaxis()) *
                    sampled_controls,
                {0}, xt::evaluation_strategy::immediate);
    prev_control_sequence = control_sequence;
}

auto MPPIORCAController::getCurrentControl() -> xt::xtensor<double, 1> {
    return xt::view(control_sequence, 0);
}

void MPPIORCAController::setAlgParams(
    const std::shared_ptr<BaseAlgParams> &alg_params) {

    auto mppi_orca_params =
        std::dynamic_pointer_cast<MPPIORCAParams>(alg_params);
    batch_size               = mppi_orca_params->batch_size;
    time_steps               = mppi_orca_params->time_steps;
    sample_mean              = mppi_orca_params->sample_mean;
    sample_std               = xt::sqrt(mppi_orca_params->sample_cov);
    control_limits           = mppi_orca_params->control_limits;
    control_limits_relax_radius = mppi_orca_params->control_limits_relax_radius;
    initial_values           = mppi_orca_params->initial_values;
    dt                       = mppi_orca_params->dt;
    mppi_lambda              = mppi_orca_params->mppi_lambda;
    mppi_gamma               = mppi_orca_params->mppi_gamma;
    mppi_enable_control_cost = mppi_orca_params->mppi_enable_control_cost;

    control_noise_std = mppi_orca_params->control_noise_std;

    rad_eps                    = mppi_orca_params->rad_eps;
    ma_dist_decay              = mppi_orca_params->ma_dist_decay;
    ma_steps_stride            = mppi_orca_params->ma_steps_stride;
    ma_min_dist_weight         = mppi_orca_params->ma_min_dist_weight;
    ma_av_dist_weight          = mppi_orca_params->ma_av_dist_weight;
    ma_side_weight             = mppi_orca_params->ma_side_weight;
    ma_collision_weight        = mppi_orca_params->ma_collision_weight;
    ma_ignore_radius           = mppi_orca_params->ma_ignore_radius;
    ma_near_goal_radius        = mppi_orca_params->ma_near_goal_radius;
    ma_near_goal_steps_horizon = mppi_orca_params->ma_near_goal_steps_horizon;
    max_neighbors_num          = mppi_orca_params->max_neighbors_num;
    goal_weight                = mppi_orca_params->goal_weight;
    goal_steps_stride          = mppi_orca_params->goal_steps_stride;
    decreased_goal_weight      = mppi_orca_params->goal_weight *
                            mppi_orca_params->decreased_goal_multiplier;

    decreased_goal_enter_radius = mppi_orca_params->decreased_goal_enter_radius;
    decreased_goal_exit_radius  = mppi_orca_params->decreased_goal_exit_radius;
    decreased_goal_neighbor_radius =
        mppi_orca_params->decreased_goal_neighbor_radius;
    terminal_weight          = mppi_orca_params->terminal_weight;
    velocity_weight          = mppi_orca_params->velocity_weight;
    velocity_reference_speed = mppi_orca_params->velocity_reference_speed;
    velocity_disable_radius  = mppi_orca_params->velocity_disable_radius;
    velocity_steps_stride    = mppi_orca_params->velocity_steps_stride;

    goal_lookahead_distance = mppi_orca_params->goal_lookahead_distance;
    goal_lookahead_disable_radius =
        mppi_orca_params->goal_lookahead_disable_radius;

    orca_params.time_boundary = mppi_orca_params->orca_time_boundary;
    orca_params.responsibility_factor =
        mppi_orca_params->orca_responsibility_factor;
    orca_params.opt_zero_vel   = mppi_orca_params->orca_opt_zero_vel;
    orca_params.ignore_radius  = mppi_orca_params->orca_ignore_radius;
    orca_params.agent_size     = agent_size + rad_eps;
    safe_constraints_max_num = mppi_orca_params->safe_constraints_max_num;
    orca_params.agents_max_num = safe_constraints_max_num;
    orca_params.time_step      = dt;
    smpl_adj_k_alpha           = mppi_orca_params->smpl_adj_k_alpha;
    control_noise_k_alpha      = mppi_orca_params->control_noise_k_alpha;
    smpl_adj_use_chebyshev     = mppi_orca_params->smpl_adj_use_chebyshev;
    smpl_adj_std_distance_weight =
        mppi_orca_params->smpl_adj_std_distance_weight;
    smpl_adj_limits_multiplier = mppi_orca_params->smpl_adj_limits_multiplier;
    exclude_unsafe             = mppi_orca_params->exclude_unsafe;
    control_noise_accounting   = mppi_orca_params->control_noise_accounting;

    jiggle_steps_horizon   = mppi_orca_params->jiggle_steps_horizon;
    jiggle_disable_radius  = mppi_orca_params->jiggle_disable_radius;
    jiggle_weight          = mppi_orca_params->jiggle_weight;
    jiggle_speed_threshold = mppi_orca_params->jiggle_speed_threshold;
    jiggle_angle_threshold = mppi_orca_params->jiggle_angle_threshold;



    reset();
}

void MPPIORCAController::setAgentParams(
    const std::shared_ptr<BaseAgentParams> &ag_params) {
    agent_size = ag_params->size;
    r_vis      = ag_params->r_vis;
    dyn_model  = getDynamics(ag_params);

    if (initial_values.shape(0) != dyn_model->controlDim()) {
        initial_values = xt::zeros<double>({dyn_model->controlDim()});
    }

    if (sample_std.shape(0) != dyn_model->controlDim()) {
        sample_std = xt::zeros<double>(
            {dyn_model->controlDim(), dyn_model->controlDim()});
    }

    orca_params.agent_size = agent_size + rad_eps;

    reset();
}

void MPPIORCAController::propagateNeighboursTrajectories() {

    if (curr_neighbors_states.shape(0) == 0) {
        overall_neighbors_num = 0;
        return;
    }

    const std::size_t pos_dim = dyn_model->positionDim();
    auto pos0 =
        xt::view(curr_neighbors_states, xt::range(0, overall_neighbors_num),
                 xt::range(0, pos_dim)); // (N,P)
    auto vel =
        xt::view(curr_neighbors_states, xt::range(0, overall_neighbors_num),
                 xt::range(pos_dim, xt::placeholders::_)); // (N,P)
    auto t        = xt::arange<double>(static_cast<double>(time_steps)) * dt;
    auto pos0_ntp = xt::view(pos0, xt::all(), xt::newaxis(), xt::all());
    auto vel_ntp  = xt::view(vel, xt::all(), xt::newaxis(), xt::all());
    auto t_ntp    = xt::view(t, xt::newaxis(), xt::all(), xt::newaxis());
    xt::view(neighbors_traj, xt::range(0, overall_neighbors_num), xt::all(),
             xt::all()) = pos0_ntp + vel_ntp * t_ntp;
}

void MPPIORCAController::resetNeighborsTrajectories() {
    neighbors_traj = xt::zeros<double>(
        {max_neighbors_num, time_steps, dyn_model->positionDim()});
}

void MPPIORCAController::setStates(const xt::xtensor<double, 1> &initial_state,
                                   const xt::xtensor<double, 1> &goal_state) {
    curr_initial_state = initial_state;
    curr_initial_vel =
        xt::view(curr_initial_state,
                 xt::range(dyn_model->stateDim(),
                           dyn_model->stateDim() + dyn_model->positionDim()));
    curr_goal_state = goal_state;

    xt::view(generated_trajectories, xt::all(), 0) =
        xt::view(curr_initial_state, xt::range(0, dyn_model->stateDim()));
}

void MPPIORCAController::setNeighbors(
    const xt::xtensor<double, 2> &neighbors_states,
    const xt::xtensor<double, 1> &neighbors_sizes) {

    overall_neighbors_num = (max_neighbors_num > neighbors_states.shape(0))
                                ? neighbors_states.shape(0)
                                : max_neighbors_num;
    curr_neighbors_states = xt::view(
        neighbors_states, xt::range(0, overall_neighbors_num), xt::all());
    curr_neighbors_sizes =
        xt::view(neighbors_sizes, xt::range(0, overall_neighbors_num));
    curr_neighbors_vel = xt::view(
        neighbors_states, xt::range(0, overall_neighbors_num),
        xt::range(dyn_model->positionDim(), 2 * dyn_model->positionDim()));
}

void MPPIORCAController::multiAgentCost() {

    if (overall_neighbors_num == 0)
        return;

    size_t nearest_neighbors_num = overall_neighbors_num;
    auto ego_now =
        xt::view(curr_initial_state, xt::range(0, dyn_model->positionDim()));

    for (size_t neighbor = 0; neighbor < overall_neighbors_num; ++neighbor) {
        auto neighbor_pos = xt::view(curr_neighbors_states, neighbor,
                                     xt::range(0, dyn_model->positionDim()));
        auto rel_position = neighbor_pos - ego_now;
        double curr_dist  = xt::linalg::norm(rel_position, 2);
        if (curr_dist > ma_ignore_radius) {
            nearest_neighbors_num = neighbor;
            break;
        }
    }

    if (nearest_neighbors_num == 0)
        return;

    auto goal_xy =
        xt::view(curr_goal_state, xt::range(0, dyn_model->positionDim()));
    auto goal_vec = ego_now - goal_xy;

    double goal_dist = xt::sqrt(xt::sum(xt::square(goal_vec)))[0];
    size_t traj_step = ma_steps_stride;

    size_t t_max = time_steps - 1;
    if (goal_dist < ma_near_goal_radius) {
        t_max     = ma_near_goal_steps_horizon;
        traj_step = 1;
    }

    auto ego_btp                  = xt::view(generated_trajectories, xt::all(),
                                             xt::range(0, t_max + 1, traj_step),
                                             xt::range(0, dyn_model->positionDim()));
    size_t steps_into_account     = ego_btp.shape(1);
    double inv_steps_into_account = 1.0 / steps_into_account;

    auto nb_ntp = xt::view(neighbors_traj, xt::range(0, nearest_neighbors_num),
                           xt::range(0, t_max + 1, traj_step),
                           xt::range(0, dyn_model->positionDim()));
    auto diff_bntp =
        xt::view(nb_ntp, xt::newaxis(), xt::all(), xt::all(), xt::all()) -
        xt::view(ego_btp, xt::all(), xt::newaxis(), xt::all(), xt::all());
    auto dist_bnt = xt::eval(xt::sqrt(xt::sum(xt::square(diff_bntp), {3})));

    auto nb_sizes =
        xt::view(curr_neighbors_sizes, xt::range(0, nearest_neighbors_num));
    auto thresh_n = nb_sizes + agent_size + 2.0 * rad_eps;

    auto dist_to_bound_bnt =
        dist_bnt - xt::view(thresh_n, xt::newaxis(), xt::all(), xt::newaxis());

    auto collide_bnt = dist_to_bound_bnt < 0;
    auto collided_bt = xt::sum(collide_bnt, {1}) > 0;
    auto collided_b =
        xt::sum(collided_bt, {1}, xt::evaluation_strategy::immediate);
    traj_costs += xt::where(collided_b > 0, ma_collision_weight, 0.0);

    // Min dist cost
    auto min_dist_to_bound_bt = xt::eval(xt::amin(dist_to_bound_bnt, {1}));
    auto min_dist_cost_bt =
        xt::where(min_dist_to_bound_bt < 0, 0.0,
                  xt::exp(-ma_dist_decay * min_dist_to_bound_bt));

    auto min_dist_cost_b =
        xt::sum(min_dist_cost_bt, {1}, xt::evaluation_strategy::immediate) *
        inv_steps_into_account;
    traj_costs += ma_min_dist_weight * min_dist_cost_b;

    // Av dist cost
    auto sum_dist_to_bound_bt =
        xt::sum(dist_to_bound_bnt, {1}, xt::evaluation_strategy::immediate);
    auto av_dist_to_bound_bt = sum_dist_to_bound_bt / nearest_neighbors_num;
    auto av_dist_cost_bt =
        xt::where(min_dist_to_bound_bt < 0, 0.0,
                  xt::exp(-ma_dist_decay * av_dist_to_bound_bt));

    auto av_dist_cost_b =
        xt::sum(av_dist_cost_bt, {1}, xt::evaluation_strategy::immediate) *
        inv_steps_into_account;
    traj_costs += ma_av_dist_weight * av_dist_cost_b;

    // Side cost
    if (ma_side_weight == 0.0)
        return;

    auto goal_vec_norm = goal_vec / std::max(goal_dist, 1e-5);
    auto cross_bnt = xt::view(diff_bntp, xt::all(), xt::all(), xt::all(), 0) *
                         xt::view(goal_vec_norm, xt::newaxis(), xt::newaxis(),
                                  xt::newaxis(), 1) -
                     xt::view(diff_bntp, xt::all(), xt::all(), xt::all(), 1) *
                         xt::view(goal_vec_norm, xt::newaxis(), xt::newaxis(),
                                  xt::newaxis(), 0);

    double cross_eps = 1e-5;
    auto side_bnt    = cross_bnt < cross_eps;
    xt::xtensor<double, 2> side_cost_bt =
        xt::sum(side_bnt, {1}, xt::evaluation_strategy::immediate) /
        static_cast<double>(nearest_neighbors_num);
    xt::xtensor<double, 1> side_cost_b =
        xt::sum(side_cost_bt, {1}, xt::evaluation_strategy::immediate) *
        inv_steps_into_account;
    traj_costs += ma_side_weight * side_cost_b;
}

void MPPIORCAController::computeMainTrajectory() {
    main_trajectory = xt::zeros<double>({time_steps, dyn_model->stateDim()});
    xt::view(main_trajectory, 0) =
        xt::view(curr_initial_state, xt::range(0, 3));
    for (size_t t = 0; t < time_steps - 1; ++t) {
        xt::view(main_trajectory, t + 1) = dyn_model->step(
            xt::view(main_trajectory, t), xt::view(control_sequence, t), dt);
    }
}

void MPPIORCAController::excludeUnsafeTrajectories() {
    if (not exclude_unsafe)
        return;

    double curr_x, curr_y, curr_theta, next_x, next_y;
    curr_x     = curr_initial_state(0);
    curr_y     = curr_initial_state(1);
    curr_theta = curr_initial_state(2);

    xt::xtensor<double, 2> adjusted_constraints = curr_constraints;
    if (control_noise_accounting) {
        const double cos_theta = std::cos(curr_theta);
        const double sin_theta = std::sin(curr_theta);
        for (size_t i = 0; i < adjusted_constraints.shape(0); ++i) {
            const double coef = adjusted_constraints(i, 0) * cos_theta +
                                adjusted_constraints(i, 1) * sin_theta;
            adjusted_constraints(i, 2) -=
                control_noise_k_alpha * std::abs(coef * control_noise_std[0]);
        }
    }
    excluded_traj_count = 0;
    for (size_t batch = 0; batch < batch_size; ++batch) {

        next_x = generated_trajectories[{batch, static_cast<size_t>(1),
                                         static_cast<size_t>(0)}];
        next_y = generated_trajectories[{batch, static_cast<size_t>(1),
                                         static_cast<size_t>(1)}];

        next_x = (next_x - curr_x) / dt;
        next_y = (next_y - curr_y) / dt;
        for (size_t line_id = 0; line_id < curr_constraints.shape(0);
             ++line_id) {

            const double a = adjusted_constraints(line_id, 0);
            const double b = adjusted_constraints(line_id, 1);
            const double c = adjusted_constraints(line_id, 2);

            if ((a * next_x + b * next_y + c) > 1e-3) {
                excluded_traj_count += 1;
                excluded_traj[batch] = true;
                break;
            }
        }
    }
}

} // namespace mppirl
