#ifndef MPPI_RL_CPP_UTILS_HPP
#define MPPI_RL_CPP_UTILS_HPP

#include <xtensor/xtensor.hpp>

namespace mppirl {

using std::cout;
using std::endl;
using namespace xt::placeholders;

xt::xtensor<double, 1>
getObservation(const xt::xtensor<double, 1> &curr_state,
			   const xt::xtensor<double, 2> &neighbors_states,
			   const xt::xtensor<double, 1> &neighbors_sizes,
			   const xt::xtensor<double, 1> &goal_state, const int &max_obs,
			   const double &window, const double &scale);

xt::xtensor<double, 1> NPRemainder(const xt::xtensor<double, 1> &a,
								   const double &n);

double NPRemainder(const double &a, const double &n);

} // namespace mppirl

#endif // MPPI_RL_CPP_UTILS_HPP