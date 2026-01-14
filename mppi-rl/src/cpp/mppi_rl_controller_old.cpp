#include "mppi_rl_controller_old.hpp"
#include "utils.hpp"
#include "xtensor/xbuilder.hpp"
#include "xtensor/xslice.hpp"

#include <chrono>
#include <cstddef>
#include <iomanip>
#include <tuple>
#include <unistd.h>
#include <vector>

#include <ortools/linear_solver/linear_solver.h>
#include <xtensor-blas/xlinalg.hpp>
#include <xtensor/xarray.hpp>
#include <xtensor/xfixed.hpp>
#include <xtensor/xio.hpp>
#include <xtensor/xmath.hpp>
#include <xtensor/xrandom.hpp>
#include <xtensor/xvectorize.hpp>
#include <xtensor/xview.hpp>

namespace mppirl {

MPPIRLControllerOld::MPPIRLControllerOld(size_t a_id)
    : mppirl::IController(a_id),
      env(ORT_LOGGING_LEVEL_WARNING, "mppi_rl_controller_old"),
      session_options(), session(nullptr), io(nullptr), obs_tensor(nullptr),
      rnn_in_tensor(nullptr), means_tensor(nullptr), stds_tensor(nullptr),
      rnn_out_tensor(nullptr), run_opts(nullptr),
      mem_info(Ort::MemoryInfo::CreateCpu(OrtDeviceAllocator, OrtMemTypeCPU)) {

    session_options.SetIntraOpNumThreads(1);
    session_options.SetExecutionMode(ORT_SEQUENTIAL);
    session_options.EnableCpuMemArena();
    session_options.SetGraphOptimizationLevel(ORT_ENABLE_ALL);
    session_options.DisableProfiling();

    // xt::random::seed(a_id);

    eng                = xt::random::default_engine_type(a_id);
    dyn_model          = std::make_shared<BaseDynamics>();
    initial_values     = xt::zeros<double>({0});
    sample_std         = xt::zeros<double>({0, 0});
    curr_initial_state = xt::zeros<double>({0});
    batch_size         = 1;
    time_steps         = 1;
    max_neighbors_num  = 1;

    runtime = std::vector<double>(14, 0.0);
}

auto MPPIRLControllerOld::nextStep(
    const xt::xtensor<double, 1> &curr_state,
    const xt::xtensor<double, 2> &neighbors_states,
    const xt::xtensor<double, 1> &neighbors_sizes,
    const xt::xtensor<double, 1> &goal_state) -> xt::xtensor<double, 1> {

    using std::chrono::duration;
    using std::chrono::duration_cast;
    using std::chrono::high_resolution_clock;
    using std::chrono::milliseconds;

    // auto t1 = high_resolution_clock::now();
    resetTrajectories();
    // auto t2 = high_resolution_clock::now();
    // duration<double, std::milli> ms_double = t2 - t1;
    // runtime[0] += ms_double.count();

    // t1 = high_resolution_clock::now();
    setStates(curr_state, goal_state);
    // t2 = high_resolution_clock::now();
    // ms_double = t2 - t1;
    // runtime[1] += ms_double.count();

    // t1 = high_resolution_clock::now();
    setNeighbors(neighbors_states, neighbors_sizes);
    // t2 = high_resolution_clock::now();
    // ms_double = t2 - t1;
    // runtime[2] += ms_double.count();

    // t1 = high_resolution_clock::now();
    propagateNeighboursTrajectories();
    // t2 = high_resolution_clock::now();
    // ms_double = t2 - t1;
    // runtime[3] += ms_double.count();

    // t1 = high_resolution_clock::now();
    computeInitialControlSequence();
    // t2 = high_resolution_clock::now();
    // ms_double = t2 - t1;
    // runtime[4] += ms_double.count();

    // t1 = high_resolution_clock::now();
    generateSamples();
    // t2 = high_resolution_clock::now();
    // ms_double = t2 - t1;
    // runtime[5] += ms_double.count();

    // t1 = high_resolution_clock::now();
    updateControl();
    // t2 = high_resolution_clock::now();
    // ms_double = t2 - t1;
    // runtime[6] += ms_double.count();

    // t1 = high_resolution_clock::now();
    limitControl();
    // t2 = high_resolution_clock::now();
    // ms_double = t2 - t1;
    // runtime[7] += ms_double.count();

    // t1 = high_resolution_clock::now();
    updateTrajectory();
    // t2 = high_resolution_clock::now();
    // ms_double = t2 - t1;
    // runtime[8] += ms_double.count();

    // t1 = high_resolution_clock::now();
    computeRunningCosts();
    // t2 = high_resolution_clock::now();
    // ms_double = t2 - t1;
    // runtime[9] += ms_double.count();

    // t1 = high_resolution_clock::now();
    computeTerminalCosts();
    // t2 = high_resolution_clock::now();
    // ms_double = t2 - t1;
    // runtime[10] += ms_double.count();

    // t1 = high_resolution_clock::now();
    controlCost();
    // t2 = high_resolution_clock::now();
    // ms_double = t2 - t1;
    // runtime[11] += ms_double.count();

    // t1 = high_resolution_clock::now();
    excludeUnsafeTrajectories();
    // t2 = high_resolution_clock::now();
    // ms_double = t2 - t1;
    // runtime[12] += ms_double.count();

    // t1 = high_resolution_clock::now();
    updateControlSequence();
    // t2 = high_resolution_clock::now();
    // ms_double = t2 - t1;
    // runtime[13] += ms_double.count();

    // auto sumtime = std::accumulate(runtime.begin(), runtime.end(), 0);

    // for (int i = 0; i < runtime.size(); ++i) {
    // 	std::cout << i << " " << runtime[i] << " ms, "
    // 			  << runtime[i] / sumtime * 100 << "% " << std::endl;
    // }
    // std::cout << std::endl;

    return getCurrentControl();
}

void MPPIRLControllerOld::reset() {
    resetTrajectories();
    resetControlSeq();
    resetSamples();
    resetNeighborsTrajectories();
}

xt::xtensor<double, 2> MPPIRLControllerOld::getMainTrajectory() {
    computeMainTrajectory();
    return main_trajectory;
}

xt::xtensor<double, 3> MPPIRLControllerOld::getRolloutTrajectories() {
    // return neighbors_traj;
    return generated_trajectories;
}

void MPPIRLControllerOld::resetTrajectories() {

    generated_trajectories =
        xt::zeros<double>({batch_size, time_steps, dyn_model->stateDim()});
    traj_costs    = xt::zeros<double>({batch_size});
    included_traj = std::vector<size_t>();

    control_sequence_std =
        xt::empty<double>({time_steps - 1, dyn_model->controlDim()});
    control_sequence_std =
        xt::broadcast(xt::diagonal(sample_std), control_sequence_std.shape());
}

void MPPIRLControllerOld::setupModel() {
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

    obs_buf          = xt::zeros<float>({input_shapes[0][1]});
    rnn_in_buf       = xt::zeros<float>({rnn_states_size});
    means_buf        = xt::zeros<float>({output_shapes[0][1]});
    stds_buf         = xt::zeros<float>({output_shapes[1][1]});
    rnn_out_buf      = xt::zeros<float>({rnn_states_size});
    rnn_out_buf_prev = xt::zeros<float>({rnn_states_size});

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

void MPPIRLControllerOld::computeInitialControlSequence() {

    // if (agent_id == 1) std::cout << "AAAAA " << mppi_batches << " " <<
    // rl_batches << std::endl;

    if (mppi_batches > 0) {
        shiftControlSequence();
        computeInitialControlSequence(control_sequence, control_sequence_std,
                                      false);
    }
    if (rl_batches > 0) {
        computeInitialControlSequence(control_sequence_rl,
                                      control_sequence_rl_std, true);
    }
}

void MPPIRLControllerOld::computeInitialControlSequence(
    xt::xtensor<double, 2> &curr_control_sequence,
    xt::xtensor<double, 2> &curr_control_sequence_std, bool use_rl) {

    if (not use_orca) {
        computeBVCLinearConstraintsForState(
            curr_initial_state, curr_neighbors_states, curr_neighbors_sizes);
    }

    xt::xtensor<double, 1> curr_state =
        xt::view(curr_initial_state, xt::range(0, dyn_model->stateDim()));
    xt::xtensor<double, 1> curr_vel;
    if (use_orca) {
        curr_vel = xt::view(
            curr_initial_state,
            xt::range(dyn_model->stateDim(),
                      dyn_model->stateDim() + dyn_model->positionDim()));
    }

    xt::xtensor<double, 2> neighbors_states_predicted;
    xt::xtensor<double, 1> obs;
    std::copy(rnn_out_buf_prev.begin(), rnn_out_buf_prev.end(),
              rnn_in_buf.begin());

    double linear_speed, angular_speed;
    double linear_std, angular_std;
    bool feasible = false;

    // if (agent_id == 1) std::cout << "AAAAA " << use_rl << " " <<
    // use_chebyshev_mppi << " " << use_chebyshev_rl << std::endl;

    size_t predict_time = use_rl ? time_steps - 1 : constraints_max_time;
    bool use_chebyshev  = use_rl ? use_chebyshev_rl : use_chebyshev_mppi;

    for (size_t t = 0; t < predict_time; ++t) {

        neighbors_states_predicted =
            xt::view(neighbors_traj, xt::range(0, neighbors_num), t, xt::all());

        if (use_rl) {

            // if (agent_id == 1)
            //     std::cout << max_obs << " " << curr_state << " "
            //               << neighbors_states_predicted << std::endl;

            auto flipped_curr_state = curr_state;
            flipped_curr_state[2] = flipped_curr_state[2] + std::numbers::pi;
            const double two_pi = 2.0 * std::numbers::pi;
            flipped_curr_state[2] = std::fmod(flipped_curr_state[2] + std::numbers::pi, two_pi);
            if (flipped_curr_state[2] < 0) flipped_curr_state[2] += two_pi;
            flipped_curr_state[2] = flipped_curr_state[2] - std::numbers::pi;


            obs = getObservation(flipped_curr_state, neighbors_states_predicted,
                                 curr_neighbors_sizes, curr_goal_state, max_obs,
                                 window, scale);
            // if (agent_id == 1)
            //     std::cout << obs << std::endl;
            // if (agent_id == 1)
            //     std::cout << xt::sum(rnn_in_buf) << std::endl;

            for (size_t i = 0; i < obs.size(); ++i)
                obs_buf(i) = static_cast<float>(obs(i));

            session.Run(run_opts, io);
            // linear_speed  = means_buf[0];
            linear_speed  = -means_buf[0];

            angular_speed = 2.0f * means_buf[1];
            linear_speed  = std::clamp(linear_speed, control_limits[{0, 0}],
                                       control_limits[{0, 1}]);

            angular_speed = std::clamp(angular_speed, control_limits[{1, 0}],
                                       control_limits[{1, 1}]);

            linear_std  = stds_buf[0];
            angular_std = stds_buf[1];

            if (t == 0) {
                std::copy(rnn_out_buf.begin(), rnn_out_buf.end(),
                          rnn_out_buf_prev.begin());
            }

            std::copy(rnn_out_buf.begin(), rnn_out_buf.end(),
                      rnn_in_buf.begin());

            // if (agent_id == 1) std::cout << linear_speed << " " <<
            // angular_speed << " " << linear_std << " " << angular_std <<
            // std::endl << std::endl; if (agent_id == 1) std::cout << t << "
            // u_curr: " << linear_speed
            // << " std_curr: " << linear_std << std::endl;

        } else {
            linear_speed  = curr_control_sequence[{t, static_cast<size_t>(0)}];
            angular_speed = curr_control_sequence[{t, static_cast<size_t>(1)}];

            linear_std = curr_control_sequence_std[{t, static_cast<size_t>(0)}];
            angular_std =
                curr_control_sequence_std[{t, static_cast<size_t>(1)}];
        }

        if (t < constraints_max_time) {

            if (use_orca) {
                computeORCALinearConstraintsForState(
                    curr_state, curr_vel, neighbors_states_predicted,
                    curr_neighbors_vel, curr_neighbors_sizes);
            }

            std::tie(feasible, linear_speed, linear_std) =
                computeNewDistr(curr_state, {linear_speed, angular_speed},
                                {linear_std, angular_std}, use_chebyshev);

            // if (agent_id == 3) {

            //     // if (linear_constraints.shape(0) != 0) {
            //     std::cout << std::fixed << std::setprecision(10);
            //     std::cout << t << " " << curr_state << " " << linear_speed
            //               << " " << linear_std << " "
            //               << neighbors_states_predicted << " "
            //               << linear_constraints << " " << control_limits << " "
            //               << control_noise_std << " " << noise_in_control << " "
            //               << k_alpha << " " << k_alpha2 << " " << use_chebyshev
            //               << " " << std::endl;
            //     // }
            // }
        }

        curr_control_sequence[{t, static_cast<size_t>(0)}] = linear_speed;
        curr_control_sequence[{t, static_cast<size_t>(1)}] = angular_speed;

        curr_control_sequence_std[{t, static_cast<size_t>(0)}] = linear_std;
        curr_control_sequence_std[{t, static_cast<size_t>(1)}] = angular_std;

        curr_vel = dyn_model->shift(curr_state, dt) +
                   dyn_model->dynamic(curr_state,
                                      xt::view(curr_control_sequence, t), dt);

        curr_state = curr_state + curr_vel;
        curr_vel =
            xt::view(curr_vel, xt::range(0, dyn_model->positionDim())) / dt;
    }
}



void MPPIRLControllerOld::shiftControlSequence() {
    using namespace xt::placeholders;
    xt::view(control_sequence, xt::range(0, time_steps - 1), xt::all()) =
        xt::view(control_sequence, xt::range(1, time_steps), xt::all());
    xt::view(control_sequence, -1, xt::all()) = initial_values;
}

void MPPIRLControllerOld::resetControlSeq() {
    control_sequence =
        xt::empty<double>({time_steps - 1, dyn_model->controlDim()});
    xt::view(control_sequence, xt::all(), xt::all()) = initial_values;

    control_sequence_rl =
        xt::empty<double>({time_steps - 1, dyn_model->controlDim()});
    xt::view(control_sequence_rl, xt::all(), xt::all()) = initial_values;

    control_sequence_std =
        xt::empty<double>({time_steps - 1, dyn_model->controlDim()});
    control_sequence_std =
        xt::broadcast(xt::diagonal(sample_std), control_sequence_std.shape());

    control_sequence_rl_std =
        xt::empty<double>({time_steps - 1, dyn_model->controlDim()});
}

void MPPIRLControllerOld::resetSamples() {
    samples = xt::zeros<double>(
        {batch_size, time_steps - 1, dyn_model->controlDim()});
    sampled_controls = xt::zeros<double>(
        {batch_size, time_steps - 1, dyn_model->controlDim()});
}

void MPPIRLControllerOld::generateSamples() {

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

void MPPIRLControllerOld::updateControl() {
    xt::view(sampled_controls, xt::range(0, mppi_batches), xt::all(),
             xt::all()) =
        xt::view(samples, xt::range(0, mppi_batches), xt::all(), xt::all()) +
        control_sequence;
    xt::view(sampled_controls, xt::range(mppi_batches, batch_size), xt::all(),
             xt::all()) = xt::view(samples, xt::range(mppi_batches, batch_size),
                                   xt::all(), xt::all()) +
                          control_sequence_rl;
}

void MPPIRLControllerOld::limitControl() {
    for (size_t i = 0; i < dyn_model->controlDim(); ++i) {
        auto new_control =
            xt::clip(xt::view(sampled_controls, xt::all(), xt::all(), i),
                     control_limits[{i, static_cast<size_t>(0)}],
                     control_limits[{i, static_cast<size_t>(1)}]);

        auto diff =
            xt::view(sampled_controls, xt::all(), xt::all(), i) - new_control;
        xt::view(samples, xt::all(), xt::all(), i) =
            xt::view(samples, xt::all(), xt::all(), i) - diff;
        xt::view(sampled_controls, xt::all(), xt::all(), i) = new_control;
    }
}

void MPPIRLControllerOld::updateTrajectory(size_t batch, size_t time_step) {
    xt::view(generated_trajectories, batch, time_step + 1) =
        xt::view(generated_trajectories, batch, time_step) +
        dyn_model->shift(xt::view(generated_trajectories, batch, time_step),
                         dt) +
        dyn_model->dynamic(xt::view(generated_trajectories, batch, time_step),
                           xt::view(sampled_controls, batch, time_step), dt);
}

void MPPIRLControllerOld::updateTrajectory() {
    for (size_t time_step = 0; time_step < time_steps - 1; ++time_step) {
        xt::view(generated_trajectories, xt::all(), time_step + 1) =
            xt::view(generated_trajectories, xt::all(), time_step) +
            dyn_model->shift_batch(
                xt::view(generated_trajectories, xt::all(), time_step), dt) +
            dyn_model->dynamic_batch(
                xt::view(generated_trajectories, xt::all(), time_step),
                xt::view(sampled_controls, xt::all(), time_step), dt);
    }
}

// void MPPIRLControllerOld::computeRunningCosts(size_t batch, size_t time_step)
// {
//     commonStateCost(batch, time_step);
//     if (use_ma_cost) {
//         multiAgentCost(batch, time_step);
//     }
//     if (velocity_weight > 0)
//         computeVelocityCost(batch, time_step);
//     if (linear_velocity_weight > 0)
//         computeLinearVelocityCost(batch, time_step);
// }

void MPPIRLControllerOld::computeRunningCosts() {

    commonStateCost();

    if (use_ma_cost)
        multiAgentCost();
    if (velocity_weight > 0)
        computeVelocityCost();
    if (linear_velocity_weight > 0)
        computeLinearVelocityCost();

    jiggleCost();
}

// void MPPIRLControllerOld::computeLinearVelocityCost(size_t batch,
//                                                     size_t time_step) {
//     auto goal_pos    = xt::view(curr_goal_state, xt::range(0, 2));
//     auto current_pos = xt::view(generated_trajectories, batch,
//                                 static_cast<size_t>(0), xt::range(0, 2));
//     auto dist        = xt::linalg::norm(current_pos - goal_pos, 2);
//     if (dist < linear_velocity_close_to_goal_dist) {
//         return;
//     }

//     double v     = sampled_controls(batch, time_step, 0);
//     double max_v = control_limits(0, 1);

//     traj_costs[batch] += (max_v - v) * linear_velocity_weight;
// }

void MPPIRLControllerOld::computeLinearVelocityCost() {
    auto goal_pos    = xt::view(curr_goal_state, xt::range(0, 2));
    auto current_pos = xt::view(curr_initial_state, xt::range(0, 2));
    auto dist        = xt::linalg::norm(current_pos - goal_pos, 2);
    if (dist < linear_velocity_close_to_goal_dist) {
        return;
    }
    constexpr double neg_eps = -1e-5;
    auto v        = xt::view(sampled_controls, xt::all(), xt::all(), 0);
    auto neg_mask = v < neg_eps;
    auto per_step_cost =
        xt::where(neg_mask, xt::square(v) * linear_velocity_weight, 0.0);
    traj_costs +=
        xt::sum(per_step_cost, {1}, xt::evaluation_strategy::immediate);
}

// void MPPIRLControllerOld::computeVelocityCost(size_t batch, size_t time_step)
// {

//     auto goal_pos    = xt::view(curr_goal_state, xt::range(0, 2));
//     auto current_pos = xt::view(generated_trajectories, batch,
//                                 static_cast<size_t>(0), xt::range(0, 2));
//     auto dist        = xt::linalg::norm(current_pos - goal_pos, 2);
//     if (dist < velocity_close_to_goal_dist) {
//         return;
//     }

//     if (time_step == 0)
//         return;

//     auto dx =
//         generated_trajectories[{batch, time_step, static_cast<size_t>(0)}] -
//         generated_trajectories[{batch, time_step - 1,
//         static_cast<size_t>(0)}];
//     auto dy =
//         generated_trajectories[{batch, time_step, static_cast<size_t>(1)}] -
//         generated_trajectories[{batch, time_step - 1,
//         static_cast<size_t>(1)}];

//     auto step_movement = sqrt(dx * dx + dy * dy);
//     if (abs(step_movement) < 0.001) {
//         step_movement = 0.001;
//     }
//     // if (agent_id == 0)
//     // 	std::cout << time_step << " " << (1 / step_movement) *
//     velocity_weight
//     // << std::endl;
//     traj_costs[batch] += (1 / step_movement) * velocity_weight;
// }

void MPPIRLControllerOld::computeVelocityCost() {

    auto goal_pos    = xt::view(curr_goal_state, xt::range(0, 2));
    auto current_pos = xt::view(curr_initial_state, xt::range(0, 2));
    auto dist        = xt::linalg::norm(current_pos - goal_pos, 2);
    if (dist < velocity_close_to_goal_dist) {
        return;
    }

    auto pos_xy_btp =
        xt::view(generated_trajectories, xt::all(), xt::all(), xt::range(0, 2));

    auto delta_xy_btp =
        xt::view(pos_xy_btp, xt::all(), xt::range(1, time_steps), xt::all()) -
        xt::view(pos_xy_btp, xt::all(), xt::range(0, time_steps - 1),
                 xt::all());

    auto step_move_bt = xt::sqrt(xt::sum(xt::square(delta_xy_btp), {2},
                                         xt::evaluation_strategy::immediate));

    auto step_move_clipped_bt = xt::maximum(step_move_bt, 1e-3);

    auto per_step_cost_bt = (1.0 / step_move_clipped_bt) * velocity_weight;

    // if (agent_id == 0)
    // 	std::cout << xt::view(per_step_cost_bt, 0, xt::all()) << std::endl;

    traj_costs +=
        xt::sum(per_step_cost_bt, {1}, xt::evaluation_strategy::immediate);
}

void MPPIRLControllerOld::controlCost() {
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

void MPPIRLControllerOld::commonStateCost(size_t batch, size_t time_step) {
    auto dist = xt::linalg::norm(
        xt::view(generated_trajectories, batch, time_step, xt::range(0, 2)) -
        xt::view(curr_goal_state, xt::range(0, 2)));

    traj_costs[batch] += dist_to_goal_weight * dist;
}

void MPPIRLControllerOld::commonStateCost() {

    const std::size_t B  = generated_trajectories.shape(0);
    const std::size_t T  = generated_trajectories.shape(1);
    constexpr double eps = 1e-12;

    auto goal_p = xt::view(curr_goal_state, xt::range(0, 2));
    auto start_bp =
        xt::view(generated_trajectories, xt::all(), 0, xt::range(0, 2));

    auto g_vec_bp = goal_p - start_bp;
    auto g_len_b  = xt::sqrt(
        xt::sum(xt::square(g_vec_bp), {1}, xt::evaluation_strategy::immediate));
    auto far_mask_b    = g_len_b > 0.3; // TODO: param
    auto g_len_safe_b1 = xt::expand_dims(xt::maximum(g_len_b, eps), 1);
    auto g_norm_bp     = g_vec_bp / g_len_safe_b1;
    auto lookahead_bp  = start_bp + lookahead_distance * g_norm_bp;
    auto goal_bp       = xt::broadcast(goal_p, {B, std::size_t(2)});

    auto target_bp =
        xt::where(xt::expand_dims(far_mask_b, 1), lookahead_bp, goal_bp);

    auto pos_btp =
        view(generated_trajectories, xt::all(), xt::all(), xt::range(0, 2));
    auto target_b1p = xt::view(target_bp, xt::all(), xt::newaxis(), xt::all());
    auto diff_btp   = target_b1p - pos_btp;
    auto dists_bt   = xt::sqrt(xt::sum(xt::square(diff_btp), {2}));

    traj_costs = dist_to_goal_weight * xt::sum(dists_bt, {1});
}

void MPPIRLControllerOld::jiggleCost() {


    auto goal_pos    = xt::view(curr_goal_state, xt::range(0, 2));
    auto current_pos = xt::view(curr_initial_state, xt::range(0, 2));
    auto dist        = xt::linalg::norm(current_pos - goal_pos, 2);
    if (dist < velocity_close_to_goal_dist) {
        return;
    }

    auto pos_xy_btp = xt::view(generated_trajectories, xt::all(), xt::all(),
                               xt::range(0, dyn_model->positionDim()));


    xt::xtensor<double, 3> vel_btp =
        xt::zeros<double>({batch_size, time_steps, dyn_model->positionDim()});
    xt::view(vel_btp, xt::all(), 0, xt::all()) =
        xt::view(curr_initial_vel, xt::all());

    xt::view(vel_btp, xt::all(), xt::range(1, time_steps), xt::all()) =
        xt::view(pos_xy_btp, xt::all(), xt::range(1, time_steps), xt::all()) -
        xt::view(pos_xy_btp, xt::all(), xt::range(0, time_steps - 1),
                 xt::all()) /
            dt;


    size_t steps_into_account = 1;

    auto curr_vels_btp =
        xt::view(vel_btp, xt::all(), xt::range(1, steps_into_account+1), xt::all());
    auto prev_vels_btp =
        xt::view(vel_btp, xt::all(), xt::range(0, steps_into_account), xt::all());
    auto dot_bt = xt::sum(curr_vels_btp * prev_vels_btp, {-1});

    auto curr_speed_bt = xt::sqrt(xt::sum(xt::square(curr_vels_btp), {-1}));
    auto prev_speed_bt = xt::sqrt(xt::sum(xt::square(prev_vels_btp), {-1}));

    auto diff_dir_bt = dot_bt < -1e-5;

    auto sign_bt = xt::where(diff_dir_bt, -1, 1);

    auto diff_bt       = prev_speed_bt - sign_bt * curr_speed_bt;
    auto neg_diff_bt   = xt::where(diff_bt < 0.0 & sign_bt > 0, 0, diff_bt);
    auto jiggle_cost_b = xt::sum(neg_diff_bt, 1);
    traj_costs += 50 * jiggle_cost_b;
}


void MPPIRLControllerOld::computeTerminalCosts(size_t batch) {
    commonTerminalCost(batch);
}

void MPPIRLControllerOld::computeTerminalCosts() { commonTerminalCost(); }

void MPPIRLControllerOld::commonTerminalCost(size_t batch) {

    auto last_pos =
        xt::view(generated_trajectories, batch, -1, xt::range(0, 2));
    auto goal_pos = xt::view(curr_goal_state, xt::range(0, 2));
    auto goal_vector =
        goal_pos - xt::view(generated_trajectories, batch, 0, xt::range(0, 2));
    double goal_vector_len = xt::linalg::norm(goal_vector, 2);

    double xy_goal_tolerance = 0.3;

    double dist = 0.0;
    if (goal_vector_len > lookahead_distance) {
        auto curr_goal_pos =
            xt::view(generated_trajectories, batch, 0, xt::range(0, 2)) +
            lookahead_distance * (goal_vector / goal_vector_len);

        dist = xt::linalg::norm(last_pos - curr_goal_pos, 2);
    } else {
        dist = xt::linalg::norm(last_pos - goal_pos, 2);
    }

    traj_costs[batch] += terminal_weight * dist;
}

void MPPIRLControllerOld::commonTerminalCost() {

    const std::size_t B  = generated_trajectories.shape(0);
    const std::size_t T  = generated_trajectories.shape(1);
    constexpr double eps = 1e-12;

    auto goal_xy = xt::view(curr_goal_state, xt::range(0, 2));
    auto start_xy =
        xt::view(generated_trajectories, xt::all(), 0, xt::range(0, 2));
    auto last_xy =
        xt::view(generated_trajectories, xt::all(), T - 1, xt::range(0, 2));
    auto gvec = goal_xy - start_xy;
    auto glen = xt::sqrt(
        xt::sum(xt::square(gvec), {1}, xt::evaluation_strategy::immediate));
    auto far_mask          = glen > 0.3; // TODO: param
    auto gden              = xt::expand_dims(xt::maximum(glen, eps), 1);
    auto ghat              = gvec / gden;
    auto lookahead_target  = start_xy + lookahead_distance * ghat;
    auto goal_xy_broadcast = xt::broadcast(goal_xy, {B, std::size_t(2)});
    auto target_xy = xt::where(xt::expand_dims(far_mask, 1), lookahead_target,
                               goal_xy_broadcast);
    auto dists     = xt::sqrt(xt::sum(xt::square(last_xy - target_xy), {1}));
    traj_costs += terminal_weight * dists;
}

void MPPIRLControllerOld::updateControlSequence() {

    auto traj_costs_excl = xt::view(traj_costs, xt::keep(included_traj));

    if (included_traj.size() == 0) {

        control_sequence =
            xt::empty<double>({time_steps - 1, dyn_model->controlDim()});
        xt::view(control_sequence, xt::all(), xt::all()) = initial_values;
        return;
    }

    auto beta = xt::amin(traj_costs_excl, xt::evaluation_strategy::immediate);
    auto eta = xt::sum(xt::exp((-1. / mppi_lambda) * (traj_costs_excl - beta)) +
                       1e-10);
    auto weights =
        xt::eval(xt::exp((-1. / mppi_lambda) * (traj_costs_excl - beta)) / eta);

    auto sampled_controls_excl = xt::view(
        sampled_controls, xt::keep(included_traj), xt::all(), xt::all());

    control_sequence =
        xt::sum(xt::view(weights, xt::all(), xt::newaxis(), xt::newaxis()) *
                    sampled_controls_excl,
                {0}, xt::evaluation_strategy::immediate);
}

auto MPPIRLControllerOld::getCurrentControl() -> xt::xtensor<double, 1> {
    return xt::view(control_sequence, 0);
}

void MPPIRLControllerOld::setAlgParams(
    const std::shared_ptr<BaseAlgParams> &alg_params) {

    auto mppi_rl_params =
        std::dynamic_pointer_cast<MPPIRLOldParams>(alg_params);

    batch_size     = mppi_rl_params->batch_size;
    time_steps     = mppi_rl_params->time_steps;
    sample_mean    = mppi_rl_params->sample_mean;
    sample_std     = xt::sqrt(mppi_rl_params->sample_cov);
    control_limits = mppi_rl_params->control_limits;
    initial_values = mppi_rl_params->initial_values;
    dt             = mppi_rl_params->dt;
    mppi_lambda    = mppi_rl_params->mppi_lambda;
    mppi_gamma     = mppi_rl_params->mppi_gamma;

    control_noise_std = mppi_rl_params->control_noise_std;

    rad_eps                     = mppi_rl_params->rad_eps;
    use_ma_cost                 = mppi_rl_params->use_ma_cost;
    ma_dist_weight              = mppi_rl_params->ma_dist_weight;
    ma_av_dist_weight           = mppi_rl_params->ma_av_dist_weight;
    ma_collision_value          = mppi_rl_params->ma_collision_value;
    ma_dist_threshold           = mppi_rl_params->ma_dist_threshold;
    ma_close_to_goal_dist       = mppi_rl_params->ma_close_to_goal_dist;
    ma_close_to_goal_ts         = mppi_rl_params->ma_close_to_goal_ts;
    max_neighbors_num           = mppi_rl_params->max_neighbors_num;
    dist_to_goal_weight         = mppi_rl_params->dist_to_goal_weight;
    terminal_weight             = mppi_rl_params->terminal_weight;
    velocity_weight             = mppi_rl_params->velocity_weight;
    velocity_close_to_goal_dist = mppi_rl_params->velocity_close_to_goal_dist;

    linear_velocity_weight = mppi_rl_params->linear_velocity_weight;
    linear_velocity_close_to_goal_dist =
        mppi_rl_params->linear_velocity_close_to_goal_dist;

    lookahead_distance = mppi_rl_params->lookahead_distance;

    double rl_percent = mppi_rl_params->rl_percent;
    rl_batches   = static_cast<size_t>(std::round(batch_size * rl_percent));
    mppi_batches = batch_size - rl_batches;

    weights_path = mppi_rl_params->weights_path;
    max_obs      = mppi_rl_params->max_obs;

    if (rl_batches > 0) {
        setupModel();
    }

    orca_params.time_boundary = mppi_rl_params->orca_time_boundary;
    orca_params.responsibility_factor =
        mppi_rl_params->orca_responsibility_factor;
    orca_params.opt_zero_vel   = mppi_rl_params->orca_opt_zero_vel;
    orca_params.ignore_radius  = mppi_rl_params->orca_ignore_radius;
    orca_params.agent_size     = agent_size + rad_eps;
    orca_params.agents_max_num = max_neighbors_num;
    orca_params.time_step      = dt;
    k_alpha                    = mppi_rl_params->k_alpha;
    k_alpha2                   = mppi_rl_params->k_alpha2;
    constraints_max_time       = mppi_rl_params->constraints_max_time;
    use_chebyshev_rl           = mppi_rl_params->use_chebyshev_rl;
    use_chebyshev_mppi         = mppi_rl_params->use_chebyshev_mppi;
    use_orca                   = true;
    exclude_trajectories       = mppi_rl_params->exclude_trajectories;
    noise_in_control           = mppi_rl_params->noise_in_control;

    scale  = 0.03 / (agent_size);
    window = mppi_rl_params->window * scale;
    reset();
}

void MPPIRLControllerOld::setAgentParams(
    const std::shared_ptr<BaseAgentParams> &ag_params) {
    agent_size = ag_params->size;
    r_vis      = ag_params->r_vis;
    dyn_model  = getDynamics(ag_params);

    scale = 0.03 / (agent_size);

    if (initial_values.shape(0) != dyn_model->controlDim()) {
        initial_values = xt::zeros<double>({dyn_model->controlDim()});
    }

    if (sample_std.shape(0) != dyn_model->controlDim()) {
        sample_std = xt::zeros<double>(
            {dyn_model->controlDim(), dyn_model->controlDim()});
    }

    orca_params.agent_size = agent_size + rad_eps;

    reset();
}

void MPPIRLControllerOld::propagateNeighboursTrajectories() {

    if (curr_neighbors_states.shape(0) == 0) {
        neighbors_num = 0;
        return;
    }

    const std::size_t pos_dim = dyn_model->positionDim();
    auto pos0     = xt::view(curr_neighbors_states, xt::range(0, neighbors_num),
                             xt::range(0, pos_dim)); // (N,P)
    auto vel      = xt::view(curr_neighbors_states, xt::range(0, neighbors_num),
                             xt::range(pos_dim, xt::placeholders::_)); // (N,P)
    auto t        = xt::arange<double>(static_cast<double>(time_steps)) * dt;
    auto pos0_ntp = xt::view(pos0, xt::all(), xt::newaxis(), xt::all());
    auto vel_ntp  = xt::view(vel, xt::all(), xt::newaxis(), xt::all());
    auto t_ntp    = xt::view(t, xt::newaxis(), xt::all(), xt::newaxis());
    xt::view(neighbors_traj, xt::range(0, neighbors_num), xt::all(),
             xt::all()) = pos0_ntp + vel_ntp * t_ntp;
}

void MPPIRLControllerOld::resetNeighborsTrajectories() {
    neighbors_traj = xt::zeros<double>(
        {max_neighbors_num, time_steps, dyn_model->positionDim()});
}

void MPPIRLControllerOld::setStates(const xt::xtensor<double, 1> &initial_state,
                                    const xt::xtensor<double, 1> &goal_state) {
    curr_initial_state = initial_state;
    curr_initial_vel =
        xt::view(curr_initial_state,
                 xt::range(dyn_model->stateDim(),
                           dyn_model->stateDim() + dyn_model->positionDim()));
    curr_goal_state = goal_state;

    xt::view(generated_trajectories, xt::all(), 0) =
        xt::view(curr_initial_state, xt::range(0, dyn_model->stateDim()));
}

void MPPIRLControllerOld::setNeighbors(
    const xt::xtensor<double, 2> &neighbors_states,
    const xt::xtensor<double, 1> &neighbors_sizes) {

    neighbors_num = (max_neighbors_num > neighbors_states.shape(0))
                        ? neighbors_states.shape(0)
                        : max_neighbors_num;
    curr_neighbors_states =
        xt::view(neighbors_states, xt::range(0, neighbors_num), xt::all());
    curr_neighbors_sizes =
        xt::view(neighbors_sizes, xt::range(0, neighbors_num));
    curr_neighbors_vel = xt::view(
        neighbors_states, xt::range(0, neighbors_num),
        xt::range(dyn_model->positionDim(), 2 * dyn_model->positionDim()));
}

void MPPIRLControllerOld::multiAgentCost(size_t batch, size_t time_step) {

    if (neighbors_num == 0)
        return;

    auto curr_pos =
        xt::view(curr_initial_state, xt::range(0, dyn_model->positionDim()));

    auto goal_pos  = xt::view(curr_goal_state, xt::range(0, 2));
    auto goal_dist = xt::linalg::norm(curr_pos - goal_pos, 2);
    if (goal_dist < ma_close_to_goal_dist and time_step > ma_close_to_goal_ts)
        return;

    double min_dist = std::numeric_limits<double>::max();
    // TODO: Optimize using kd-tree
    for (int agent = 0; agent < neighbors_num; ++agent) {
        double dist = xt::linalg::norm(
            xt::view(neighbors_traj, agent, time_step, xt::all()) -
                xt::view(generated_trajectories, batch, time_step,
                         xt::range(0, dyn_model->positionDim())),
            2);
        if (dist < min_dist)
            min_dist = dist;

        auto neighbor_size = curr_neighbors_sizes[agent];

        if (dist < ((neighbor_size + agent_size) + 2 * rad_eps)) {
            traj_costs[batch] = ma_collision_value;
            return;
        }
    }

    if (min_dist > ma_dist_threshold)
        return;
    traj_costs[batch] += ma_dist_weight * (1 / (min_dist));
}

void MPPIRLControllerOld::multiAgentCost() {

    // if (neighbors_num == 0)
    //     return;

    // constexpr double eps = 1e-9;

    // auto goal_xy =
    //     xt::view(curr_goal_state, xt::range(0, dyn_model->positionDim()));
    // auto ego_now =
    //     xt::view(curr_initial_state, xt::range(0, dyn_model->positionDim()));

    // double goal_dist = xt::sqrt(xt::sum(xt::square(ego_now - goal_xy)))[0];

    // xt::xtensor<bool, 2> active_bt = xt::ones<bool>({batch_size,
    // time_steps}); if (goal_dist < ma_close_to_goal_dist) {
    //     auto tmask = xt::arange<std::size_t>(time_steps) <=
    //                  static_cast<std::size_t>(ma_close_to_goal_ts);
    //     active_bt = xt::broadcast(tmask, {batch_size, time_steps});
    // }

    // auto ego_btp = xt::view(generated_trajectories, xt::all(), xt::all(),
    //                         xt::range(0, dyn_model->positionDim()));
    // auto nb_ntp  = xt::view(neighbors_traj, xt::range(0, neighbors_num),
    //                         xt::all(), xt::range(0,
    //                         dyn_model->positionDim()));
    // auto diff_bntp =
    //     xt::view(ego_btp, xt::all(), xt::newaxis(), xt::all(), xt::all()) -
    //     xt::view(nb_ntp, xt::newaxis(), xt::all(), xt::all(), xt::all());
    // auto dist_bnt = xt::sqrt(xt::sum(xt::square(diff_bntp), {3}));
    // auto nb_sizes = xt::view(curr_neighbors_sizes, xt::all());
    // auto thresh_n = nb_sizes + agent_size + 2.0 * rad_eps;
    // auto collide_bnt =
    //     dist_bnt < xt::view(thresh_n, xt::newaxis(), xt::all(),
    //     xt::newaxis());
    // auto collided_bt      = xt::sum(collide_bnt, {1}) > 0;
    // auto collided_b       = xt::sum(collided_bt, {1}) > 0;
    // auto min_dist_bt      = xt::amin(dist_bnt, {1});
    // auto min_dist_safe_bt = xt::maximum(min_dist_bt, eps);
    // auto near_mask_bt     = (min_dist_bt <= ma_dist_threshold);

    // auto valid_mask_bt = active_bt;

    // auto near_mask_bnt    = (dist_bnt <= ma_dist_threshold);
    // auto dist_clipped_bnt = xt::where(near_mask_bnt, dist_bnt, 0.0);
    // auto sum_dist_bt      = xt::sum(dist_clipped_bnt, {1});
    // auto num_ag_bt        = xt::sum(near_mask_bnt, {1});
    // auto inv_av_dist_bt   = num_ag_bt / sum_dist_bt;

    // auto invdist_bt       = 1.0 / min_dist_safe_bt;
    // auto per_step_cost_bt = xt::where(near_mask_bt & valid_mask_bt,
    //                                   ma_dist_weight * invdist_bt, 0.0);

    // auto per_step_cost_bt_2 = xt::where(
    //     near_mask_bt & valid_mask_bt, ma_av_dist_weight * inv_av_dist_bt,
    //     0.0);

    // auto add_cost_b = xt::sum(per_step_cost_bt, {1});

    // auto add_cost_b_2 = xt::sum(per_step_cost_bt_2, {1});

    // traj_costs = xt::where(
    //     collided_b, traj_costs + add_cost_b + add_cost_b_2 +
    //     ma_collision_value, traj_costs + add_cost_b + add_cost_b_2);

    if (neighbors_num == 0)
        return;

    constexpr double eps = 1e-9;

    auto goal_xy =
        xt::view(curr_goal_state, xt::range(0, dyn_model->positionDim()));
    auto ego_now =
        xt::view(curr_initial_state, xt::range(0, dyn_model->positionDim()));

    auto goal_vec = ego_now - goal_xy;

    double goal_dist = xt::sqrt(xt::sum(xt::square(goal_vec)))[0];

    xt::xtensor<bool, 2> active_bt = xt::ones<bool>({batch_size, time_steps});
    if (goal_dist < ma_close_to_goal_dist) {
        auto tmask = xt::arange<std::size_t>(time_steps) <=
                     static_cast<std::size_t>(ma_close_to_goal_ts);
        active_bt = xt::broadcast(tmask, {batch_size, time_steps});
    }

    auto ego_btp = xt::view(generated_trajectories, xt::all(), xt::all(),
                            xt::range(0, dyn_model->positionDim()));
    auto nb_ntp  = xt::view(neighbors_traj, xt::range(0, neighbors_num),
                            xt::all(), xt::range(0, dyn_model->positionDim()));
    auto diff_bntp =
        xt::view(nb_ntp, xt::newaxis(), xt::all(), xt::all(), xt::all()) -
        xt::view(ego_btp, xt::all(), xt::newaxis(), xt::all(), xt::all());
    auto dist_bnt = xt::sqrt(xt::sum(xt::square(diff_bntp), {3}));
    auto nb_sizes = xt::view(curr_neighbors_sizes, xt::all());
    auto thresh_n = nb_sizes + agent_size + 2.0 * rad_eps;
    auto collide_bnt =
        dist_bnt < xt::view(thresh_n, xt::newaxis(), xt::all(), xt::newaxis());
    auto collided_bt      = xt::sum(collide_bnt, {1}) > 0;
    auto collided_b       = xt::sum(collided_bt, {1}) > 0;
    auto min_dist_bt      = xt::amin(dist_bnt, {1});
    auto min_dist_safe_bt = xt::maximum(min_dist_bt, eps);
    auto near_mask_bt     = (min_dist_bt <= ma_dist_threshold);

    auto valid_mask_bt  = active_bt;
    auto sum_dist_bt    = xt::sum(dist_bnt, {1});
    auto inv_av_dist_bt = neighbors_num / sum_dist_bt;

    auto invdist_bt       = 1.0 / min_dist_safe_bt;
    auto per_step_cost_bt = xt::where(near_mask_bt & valid_mask_bt,
                                      ma_dist_weight * invdist_bt, 0.0);

    auto per_step_cost_bt_2 = xt::where(
        near_mask_bt & valid_mask_bt, ma_av_dist_weight * inv_av_dist_bt, 0.0);

    auto add_cost_b = xt::sum(per_step_cost_bt, {1});

    auto add_cost_b_2 = xt::sum(per_step_cost_bt_2, {1});

    auto near_mask_bnt = (dist_bnt <= ma_dist_threshold);

    auto goal_vec_norm = goal_vec / goal_dist;

    auto cross_bnt = xt::view(diff_bntp, xt::all(), xt::all(), xt::all(), 0) *
                         xt::view(goal_vec_norm, xt::newaxis(), xt::newaxis(),
                                  xt::newaxis(), 1) -
                     xt::view(diff_bntp, xt::all(), xt::all(), xt::all(), 1) *
                         xt::view(goal_vec_norm, xt::newaxis(), xt::newaxis(),
                                  xt::newaxis(), 0);

    double cross_eps   = -1e-5;
    auto side_bnt      = cross_bnt > cross_eps;
    auto side_cost_bnt = xt::where(side_bnt, 1, 0);

    auto side_cost_bt        = xt::sum(side_cost_bnt, {1});
    auto active_side_cost_bt = xt::where(valid_mask_bt, side_cost_bt, 0.0);
    xt::xtensor<double, 1> side_cost_b =
        15.0 * xt::sum(active_side_cost_bt, {1});

    traj_costs =
        xt::where(collided_b,
                  traj_costs + add_cost_b + add_cost_b_2 + side_cost_b +
                      ma_collision_value,
                  traj_costs + add_cost_b + add_cost_b_2 + side_cost_b);
}

void MPPIRLControllerOld::computeMainTrajectory() {
    main_trajectory = xt::zeros<double>({time_steps, dyn_model->stateDim()});
    xt::view(main_trajectory, 0) =
        xt::view(curr_initial_state, xt::range(0, 3));
    for (size_t t = 0; t < time_steps - 1; ++t) {

        xt::view(main_trajectory, t + 1) =
            xt::view(main_trajectory, t) +
            dyn_model->shift(xt::view(main_trajectory, t), dt) +
            dyn_model->dynamic(xt::view(main_trajectory, t),
                               xt::view(control_sequence, t), dt);
    }
}

void MPPIRLControllerOld::computeORCALinearConstraintsForState(
    const xt::xtensor<double, 1> &state, const xt::xtensor<double, 1> &vel,
    const xt::xtensor<double, 2> &input_neighbors_states,
    const xt::xtensor<double, 2> &input_neighbors_vel,
    const xt::xtensor<double, 1> &input_neighbors_sizes) {

    orca_lines =
        computeORCALines(orca_params, state, vel, input_neighbors_states,
                         input_neighbors_vel, input_neighbors_sizes, 0.0);

    linear_constraints =
        xt::zeros<double>({orca_lines.size(), static_cast<size_t>(3)});

    for (size_t i = 0; i < orca_lines.size(); ++i) {
        auto orca_line = orca_lines[i];
        double a       = orca_line.dir[1];
        double b       = -orca_line.dir[0];
        double c       = -orca_line.dir[1] * orca_line.point_lies_on[0] +
                   orca_line.dir[0] * orca_line.point_lies_on[1];
        if (orca_params.opt_zero_vel and c > 0) {
            c = 0;
        }
        linear_constraints[{i, static_cast<size_t>(0)}] = a;
        linear_constraints[{i, static_cast<size_t>(1)}] = b;
        linear_constraints[{i, static_cast<size_t>(2)}] = c;
    }
}

void MPPIRLControllerOld::computeBVCLinearConstraintsForState(
    const xt::xtensor<double, 1> &state,
    const xt::xtensor<double, 2> &input_neighbors_states,
    const xt::xtensor<double, 1> &input_neighbors_sizes) {

    linear_constraints =
        xt::zeros<double>({neighbors_num, static_cast<size_t>(3)});

    others_linear_constraints =
        xt::zeros<double>({neighbors_num, static_cast<size_t>(3)});

    auto agent_pos = xt::view(state, xt::range(0, dyn_model->positionDim()));

    const double ap_norm2 =
        xt::sum(agent_pos * agent_pos, xt::evaluation_strategy::immediate)[0];

    for (size_t i = 0; i < neighbors_num; ++i) {
        xt::xtensor<double, 1> neighbor_pos = xt::view(
            input_neighbors_states, i, xt::range(0, dyn_model->positionDim()));

        xt::xtensor<double, 1> diff = (neighbor_pos - agent_pos);
        double diff_norm            = xt::sqrt(
            xt::sum(diff * diff, xt::evaluation_strategy::immediate))[0];
        xt::xtensor<double, 1> diff_normalized = diff / diff_norm;

        xt::view(linear_constraints, i, xt::range(0, 2)) = diff_normalized;
        xt::view(others_linear_constraints, i, xt::range(0, 2)) =
            -diff_normalized;

        const double np_norm2 = xt::sum(neighbor_pos * neighbor_pos,
                                        xt::evaluation_strategy::immediate)[0];
        auto summ             = neighbor_pos + agent_pos;
        linear_constraints[{i, static_cast<size_t>(2)}] =
            -0.5 *
                (diff_normalized[0] * summ[0] + diff_normalized[1] * summ[1]) +
            (rad_eps + agent_size);

        others_linear_constraints[{i, static_cast<size_t>(2)}] =
            -0.5 *
                (-diff_normalized[0] * summ[0] - diff_normalized[1] * summ[1]) +
            (rad_eps + agent_size);
    }
}

std::tuple<xt::xtensor<double, 1>, xt::xtensor<double, 1>>
MPPIRLControllerOld::translateConstraintsToControlBounds(
    const xt::xtensor<double, 1> &state) {

    xt::xtensor<double, 1> coefs =
        xt::zeros<double>({linear_constraints.shape(0)});
    xt::xtensor<double, 1> bounds =
        xt::zeros<double>({linear_constraints.shape(0)});
    double a, b, c;
    const double x     = state[0];
    const double y     = state[1];
    const double theta = state[2];

    for (size_t line_num = 0; line_num < linear_constraints.shape(0);
         ++line_num) {
        a = linear_constraints[{line_num, static_cast<size_t>(0)}];
        b = linear_constraints[{line_num, static_cast<size_t>(1)}];
        c = linear_constraints[{line_num, static_cast<size_t>(2)}];
        coefs[line_num] = (a * cos(theta) + b * sin(theta));
        if (not use_orca) {
            coefs[line_num] *= dt;
            c += a * x + b * y;
        }

        if (noise_in_control) {
            c = c - k_alpha2 * std::abs(coefs[line_num] * control_noise_std[0]);
        }
        bounds[line_num] = -c;
    }

    return {coefs, bounds};
}

std::tuple<bool, double, double> MPPIRLControllerOld::computeNewDistr(
    const xt::xtensor<double, 1> &state, const xt::xtensor<double, 1> &mean,
    const xt::xtensor<double, 1> &std, bool use_chebyshev) {

    // TODO: Generalize to common dynamics using SOCP
    using operations_research::MPConstraint;
    using operations_research::MPObjective;
    using operations_research::MPSolver;
    using operations_research::MPVariable;
    xt::xtensor<double, 1> coefs;
    xt::xtensor<double, 1> bounds;
    std::tie(coefs, bounds) = translateConstraintsToControlBounds(state);

    double mu0    = mean[0];
    double sigma0 = std[0];
    double v_min  = control_limits[{0, 0}];
    double v_max  = control_limits[{0, 1}];

    std::unique_ptr<MPSolver> solver(MPSolver::CreateSolver("GLOP"));
    if (not solver) {
        std::cout << "GLOP solver unavailable.";
        exit(-1);
    }
    const double infinity = solver->infinity();
    std::vector<MPVariable *> variables;

    if (use_chebyshev) {
        const double infinity = solver->infinity();
        variables             = std::vector<MPVariable *>(4);
        variables[0]          = solver->MakeNumVar(-infinity, infinity, "v");
        variables[1]          = solver->MakeNumVar(-0.00001, infinity, "std");
        variables[2]          = solver->MakeNumVar(-infinity, infinity, "t");

        auto n_constr = coefs.shape(0);
        for (size_t i = 0; i < n_constr; ++i) {
            MPConstraint *const c0 =
                solver->MakeRowConstraint(-infinity, bounds[i]);
            c0->SetCoefficient(variables[0], coefs[i]);
            c0->SetCoefficient(variables[1], coefs[i] * -k_alpha);
        }
        MPConstraint *const c1 =
            solver->MakeRowConstraint(-infinity, 5 * v_max);
        c1->SetCoefficient(variables[0], 1.0);
        c1->SetCoefficient(variables[1], -k_alpha);
        MPConstraint *const c2 =
            solver->MakeRowConstraint(-infinity, -5 * v_min);
        c2->SetCoefficient(variables[0], -1.0);
        c2->SetCoefficient(variables[1], -k_alpha);

        MPConstraint *const c3 = solver->MakeRowConstraint(-infinity, mu0);
        c3->SetCoefficient(variables[0], 1.0);
        c3->SetCoefficient(variables[1], 0.0);
        c3->SetCoefficient(variables[2], -1.0);

        MPConstraint *const c4 = solver->MakeRowConstraint(-infinity, sigma0);
        c4->SetCoefficient(variables[0], 0.0);
        c4->SetCoefficient(variables[1], 1.0);
        c4->SetCoefficient(variables[2], -1.0);

        MPConstraint *const c5 = solver->MakeRowConstraint(-infinity, -mu0);
        c5->SetCoefficient(variables[0], -1.0);
        c5->SetCoefficient(variables[1], 0.0);
        c5->SetCoefficient(variables[2], -1.0);

        MPConstraint *const c6 = solver->MakeRowConstraint(-infinity, -sigma0);
        c6->SetCoefficient(variables[0], 0.0);
        c6->SetCoefficient(variables[1], -1.0);
        c6->SetCoefficient(variables[2], -1.0);

        MPObjective *const objective = solver->MutableObjective();

        objective->SetCoefficient(variables[0], 0.0);
        objective->SetCoefficient(variables[1], 0.0);
        objective->SetCoefficient(variables[2], 1.0);
        objective->SetMinimization();

    } else {
        variables    = std::vector<MPVariable *>(4);
        variables[0] = solver->MakeNumVar(-infinity, infinity, "v");
        variables[1] = solver->MakeNumVar(-0.00001, infinity, "std");
        variables[2] = solver->MakeNumVar(-infinity, infinity, "t1");
        variables[3] = solver->MakeNumVar(-infinity, infinity, "t2");

        auto n_constr = coefs.shape(0);
        for (size_t i = 0; i < n_constr; ++i) {
            MPConstraint *const c0 =
                solver->MakeRowConstraint(-infinity, bounds[i]);
            c0->SetCoefficient(variables[0], coefs[i]);
            c0->SetCoefficient(variables[1], coefs[i] * -k_alpha);
        }
        MPConstraint *const c1 = solver->MakeRowConstraint(-infinity, v_max);
        c1->SetCoefficient(variables[0], 1.0);
        c1->SetCoefficient(variables[1], -k_alpha);
        MPConstraint *const c2 = solver->MakeRowConstraint(-infinity, -v_min);
        c2->SetCoefficient(variables[0], -1.0);
        c2->SetCoefficient(variables[1], -k_alpha);
        MPConstraint *const c3 = solver->MakeRowConstraint(-infinity, mu0);
        c3->SetCoefficient(variables[0], 1.0);
        c3->SetCoefficient(variables[1], 0.0);
        c3->SetCoefficient(variables[2], -1.0);
        c3->SetCoefficient(variables[3], 0.0);
        MPConstraint *const c4 = solver->MakeRowConstraint(-infinity, sigma0);
        c4->SetCoefficient(variables[0], 0.0);
        c4->SetCoefficient(variables[1], 1.0);
        c4->SetCoefficient(variables[2], 0.0);
        c4->SetCoefficient(variables[3], -1.0);
        MPConstraint *const c5 = solver->MakeRowConstraint(-infinity, -mu0);
        c5->SetCoefficient(variables[0], -1.0);
        c5->SetCoefficient(variables[1], 0.0);
        c5->SetCoefficient(variables[2], -1.0);
        c5->SetCoefficient(variables[3], 0.0);
        MPConstraint *const c6 = solver->MakeRowConstraint(-infinity, -sigma0);
        c6->SetCoefficient(variables[0], 0.0);
        c6->SetCoefficient(variables[1], -1.0);
        c6->SetCoefficient(variables[2], 0.0);
        c6->SetCoefficient(variables[3], -1.0);
        MPObjective *const objective = solver->MutableObjective();
        objective->SetCoefficient(variables[0], 0.0);
        objective->SetCoefficient(variables[1], 0.0);
        objective->SetCoefficient(variables[2], 1.0);
        objective->SetCoefficient(variables[3], 1.0);
        objective->SetMinimization();
    }

    const MPSolver::ResultStatus result_status = solver->Solve();

    if (result_status != MPSolver::OPTIMAL and
        result_status != MPSolver::FEASIBLE) {
        return {false, 0.0, 0.0};
    }
    double result_std = variables[1]->solution_value();
    if (result_std < 0)
        result_std = 0.0;
    return {true, variables[0]->solution_value(), result_std};
}

void MPPIRLControllerOld::excludeUnsafeTrajectories() {

    if (not exclude_trajectories)
        return;

    included_traj.clear();

    xt::xtensor<double, 1> curr_vel;
    double curr_x, curr_y, curr_theta, next_x, next_y;

    if (use_orca) {
        curr_vel = xt::view(
            curr_initial_state,
            xt::range(dyn_model->stateDim(),
                      dyn_model->stateDim() + dyn_model->positionDim()));
        computeORCALinearConstraintsForState(
            curr_initial_state, curr_vel, curr_neighbors_states,
            curr_neighbors_vel, curr_neighbors_sizes);
    }
    curr_x     = curr_initial_state(0);
    curr_y     = curr_initial_state(1);
    curr_theta = curr_initial_state(2);

    int sumfail = 0;
    for (size_t batch = 0; batch < batch_size; ++batch) {
        bool fail = false;

        next_x = generated_trajectories[{batch, static_cast<size_t>(1),
                                         static_cast<size_t>(0)}];
        next_y = generated_trajectories[{batch, static_cast<size_t>(1),
                                         static_cast<size_t>(1)}];

        if (use_orca) {
            next_x = (next_x - curr_x) / dt;
            next_y = (next_y - curr_y) / dt;
        }

        for (size_t line_id = 0; line_id < linear_constraints.shape(0);
             ++line_id) {

            xt::xtensor<double, 1> line =
                xt::view(linear_constraints, line_id, xt::all());

            double a = line[0];
            double b = line[1];
            double c = line[2];

            if (noise_in_control) {
                double coef = (a * cos(curr_theta) + b * sin(curr_theta));
                if (not use_orca) {
                    coef *= dt;
                }
                c = c - k_alpha2 * std::abs(coef * control_noise_std[0]);
            }

            if ((a * next_x + b * next_y + c) > 1e-3) {
                sumfail += 1;
                fail = true;
                break;
            }
        }
        if (not fail) {
            included_traj.push_back(batch);
        }
    }
}

} // namespace mppirl
