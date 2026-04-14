#include "mppi_orca_controller.hpp"
#include "adjust_distribution.hpp"
#include "params.hpp"
#include "xtensor/xbroadcast.hpp"
#include "xtensor/xbuilder.hpp"
#include "xtensor/xoperation.hpp"
#include "xtensor/xreducer.hpp"
#include "xtensor/xslice.hpp"

#include <array>
#include <chrono>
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

    #if MPPI_RL_ENABLE_DEBUG_TRACE
namespace {
template <class T>
xt::xtensor<T, 2> flatTraceToTensor2D(const std::vector<T> &flat,
                                      std::size_t width) {
    xt::xtensor<T, 2> result = xt::zeros<T>(
        {flat.empty() ? std::size_t(0) : flat.size() / width, width});
    std::copy(flat.begin(), flat.end(), result.begin());
    return result;
}

xt::xtensor<bool, 1>
boolTraceToTensor1D(const std::vector<unsigned char> &flat) {
    xt::xtensor<bool, 1> result = xt::zeros<bool>({flat.size()});
    for (std::size_t i = 0; i < flat.size(); ++i) {
        result(i) = (flat[i] != 0U);
    }
    return result;
}

} // namespace
#endif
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

#if MPPI_RL_ENABLE_DEBUG_TRACE
    debug_last_lp_feasible = false;
#endif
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
    updateSamplingParameters();
    generateSamples();
    updateControl();
    limitControl();
    updateTrajectory();
    computeRunningCosts();
#if MPPI_RL_ENABLE_DEBUG_TRACE
    debug_costs_after_running = traj_costs;
#endif
    computeTerminalCosts();
#if MPPI_RL_ENABLE_DEBUG_TRACE
    debug_costs_after_terminal = traj_costs;
#endif
    controlCost();
#if MPPI_RL_ENABLE_DEBUG_TRACE
    debug_costs_after_control = traj_costs;
#endif
    excludeUnsafeTrajectories();
    updateControlSequence();
#if MPPI_RL_ENABLE_DEBUG_TRACE
    debug_costs_final = traj_costs;
#endif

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

#if MPPI_RL_ENABLE_DEBUG_TRACE
xt::xtensor<double, 2> MPPIORCAController::getLastLinearConstraints() {
    return debug_last_linear_constraints;
}

xt::xtensor<double, 1> MPPIORCAController::getLastLPInputMean() {
    return debug_last_lp_input_mean;
}

xt::xtensor<double, 1> MPPIORCAController::getLastLPInputStd() {
    return debug_last_lp_input_std;
}

xt::xtensor<double, 1> MPPIORCAController::getLastLPOutputMean() {
    return debug_last_lp_output_mean;
}

xt::xtensor<double, 1> MPPIORCAController::getLastLPOutputStd() {
    return debug_last_lp_output_std;
}

bool MPPIORCAController::getLastLPFeasible() { return debug_last_lp_feasible; }

xt::xtensor<double, 2> MPPIORCAController::getLPInputMeansTrace() {
    return flatTraceToTensor2D(debug_lp_input_means_trace_flat,
                               dyn_model->controlDim());
}

xt::xtensor<double, 2> MPPIORCAController::getLPInputStdsTrace() {
    return flatTraceToTensor2D(debug_lp_input_stds_trace_flat,
                               dyn_model->controlDim());
}

xt::xtensor<double, 2> MPPIORCAController::getLPOutputMeansTrace() {
    return flatTraceToTensor2D(debug_lp_output_means_trace_flat,
                               dyn_model->controlDim());
}

xt::xtensor<double, 2> MPPIORCAController::getLPOutputStdsTrace() {
    return flatTraceToTensor2D(debug_lp_output_stds_trace_flat,
                               dyn_model->controlDim());
}

xt::xtensor<bool, 1> MPPIORCAController::getLPFeasibleTrace() {
    return boolTraceToTensor1D(debug_lp_feasible_trace);
}

xt::xtensor<double, 1> MPPIORCAController::getCostsAfterRunning() {
    return debug_costs_after_running;
}

xt::xtensor<double, 1> MPPIORCAController::getCostsAfterTerminal() {
    return debug_costs_after_terminal;
}

xt::xtensor<double, 1> MPPIORCAController::getCostsAfterControl() {
    return debug_costs_after_control;
}

xt::xtensor<double, 1> MPPIORCAController::getCostsFinal() {
    return debug_costs_final;
}

xt::xtensor<double, 2> MPPIORCAController::getResultControlSequence() {
    return control_sequence;
}

