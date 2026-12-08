#include "dynamics.hpp"
#include "params.hpp"
#include "xtensor/xbuilder.hpp"
#include "xtensor/xmath.hpp"
#include <cmath>

namespace mppirl {

auto BaseDynamics::getLimits() -> xt::xtensor<double, 2> const {
    return xt::zeros<double>({controlDim(), 2ul});
}

auto BaseDynamics::f(const xt::xtensor<double, 1> &state)
    -> xt::xtensor<double, 1> {
    return xt::zeros<double>({stateDim()});
}

auto BaseDynamics::g(const xt::xtensor<double, 1> &state,
                     double dt) -> xt::xtensor<double, 2> {

    return xt::zeros<double>({stateDim(), controlDim()});
}

auto BaseDynamics::fBatch(const xt::xtensor<double, 2> &states)
    -> xt::xtensor<double, 2> {
    return xt::zeros<double>({states.shape(0), stateDim()});
}

auto BaseDynamics::gBatch(const xt::xtensor<double, 2> &states,
                          double dt) -> xt::xtensor<double, 3> {

    return xt::zeros<double>({states.shape(0), stateDim(), controlDim()});
}

auto BaseDynamics::guBatch(const xt::xtensor<double, 2> &states,
                           const xt::xtensor<double, 2> &control,
                           double dt) -> xt::xtensor<double, 2> {

    return xt::zeros<double>({states.shape(0), stateDim()});
}

auto BaseDynamics::step(const xt::xtensor<double, 1> &state,
                        const xt::xtensor<double, 1> &control,
                        double dt) -> xt::xtensor<double, 1> {
    return state;
}

void BaseDynamics::stepBatch(xt::xtensor<double, 3> &trajectories,
                             const xt::xtensor<double, 3> &controls,
                             size_t step, double dt) {
    xt::view(trajectories, xt::all(), step + 1) =
        xt::view(trajectories, xt::all(), step);
}

DiffDrive::DiffDrive(const std::shared_ptr<BaseAgentParams> &params)
    : BaseDynamics(params) {
    auto dd_params = std::dynamic_pointer_cast<DiffDriveAgentParams>(params);
    v_min          = dd_params->v_min;
    v_max          = dd_params->v_max;
    w_min          = dd_params->w_min;
    w_max          = dd_params->w_max;
    u_max = {{v_min, v_max}, {w_min, w_max}};
}

auto DiffDrive::getLimits() -> xt::xtensor<double, 2> const {
    return u_max;
}

auto DiffDrive::f(const xt::xtensor<double, 1> &state)
    -> xt::xtensor<double, 1> {
    return state;
}

auto DiffDrive::g(const xt::xtensor<double, 1> &state,
                  double dt) -> xt::xtensor<double, 2> {

    xt::xtensor<double, 2> result =
        xt::zeros<double>({stateDim(), controlDim()});
    double theta = state[2];
    result(0, 0) = std::cos(theta) * dt;
    result(1, 0) = std::sin(theta) * dt;
    result(2, 1) = dt;
    return result;
}

auto DiffDrive::fBatch(const xt::xtensor<double, 2> &states)
    -> xt::xtensor<double, 2> {
    return states;
}

auto DiffDrive::gBatch(const xt::xtensor<double, 2> &states,
                       double dt) -> xt::xtensor<double, 3> {
    xt::xtensor<double, 3> result =
        xt::zeros<double>({states.shape(0), stateDim(), controlDim()});

    auto thetas                       = xt::view(states, xt::all(), 2);
    xt::view(result, xt::all(), 0, 0) = xt::cos(thetas) * dt;
    xt::view(result, xt::all(), 1, 0) = xt::sin(thetas) * dt;
    xt::view(result, xt::all(), 2, 1) = dt;
    return result;
}

auto DiffDrive::guBatch(const xt::xtensor<double, 2> &states,
                        const xt::xtensor<double, 2> &controls,
                        double dt) -> xt::xtensor<double, 2> {
    xt::xtensor<double, 2> result =
        xt::empty<double>({states.shape(0), stateDim()});

    auto thetas = xt::view(states, xt::all(), 2);
    auto v_raw  = xt::view(controls, xt::all(), 0);
    auto w_raw  = xt::view(controls, xt::all(), 1);

    auto v = xt::clip(v_raw, v_min, v_max);
    auto w = xt::clip(w_raw, w_min, w_max);

    xt::view(result, xt::all(), 0) = v * xt::cos(thetas) * dt;
    xt::view(result, xt::all(), 1) = v * xt::sin(thetas) * dt;
    xt::view(result, xt::all(), 2) = w * dt;

    return result;
}

void DiffDrive::stepBatch(xt::xtensor<double, 3> &trajectories,
                          const xt::xtensor<double, 3> &controls, size_t step,
                          double dt) {

    auto thetas = xt::view(trajectories, xt::all(), step, 2);
    auto v_raw  = xt::view(controls, xt::all(), step, 0);
    auto w_raw  = xt::view(controls, xt::all(), step, 1);

    auto v = xt::clip(v_raw, v_min, v_max);
    auto w = xt::clip(w_raw, w_min, w_max);

    xt::view(trajectories, xt::all(), step + 1, 0) =
        xt::view(trajectories, xt::all(), step, 0) + v * xt::cos(thetas) * dt;
    xt::view(trajectories, xt::all(), step + 1, 1) =
        xt::view(trajectories, xt::all(), step, 1) + v * xt::sin(thetas) * dt;
    xt::view(trajectories, xt::all(), step + 1, 2) =
        xt::view(trajectories, xt::all(), step, 2) + w * dt;
}

auto DiffDrive::step(const xt::xtensor<double, 1> &state,
                     const xt::xtensor<double, 1> &control,
                     double dt) -> xt::xtensor<double, 1> {
    xt::xtensor<double, 1> result = xt::empty<double>({stateDim()});

    auto theta = xt::view(state, 2);
    auto v_raw = xt::view(control, 0);
    auto w_raw = xt::view(control, 1);

    auto v = xt::clip(v_raw, v_min, v_max);
    auto w = xt::clip(w_raw, w_min, w_max);

    xt::view(result, 0) = state[0] + v * xt::cos(theta) * dt;
    xt::view(result, 1) = state[1] + v * xt::sin(theta) * dt;
    xt::view(result, 2) = state[2] + w * dt;

    return result;
}

CarLike::CarLike(const std::shared_ptr<BaseAgentParams> &params)
    : BaseDynamics(params) {
    auto cl_params = std::dynamic_pointer_cast<CarLikeAgentParams>(params);
    v_min          = cl_params->v_min;
    v_max          = cl_params->v_max;
    phi_min        = cl_params->phi_min;
    phi_max        = cl_params->phi_max;
    wheel_base     = cl_params->wheel_base;
    u_max = {{v_min, v_max}, {phi_min, phi_max}};

}

auto CarLike::getLimits() -> xt::xtensor<double, 2> const {
    return u_max;
}

auto CarLike::f(const xt::xtensor<double, 1> &state) -> xt::xtensor<double, 1> {
    return xt::zeros<double>({stateDim()});
}

auto CarLike::fBatch(const xt::xtensor<double, 2> &states)
    -> xt::xtensor<double, 2> {
    return xt::zeros<double>({states.shape(0), stateDim()});
}

auto CarLike::g(const xt::xtensor<double, 1> &state,
                double dt) -> xt::xtensor<double, 2> {
    xt::xtensor<double, 2> result =
        xt::zeros<double>({stateDim(), controlDim()});
    // double theta                  = state[2];
    // double v   = std::max(v_min, std::min(control[0], v_max));
    // double phi = std::max(phi_min, std::min(control[1], phi_max));
    // result[0]  = v * std::cos(theta) * dt;
    // result[1]  = v * std::sin(theta) * dt;
    // result[2]  = v / wheel_base * std::tan(phi) * dt;

    return result;
}

auto CarLike::gBatch(const xt::xtensor<double, 2> &states,
                     double dt) -> xt::xtensor<double, 3> {
    xt::xtensor<double, 3> result =
        xt::empty<double>({states.shape(0), stateDim(), controlDim()});
    return result;
}

auto CarLike::guBatch(const xt::xtensor<double, 2> &states,
                      const xt::xtensor<double, 2> &controls,
                      double dt) -> xt::xtensor<double, 2> {
    xt::xtensor<double, 2> result =
        xt::empty<double>({states.shape(0), stateDim()});

    // auto thetas = xt::view(states, xt::all(), 2);
    // auto v_raw  = xt::view(controls, xt::all(), 0);
    // auto w_raw  = xt::view(controls, xt::all(), 1);

    // auto v   = xt::clip(v_raw, v_min, v_max);
    // auto phi = xt::clip(w_raw, phi_min, phi_max);

    // xt::view(result, xt::all(), 0) = v * xt::cos(thetas) * dt;
    // xt::view(result, xt::all(), 1) = v * xt::sin(thetas) * dt;
    // xt::view(result, xt::all(), 2) = v / wheel_base * xt::tan(phi) * dt;

    return result;
}

std::shared_ptr<BaseDynamics>
getDynamics(const std::shared_ptr<BaseAgentParams> &ag_params) {
    if (ag_params->modelName() == DiffDriveAgentParams().modelName()) {
        return std::make_shared<DiffDrive>(ag_params);
    } else if (ag_params->modelName() == CarLikeAgentParams().modelName()) {
        return std::make_shared<CarLike>(ag_params);
    } else {
        return nullptr;
    }
}

void CarLike::stepBatch(xt::xtensor<double, 3> &trajectories,
                        const xt::xtensor<double, 3> &controls, size_t step,
                        double dt) {
    for (size_t b = 0; b < trajectories.shape(0); ++b) {
        const double theta = trajectories(b, step, 2);
        const double v = std::min(std::max(controls(b, step, 0), v_min), v_max);
        const double w =
            std::min(std::max(controls(b, step, 1), phi_min), phi_max);
        const double dx     = v * std::cos(theta) * dt;
        const double dy     = v * std::sin(theta) * dt;
        const double dtheta = v / wheel_base * std::tan(w) * dt;
        // Preserve the original state + zero shift + dynamic operation order.
        trajectories(b, step + 1, 0) = (trajectories(b, step, 0) + 0.0) + dx;
        trajectories(b, step + 1, 1) = (trajectories(b, step, 1) + 0.0) + dy;
        trajectories(b, step + 1, 2) =
            (trajectories(b, step, 2) + 0.0) + dtheta;
    }
}

auto CarLike::step(const xt::xtensor<double, 1> &state,
                   const xt::xtensor<double, 1> &control,
                   double dt) -> xt::xtensor<double, 1> {
    xt::xtensor<double, 1> result = xt::empty<double>({stateDim()});

    auto theta   = xt::view(state, 2);
    auto v_raw   = xt::view(control, 0);
    auto phi_raw = xt::view(control, 1);

    auto v   = xt::clip(v_raw, v_min, v_max);
    auto phi = xt::clip(phi_raw, phi_min, phi_max);

    xt::view(result, 0) = state[0] + v * xt::cos(theta) * dt;
    xt::view(result, 1) = state[1] + v * xt::sin(theta) * dt;
    xt::view(result, 2) = state[2] + v / wheel_base * std::tan(phi) * dt;

    return result;
}

} // namespace mppirl

// std::tuple<double, double, double>
// BaseDynamics::getLipschitzBounds(const xt::xtensor<double, 1> &state,
//                                  double radius, double dt) const {
//     return {0.0, 0.0, 0.0};
// }

// double BaseDynamics::getMaxControlNorm() const { return 0.0; }

// std::tuple<double, double, double>
// CarLike::getLipschitzBounds(const xt::xtensor<double, 1> &state, double
// radius,
//                             double dt) const {
//     return {0, 0, 0};
// }

// double CarLike::getMaxControlNorm() const { return max_control_norm; }

// std::tuple<double, double, double>
// DiffDrive::getLipschitzBounds(const xt::xtensor<double, 1> &state,
//                               double radius, double dt) const {
//     return {1.0, dt, dt};
// }

// double DiffDrive::getMaxControlNorm() const { return max_control_norm; }