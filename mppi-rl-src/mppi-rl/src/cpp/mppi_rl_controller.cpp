#include "mppi_rl_controller.hpp"
#include "adjust_distribution.hpp"
#include "mppi_orca_controller.hpp"
#include "utils.hpp"
#include "xtensor/xslice.hpp"
#include "xtensor/xtensor_forward.hpp"
#include <algorithm>
#include <cstddef>
#include <iomanip>
#include <ostream>
#include <tuple>

namespace mppirl {
MPPIRLController::MPPIRLController(size_t a_id)
    : mppirl::MPPIORCAController(a_id),
      env(ORT_LOGGING_LEVEL_WARNING, "mppi_rl_controller"), session_options(),
      session(nullptr), io(nullptr), obs_tensor(nullptr), ego_tensor(nullptr),
      neighbors_tensor(nullptr), neighbor_mask_tensor(nullptr),
      rnn_in_tensor(nullptr), means_tensor(nullptr), stds_tensor(nullptr),
      rnn_out_tensor(nullptr), run_opts(nullptr),
      mem_info(Ort::MemoryInfo::CreateCpu(OrtDeviceAllocator, OrtMemTypeCPU)),
      rnn_states_size(0), use_encoder_inputs(false) {

    session_options.SetIntraOpNumThreads(1);
    session_options.SetInterOpNumThreads(1);
    session_options.SetExecutionMode(ORT_SEQUENTIAL);
    session_options.EnableCpuMemArena();
    session_options.SetGraphOptimizationLevel(ORT_ENABLE_ALL);
    session_options.DisableProfiling();
}

void MPPIRLController::setAlgParams(
    const std::shared_ptr<BaseAlgParams> &alg_params) {
    MPPIORCAController::setAlgParams(alg_params);

    auto mppi_rl_params = std::dynamic_pointer_cast<MPPIRLParams>(alg_params);

    double rl_percent = mppi_rl_params->rl_percent;
    rl_batches   = static_cast<size_t>(std::round(batch_size * rl_percent));
    mppi_batches = batch_size - rl_batches;

    weights_path = mppi_rl_params->weights_path;

    rnn_states_size = 0;
    if (rl_batches > 0) {
        setupModel();
    }
    use_chebyshev_rl     = mppi_rl_params->use_chebyshev_rl;
    constraints_max_time = mppi_rl_params->constraints_max_time;
    scale                = 0.03 / (agent_size);
    window               = mppi_rl_params->window * scale;

    reset();
}

void MPPIRLController::setAgentParams(
    const std::shared_ptr<BaseAgentParams> &ag_params) {
    MPPIORCAController::setAgentParams(ag_params);
    scale = 0.03 / (agent_size);
}

void MPPIRLController::resetControlSeq() {
    MPPIORCAController::resetControlSeq();

    control_sequence_rl =
        xt::empty<double>({time_steps - 1, dyn_model->controlDim()});
    xt::view(control_sequence_rl, xt::all(), xt::all()) = initial_values;

    control_sequence_rl_std =
        xt::empty<double>({time_steps - 1, dyn_model->controlDim()});
}

void MPPIRLController::resetTrajectories() {

    MPPIORCAController::resetTrajectories();

    control_sequence_rl =
        xt::empty<double>({time_steps - 1, dyn_model->controlDim()});
    control_sequence_rl_std =
        xt::empty<double>({time_steps - 1, dyn_model->controlDim()});
    control_sequence_rl_std = xt::broadcast(xt::diagonal(sample_std),
                                            control_sequence_rl_std.shape());
}

void MPPIRLController::setupModel() {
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

    int ego_input           = -1;
    int neighbors_input     = -1;
    int neighbor_mask_input = -1;
    int obs_input           = -1;
    int rnn_input           = -1;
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
    model_max_obs   = use_encoder_inputs ? input_shapes[neighbors_input][1]
                                         : (input_shapes[obs_input][1] - 2) / 2;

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
        ego_buf =
            xt::zeros<float>({static_cast<size_t>(input_shapes[ego_input][1])});
        neighbors_buf = xt::zeros<float>(
            {static_cast<size_t>(input_shapes[neighbors_input][1]),
             static_cast<size_t>(input_shapes[neighbors_input][2])});
        neighbor_mask_buf = xt::zeros<float>(
            {static_cast<size_t>(input_shapes[neighbor_mask_input][1])});
    } else {
        obs_buf =
            xt::zeros<float>({static_cast<size_t>(input_shapes[obs_input][1])});
    }
    rnn_in_buf  = xt::zeros<float>({rnn_states_size});
    means_buf   = xt::zeros<float>({output_shapes[0][1]});
    stds_buf    = xt::zeros<float>({output_shapes[1][1]});
    rnn_out_buf = xt::zeros<float>({rnn_states_size});
    rnn_out_buf_prev = xt::zeros<float>({rnn_states_size});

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

void MPPIRLController::updateSamplingParameters() {

    curr_linear_constraints = mppirl::computeLinearConstraintsForState(
        curr_initial_state, curr_initial_vel, curr_neighbors_states,
        curr_neighbors_vel, curr_neighbors_sizes, orca_params);

    if (mppi_batches > 0) {
        computeInitialControlSequence(control_sequence, control_sequence_std,
                                      false);
    }
    if (rl_batches > 0) {
        std::copy(rnn_out_buf_prev.begin(), rnn_out_buf_prev.end(),
                  rnn_in_buf.begin());
        computeInitialControlSequence(control_sequence_rl,
                                      control_sequence_rl_std, true);
    }
}

std::tuple<xt::xtensor<double, 1>, xt::xtensor<double, 1>>
MPPIRLController::doRLStep(size_t t, const xt::xtensor<double, 1> &state,
                           const xt::xtensor<double, 2> neighbors_states) {

    xt::xtensor<double, 1> u_curr, std_curr;

    if (use_encoder_inputs) {
        xt::xtensor<double, 1> ego;
        xt::xtensor<double, 2> neighbors;
        xt::xtensor<double, 1> neighbor_mask;
        std::tie(ego, neighbors, neighbor_mask) =
            getObservationEnc(state, neighbors_states, curr_neighbors_sizes,
                              curr_goal_state, model_max_obs, window, scale);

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

        for (size_t i = 0; i < rnn_out_buf.size(); ++i) {
            rnn_in_buf[i] = snapDistributionValue(rnn_in_buf[i], 1e-5);
        }
    } else {
        xt::xtensor<double, 1> obs =
            getObservation(state, neighbors_states, curr_neighbors_sizes,
                           curr_goal_state, model_max_obs, window, scale);

        for (size_t i = 0; i < obs.size(); ++i) {
            obs_buf(i) = static_cast<float>(obs(i));
        }

        for (size_t i = 0; i < rnn_out_buf.size(); ++i) {
            rnn_in_buf[i] = snapDistributionValue(rnn_in_buf[i], 1e-5);
        }
    }

    session.Run(run_opts, io);

    double linear_speed = snapDistributionValue(means_buf[0], 1e-5);

    linear_speed = ((linear_speed + 1) *
                    (control_limits[{0, 1}] - control_limits[{0, 0}]) / 2) +
                   control_limits[{0, 0}];

    linear_speed = std::clamp(linear_speed, control_limits[{0, 0}],
                              control_limits[{0, 1}]);

    double angular_speed = snapDistributionValue(means_buf[1], 1e-5);

    angular_speed = ((angular_speed + 1) *
                     (control_limits[{1, 1}] - control_limits[{1, 0}]) / 2) +
                    control_limits[{1, 0}];

    angular_speed = std::clamp(angular_speed, control_limits[{1, 0}],
                               control_limits[{1, 1}]);

    double linear_std  = stds_buf[0];
    double angular_std = stds_buf[1];
    linear_std         = snapDistributionValue(linear_std, 1e-5);
    angular_std        = snapDistributionValue(angular_std, 1e-5);
    if (t == 0) {
        std::copy(rnn_out_buf.begin(), rnn_out_buf.end(),
                  rnn_out_buf_prev.begin());
    }

    std::copy(rnn_out_buf.begin(), rnn_out_buf.end(), rnn_in_buf.begin());

    return {{linear_speed, angular_speed}, {linear_std, angular_std}};
}

void MPPIRLController::computeInitialControlSequence(
    xt::xtensor<double, 2> &curr_control_sequence,
    xt::xtensor<double, 2> &curr_control_sequence_std, bool use_rl) {

    xt::xtensor<double, 1> curr_state =
        xt::view(curr_initial_state, xt::range(0, dyn_model->stateDim()));
    xt::xtensor<double, 1> curr_vel =
        xt::view(curr_initial_vel, xt::range(0, dyn_model->positionDim()));
    xt::xtensor<double, 2> neighbors_states_predicted;
    xt::xtensor<double, 1> u_curr, std_curr;
    bool feasible       = false;
    size_t predict_time = use_rl ? time_steps - 1 : constraints_max_time;
    bool use_chebyshev  = use_rl ? use_chebyshev_rl : use_chebyshev_mppi;

    for (size_t t = 0; t < predict_time; ++t) {

        neighbors_states_predicted =
            xt::view(neighbors_traj, xt::range(0, neighbors_num), t, xt::all());

        if (use_rl) {
            std::tie(u_curr, std_curr) =
                doRLStep(t, curr_state, neighbors_states_predicted);
        } else {
            u_curr   = xt::view(curr_control_sequence, t, xt::all());
            std_curr = xt::view(curr_control_sequence_std, t, xt::all());
        }

        if (t < constraints_max_time) {
            auto linear_constraints =
                (t == 0) ? curr_linear_constraints
                         : computeLinearConstraintsForState(
                               curr_state, curr_vel, neighbors_states_predicted,
                               curr_neighbors_vel, curr_neighbors_sizes,
                               orca_params);

            auto prev_u   = xt::eval(u_curr);
            auto prev_std = xt::eval(std_curr);

            std::tie(feasible, u_curr, std_curr) = computeNewDistribution(
                agent_id, curr_state, u_curr, std_curr, linear_constraints,
                control_limits, control_noise_std, noise_in_control, k_alpha,
                k_alpha2, use_chebyshev);
        }

        xt::view(curr_control_sequence, t, xt::all())     = u_curr;
        xt::view(curr_control_sequence_std, t, xt::all()) = std_curr;

        auto dx = dyn_model->shift(curr_state, dt) +
                  dyn_model->dynamic(curr_state, u_curr, dt);

        curr_state = curr_state + dx;

        curr_vel = xt::view(dx, xt::range(0, dyn_model->positionDim())) / dt;
    }
}

void MPPIRLController::generateSamples() {

    samples = xt::random::randn<double>(
        {batch_size, time_steps - 1, dyn_model->controlDim()}, 0, 1, eng);

    auto mppi_stds_broadcasted = xt::expand_dims(control_sequence_std, 0);
    auto rl_stds_broadcasted   = xt::expand_dims(control_sequence_rl_std, 0);

    xt::view(samples, xt::range(0, mppi_batches), xt::all(), xt::all()) =
        xt::view(samples, xt::range(0, mppi_batches), xt::all(), xt::all()) *
        mppi_stds_broadcasted;

    xt::view(samples, xt::range(mppi_batches, batch_size), xt::all(),
             xt::all()) = xt::view(samples, xt::range(mppi_batches, batch_size),
                                   xt::all(), xt::all()) *
                          rl_stds_broadcasted;
}

void MPPIRLController::updateControl() {
    xt::view(sampled_controls, xt::range(0, mppi_batches), xt::all(),
             xt::all()) =
        xt::view(samples, xt::range(0, mppi_batches), xt::all(), xt::all()) +
        control_sequence;
    xt::view(sampled_controls, xt::range(mppi_batches, batch_size), xt::all(),
             xt::all()) = xt::view(samples, xt::range(mppi_batches, batch_size),
                                   xt::all(), xt::all()) +
                          control_sequence_rl;
}

void MPPIRLController::controlCost() {
    auto inv_sigma = 1.0 / xt::square(control_noise_std);
    auto term1     = xt::sum(xt::square(sampled_controls) * inv_sigma, {1, 2});
    auto term2 = 2.0 * xt::sum(sampled_controls * samples * inv_sigma, {1, 2});
    auto orig_var = xt::square(control_noise_std);

    xt::xtensor<double, 1> term3 = xt::zeros<double>({batch_size});

    auto mppi_new_var      = xt::square(control_sequence_std);
    auto mppi_new_var_safe = xt::maximum(mppi_new_var, 1e-10);
    auto mppi_factor       = 1.0 - (orig_var / mppi_new_var_safe);

    auto mppi_samples =
        xt::view(samples, xt::range(0, mppi_batches), xt::all(), xt::all());

    auto mppi_term3 =
        xt::sum((xt::square(mppi_samples) * inv_sigma) * mppi_factor, {1, 2});

    xt::view(term3, xt::range(0, mppi_batches)) = mppi_term3;

    auto rl_new_var      = xt::square(control_sequence_rl_std);
    auto rl_new_var_safe = xt::maximum(rl_new_var, 1e-10);
    auto rl_factor       = 1.0 - (orig_var / rl_new_var_safe);

    auto rl_samples = xt::view(samples, xt::range(mppi_batches, batch_size),
                               xt::all(), xt::all());
    auto rl_term3 =
        xt::sum((xt::square(rl_samples) * inv_sigma) * rl_factor, {1, 2});
    xt::view(term3, xt::range(mppi_batches, batch_size)) = rl_term3;
    traj_costs +=
        (0.5 * mppi_gamma * (term1 + term2)) + (0.5 * mppi_lambda * term3);
}

} // namespace mppirl
