#ifndef MPPI_RL_CPP_ORCA_LINES_HPP
#define MPPI_RL_CPP_ORCA_LINES_HPP

#include <xtensor/xtensor.hpp>

namespace mppirl {

struct ORCALine {
	xt::xtensor<double, 1> dir = xt::zeros<double>({2});
	xt::xtensor<double, 1> point_lies_on = xt::zeros<double>({2});
};

struct ORCAParams {
	size_t agents_max_num;
	double agent_size;
	double time_boundary;
	double time_step;
	double responsibility_factor;
	bool opt_zero_vel;
	double ignore_radius;
};

std::vector<ORCALine> computeORCALines(
	const ORCAParams &params, const xt::xtensor<double, 1> &agent_state,
	const xt::xtensor<double, 1> &agent_vel,
	const xt::xtensor<double, 2> &neighbors_states,
	const xt::xtensor<double, 2> &neighbors_vel,
	const xt::xtensor<double, 1> &neighbors_sizes, const double &offset);

} // namespace mppirl
#endif // MPPI_RL_CPP_ORCA_LINES_HPP
