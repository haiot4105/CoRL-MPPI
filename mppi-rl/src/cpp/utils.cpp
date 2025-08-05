#include "utils.hpp"

#include <cmath>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <limits>
#include <memory>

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

xt::xtensor<double, 1>
mppirl::getObservation(const xt::xtensor<double, 1> &curr_state,
					   const xt::xtensor<double, 2> &neighbors_states,
					   const xt::xtensor<double, 1> &neighbors_sizes,
					   const xt::xtensor<double, 1> &goal_state,
					   const int &max_obs, const double &window,
					   const double &scale) {

	xt::xtensor<double, 1> agent_pos =
		xt::view(curr_state, xt::range(0, 2)) * scale;
	xt::xtensor<double, 1> goal_pos =
		xt::view(goal_state, xt::range(0, 2)) * scale;

	xt::xtensor<double, 2> ego_agent_pos =
		xt::view(neighbors_states, xt::all(), xt::range(0, 2)) * scale -
		agent_pos;
	xt::xtensor<double, 1> dists = xt::norm_l2(ego_agent_pos, {1});

	// for (auto &d : dists) {
	// 	d = std::round(d * 1e6) / 1e6;
	// }

	double agent_angle = curr_state[2];
	// auto sorted_ids = xt::argsort(dists);

	auto sorted_ids = stable_argsort(dists);
	auto nearest_ids = xt::view(sorted_ids, xt::range(0, max_obs));

	xt::xtensor<double, 1> nearest_dists = xt::index_view(dists, nearest_ids);
	xt::xtensor<double, 2> nearest_ego_agent_pos =
		xt::view(ego_agent_pos, xt::keep(nearest_ids), xt::all());


	xt::xtensor<double, 1> nearest_angles =
		xt::atan2(xt::col(nearest_ego_agent_pos, 1),
				  xt::col(nearest_ego_agent_pos, 0)) -
		agent_angle;

	nearest_angles = NPRemainder(nearest_angles + M_PI, 2 * M_PI) - M_PI;

	auto cond = nearest_dists < window;

	nearest_angles = xt::where(cond, nearest_angles / M_PI, 1.0);
	nearest_dists = xt::where(cond, nearest_dists / window, 1.0);

	xt::xtensor<double, 2> norm_dists_col =
		xt::reshape_view(nearest_dists, {max_obs, 1});
	xt::xtensor<double, 2> norm_angles_col =
		xt::reshape_view(nearest_angles, {max_obs, 1});

	xt::xtensor<double, 2> obs_stack =
		xt::concatenate(xt::xtuple(norm_dists_col, norm_angles_col), 1);

	xt::xtensor<double, 1> obs_flat =
		xt::reshape_view(obs_stack, {2 * max_obs});

	auto ego_goal = goal_pos - agent_pos;
	double goal_dist = xt::linalg::norm(ego_goal);
	double goal_dist_norm = (goal_dist < window) ? goal_dist / window : 1.0;

	double angle_to_goal = std::atan2(ego_goal[1], ego_goal[0]);
	angle_to_goal =
		NPRemainder(angle_to_goal - agent_angle + M_PI, 2 * M_PI) - M_PI;
	double norm_angle_to_goal = angle_to_goal / M_PI;

	xt::xtensor<double, 1> final_obs = xt::concatenate(
		xt::xtuple(xt::xtensor<double, 1>({goal_dist_norm}),
				   xt::xtensor<double, 1>({norm_angle_to_goal}), obs_flat));
	return final_obs;
}
