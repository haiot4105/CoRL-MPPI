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
      session(nullptr), io(nullptr), obs_tensor(nullptr),
      rnn_in_tensor(nullptr), means_tensor(nullptr), stds_tensor(nullptr),
      rnn_out_tensor(nullptr), run_opts(nullptr),
      mem_info(Ort::MemoryInfo::CreateCpu(OrtDeviceAllocator, OrtMemTypeCPU)),
      size(0), r_vis(0), rad_eps(0) {
    session_options.SetIntraOpNumThreads(1);
    session_options.SetExecutionMode(ORT_SEQUENTIAL);
    session_options.EnableCpuMemArena();
    session_options.SetGraphOptimizationLevel(ORT_ENABLE_ALL);
    session_options.DisableProfiling();
}

xt::xtensor<double, 1>
mppirl::RLController::nextStep(const xt::xtensor<double, 1> &curr_state,
                               const xt::xtensor<double, 2> &neighbors_states,
                               const xt::xtensor<double, 1> &neighbors_sizes,
                               const xt::xtensor<double, 1> &goal_state) {

    xt::xtensor<double, 1> obs =
        getObservation(curr_state, neighbors_states, neighbors_sizes,
                       goal_state, max_obs, window, scale);

    for (size_t i = 0; i < obs.size(); ++i) {
        obs_buf(i) = static_cast<float>(obs(i));
    }

    session.Run(run_opts, io);
    double linear_speed  = means_buf[0];
    double angular_speed = 2.0f * means_buf[1];
    linear_speed         = std::clamp(linear_speed, -1.0, 1.0);
    angular_speed        = std::clamp(angular_speed, -2.0, 2.0);

    xt::xtensor<double, 1> control = {linear_speed, angular_speed};

    std::copy(rnn_out_buf.begin(), rnn_out_buf.end(), rnn_in_buf.begin());
    return control;
}

void mppirl::RLController::setAgentParams(
    const std::shared_ptr<BaseAgentParams> &ag_params) {

    size  = ag_params->size;
    r_vis = ag_params->r_vis;
    scale = 0.03 / (size + rad_eps);
}

void mppirl::RLController::setAlgParams(
    const std::shared_ptr<BaseAlgParams> &alg_params) {
    auto curr_alg_params = std::dynamic_pointer_cast<RLParams>(alg_params);
    max_obs              = curr_alg_params->max_obs;
    weights_path         = curr_alg_params->weights_path;
    rad_eps              = curr_alg_params->rad_eps;
    scale                = 0.03 / (size + rad_eps);
    window               = curr_alg_params->window * scale;
    setupModel();
}

void mppirl::RLController::reset() {}

void mppirl::RLController::setupModel() {

    session  = Ort::Session(env, weights_path.c_str(), session_options);
    io       = Ort::IoBinding(session);
    mem_info = Ort::MemoryInfo::CreateCpu(OrtDeviceAllocator, OrtMemTypeCPU);
    Ort::AllocatorWithDefaultOptions allocator;

    std::vector<std::string> input_names;
    input_names.reserve(session.GetInputCount());
    for (std::size_t i = 0; i < session.GetInputCount(); i++) {
        input_names.emplace_back(
            session.GetInputNameAllocated(i, allocator).get());
        input_shapes.emplace_back(
            session.GetInputTypeInfo(i).GetTensorTypeAndShapeInfo().GetShape());
    }

    model_max_obs   = input_shapes[0][1];
    rnn_states_size = input_shapes[1][1];

    for (auto &inp : input_shapes) {
        for (auto &s : inp) {
            if (s < 0) {
                s = 1;
            }
        }
    }

    std::vector<std::string> output_names;

    output_names.reserve(session.GetOutputCount());
    for (std::size_t i = 0; i < session.GetOutputCount(); i++) {
        output_names.emplace_back(
            session.GetOutputNameAllocated(i, allocator).get());
        output_shapes.emplace_back(session.GetOutputTypeInfo(i)
                                       .GetTensorTypeAndShapeInfo()
                                       .GetShape());
    }

    output_shapes[0][0] = 1;
    output_shapes[0][1] = 2;

    output_shapes[1][0] = 1;
    output_shapes[1][1] = 2;

    output_shapes[2][0] = 1;
    output_shapes[2][1] = rnn_states_size;

    obs_buf     = xt::zeros<float>({input_shapes[0][1]});
    rnn_in_buf  = xt::zeros<float>({rnn_states_size});
    means_buf   = xt::zeros<float>({output_shapes[0][1]});
    stds_buf    = xt::zeros<float>({output_shapes[1][1]});
    rnn_out_buf = xt::zeros<float>({rnn_states_size});

    obs_tensor = Ort::Value::CreateTensor<float>(
        mem_info, obs_buf.data(), obs_buf.size(), input_shapes[0].data(),
        input_shapes[0].size());
    rnn_in_tensor = Ort::Value::CreateTensor<float>(
        mem_info, rnn_in_buf.data(), rnn_in_buf.size(), input_shapes[1].data(),
        input_shapes[1].size());
    means_tensor = Ort::Value::CreateTensor<float>(
        mem_info, means_buf.data(), means_buf.size(), output_shapes[0].data(),
        output_shapes[0].size());
    stds_tensor = Ort::Value::CreateTensor<float>(
        mem_info, stds_buf.data(), stds_buf.size(), output_shapes[1].data(),
        output_shapes[1].size());
    rnn_out_tensor = Ort::Value::CreateTensor<float>(
        mem_info, rnn_out_buf.data(), rnn_out_buf.size(),
        output_shapes[2].data(), output_shapes[2].size());

    io.BindInput(input_names[0].c_str(), obs_tensor);
    io.BindInput(input_names[1].c_str(), rnn_in_tensor);
    io.BindOutput(output_names[0].c_str(), means_tensor);
    io.BindOutput(output_names[1].c_str(), stds_tensor);
    io.BindOutput(output_names[2].c_str(), rnn_out_tensor);
}