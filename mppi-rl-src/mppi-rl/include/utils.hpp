#ifndef MPPI_RL_CPP_UTILS_HPP
#define MPPI_RL_CPP_UTILS_HPP

#include "xtensor/xview.hpp"
#include <xtensor/xnoalias.hpp>
#include <xtensor/xtensor.hpp>

namespace mppirl {

using std::cout;
using std::endl;
using namespace xt::placeholders;

xt::xtensor<float, 1> NPRemainder(const xt::xtensor<float, 1> &a,
                                   const float &n);

float NPRemainder(const float &a, const float &n);

double pointToLineSegmentDistance(const xt::xtensor<double, 1> &line_p1,
                                  const xt::xtensor<double, 1> &line_p2,
                                  const xt::xtensor<double, 1> &point);

double determinant2D(const xt::xtensor<double, 1> &ab,
                     const xt::xtensor<double, 1> &cd);

std::tuple<bool, double, double>
lineIntersection(const xt::xtensor<double, 1> &line1,
                 const xt::xtensor<double, 1> &line2);

void getObservation(const xt::xtensor<double, 1> &curr_state,
                    const xt::xtensor<double, 2> &neighbors_states,
                    const xt::xtensor<double, 1> &neighbors_sizes,
                    const xt::xtensor<double, 1> &goal_state,
                    const int &max_obs, const double &window,
                    const double &scale, xt::xtensor<float, 1> &out_obs);

void getObservationEnc(const xt::xtensor<double, 1> &curr_state,
                       const xt::xtensor<double, 2> &neighbors_states,
                       const xt::xtensor<double, 1> &neighbors_sizes,
                       const xt::xtensor<double, 1> &goal_state,
                       const int64_t &max_obs, const double &window,
                       const double &scale, xt::xtensor<float, 1> &out_ego,
                       xt::xtensor<float, 2> &out_neighbors,
                       xt::xtensor<float, 1> &out_neighbor_mask);

inline double snapDistributionValue(double value, double k_distribution_quant) {
    if (std::abs(value) < k_distribution_quant) {
        return 0.0;
    }
    return std::nearbyint(value / k_distribution_quant) * k_distribution_quant;
}

inline void snapDistributionValues(xt::xtensor<float, 1> &values,
                                   float k_distribution_quant) {
    xt::noalias(values) = xt::where(
        xt::abs(values) < k_distribution_quant, 0.0f,
        xt::nearbyint(values / k_distribution_quant) * k_distribution_quant);
}

std::string d2s(double x);

} // namespace mppirl

#endif // MPPI_RL_CPP_UTILS_HPP