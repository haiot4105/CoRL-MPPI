#ifndef MPPI_RL_CPP_UTILS_HPP
#define MPPI_RL_CPP_UTILS_HPP

#include <xtensor/xtensor.hpp>

namespace mppirl {

using std::cout;
using std::endl;
using namespace xt::placeholders;

xt::xtensor<double, 1> NPRemainder(const xt::xtensor<double, 1> &a,
                                   const double &n);

double NPRemainder(const double &a, const double &n);

double pointToLineSegmentDistance(const xt::xtensor<double, 1> &line_p1,
                                  const xt::xtensor<double, 1> &line_p2,
                                  const xt::xtensor<double, 1> &point);

double determinant2D(const xt::xtensor<double, 1> &ab,
                     const xt::xtensor<double, 1> &cd);

std::tuple<bool, double, double>
lineIntersection(const xt::xtensor<double, 1> &line1,
                 const xt::xtensor<double, 1> &line2);

xt::xtensor<double, 1>
getObservation(const xt::xtensor<double, 1> &curr_state,
               const xt::xtensor<double, 2> &neighbors_states,
               const xt::xtensor<double, 1> &neighbors_sizes,
               const xt::xtensor<double, 1> &goal_state, const int &max_obs,
               const double &window, const double &scale);

auto getObservationEnc(const xt::xtensor<double, 1> &curr_state,
                       const xt::xtensor<double, 2> &neighbors_states,
                       const xt::xtensor<double, 1> &neighbors_sizes,
                       const xt::xtensor<double, 1> &goal_state,
                       const int64_t &max_obs, const double &window,
                       const double &scale)
    -> std::tuple<xt::xtensor<double, 1>, xt::xtensor<double, 2>,
                  xt::xtensor<double, 1>>;

inline double snapDistributionValue(double value, double k_distribution_quant) {
    if (std::abs(value) < k_distribution_quant) {
        return 0.0;
    }
    return std::nearbyint(value / k_distribution_quant) * k_distribution_quant;
}

std::string d2s(double x);

} // namespace mppirl

#endif // MPPI_RL_CPP_UTILS_HPP