#include "rl_controller.hpp"

#include <algorithm>
#include <cmath>
#include <ctime>
#include <fstream>
#include <iostream>
#include <limits>
#include <memory>
#include <random>
#include <tuple>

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
      session(nullptr), io(nullptr), obs_tensor(nullptr), ego_tensor(nullptr),
      neighbors_tensor(nullptr), neighbor_mask_tensor(nullptr),
      rnn_in_tensor(nullptr), means_tensor(nullptr), stds_tensor(nullptr),
      rnn_out_tensor(nullptr), run_opts(nullptr),
      mem_info(Ort::MemoryInfo::CreateCpu(OrtDeviceAllocator, OrtMemTypeCPU)),
      rnn_states_size(0), use_encoder_inputs(false), size(0), r_vis(0),
      rad_eps(0),
      control_limits(xt::zeros<double>({2, 2})) {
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

    if (use_encoder_inputs) {
        xt::xtensor<double, 1> ego;
        xt::xtensor<double, 2> neighbors;
        xt::xtensor<double, 1> neighbor_mask;
        std::tie(ego, neighbors, neighbor_mask) =
            getObservationEnc(curr_state, neighbors_states, neighbors_sizes,
                              goal_state, model_max_obs, window, scale);

        for (size_t i = 0; i < ego.size(); ++i) {
            ego_buf(i) = static_cast<float>(ego(i));
        }
        for (size_t i = 0; i < neighbors.shape(0); ++i) {
            for (size_t j = 0; j < neighbors.shape(1); ++j) {
                neighbors_buf(i, j) = static_cast<float>(neighbors(i, j));
            }
        }
        for (size_t i = 0; i < neighbor_mask.size(); ++i) {
            neighbor_mask_buf(i) = static_cast<float>(neighbor_mask(i));
        }
    } else {
        xt::xtensor<double, 1> obs =
            getObservation(curr_state, neighbors_states, neighbors_sizes,
                           goal_state, model_max_obs, window, scale);

        for (size_t i = 0; i < obs.size(); ++i) {
            obs_buf(i) = static_cast<float>(obs(i));
        }
    }

    session.Run(run_opts, io);
    double linear_speed = means_buf[0];
    linear_speed = ((linear_speed + 1.0) *
                    (control_limits[{0, 1}] - control_limits[{0, 0}]) / 2.0) +
                   control_limits[{0, 0}];
    linear_speed = std::clamp(linear_speed, control_limits[{0, 0}],
                              control_limits[{0, 1}]);

    double angular_speed = means_buf[1];
    angular_speed =
        ((angular_speed + 1.0) *
         (control_limits[{1, 1}] - control_limits[{1, 0}]) / 2.0) +
        control_limits[{1, 0}];
    angular_speed = std::clamp(angular_speed, control_limits[{1, 0}],
                               control_limits[{1, 1}]);

    xt::xtensor<double, 1> control = {linear_speed, angular_speed};

    std::copy(rnn_out_buf.begin(), rnn_out_buf.end(), rnn_in_buf.begin());
    return control;
}

void mppirl::RLController::setAgentParams(
    const std::shared_ptr<BaseAgentParams> &ag_params) {

    size  = ag_params->size;
    r_vis = ag_params->r_vis;
    scale = 0.03 / (size + rad_eps);

    if (auto diff_drive_params =
            std::dynamic_pointer_cast<DiffDriveAgentParams>(ag_params)) {
        control_limits[{0, 0}] = diff_drive_params->v_min;
        control_limits[{0, 1}] = diff_drive_params->v_max;
        control_limits[{1, 0}] = diff_drive_params->w_min;
        control_limits[{1, 1}] = diff_drive_params->w_max;
    } else if (auto car_like_params =
                   std::dynamic_pointer_cast<CarLikeAgentParams>(ag_params)) {
        control_limits[{0, 0}] = car_like_params->v_min;
        control_limits[{0, 1}] = car_like_params->v_max;
        control_limits[{1, 0}] = car_like_params->phi_min;
        control_limits[{1, 1}] = car_like_params->phi_max;
    }
}

