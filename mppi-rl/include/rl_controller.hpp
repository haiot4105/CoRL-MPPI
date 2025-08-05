#ifndef MPPI_RL_CPP_RL_CONTROLLER_HPP
#define MPPI_RL_CPP_RL_CONTROLLER_HPP

#include "params.hpp"
#include "icontroller.hpp"
#include <onnxruntime_cxx_api.h>
#include <xtensor/xtensor.hpp>

namespace mppirl {

using std::cout;
using std::endl;
using namespace xt::placeholders;

class RLController : public IController {
  public:
	explicit RLController(size_t a_id);

	xt::xtensor<double, 1>
	nextStep(const xt::xtensor<double, 1> &curr_state,
			 const xt::xtensor<double, 2> &neighbors_states,
			 const xt::xtensor<double, 1> &neighbors_sizes,
			 const xt::xtensor<double, 1> &goal_state) override;

	void setAgentParams(const std::shared_ptr<BaseAgentParams> &ag_params) override;

	void
	setAlgParams(const std::shared_ptr<BaseAlgParams> &alg_params) override;

	void reset() override;

  private:
	Ort::Env env;
	Ort::SessionOptions session_options;
	Ort::Session session;

	double window;
	double scale;
	int32_t max_obs;
};

} // namespace mppirl

#endif // MPPI_RL_CPP_RL_CONTROLLER_HPP