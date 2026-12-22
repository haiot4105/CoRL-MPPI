#include <cmath>
#include <iostream>
#include <tuple>
#include <xtensor/xfixed.hpp>
#include <xtensor/xio.hpp>
#include <xtensor/xrandom.hpp>
#include <xtensor/xtensor.hpp>
#include <xtensor/xview.hpp>

#include "params.hpp"

#ifndef MPPI_RL_CPP_DYNAMICS_HPP
#define MPPI_RL_CPP_DYNAMICS_HPP

namespace mppirl {

class BaseDynamics {
  public:
    virtual size_t stateDim() const { return 0; }
    virtual size_t controlDim() const { return 0; }
    virtual size_t positionDim() const { return 0; }

    BaseDynamics() = default;

    BaseDynamics(const std::shared_ptr<BaseAgentParams> &params){};

    virtual auto getLimits() -> xt::xtensor<double, 2> const;

    virtual auto
    f(const xt::xtensor<double, 1> &state) -> xt::xtensor<double, 1>;

    virtual auto g(const xt::xtensor<double, 1> &state,
                   double dt) -> xt::xtensor<double, 2>;

    virtual auto step(const xt::xtensor<double, 1> &state,
                      const xt::xtensor<double, 1> &control,
                      double dt) -> xt::xtensor<double, 1>;

    virtual auto
    fBatch(const xt::xtensor<double, 2> &states) -> xt::xtensor<double, 2>;

    virtual auto gBatch(const xt::xtensor<double, 2> &states,
                        double dt) -> xt::xtensor<double, 3>;

    virtual auto guBatch(const xt::xtensor<double, 2> &states,
                         const xt::xtensor<double, 2> &controls,
                         double dt) -> xt::xtensor<double, 2>;

    virtual void stepBatch(xt::xtensor<double, 3> &trajectories,
                           const xt::xtensor<double, 3> &controls, size_t step,
                           double dt);
};

class DiffDrive : public BaseDynamics {
  public:
    virtual size_t stateDim() const override { return 3; }
    virtual size_t controlDim() const override { return 2; }
    virtual size_t positionDim() const override { return 2; }

    DiffDrive(const std::shared_ptr<BaseAgentParams> &params);

    auto getLimits() -> xt::xtensor<double, 2> const override;

    auto
    f(const xt::xtensor<double, 1> &state) -> xt::xtensor<double, 1> override;

    auto g(const xt::xtensor<double, 1> &state,
           double dt) -> xt::xtensor<double, 2> override;

    auto step(const xt::xtensor<double, 1> &state,
              const xt::xtensor<double, 1> &control,
              double dt) -> xt::xtensor<double, 1> override;

    auto fBatch(const xt::xtensor<double, 2> &states)
        -> xt::xtensor<double, 2> override;

    auto gBatch(const xt::xtensor<double, 2> &states,
                double dt) -> xt::xtensor<double, 3> override;

    auto guBatch(const xt::xtensor<double, 2> &states,
                 const xt::xtensor<double, 2> &controls,
                 double dt) -> xt::xtensor<double, 2> override;

    void stepBatch(xt::xtensor<double, 3> &trajectories,
                   const xt::xtensor<double, 3> &controls, size_t step,
                   double dt) override;

    double v_min;
    double v_max;
    double w_min;
    double w_max;
    xt::xtensor<double, 2> u_max;
};

class CarLike : public BaseDynamics {

  public:
    virtual size_t stateDim() const override { return 3; }
    virtual size_t controlDim() const override { return 2; }
    virtual size_t positionDim() const override { return 2; }

    CarLike(const std::shared_ptr<BaseAgentParams> &params);

    auto getLimits() -> xt::xtensor<double, 2> const override;

    // f/g and their batch versions describe only the Euler position update.
    // The full state update, including nonlinear steering, is in step/stepBatch.
    auto
    f(const xt::xtensor<double, 1> &state) -> xt::xtensor<double, 1> override;

    auto g(const xt::xtensor<double, 1> &state,
           double dt) -> xt::xtensor<double, 2> override;

    auto step(const xt::xtensor<double, 1> &state,
              const xt::xtensor<double, 1> &control,
              double dt) -> xt::xtensor<double, 1> override;

    auto fBatch(const xt::xtensor<double, 2> &states)
        -> xt::xtensor<double, 2> override;

    auto gBatch(const xt::xtensor<double, 2> &states,
                double dt) -> xt::xtensor<double, 3> override;

    auto guBatch(const xt::xtensor<double, 2> &states,
                 const xt::xtensor<double, 2> &controls,
                 double dt) -> xt::xtensor<double, 2> override;

    void stepBatch(xt::xtensor<double, 3> &trajectories,
                   const xt::xtensor<double, 3> &controls, size_t step,
                   double dt) override;

    double v_min;
    double v_max;
    double phi_min;
    double phi_max;
    double wheel_base;
    xt::xtensor<double, 2> u_max;
};

std::shared_ptr<BaseDynamics>
getDynamics(const std::shared_ptr<BaseAgentParams> &ag_params);

} // namespace mppirl
#endif // MPPI_RL_CPP_DYNAMICS_HPP