xt::xtensor<double, 2> MPPIORCAController::getResultControlSequenceStd() {
    return control_sequence_std;
}

void MPPIORCAController::resetDebugLPTrace() {
    debug_lp_input_means_trace_flat.clear();
    debug_lp_input_stds_trace_flat.clear();
    debug_lp_output_means_trace_flat.clear();
    debug_lp_output_stds_trace_flat.clear();
    debug_lp_feasible_trace.clear();
}

void MPPIORCAController::appendDebugLPTrace(
    const xt::xtensor<double, 1> &input_mean,
    const xt::xtensor<double, 1> &input_std,
    const xt::xtensor<double, 1> &output_mean,
    const xt::xtensor<double, 1> &output_std, bool feasible) {

    debug_lp_input_means_trace_flat.insert(
        debug_lp_input_means_trace_flat.end(), input_mean.begin(),
        input_mean.end());
    debug_lp_input_stds_trace_flat.insert(debug_lp_input_stds_trace_flat.end(),
                                          input_std.begin(), input_std.end());
    debug_lp_output_means_trace_flat.insert(
        debug_lp_output_means_trace_flat.end(), output_mean.begin(),
        output_mean.end());
    debug_lp_output_stds_trace_flat.insert(
        debug_lp_output_stds_trace_flat.end(), output_std.begin(),
        output_std.end());
    debug_lp_feasible_trace.push_back(feasible ? 1U : 0U);
}
#endif

void MPPIORCAController::resetTrajectories() {
    generated_trajectories =
        xt::zeros<double>({batch_size, time_steps, dyn_model->stateDim()});
    traj_costs = xt::zeros<double>({batch_size});

#if MPPI_RL_ENABLE_DEBUG_TRACE
    debug_costs_after_running  = xt::zeros<double>({batch_size});
    debug_costs_after_terminal = xt::zeros<double>({batch_size});
    debug_costs_after_control  = xt::zeros<double>({batch_size});
    debug_costs_final          = xt::zeros<double>({batch_size});
    resetDebugLPTrace();
#endif
    excluded_traj       = xt::zeros<bool>({batch_size});
    excluded_traj_count = 0;

    control_sequence_std =
        xt::empty<double>({time_steps - 1, dyn_model->controlDim()});
    control_sequence_std =
        xt::broadcast(xt::diagonal(sample_std), control_sequence_std.shape());
}

void MPPIORCAController::updateSamplingParameters() {

    curr_linear_constraints = mppirl::computeLinearConstraintsForState(
        curr_initial_state, curr_initial_vel, curr_neighbors_states,
        curr_neighbors_vel, curr_neighbors_sizes, orca_params);

    bool feasible = false;
    xt::xtensor<double, 1> new_mean, new_std;
    auto prev_mean = xt::eval(xt::view(control_sequence, 0, xt::all()));
    auto prev_std  = xt::eval(xt::view(control_sequence_std, 0, xt::all()));

    std::tie(feasible, new_mean, new_std) = computeNewDistribution(
        agent_id, curr_initial_state, prev_mean, prev_std,
        curr_linear_constraints, control_limits, control_noise_std,
        noise_in_control, k_alpha, k_alpha2, use_chebyshev_mppi);

#if MPPI_RL_ENABLE_DEBUG_TRACE
    debug_last_linear_constraints = curr_linear_constraints;
    debug_last_lp_input_mean      = prev_mean;
    debug_last_lp_input_std       = prev_std;
    debug_last_lp_output_mean     = new_mean;
    debug_last_lp_output_std      = new_std;
    debug_last_lp_feasible        = feasible;
    appendDebugLPTrace(prev_mean, prev_std, new_mean, new_std, feasible);
#endif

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
    for (size_t i = 0; i < dyn_model->controlDim(); ++i) {
        auto new_control =
            xt::clip(xt::view(sampled_controls, xt::all(), xt::all(), i),
                     control_limits[{i, static_cast<size_t>(0)}],
                     control_limits[{i, static_cast<size_t>(1)}]);

        auto diff =
            xt::view(sampled_controls, xt::all(), xt::all(), i) - new_control;
        xt::view(samples, xt::all(), xt::all(), i) =
            xt::view(samples, xt::all(), xt::all(), i) - diff;
        xt::view(sampled_controls, xt::all(), xt::all(), i) = new_control;
    }
}

