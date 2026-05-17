#include "utils.hpp"
#include "xtensor/xbuilder.hpp"
#include "xtensor/xslice.hpp"
#include "xtensor/xtensor_forward.hpp"

#include <cmath>
#include <cstddef>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <limits>
#include <memory>

#include <string>
#include <xtensor-blas/xlinalg.hpp>
#include <xtensor/xadapt.hpp>
#include <xtensor/xarray.hpp>
#include <xtensor/xfixed.hpp>
#include <xtensor/xio.hpp>
#include <xtensor/xmath.hpp>
#include <xtensor/xnorm.hpp>
#include <xtensor/xrandom.hpp>
#include <xtensor/xsort.hpp>
#include <xtensor/xview.hpp>

xt::xtensor<double, 1> mppirl::NPRemainder(const xt::xtensor<double, 1> &a,
                                           const double &n) {
    return a - n * xt::floor(a / n);
}

double mppirl::NPRemainder(const double &a, const double &n) {
    return a - n * std::floor(a / n);
}

xt::xtensor<size_t, 1> stable_argsort(const xt::xtensor<double, 1> &arr) {

    std::vector<size_t> indices(arr.shape()[0]);
    std::iota(indices.begin(), indices.end(), 0);

    std::stable_sort(
        indices.begin(), indices.end(),
        [&arr](size_t i1, size_t i2) { return arr[i1] < arr[i2]; });
    return xt::adapt(indices);
}

double mppirl::pointToLineSegmentDistance(const xt::xtensor<double, 1> &line_p1,
                                          const xt::xtensor<double, 1> &line_p2,
                                          const xt::xtensor<double, 1> &point) {
    if (xt::allclose(line_p1, point) or xt::allclose(line_p2, point))
        return 0.0;

    auto v = line_p2 - line_p1;
    auto w = point - line_p1;
    double c1, c2;

    c1 = xt::linalg::dot(w, v)[0];

    if (c1 <= 0.0)
        return xt::linalg::norm(w, 2);
    c2 = xt::linalg::dot(v, v)[0];
    if (c2 <= c1)
        return xt::linalg::norm(point - line_p2, 2);

    double b = c1 / c2;
    auto pb  = line_p1 + v * b;
    return xt::linalg::norm(point - pb, 2);
}

double mppirl::determinant2D(const xt::xtensor<double, 1> &ab,
                             const xt::xtensor<double, 1> &cd) {
    return ab[0] * cd[1] - ab[1] * cd[0];
}

std::tuple<bool, double, double>
mppirl::lineIntersection(const xt::xtensor<double, 1> &line1,
                         const xt::xtensor<double, 1> &line2) {
    double a1 = line1[0], b1 = line1[1], c1 = line1[2];

    double a2 = line2[0], b2 = line2[1], c2 = line2[2];
    double determinant = a1 * b2 - a2 * b1;

    if (std::abs(determinant) <= 1e-10)
        return {false, 0, 0};
    else {
        double x = (b2 * -c1 - b1 * -c2) / determinant;
        double y = (a1 * -c2 - a2 * -c1) / determinant;
        return {true, x, y};
    }
}

