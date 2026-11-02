#ifndef MPPI_RL_CPP_RL_CONTROLLER_HPP
#define MPPI_RL_CPP_RL_CONTROLLER_HPP

#include "icontroller.hpp"
#include "params.hpp"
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

	void
	setAgentParams(const std::shared_ptr<BaseAgentParams> &ag_params) override;

	void
	setAlgParams(const std::shared_ptr<BaseAlgParams> &alg_params) override;

	void reset() override;

	void setupModel();

  private:
	Ort::Env env;
	Ort::SessionOptions session_options;
	Ort::Session session;
	Ort::MemoryInfo mem_info;
	Ort::IoBinding io;
	Ort::RunOptions run_opts;

	std::vector<std::vector<int64_t>> input_shapes;
	std::vector<std::vector<int64_t>> output_shapes;
	int32_t rnn_states_size;
	bool use_encoder_inputs;
	Ort::Value obs_tensor;
	Ort::Value ego_tensor;
	Ort::Value neighbors_tensor;
	Ort::Value neighbor_mask_tensor;
	Ort::Value rnn_in_tensor;
	Ort::Value means_tensor;
	Ort::Value stds_tensor;
	Ort::Value rnn_out_tensor;

	xt::xtensor<float, 1> obs_buf;
	xt::xtensor<float, 1> ego_buf;
	xt::xtensor<float, 2> neighbors_buf;
	xt::xtensor<float, 1> neighbor_mask_buf;
	xt::xtensor<float, 1> rnn_in_buf;
	xt::xtensor<float, 1> means_buf;
	xt::xtensor<float, 1> stds_buf;
	xt::xtensor<float, 1> rnn_out_buf;

	double size;
	double r_vis;
	double rad_eps;
	xt::xtensor<double, 2> control_limits;

	double window;
	double scale;
	int32_t model_max_obs;



	std::string weights_path;
};

} // namespace mppirl

#endif // MPPI_RL_CPP_RL_CONTROLLER_HPP