void mppirl::RLController::setAlgParams(
    const std::shared_ptr<BaseAlgParams> &alg_params) {
    auto curr_alg_params = std::dynamic_pointer_cast<RLParams>(alg_params);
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
    input_shapes.clear();
    for (std::size_t i = 0; i < session.GetInputCount(); i++) {
        input_names.emplace_back(
            session.GetInputNameAllocated(i, allocator).get());
        input_shapes.emplace_back(
            session.GetInputTypeInfo(i).GetTensorTypeAndShapeInfo().GetShape());
    }

    int ego_input = -1;
    int neighbors_input = -1;
    int neighbor_mask_input = -1;
    int obs_input = -1;
    int rnn_input = -1;
    for (std::size_t i = 0; i < input_names.size(); ++i) {
        if (input_names[i] == "ego") {
            ego_input = static_cast<int>(i);
        } else if (input_names[i] == "neighbors") {
            neighbors_input = static_cast<int>(i);
        } else if (input_names[i] == "neighbor_mask") {
            neighbor_mask_input = static_cast<int>(i);
        } else if (input_names[i] == "obs") {
            obs_input = static_cast<int>(i);
        } else if (input_names[i] == "rnn_states") {
            rnn_input = static_cast<int>(i);
        }
    }

    use_encoder_inputs =
        ego_input >= 0 && neighbors_input >= 0 && neighbor_mask_input >= 0;
    rnn_states_size = input_shapes[rnn_input][1];
    model_max_obs = use_encoder_inputs ? input_shapes[neighbors_input][1]
                                       : (input_shapes[obs_input][1]-2)/2;

    for (auto &inp : input_shapes) {
        for (auto &s : inp) {
            if (s < 0) {
                s = 1;
            }
        }
    }

    std::vector<std::string> output_names;

    output_names.reserve(session.GetOutputCount());
    output_shapes.clear();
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

    if (use_encoder_inputs) {
        ego_buf = xt::zeros<float>(
            {static_cast<size_t>(input_shapes[ego_input][1])});
        neighbors_buf = xt::zeros<float>(
            {static_cast<size_t>(input_shapes[neighbors_input][1]),
             static_cast<size_t>(input_shapes[neighbors_input][2])});
        neighbor_mask_buf = xt::zeros<float>(
            {static_cast<size_t>(input_shapes[neighbor_mask_input][1])});
    } else {
        obs_buf = xt::zeros<float>(
            {static_cast<size_t>(input_shapes[obs_input][1])});
    }
    rnn_in_buf  = xt::zeros<float>({rnn_states_size});
    means_buf   = xt::zeros<float>({output_shapes[0][1]});
    stds_buf    = xt::zeros<float>({output_shapes[1][1]});
    rnn_out_buf = xt::zeros<float>({rnn_states_size});

    if (use_encoder_inputs) {
        ego_tensor = Ort::Value::CreateTensor<float>(
            mem_info, ego_buf.data(), ego_buf.size(),
            input_shapes[ego_input].data(), input_shapes[ego_input].size());
        neighbors_tensor = Ort::Value::CreateTensor<float>(
            mem_info, neighbors_buf.data(), neighbors_buf.size(),
            input_shapes[neighbors_input].data(),
            input_shapes[neighbors_input].size());
        neighbor_mask_tensor = Ort::Value::CreateTensor<float>(
            mem_info, neighbor_mask_buf.data(), neighbor_mask_buf.size(),
            input_shapes[neighbor_mask_input].data(),
            input_shapes[neighbor_mask_input].size());
    } else {
        obs_tensor = Ort::Value::CreateTensor<float>(
            mem_info, obs_buf.data(), obs_buf.size(),
            input_shapes[obs_input].data(), input_shapes[obs_input].size());
    }
    rnn_in_tensor = Ort::Value::CreateTensor<float>(
        mem_info, rnn_in_buf.data(), rnn_in_buf.size(),
        input_shapes[rnn_input].data(), input_shapes[rnn_input].size());
    means_tensor = Ort::Value::CreateTensor<float>(
        mem_info, means_buf.data(), means_buf.size(), output_shapes[0].data(),
        output_shapes[0].size());
    stds_tensor = Ort::Value::CreateTensor<float>(
        mem_info, stds_buf.data(), stds_buf.size(), output_shapes[1].data(),
        output_shapes[1].size());
    rnn_out_tensor = Ort::Value::CreateTensor<float>(
        mem_info, rnn_out_buf.data(), rnn_out_buf.size(),
        output_shapes[2].data(), output_shapes[2].size());

    if (use_encoder_inputs) {
        io.BindInput(input_names[ego_input].c_str(), ego_tensor);
        io.BindInput(input_names[neighbor_mask_input].c_str(),
                     neighbor_mask_tensor);
        io.BindInput(input_names[neighbors_input].c_str(), neighbors_tensor);
    } else {
        io.BindInput(input_names[obs_input].c_str(), obs_tensor);
    }
    io.BindInput(input_names[rnn_input].c_str(), rnn_in_tensor);
    io.BindOutput(output_names[0].c_str(), means_tensor);
    io.BindOutput(output_names[1].c_str(), stds_tensor);
    io.BindOutput(output_names[2].c_str(), rnn_out_tensor);
}
