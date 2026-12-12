#ifndef MPPI_RL_CPP_LINEAR_CONSTRAINTS_HPP
#define MPPI_RL_CPP_LINEAR_CONSTRAINTS_HPP

#include "orca_lines.hpp"
#include <xtensor/xtensor.hpp>

namespace mppirl {

xt::xtensor<double, 2> computeLinearConstraintsForState(
    const xt::xtensor<double, 1> &state, const xt::xtensor<double, 1> &vel,
    const xt::xtensor<double, 2> &input_neighbors_states,
    const xt::xtensor<double, 2> &input_neighbors_vel,
    const xt::xtensor<double, 1> &input_neighbors_sizes,
    const ORCAParams &params);

std::tuple<xt::xtensor<double, 1>, xt::xtensor<double, 1>>
translateConstraintsToControlSpace(
    const xt::xtensor<double, 1> &state,
    const xt::xtensor<double, 2> &linear_constraints,
    const xt::xtensor<double, 1> &control_noise_std, bool control_noise_accounting,
    double control_noise_k_alpha);

std::tuple<bool, const xt::xtensor<double, 1>, const xt::xtensor<double, 1>>
computeNewDistribution(int agent_id, const xt::xtensor<double, 1> &state,
                       const xt::xtensor<double, 1> &mean,
                       const xt::xtensor<double, 1> &std,
                       const xt::xtensor<double, 2> &linear_constraints,
                       const xt::xtensor<double, 2> &control_limits,
                       const xt::xtensor<double, 1> &control_noise_std,
                       bool control_noise_accounting, double smpl_adj_k_alpha, double control_noise_k_alpha,
                       bool smpl_adj_use_chebyshev,
                       double smpl_adj_std_distance_weight,
                       double smpl_adj_limits_multiplier);

} // namespace mppirl
#endif // MPPI_RL_CPP_LINEAR_CONSTRAINTS_HPP