xt::xtensor<double, 1>
mppirl::getObservation(const xt::xtensor<double, 1> &curr_state,
                       const xt::xtensor<double, 2> &neighbors_states,
                       const xt::xtensor<double, 1> &neighbors_sizes,
                       const xt::xtensor<double, 1> &goal_state,
                       const int &max_obs, const double &window,
                       const double &scale) {

    int agents_num = neighbors_states.shape(0);
    xt::xtensor<double, 1> agent_pos =
        xt::view(curr_state, xt::range(0, 2)) * scale;
    xt::xtensor<double, 1> goal_pos =
        xt::view(goal_state, xt::range(0, 2)) * scale;

    xt::xtensor<double, 2> ego_agent_pos =
        xt::view(neighbors_states, xt::all(), xt::range(0, 2)) * scale -
        agent_pos;
    xt::xtensor<double, 1> dists =
        xt::round(xt::norm_l2(ego_agent_pos, {1}) * 1e10) * 1e-10;

    int pad_agents = std::max(0, max_obs - agents_num);
    if (pad_agents > 0) {
            xt::xtensor<double, 1> far_dists =
                xt::ones<double>({pad_agents}) * window * 10.0;
            dists = xt::concatenate(xt::xtuple(dists, far_dists), 0);
            auto zeros_pos =
                xt::zeros<double>({pad_agents, 2});
            ego_agent_pos =
                xt::concatenate(xt::xtuple(ego_agent_pos, zeros_pos), 0);
    }
    double agent_angle = curr_state[2];
    auto sorted_ids    = stable_argsort(dists);

    auto nearest_ids = xt::view(sorted_ids, xt::range(0, max_obs));

    xt::xtensor<double, 1> nearest_dists = xt::index_view(dists, nearest_ids);
    xt::xtensor<double, 2> nearest_ego_agent_pos =
        xt::view(ego_agent_pos, xt::keep(nearest_ids), xt::all());

    xt::xtensor<double, 1> nearest_angles =
        xt::atan2(xt::col(nearest_ego_agent_pos, 1),
                  xt::col(nearest_ego_agent_pos, 0)) -
        agent_angle;

    nearest_angles = NPRemainder(nearest_angles + M_PI, 2 * M_PI) - M_PI;

    auto cond =
        (nearest_dists < window) & (xt::abs(nearest_dists - window) > 1e-10);

    auto norm_nearest_angles = xt::where(cond, nearest_angles / M_PI, 1.0);
    auto norm_nearest_dists  = xt::where(cond, nearest_dists / window, 1.0);

    xt::xtensor<double, 2> norm_dists_col =
        xt::reshape_view(norm_nearest_dists, {max_obs, 1});

    xt::xtensor<double, 2> norm_angles_col =
        xt::reshape_view(norm_nearest_angles, {max_obs, 1});

    xt::xtensor<double, 2> obs_stack =
        xt::concatenate(xt::xtuple(norm_dists_col, norm_angles_col), 1);

    xt::xtensor<double, 1> obs_flat =
        xt::reshape_view(obs_stack, {2 * max_obs});
    auto ego_goal         = goal_pos - agent_pos;
    double goal_dist      = xt::linalg::norm(ego_goal);
    double goal_dist_norm = (goal_dist < window) ? goal_dist / window : 1.0;

    double angle_to_goal = std::atan2(ego_goal[1], ego_goal[0]);
    angle_to_goal =
        NPRemainder(angle_to_goal - agent_angle + M_PI, 2 * M_PI) - M_PI;
    double norm_angle_to_goal = angle_to_goal / M_PI;

    xt::xtensor<double, 1> final_obs;

    if (agents_num >= max_obs) {
        final_obs = xt::concatenate(
            xt::xtuple(xt::xtensor<double, 1>({goal_dist_norm}),
                       xt::xtensor<double, 1>({norm_angle_to_goal}), obs_flat));
    } else {
        final_obs    = xt::zeros<double>({2 + 2 * max_obs});
        final_obs[0] = goal_dist_norm;
        final_obs[1] = norm_angle_to_goal;
        xt::view(final_obs, xt::range(2, 2 + 2 * agents_num)) =
            xt::view(obs_flat, xt::range(0, 2 * agents_num));
    }

    return final_obs;
}

