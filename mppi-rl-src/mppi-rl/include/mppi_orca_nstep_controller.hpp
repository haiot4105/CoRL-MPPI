#ifndef MPPI_RL_CPP_MPPI_ORCA_NSTEP_HPP
#define MPPI_RL_CPP_MPPI_ORCA_NSTEP_HPP

#include "mppi_orca_controller.hpp"
#include "orca_lines.hpp"

#include <array>
#include <cstddef>
#include <vector>

namespace mppirl {

class MPPINStepController : public MPPIORCAController {
  public:
    explicit MPPINStepController(size_t a_id);

    void
    setAgentParams(const std::shared_ptr<BaseAgentParams> &ag_params) override;
    void
    setAlgParams(const std::shared_ptr<BaseAlgParams> &alg_params) override;

  protected:
    void computeConstraints() override;

    void updateControlSequence() override;

    void updateSamplingParameters() override;

    void computeNStepConstraints(const ORCAParams &base_orca_params,
                                 size_t neighbors_num, size_t steps_num,
                                 xt::xtensor<double, 3> &out_constraints,
                                 size_t &out_constraints_num);

    void
    computeControlStepConstraints(const xt::xtensor<double, 1> &state,
                                  const xt::xtensor<double, 2> &in_constraints,
                                  const size_t &in_constraints_num,
                                  xt::xtensor<double, 2> &out_control_coefs,
                                  xt::xtensor<double, 1> &out_control_bounds);

    void computeBVCControlStepConstraints(const xt::xtensor<double, 1> &state,
                                  const size_t &step,
                                  xt::xtensor<double, 2> &out_control_coefs,
                                  xt::xtensor<double, 1> &out_control_bounds);

    double
    computeControlNoiseMCMargin(const size_t &step,
                                const xt::xtensor<double, 2> &control_coefs,
                                xt::xtensor<double, 1> &control_bounds);

    void updateTrajectory() override;

    void limitControl() override;

    bool project(xt::xtensor<double, 1> &control,
                 const xt::xtensor<double, 2> &control_coefs,
                 const xt::xtensor<double, 1> &control_bounds);

  private:
    xt::xtensor<double, 1> fallback_control;
    size_t guide_constraints_steps_horizon;
    size_t safe_constraints_steps_horizon;

    size_t safe_constraints_neighbors_num;

    size_t safe_constraints_num;
    size_t safe_constraints_batch_size;

    xt::xtensor<double, 2> safe_constraints;

    xt::xtensor<double, 3> generated_trajectories_to_check;
    xt::xtensor<double, 3> sampled_controls_to_check;
};

} // namespace mppirl

#endif // MPPI_RL_CPP_MPPI_ORCA_NSTEP_HPP
