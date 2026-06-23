#ifndef MPPI_RL_CPP_CONTROLLER_HPP
#define MPPI_RL_CPP_CONTROLLER_HPP

#include "params.hpp"
#include <onnxruntime_cxx_api.h>
#include <xtensor/xtensor.hpp>

namespace mppirl {

class IController {
  public:
	explicit IController(size_t a_id) : agent_id(a_id) {}

	virtual ~IController() = default;

  virtual xt::xtensor<double, 1>
	nextStep(const xt::xtensor<double, 1> &curr_state,
			 const xt::xtensor<double, 2> &neighbors_states,
			 const xt::xtensor<double, 1> &neighbors_sizes,
			 const xt::xtensor<double, 1> &goal_state) = 0;

	virtual void setAgentParams(const std::shared_ptr<BaseAgentParams> &ag_params) = 0;
	virtual void
	setAlgParams(const std::shared_ptr<BaseAlgParams> &alg_params) = 0;
	virtual void reset() = 0;

  protected:
	size_t agent_id;
};

} // namespace mppirl

#endif // MPPI_RL_CPP_CONTROLLER_HPP