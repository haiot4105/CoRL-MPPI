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
#include <xtensor/xnoalias.hpp>

xt::xtensor<float, 1> mppirl::NPRemainder(const xt::xtensor<float, 1> &a,
                                           const float &n) {
    return a - n * xt::floor(a / n);
}

float mppirl::NPRemainder(const float &a, const float &n) {
    return a - n * std::floor(a / n);
}

xt::xtensor<size_t, 1> stable_argsort(const xt::xtensor<float, 1> &arr) {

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

void
mppirl::getObservation(const xt::xtensor<double, 1> &curr_state,
                       const xt::xtensor<double, 2> &neighbors_states,
                       const xt::xtensor<double, 1> &neighbors_sizes,
                       const xt::xtensor<double, 1> &goal_state,
                       const int &max_obs, const double &window,
                       const double &scale, xt::xtensor<float, 1> &out_obs) {

    int agents_num = neighbors_states.shape(0);
    xt::xtensor<float, 1> agent_pos =
        xt::view(curr_state, xt::range(0, 2)) * scale;
    xt::xtensor<float, 1> goal_pos =
        xt::view(goal_state, xt::range(0, 2)) * scale;

    xt::xtensor<float, 2> ego_agent_pos =
        xt::view(neighbors_states, xt::all(), xt::range(0, 2)) * scale -
        agent_pos;
    xt::xtensor<float, 1> dists =
        xt::round(xt::norm_l2(ego_agent_pos, {1}) * 1e10) * 1e-10;

    int pad_agents = std::max(0, max_obs - agents_num);
    if (pad_agents > 0) {
        xt::xtensor<float, 1> far_dists =
            xt::ones<float>({pad_agents}) * window * 10.0;
        dists          = xt::concatenate(xt::xtuple(dists, far_dists), 0);
        auto zeros_pos = xt::zeros<float>({pad_agents, 2});
        ego_agent_pos =
            xt::concatenate(xt::xtuple(ego_agent_pos, zeros_pos), 0);
    }
    float agent_angle = curr_state[2];
    auto sorted_ids    = stable_argsort(dists);

    auto nearest_ids = xt::view(sorted_ids, xt::range(0, max_obs));

    xt::xtensor<float, 1> nearest_dists = xt::index_view(dists, nearest_ids);
    xt::xtensor<float, 2> nearest_ego_agent_pos =
        xt::view(ego_agent_pos, xt::keep(nearest_ids), xt::all());

    xt::xtensor<float, 1> nearest_angles =
        xt::atan2(xt::col(nearest_ego_agent_pos, 1),
                  xt::col(nearest_ego_agent_pos, 0)) -
        agent_angle;

    nearest_angles = NPRemainder(nearest_angles + M_PI, 2 * M_PI) - M_PI;

    auto cond =
        (nearest_dists < window) && (xt::abs(nearest_dists - window) > 1e-10);

    xt::xtensor<float, 1> norm_nearest_angles = xt::where(cond, nearest_angles / M_PI, 1.0);
    xt::xtensor<float, 1> norm_nearest_dists  = xt::where(cond, nearest_dists / window, 1.0);

    xt::xtensor<float, 2> norm_dists_col =
        xt::reshape_view(norm_nearest_dists, {max_obs, 1});

    xt::xtensor<float, 2> norm_angles_col =
        xt::reshape_view(norm_nearest_angles, {max_obs, 1});

    xt::xtensor<float, 2> obs_stack =
        xt::concatenate(xt::xtuple(norm_dists_col, norm_angles_col), 1);

    xt::xtensor<float, 1> obs_flat =
        xt::reshape_view(obs_stack, {2 * max_obs});
    auto ego_goal         = goal_pos - agent_pos;
    float goal_dist      = xt::linalg::norm(ego_goal);
    float goal_dist_norm = (goal_dist < window) ? goal_dist / window : 1.0;

    float angle_to_goal = std::atan2(ego_goal[1], ego_goal[0]);
    angle_to_goal =
        NPRemainder(angle_to_goal - agent_angle + M_PI, 2 * M_PI) - M_PI;
    float norm_angle_to_goal = angle_to_goal / M_PI;

    out_obs.fill(0.0f);
    out_obs(0) = static_cast<float>(goal_dist_norm);
    out_obs(1) = static_cast<float>(norm_angle_to_goal);

    const int count = 2 * std::min(agents_num, max_obs);

    auto dst = xt::view(out_obs, xt::range(2, 2 + count));
    xt::noalias(dst) = xt::view(obs_flat, xt::range(0, count));


}

void mppirl::getObservationEnc(const xt::xtensor<double, 1> &curr_state,
                       const xt::xtensor<double, 2> &neighbors_states,
                       const xt::xtensor<double, 1> &neighbors_sizes,
                       const xt::xtensor<double, 1> &goal_state,
                       const int64_t &max_obs, const double &window,
                       const double &scale, xt::xtensor<float, 1> &out_ego,
                       xt::xtensor<float, 2> &out_neighbors,
                       xt::xtensor<float, 1> &out_neighbor_mask) {

    int64_t agents_num = neighbors_states.shape(0);

    xt::xtensor<float, 1> agent_pos =
        xt::view(curr_state, xt::range(0, 2)) * scale;
    xt::xtensor<float, 1> goal_pos =
        xt::view(goal_state, xt::range(0, 2)) * scale;

    xt::xtensor<float, 2> ego_agent_pos =
        xt::view(neighbors_states, xt::all(), xt::range(0, 2)) * scale -
        agent_pos;
    xt::xtensor<float, 1> dists =
        xt::round(xt::norm_l2(ego_agent_pos, {1}) * 1e10) * 1e-10;

    int64_t pad_agents =
        std::max(static_cast<int64_t>(0), max_obs - agents_num);

    xt::xtensor<float, 2> ego_agent_pos_all;
    xt::xtensor<float, 1> dists_all;

    if (pad_agents > 0) {
        xt::xtensor<float, 1> far_dists =
            xt::ones<float>({pad_agents}) * window * 10.0;
        dists_all = xt::concatenate(xt::xtuple(dists, far_dists), 0);
        auto zeros_pos =
            xt::zeros<float>({pad_agents, static_cast<int64_t>(2)});
        ego_agent_pos_all =
            xt::concatenate(xt::xtuple(ego_agent_pos, zeros_pos), 0);
    } else {
        dists_all         = dists;
        ego_agent_pos_all = ego_agent_pos;
    }

    float agent_angle = curr_state[2];

    auto sorted_ids  = stable_argsort(dists_all);
    auto nearest_ids = xt::view(sorted_ids, xt::range(0, max_obs));
    xt::xtensor<float, 1> nearest_dists =
        xt::index_view(dists_all, nearest_ids);
    xt::xtensor<float, 2> nearest_ego_agent_pos =
        xt::view(ego_agent_pos_all, xt::keep(nearest_ids), xt::all());

    xt::xtensor<float, 1> nearest_angles =
        xt::atan2(xt::col(nearest_ego_agent_pos, 1),
                  xt::col(nearest_ego_agent_pos, 0)) -
        agent_angle;

    nearest_angles = NPRemainder(nearest_angles + M_PI, 2 * M_PI) - M_PI;

    auto cond =
        (nearest_dists < window) && (xt::abs(nearest_dists - window) > 1e-10);

    xt::xtensor<float, 1> norm_nearest_angles =
        xt::where(cond, nearest_angles / M_PI, 1.0);
    xt::xtensor<float, 1> norm_nearest_dists =
        xt::where(cond, nearest_dists / window, 1.0);


    auto ego_goal         = goal_pos - agent_pos;
    float goal_dist      = xt::linalg::norm(ego_goal);
    float goal_dist_norm = (goal_dist < window) ? goal_dist / window : 1.0;

    float angle_to_goal = std::atan2(ego_goal[1], ego_goal[0]);
    angle_to_goal =
        NPRemainder(angle_to_goal - agent_angle + M_PI, 2 * M_PI) - M_PI;
    float norm_angle_to_goal = angle_to_goal / M_PI;

    out_ego(0) = goal_dist_norm;
    out_ego(1) = norm_angle_to_goal;

    auto out_dists  = xt::col(out_neighbors, 0);
    auto out_angles = xt::col(out_neighbors, 1);

    xt::noalias(out_dists)  = norm_nearest_dists;
    xt::noalias(out_angles) = norm_nearest_angles;

    xt::noalias(out_neighbor_mask) =
        xt::where(norm_nearest_dists < 1.0f, 1.0f, 0.0f);


}

std::string mppirl::d2s(double x) {
    std::ostringstream os;
    os << std::setprecision(std::numeric_limits<double>::max_digits10) << x;
    return os.str();
}
