#ifndef MPPI_RL_CPP_MPPI_RL_CONTROLLER_OLD_HPP
#define MPPI_RL_CPP_MPPI_RL_CONTROLLER_OLD_HPP

#include "dynamics.hpp"
#include "icontroller.hpp"
#include "orca_lines.hpp"
#include "params.hpp"

#include <cstddef>
#include <onnxruntime_cxx_api.h>
#include <xtensor/xtensor.hpp>

namespace mppirl {

using std::cout;
using std::endl;
using namespace xt::placeholders;

class MPPIRLControllerOld : public IController {
  public:
    explicit MPPIRLControllerOld(size_t a_id);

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

    xt::xtensor<double, 2> getMainTrajectory();
    xt::xtensor<double, 3> getRolloutTrajectories();

  private:
    void resetControlSeq();

    void resetTrajectories();

    void resetSamples();

    void resetNeighborsTrajectories();

    void setStates(const xt::xtensor<double, 1> &initial_state,
                   const xt::xtensor<double, 1> &goal_state);

    void setNeighbors(const xt::xtensor<double, 2> &neighbors_states,
                      const xt::xtensor<double, 1> &neighbors_sizes);

    void setupModel();

    void computeInitialControlSequence();

    void computeInitialControlSequence(
        xt::xtensor<double, 2> &curr_control_sequence,
        xt::xtensor<double, 2> &curr_control_sequence_std, bool use_rl);

    void generateSamples();

    void limitControl();

    void updateControl();

    void updateTrajectory(size_t batch, size_t time_step);

    void updateTrajectory();

    void updateControlSequence();

    auto getCurrentControl() -> xt::xtensor<double, 1>;

    void computeRunningCosts(size_t batch, size_t time_step);

    void computeRunningCosts();

    void commonStateCost(size_t batch, size_t time_step);

    void commonStateCost();

    void jiggleCost();

    void controlCost();

    void computeVelocityCost(size_t batch, size_t time_step);

    void computeVelocityCost();

    void computeLinearVelocityCost(size_t batch, size_t time_step);

    void computeLinearVelocityCost();

    void computeTerminalCosts(size_t batch);

    void computeTerminalCosts();

    void commonTerminalCost(size_t batch);

    void commonTerminalCost();

    void shiftControlSequence();

    void propagateNeighboursTrajectories();

    void multiAgentCost(size_t batch, size_t time_step);

    void multiAgentCost();

    void computeMainTrajectory();

    void computeORCALinearConstraintsForState(
        const xt::xtensor<double, 1> &state, const xt::xtensor<double, 1> &vel,
        const xt::xtensor<double, 2> &input_neighbors_states,
        const xt::xtensor<double, 2> &input_neighbors_vel,
        const xt::xtensor<double, 1> &input_neighbors_sizes);

    void computeBVCLinearConstraintsForState(
        const xt::xtensor<double, 1> &state,
        const xt::xtensor<double, 2> &input_neighbors_states,
        const xt::xtensor<double, 1> &input_neighbors_sizes);

    std::tuple<xt::xtensor<double, 1>, xt::xtensor<double, 1>>
    translateConstraintsToControlBounds(const xt::xtensor<double, 1> &state);

    std::tuple<bool, double, double>
    computeNewDistr(const xt::xtensor<double, 1> &state,
                    const xt::xtensor<double, 1> &control,
                    const xt::xtensor<double, 1> &std, bool use_chebyshev);

    void excludeUnsafeTrajectories();

    xt::random::default_engine_type eng;

    double agent_size;
    double r_vis;

    xt::xtensor<double, 1> curr_initial_state;
	xt::xtensor<double, 1> curr_initial_vel;
    xt::xtensor<double, 1> curr_goal_state;

    std::shared_ptr<BaseDynamics> dyn_model;

    xt::xtensor<double, 3> sampled_controls;
    xt::xtensor<double, 3> samples;
    xt::xtensor<double, 2> control_sequence;
    xt::xtensor<double, 2> control_sequence_std;

    xt::xtensor<double, 2> control_sequence_rl;
    xt::xtensor<double, 2> control_sequence_rl_std;

    xt::xtensor<double, 2> main_trajectory;

    xt::xtensor<double, 3> generated_trajectories;
    xt::xtensor<double, 1> traj_costs;

    std::vector<size_t> included_traj;

    size_t neighbors_num;
    xt::xtensor<double, 3> neighbors_traj;
    xt::xtensor<double, 2> curr_neighbors_states;
    xt::xtensor<double, 2> curr_neighbors_vel;

    xt::xtensor<double, 1> curr_neighbors_sizes;

    Ort::Env env;
    Ort::SessionOptions session_options;
    Ort::Session session;
    Ort::MemoryInfo mem_info;
    Ort::IoBinding io;
    Ort::RunOptions run_opts;

    std::vector<std::vector<int64_t>> input_shapes;
    std::vector<std::vector<int64_t>> output_shapes;
    int32_t rnn_states_size;
    Ort::Value obs_tensor;
    Ort::Value rnn_in_tensor;
    Ort::Value means_tensor;
    Ort::Value stds_tensor;
    Ort::Value rnn_out_tensor;

    xt::xtensor<float, 1> obs_buf;
    xt::xtensor<float, 1> rnn_in_buf;
    xt::xtensor<float, 1> means_buf;
    xt::xtensor<float, 1> stds_buf;
    xt::xtensor<float, 1> rnn_out_buf;
    xt::xtensor<float, 1> rnn_out_buf_prev;

    double window;
    double scale;

    size_t batch_size;
    size_t time_steps;
    xt::xtensor<double, 1> sample_mean;
    xt::xtensor<double, 2> sample_std;
    xt::xtensor<double, 2> control_limits;
    xt::xtensor<double, 1> initial_values;
    double dt;
    double mppi_lambda;
    double mppi_gamma;

    double rad_eps;
    bool use_ma_cost;
    double ma_av_dist_weight;
    double ma_dist_weight;
    double ma_collision_value;
    double ma_dist_threshold;
    double ma_close_to_goal_dist;
    size_t ma_close_to_goal_ts;
    size_t max_neighbors_num;
    double dist_to_goal_weight;
    double terminal_weight;
    double velocity_weight;
    double velocity_close_to_goal_dist;

    double linear_velocity_weight;
    double linear_velocity_close_to_goal_dist;

    double lookahead_distance;

    bool use_chebyshev_rl;
    bool use_chebyshev_mppi;
    bool use_orca;
    bool exclude_trajectories;
    ORCAParams orca_params;
    double k_alpha;
    double k_alpha2; // -2.4
    size_t constraints_max_time;

    std::vector<ORCALine> orca_lines;
    xt::xtensor<double, 2> linear_constraints;
    xt::xtensor<double, 2> others_linear_constraints;

    bool noise_in_control;
    xt::xtensor<double, 1> control_noise_std;

    std::string weights_path;
    int32_t max_obs;

    size_t rl_batches;
    size_t mppi_batches;

    std::vector<double> runtime;
};

} // namespace mppirl

#endif // MPPI_RL_CPP_MPPI_RL_CONTROLLER_OLD_HPP