void MPPIORCAController::updateTrajectory() {
    for (size_t time_step = 0; time_step < time_steps - 1; ++time_step) {
        xt::view(generated_trajectories, xt::all(), time_step + 1) =
            xt::view(generated_trajectories, xt::all(), time_step) +
            dyn_model->shift_batch(
                xt::view(generated_trajectories, xt::all(), time_step), dt) +
            dyn_model->dynamic_batch(
                xt::view(generated_trajectories, xt::all(), time_step),
                xt::view(sampled_controls, xt::all(), time_step), dt);
    }
}

void MPPIORCAController::computeRunningCosts() {

    commonStateCost();

    if (use_ma_cost)
        multiAgentCost();

    jiggleCost();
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

void MPPIORCAController::commonStateCost() {

    constexpr double eps = 1e-12;

    auto goal_p  = xt::view(curr_goal_state, xt::range(0, 2));
    auto start_p = xt::view(curr_initial_state, xt::range(0, 2));

    auto g_vec_p   = goal_p - start_p;
    double g_len_p = xt::sqrt(
        xt::sum(xt::square(g_vec_p), xt::evaluation_strategy::immediate))();

    auto too_far     = g_len_p > lookahead_close_to_goal_dist;
    auto g_len_safe  = std::max(g_len_p, eps);
    auto g_norm_p    = g_vec_p / g_len_safe;
    auto lookahead_p = start_p + lookahead_distance * g_norm_p;
    xt::xtensor<double, 1> target_p;
    if (too_far) {
        target_p = lookahead_p;
    } else {
        target_p = goal_p;
    }

    int TRAJ_STEP = 3;
    auto pos_btp  = view(generated_trajectories, xt::all(),
                         xt::range(0, _, TRAJ_STEP), xt::range(0, 2));
    auto target_btp =
        xt::view(target_p, xt::newaxis(), xt::newaxis(), xt::all());
    auto diff_btp = target_btp - pos_btp;
    auto dists_bt = xt::sqrt(xt::sum(xt::square(diff_btp), {2}));
    traj_costs += dist_to_goal_weight * xt::sum(dists_bt, {1});
}

void MPPIORCAController::jiggleCost() {

    auto goal_pos    = xt::view(curr_goal_state, xt::range(0, 2));
    auto current_pos = xt::view(curr_initial_state, xt::range(0, 2));
    auto dist        = xt::linalg::norm(current_pos - goal_pos, 2);
    if (dist < jiggle_close_to_goal_dist) {
        return;
    }

    auto pos_xy_btp = xt::view(generated_trajectories, xt::all(), xt::all(),
                               xt::range(0, dyn_model->positionDim()));

    xt::xtensor<double, 3> vel_btp =
        xt::zeros<double>({batch_size, time_steps, dyn_model->positionDim()});
    xt::view(vel_btp, xt::all(), 0, xt::all()) =
        xt::view(curr_initial_vel, xt::all());

    xt::view(vel_btp, xt::all(), xt::range(1, time_steps), xt::all()) =
        xt::view(pos_xy_btp, xt::all(), xt::range(1, time_steps), xt::all()) -
        xt::view(pos_xy_btp, xt::all(), xt::range(0, time_steps - 1),
                 xt::all()) /
            dt;

    size_t steps_into_account = jiggle_cost_max_time + 1;

    auto curr_vels_btp = xt::view(
        vel_btp, xt::all(), xt::range(1, steps_into_account + 1), xt::all());
    auto prev_vels_btp = xt::view(vel_btp, xt::all(),
                                  xt::range(0, steps_into_account), xt::all());
    auto dot_bt        = xt::sum(curr_vels_btp * prev_vels_btp, {-1});

    auto curr_speed_bt = xt::sqrt(xt::sum(xt::square(curr_vels_btp), {-1}));
    auto prev_speed_bt = xt::sqrt(xt::sum(xt::square(prev_vels_btp), {-1}));

    auto diff_dir_bt = dot_bt < -1e-5;

    auto sign_bt = xt::where(diff_dir_bt, -1, 1);

    auto diff_bt       = prev_speed_bt - sign_bt * curr_speed_bt;
    auto neg_diff_bt   = xt::where(diff_bt < 0.0 & sign_bt > 0, 0, diff_bt);
    auto jiggle_cost_b = xt::sum(neg_diff_bt, 1);
    traj_costs += jiggle_weight * jiggle_cost_b;
}

void MPPIORCAController::computeTerminalCosts() { commonTerminalCost(); }

void MPPIORCAController::commonTerminalCost() {

    constexpr double eps = 1e-12;

    auto goal_xy  = xt::view(curr_goal_state, xt::range(0, 2));
    auto start_xy = xt::view(curr_initial_state, xt::range(0, 2));
    auto last_xy =
        xt::view(generated_trajectories, xt::all(), -1, xt::range(0, 2));
    auto gvec   = goal_xy - start_xy;
    double glen = xt::sqrt(xt::sum(xt::square(gvec)))();

    bool too_far = glen > lookahead_close_to_goal_dist;

    auto gden             = std::max(glen, eps);
    auto ghat             = gvec / gden;
    auto lookahead_target = start_xy + lookahead_distance * ghat;
    xt::xtensor<double, 1> target_xy;
    if (too_far) {
        target_xy = lookahead_target;
    } else {
        target_xy = goal_xy;
    }

    auto dists = xt::sqrt(xt::sum(xt::square(last_xy - target_xy), {1}));
    traj_costs += terminal_weight * dists;
}

void MPPIORCAController::updateControlSequence() {

    // if (included_traj.size() == 0) {
    if (excluded_traj_count == batch_size) {
        control_sequence =
            xt::empty<double>({time_steps - 1, dyn_model->controlDim()});
        xt::view(control_sequence, xt::all(), xt::all()) = initial_values;
        return;
    }

    traj_costs = xt::where(excluded_traj, std::numeric_limits<double>::max(),
                           traj_costs);

    // auto traj_costs_excl = xt::view(traj_costs, xt::keep(included_traj));

    auto beta = xt::amin(traj_costs, xt::evaluation_strategy::immediate);
    auto eta =
        xt::sum(xt::exp((-1. / mppi_lambda) * (traj_costs - beta)) + 1e-10);
    auto weights =
        xt::eval(xt::exp((-1. / mppi_lambda) * (traj_costs - beta)) / eta);

    // auto sampled_controls_excl = xt::view(
    //     sampled_controls, xt::keep(included_traj), xt::all(), xt::all());

    control_sequence =
        xt::sum(xt::view(weights, xt::all(), xt::newaxis(), xt::newaxis()) *
                    sampled_controls,
                {0}, xt::evaluation_strategy::immediate);
}

auto MPPIORCAController::getCurrentControl() -> xt::xtensor<double, 1> {
    return xt::view(control_sequence, 0);
}

void MPPIORCAController::setAlgParams(
    const std::shared_ptr<BaseAlgParams> &alg_params) {

    auto mppi_orca_params =
        std::dynamic_pointer_cast<MPPIORCAParams>(alg_params);
    batch_size     = mppi_orca_params->batch_size;
    time_steps     = mppi_orca_params->time_steps;
    sample_mean    = mppi_orca_params->sample_mean;
    sample_std     = xt::sqrt(mppi_orca_params->sample_cov);
    control_limits = mppi_orca_params->control_limits;
    initial_values = mppi_orca_params->initial_values;
    dt             = mppi_orca_params->dt;
    mppi_lambda    = mppi_orca_params->mppi_lambda;
    mppi_gamma     = mppi_orca_params->mppi_gamma;

    control_noise_std = mppi_orca_params->control_noise_std;

    rad_eps                = mppi_orca_params->rad_eps;
    use_ma_cost            = mppi_orca_params->use_ma_cost;
    ma_dist_weight         = mppi_orca_params->ma_dist_weight;
    ma_av_dist_weight      = mppi_orca_params->ma_av_dist_weight;
    ma_side_weight         = mppi_orca_params->ma_side_weight;
    ma_collision_value     = mppi_orca_params->ma_collision_value;
    ma_dist_threshold      = mppi_orca_params->ma_dist_threshold;
    ma_side_dist_threshold = mppi_orca_params->ma_side_dist_threshold;
    ma_close_to_goal_dist  = mppi_orca_params->ma_close_to_goal_dist;
    ma_close_to_goal_ts    = mppi_orca_params->ma_close_to_goal_ts;
    max_neighbors_num      = mppi_orca_params->max_neighbors_num;
    dist_to_goal_weight    = mppi_orca_params->dist_to_goal_weight;
    terminal_weight        = mppi_orca_params->terminal_weight;

    lookahead_distance = mppi_orca_params->lookahead_distance;
    lookahead_close_to_goal_dist =
        mppi_orca_params->lookahead_close_to_goal_dist;

    orca_params.time_boundary = mppi_orca_params->orca_time_boundary;
    orca_params.responsibility_factor =
        mppi_orca_params->orca_responsibility_factor;
    orca_params.opt_zero_vel   = mppi_orca_params->orca_opt_zero_vel;
    orca_params.ignore_radius  = mppi_orca_params->orca_ignore_radius;
    orca_params.agent_size     = agent_size + rad_eps;
    orca_params.agents_max_num = max_neighbors_num;
    orca_params.time_step      = dt;
    k_alpha                    = mppi_orca_params->k_alpha;
    k_alpha2                   = mppi_orca_params->k_alpha2;
    use_chebyshev_mppi         = mppi_orca_params->use_chebyshev_mppi;
    exclude_trajectories       = mppi_orca_params->exclude_trajectories;
    noise_in_control           = mppi_orca_params->noise_in_control;

    jiggle_cost_max_time      = mppi_orca_params->jiggle_cost_max_time;
    jiggle_close_to_goal_dist = mppi_orca_params->jiggle_close_to_goal_dist;
    jiggle_weight             = mppi_orca_params->jiggle_weight;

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
        neighbors_num = 0;
        return;
    }

    const std::size_t pos_dim = dyn_model->positionDim();
    auto pos0     = xt::view(curr_neighbors_states, xt::range(0, neighbors_num),
                             xt::range(0, pos_dim)); // (N,P)
    auto vel      = xt::view(curr_neighbors_states, xt::range(0, neighbors_num),
                             xt::range(pos_dim, xt::placeholders::_)); // (N,P)
    auto t        = xt::arange<double>(static_cast<double>(time_steps)) * dt;
    auto pos0_ntp = xt::view(pos0, xt::all(), xt::newaxis(), xt::all());
    auto vel_ntp  = xt::view(vel, xt::all(), xt::newaxis(), xt::all());
    auto t_ntp    = xt::view(t, xt::newaxis(), xt::all(), xt::newaxis());
    xt::view(neighbors_traj, xt::range(0, neighbors_num), xt::all(),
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

    neighbors_num = (max_neighbors_num > neighbors_states.shape(0))
                        ? neighbors_states.shape(0)
                        : max_neighbors_num;
    curr_neighbors_states =
        xt::view(neighbors_states, xt::range(0, neighbors_num), xt::all());
    curr_neighbors_sizes =
        xt::view(neighbors_sizes, xt::range(0, neighbors_num));
    curr_neighbors_vel = xt::view(
        neighbors_states, xt::range(0, neighbors_num),
        xt::range(dyn_model->positionDim(), 2 * dyn_model->positionDim()));
}

void MPPIORCAController::multiAgentCost() {

    if (neighbors_num == 0)
        return;

    constexpr double eps = 1e-9;

    auto goal_xy =
        xt::view(curr_goal_state, xt::range(0, dyn_model->positionDim()));
    auto ego_now =
        xt::view(curr_initial_state, xt::range(0, dyn_model->positionDim()));

    auto goal_vec = ego_now - goal_xy;

    double goal_dist = xt::sqrt(xt::sum(xt::square(goal_vec)))[0];
    size_t TRAJ_STEP = 3;

    size_t t_max = time_steps - 1;
    if (goal_dist < ma_close_to_goal_dist) {
        t_max     = ma_close_to_goal_ts;
        TRAJ_STEP = 1;
    }

    auto ego_btp = xt::view(generated_trajectories, xt::all(),
                            xt::range(0, t_max + 1, TRAJ_STEP),
                            xt::range(0, dyn_model->positionDim()));
    auto nb_ntp  = xt::view(neighbors_traj, xt::range(0, neighbors_num),
                            xt::range(0, t_max + 1, TRAJ_STEP),
                            xt::range(0, dyn_model->positionDim()));
    auto diff_bntp =
        xt::view(nb_ntp, xt::newaxis(), xt::all(), xt::all(), xt::all()) -
        xt::view(ego_btp, xt::all(), xt::newaxis(), xt::all(), xt::all());
    auto dist_bnt = xt::sqrt(xt::sum(xt::square(diff_bntp), {3}));

    auto nb_sizes = xt::view(curr_neighbors_sizes, xt::all());
    auto thresh_n = nb_sizes + agent_size + 2.0 * rad_eps;

    auto collide_bnt =
        dist_bnt < xt::view(thresh_n, xt::newaxis(), xt::all(), xt::newaxis());
    auto collided_bt = xt::sum(collide_bnt, {1}) > 0;
    auto collided_b  = xt::sum(collided_bt, {1}) > 0;

    traj_costs =
        xt::where(collided_b, traj_costs + ma_collision_value, traj_costs);

    auto min_dist_bt      = xt::amin(dist_bnt, {1});
    auto min_dist_safe_bt = xt::maximum(min_dist_bt, eps);
    auto near_mask_bt     = (min_dist_bt <= ma_dist_threshold);

    // Min dist cost
    auto invdist_bt = 1.0 / min_dist_safe_bt;
    auto min_dist_cost_bt =
        xt::where(near_mask_bt, ma_dist_weight * invdist_bt, 0.0);
    auto min_dist_cost_b = xt::sum(min_dist_cost_bt, {1});
    traj_costs += min_dist_cost_b;

    // Av dist cost
    auto sum_dist_bt    = xt::sum(dist_bnt, {1});
    auto inv_av_dist_bt = neighbors_num / sum_dist_bt;
    auto av_dist_cost_bt =
        xt::where(near_mask_bt, ma_av_dist_weight * inv_av_dist_bt, 0.0);
    auto av_dist_cost_b = xt::sum(av_dist_cost_bt, {1});
    traj_costs += av_dist_cost_b;

    if (ma_side_weight == 0.0)
        return;

    // Side cost
    auto curr_dists_n = xt::view(dist_bnt, 0, xt::all(), 0);
    auto curr_dists_bnt =
        xt::view(curr_dists_n, xt::newaxis(), xt::all(), xt::newaxis());
    auto near_mask_bnt = (curr_dists_bnt <= ma_side_dist_threshold);

    auto goal_vec_norm = goal_vec / goal_dist;
    auto cross_bnt = xt::view(diff_bntp, xt::all(), xt::all(), xt::all(), 0) *
                         xt::view(goal_vec_norm, xt::newaxis(), xt::newaxis(),
                                  xt::newaxis(), 1) -
                     xt::view(diff_bntp, xt::all(), xt::all(), xt::all(), 1) *
                         xt::view(goal_vec_norm, xt::newaxis(), xt::newaxis(),
                                  xt::newaxis(), 0);

    double cross_eps   = 1e-5;
    auto side_bnt      = cross_bnt < cross_eps;
    auto side_cost_bnt = xt::where(near_mask_bnt & side_bnt, 1, 0);

    auto side_cost_bt = xt::sum(side_cost_bnt, {1});
    xt::xtensor<double, 1> side_cost_b =
        ma_side_weight * xt::sum(side_cost_bt, {1});
    traj_costs += side_cost_b;
}

void MPPIORCAController::computeMainTrajectory() {
    main_trajectory = xt::zeros<double>({time_steps, dyn_model->stateDim()});
    xt::view(main_trajectory, 0) =
        xt::view(curr_initial_state, xt::range(0, 3));
    for (size_t t = 0; t < time_steps - 1; ++t) {

        xt::view(main_trajectory, t + 1) =
            xt::view(main_trajectory, t) +
            dyn_model->shift(xt::view(main_trajectory, t), dt) +
            dyn_model->dynamic(xt::view(main_trajectory, t),
                               xt::view(control_sequence, t), dt);
    }
}

void MPPIORCAController::excludeUnsafeTrajectories() {
    if (not exclude_trajectories)
        return;

    double curr_x, curr_y, curr_theta, next_x, next_y;
    curr_x     = curr_initial_state(0);
    curr_y     = curr_initial_state(1);
    curr_theta = curr_initial_state(2);

    excluded_traj_count = 0;
    for (size_t batch = 0; batch < batch_size; ++batch) {

        next_x = generated_trajectories[{batch, static_cast<size_t>(1),
                                         static_cast<size_t>(0)}];
        next_y = generated_trajectories[{batch, static_cast<size_t>(1),
                                         static_cast<size_t>(1)}];

        next_x = (next_x - curr_x) / dt;
        next_y = (next_y - curr_y) / dt;
        for (size_t line_id = 0; line_id < curr_linear_constraints.shape(0);
             ++line_id) {

            xt::xtensor<double, 1> line =
                xt::view(curr_linear_constraints, line_id, xt::all());
            double a = line[0];
            double b = line[1];
            double c = line[2];

            if (noise_in_control) {
                double coef = (a * cos(curr_theta) + b * sin(curr_theta));
                c = c - k_alpha2 * std::abs(coef * control_noise_std[0]);
            }

            if ((a * next_x + b * next_y + c) > 1e-3) {
                excluded_traj_count += 1;
                excluded_traj[batch] = true;
                break;
            }
        }
    }
}

} // namespace mppirl
