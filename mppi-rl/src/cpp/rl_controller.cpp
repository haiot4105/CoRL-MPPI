#include "rl_controller.hpp"

#include <algorithm>
#include <cmath>
#include <ctime>
#include <fstream>
#include <iostream>
#include <limits>
#include <memory>
#include <random>

#include <xtensor-blas/xlinalg.hpp>
#include <xtensor/xarray.hpp>
#include <xtensor/xfixed.hpp>
#include <xtensor/xio.hpp>
#include <xtensor/xrandom.hpp>
#include <xtensor/xview.hpp>

#include "utils.hpp"

mppirl::RLController::RLController(size_t a_id)
	: mppirl::IController(a_id),
	  env(ORT_LOGGING_LEVEL_WARNING, "rl_controller"), session_options(),
	  session(nullptr) {
	session_options.SetIntraOpNumThreads(1);
}

xt::xtensor<double, 1>
mppirl::RLController::nextStep(const xt::xtensor<double, 1> &curr_state,
							   const xt::xtensor<double, 2> &neighbors_states,
							   const xt::xtensor<double, 1> &neighbors_sizes,
							   const xt::xtensor<double, 1> &goal_state) {
	// std::cout << "Before get obs" << std::endl;
	xt::xtensor<double, 1> obs =
		getObservation(curr_state, neighbors_states, neighbors_sizes,
					   goal_state, max_obs, window, scale);
	// std::cout << "After get obs" << std::endl;
	xt::xtensor<float, 1> obs_float = xt::cast<float>(obs);

	Ort::AllocatorWithDefaultOptions allocator;
	std::vector<std::string> input_names;
	std::vector<int64_t> input_shapes;

	for (std::size_t i = 0; i < session.GetInputCount(); i++) {
		input_names.emplace_back(
			session.GetInputNameAllocated(i, allocator).get());
		input_shapes =
			session.GetInputTypeInfo(i).GetTensorTypeAndShapeInfo().GetShape();
	}

	for (auto &s : input_shapes) {
		if (s < 0) {
			s = 1;
		}
	}

	std::vector<std::string> output_names;

	output_names.reserve(session.GetOutputCount());
	for (std::size_t i = 0; i < session.GetOutputCount(); i++) {
		output_names.emplace_back(
			session.GetOutputNameAllocated(i, allocator).get());
	}

	const char *input_name = input_names[0].c_str();
	const char *output_name_0 = output_names[0].c_str();
	const char *output_name_1 = output_names[1].c_str();

	// std::cout << "Input name: " << input_name << std::endl;
	// std::cout << "Output name 0: " << output_name_0 << std::endl;
	// std::cout << "Output name 1: " << output_name_1 << std::endl;

	Ort::MemoryInfo mem_info =
		Ort::MemoryInfo::CreateCpu(OrtDeviceAllocator, OrtMemTypeCPU);
	Ort::Value input_tensor = Ort::Value::CreateTensor<float>(
		mem_info, obs_float.data(), obs_float.size(), input_shapes.data(),
		input_shapes.size());

	std::vector<Ort::Value> output_tensors = session.Run(
		Ort::RunOptions{nullptr}, &input_name, &input_tensor, 1,
		std::array<const char *, 2>{output_name_0, output_name_1}.data(), 2);

	const auto agents_loc = output_tensors[0].GetTensorMutableData<float>();
	const auto agents_scale = output_tensors[1].GetTensorMutableData<float>();

	// std::cout << "Agents loc: " << agents_loc[0] << " " << agents_loc[1]
	// 		  << std::endl;
	// std::cout << "Agents scale: " << agents_scale[0] << " " << agents_scale[1]
	// 		  << std::endl;

	double linear_speed = agents_loc[0];
	double angular_speed = 2.0f * agents_loc[1];
	linear_speed = std::clamp(linear_speed, -1.0, 1.0);
	angular_speed = std::clamp(angular_speed, -2.0, 2.0);
	xt::xtensor<double, 1> control = {linear_speed, angular_speed};

	return control;
}

void mppirl::RLController::setAgentParams(
	const std::shared_ptr<BaseAgentParams> &ag_params) {
	scale = 0.03 / ag_params->size;
	window = ag_params->r_vis * scale;
}

void mppirl::RLController::setAlgParams(
	const std::shared_ptr<BaseAlgParams> &alg_params) {
    auto curr_alg_params = std::dynamic_pointer_cast<RLParams>(alg_params);
	max_obs = curr_alg_params->max_obs;
    session = Ort::Session(env, curr_alg_params->weights_path.c_str(), session_options);
}

void mppirl::RLController::reset() {}