auto mppirl::getObservationEnc(const xt::xtensor<double, 1> &curr_state,
                               const xt::xtensor<double, 2> &neighbors_states,
                               const xt::xtensor<double, 1> &neighbors_sizes,
                               const xt::xtensor<double, 1> &goal_state,
                               const int64_t &max_obs, const double &window,
                               const double &scale)
    -> std::tuple<xt::xtensor<double, 1>, xt::xtensor<double, 2>,
                  xt::xtensor<double, 1>> {

    int64_t agents_num = neighbors_states.shape(0);

    xt::xtensor<double, 1> agent_pos =
        xt::view(curr_state, xt::range(0, 2)) * scale;
    xt::xtensor<double, 1> goal_pos =
        xt::view(goal_state, xt::range(0, 2)) * scale;

    xt::xtensor<double, 2> ego_agent_pos =
        xt::view(neighbors_states, xt::all(), xt::range(0, 2)) * scale -
        agent_pos;
    xt::xtensor<double, 1> dists =
        xt::round(xt::norm_l2(ego_agent_pos, {1}) * 1e10) * 1e-10;

    int64_t pad_agents =
        std::max(static_cast<int64_t>(0), max_obs - agents_num);

    xt::xtensor<double, 2> ego_agent_pos_all;
    xt::xtensor<double, 1> dists_all;

    if (pad_agents > 0) {
        xt::xtensor<double, 1> far_dists =
            xt::ones<double>({pad_agents}) * window * 10.0;
        dists_all = xt::concatenate(xt::xtuple(dists, far_dists), 0);
        auto zeros_pos =
            xt::zeros<double>({pad_agents, static_cast<int64_t>(2)});
        ego_agent_pos_all =
            xt::concatenate(xt::xtuple(ego_agent_pos, zeros_pos), 0);
    } else {
        dists_all         = dists;
        ego_agent_pos_all = ego_agent_pos;
    }

    double agent_angle = curr_state[2];

    auto sorted_ids  = stable_argsort(dists_all);
    auto nearest_ids = xt::view(sorted_ids, xt::range(0, max_obs));
    xt::xtensor<double, 1> nearest_dists =
        xt::index_view(dists_all, nearest_ids);
    xt::xtensor<double, 2> nearest_ego_agent_pos =
        xt::view(ego_agent_pos_all, xt::keep(nearest_ids), xt::all());

    xt::xtensor<double, 1> nearest_angles =
        xt::atan2(xt::col(nearest_ego_agent_pos, 1),
                  xt::col(nearest_ego_agent_pos, 0)) -
        agent_angle;

    nearest_angles = NPRemainder(nearest_angles + M_PI, 2 * M_PI) - M_PI;

    auto cond =
        (nearest_dists < window) & (xt::abs(nearest_dists - window) > 1e-10);

    xt::xtensor<double, 1> norm_nearest_angles = xt::where(cond, nearest_angles / M_PI, 1.0);
    xt::xtensor<double, 1> norm_nearest_dists  = xt::where(cond, nearest_dists / window, 1.0);


    xt::xtensor<double, 2> neighbors = xt::zeros<double>({static_cast<size_t>(max_obs), static_cast<size_t>(2)});

    xt::view(neighbors, xt::all(), 0) = xt::view(norm_nearest_dists, xt::all());
    xt::view(neighbors, xt::all(), 1) = xt::view(norm_nearest_angles, xt::all());



    auto ego_goal         = goal_pos - agent_pos;
    double goal_dist      = xt::linalg::norm(ego_goal);
    double goal_dist_norm = (goal_dist < window) ? goal_dist / window : 1.0;

    double angle_to_goal = std::atan2(ego_goal[1], ego_goal[0]);
    angle_to_goal =
        NPRemainder(angle_to_goal - agent_angle + M_PI, 2 * M_PI) - M_PI;
    double norm_angle_to_goal = angle_to_goal / M_PI;

    xt::xtensor<double, 1> ego =
        xt::xtensor<double, 1>({goal_dist_norm, norm_angle_to_goal});
    xt::xtensor<double, 1> neighbor_mask = (norm_nearest_dists < 1.0);
    // xt::xtensor<double, 1> neighbor_mask = xt::zeros<double>({max_obs});

    return {ego, neighbors, neighbor_mask};
}

std::string mppirl::d2s(double x) {
    std::ostringstream os;
    os << std::setprecision(std::numeric_limits<double>::max_digits10) << x;
    return os.str();
}
