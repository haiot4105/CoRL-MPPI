#include "orca_lines.hpp"
#include "utils.hpp"

#include <ctime>
#include <iostream>
#include <limits>
#include <xtensor-blas/xlinalg.hpp>
#include <xtensor/xarray.hpp>
#include <xtensor/xfixed.hpp>
#include <xtensor/xio.hpp>
#include <xtensor/xrandom.hpp>
#include <xtensor/xview.hpp>

std::vector<mppirl::ORCALine> mppirl::computeORCALines(
	const ORCAParams &params, const xt::xtensor<double, 1> &agent_state,
	const xt::xtensor<double, 1> &agent_vel,
	const xt::xtensor<double, 2> &neighbors_states,
	const xt::xtensor<double, 2> &neighbors_vel,
	const xt::xtensor<double, 1> &neighbors_sizes, const double &offset = 0) {

	std::vector<ORCALine> lines;
	ORCALine curr_line;
	double inv_time_boundary = 1 / params.time_boundary;
	xt::xtensor<double, 1> u, w, nw;
	double w_length;
	size_t neighbors_num = (params.agents_max_num < neighbors_states.shape(0))
							   ? params.agents_max_num
							   : neighbors_states.shape(0);

	bool optimize_zero_velocities = params.opt_zero_vel;
	xt::xtensor<double, 1> agent_pos = xt::view(agent_state, xt::range(0, 2));
	xt::xtensor<double, 1> neighbor_pos = xt::zeros<double>({2});
	xt::xtensor<double, 1> neighbor_vel = xt::zeros<double>({2});
	xt::xtensor<double, 1> rel_position, rel_velocity;
	double radius_sum, radius_sum_sq, curr_dist, curr_dist_sq;

	for (size_t neighbor = 0; neighbor < neighbors_num; ++neighbor) {
		neighbor_pos = xt::view(neighbors_states, neighbor, xt::range(0, 2));
		neighbor_vel = xt::view(neighbors_vel, neighbor, xt::all());

		rel_position = neighbor_pos - agent_pos; // (P_b - P_a)
		curr_dist = xt::linalg::norm(rel_position, 2);

		if (curr_dist > params.ignore_radius) {
			continue;
		}

		if (optimize_zero_velocities)
			rel_velocity = xt::zeros<double>({2}); // (0, 0)
		else
			rel_velocity = (agent_vel - neighbor_vel); // (V_a - V_b)

		radius_sum =
			params.agent_size + neighbors_sizes[neighbor]; // (R_a + R_b)
		radius_sum_sq = radius_sum * radius_sum;

		curr_dist_sq = curr_dist * curr_dist;

		if (curr_dist >= radius_sum) {
			w = rel_velocity - (rel_position * inv_time_boundary);

			w_length = xt::linalg::norm(w, 2);

			double sq_w_length = w_length * w_length;
			double w_proj = xt::linalg::dot(w, rel_position)[0];

			if (w_proj < 0.0f and
				(w_proj * w_proj) > sq_w_length * radius_sum_sq) {
				nw = w / w_length;
				curr_line.dir[0] = nw[1];
				curr_line.dir[1] = -nw[0];
				u = nw * ((radius_sum * inv_time_boundary) - w_length);
			} else {
				double leg = std::sqrt(curr_dist_sq - radius_sum_sq);
				if (determinant2D(rel_position, w) > 0.0f) {
					curr_line.dir[0] =
						rel_position[0] * leg - rel_position[1] * radius_sum;
					curr_line.dir[1] =
						rel_position[0] * radius_sum + rel_position[1] * leg;
					curr_line.dir /= curr_dist_sq;
				} else {
					curr_line.dir[0] =
						rel_position[0] * leg + rel_position[1] * radius_sum;
					curr_line.dir[1] =
						-rel_position[0] * radius_sum + rel_position[1] * leg;
					curr_line.dir *= -1;
					curr_line.dir /= curr_dist_sq;
				}
				double rv_proj =
					xt::linalg::dot(rel_velocity, curr_line.dir)[0];
				u = curr_line.dir * rv_proj - rel_velocity;
			}
		} else {
			double inv_time_step = 1.0f / params.time_step;
			w = rel_velocity - (rel_position * inv_time_step);
			w_length = xt::linalg::norm(w, 2);
			nw = w / w_length;
			curr_line.dir[0] = nw[1];
			curr_line.dir[1] = -nw[0];
			u = nw * ((radius_sum * inv_time_step) - w_length);
		}

		auto u_norm = u / xt::linalg::norm(u);

		u = u + u_norm * offset;

		if (optimize_zero_velocities)
			curr_line.point_lies_on = u * params.responsibility_factor;
		else
			curr_line.point_lies_on =
				agent_vel + (u * params.responsibility_factor);

		lines.push_back(curr_line);
	}
	return lines;
}

