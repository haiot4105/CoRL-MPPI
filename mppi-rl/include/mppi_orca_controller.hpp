#ifndef MPPI_RL_CPP_MPPI_ORCA_CONTROLLER_HPP
#define MPPI_RL_CPP_MPPI_ORCA_CONTROLLER_HPP

#include "dynamics.hpp"
#include "icontroller.hpp"
#include "orca_lines.hpp"
#include "params.hpp"

#include <cstddef>
#include <vector>
#include <xtensor/xtensor.hpp>

#ifndef MPPI_RL_ENABLE_DEBUG_TRACE
#define MPPI_RL_ENABLE_DEBUG_TRACE 0
#endif

namespace mppirl {

using std::cout;
using std::endl;
using namespace xt::placeholders;

class MPPIORCAController : public IController {
  public:
    explicit MPPIORCAController(size_t a_id);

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

#if MPPI_RL_ENABLE_DEBUG_TRACE
    xt::xtensor<double, 2> getLastLinearConstraints();
    xt::xtensor<double, 1> getLastLPInputMean();
    xt::xtensor<double, 1> getLastLPInputStd();
    xt::xtensor<double, 1> getLastLPOutputMean();
    xt::xtensor<double, 1> getLastLPOutputStd();
    bool getLastLPFeasible();

    xt::xtensor<double, 2> getLPInputMeansTrace();
    xt::xtensor<double, 2> getLPInputStdsTrace();
    xt::xtensor<double, 2> getLPOutputMeansTrace();
    xt::xtensor<double, 2> getLPOutputStdsTrace();
    xt::xtensor<bool, 1> getLPFeasibleTrace();

    xt::xtensor<double, 1> getCostsAfterRunning();
    xt::xtensor<double, 1> getCostsAfterTerminal();
    xt::xtensor<double, 1> getCostsAfterControl();
    xt::xtensor<double, 1> getCostsFinal();

    xt::xtensor<double, 2> getResultControlSequence();
    xt::xtensor<double, 2> getResultControlSequenceStd();
#endif

  protected:
    virtual void resetControlSeq();

    virtual void resetTrajectories();

    virtual void resetSamples();

    virtual void resetNeighborsTrajectories();

    virtual void setStates(const xt::xtensor<double, 1> &initial_state,
                           const xt::xtensor<double, 1> &goal_state);

    virtual void setNeighbors(const xt::xtensor<double, 2> &neighbors_states,
                              const xt::xtensor<double, 1> &neighbors_sizes);

    virtual void updateSamplingParameters();

    virtual void generateSamples();

    virtual void limitControl();

    virtual void updateControl();

    virtual void updateTrajectory();

    virtual void updateControlSequence();

    virtual auto getCurrentControl() -> xt::xtensor<double, 1>;

    virtual void computeRunningCosts();

    virtual void commonStateCost();

    virtual void jiggleCost();

    virtual void controlCost();

    virtual void computeTerminalCosts();

    virtual void commonTerminalCost();

    virtual void shiftControlSequence();

    virtual void propagateNeighboursTrajectories();

    virtual void multiAgentCost();

    virtual void computeMainTrajectory();

    virtual void excludeUnsafeTrajectories();

#if MPPI_RL_ENABLE_DEBUG_TRACE
    void resetDebugLPTrace();
    void appendDebugLPTrace(const xt::xtensor<double, 1> &input_mean,
                            const xt::xtensor<double, 1> &input_std,
                            const xt::xtensor<double, 1> &output_mean,
                            const xt::xtensor<double, 1> &output_std,
                            bool feasible);

#endif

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

    xt::xtensor<double, 2> main_trajectory;

    xt::xtensor<double, 3> generated_trajectories;
    xt::xtensor<double, 1> traj_costs;

    xt::xtensor<bool, 1> excluded_traj;
    size_t excluded_traj_count;

    size_t neighbors_num;
    xt::xtensor<double, 3> neighbors_traj;
    xt::xtensor<double, 2> curr_neighbors_states;
    xt::xtensor<double, 2> curr_neighbors_vel;
    xt::xtensor<double, 1> curr_neighbors_sizes;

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
    double ma_side_weight;
    double ma_av_dist_weight;
    double ma_dist_weight;
    double ma_collision_value;
    double ma_dist_threshold;
    double ma_side_dist_threshold;
    double ma_close_to_goal_dist;
    size_t ma_close_to_goal_ts;
    size_t max_neighbors_num;
    double dist_to_goal_weight;
    double terminal_weight;
    double lookahead_distance;
    double lookahead_close_to_goal_dist;
    double jiggle_close_to_goal_dist;
    double jiggle_weight;
    size_t jiggle_cost_max_time;

    bool use_chebyshev_mppi;

    bool exclude_trajectories;
    ORCAParams orca_params;
    double k_alpha;
    double k_alpha2;

    size_t constraints_max_time;

    xt::xtensor<double, 2> curr_linear_constraints;

#if MPPI_RL_ENABLE_DEBUG_TRACE
    xt::xtensor<double, 2> debug_last_linear_constraints;
    xt::xtensor<double, 1> debug_last_lp_input_mean;
    xt::xtensor<double, 1> debug_last_lp_input_std;
    xt::xtensor<double, 1> debug_last_lp_output_mean;
    xt::xtensor<double, 1> debug_last_lp_output_std;
    bool debug_last_lp_feasible;
    std::vector<double> debug_lp_input_means_trace_flat;
    std::vector<double> debug_lp_input_stds_trace_flat;
    std::vector<double> debug_lp_output_means_trace_flat;
    std::vector<double> debug_lp_output_stds_trace_flat;
    std::vector<unsigned char> debug_lp_feasible_trace;

    xt::xtensor<double, 1> debug_costs_after_running;
    xt::xtensor<double, 1> debug_costs_after_terminal;
    xt::xtensor<double, 1> debug_costs_after_control;
    xt::xtensor<double, 1> debug_costs_final;
#endif

    bool noise_in_control;
    xt::xtensor<double, 1> control_noise_std;
};

} // namespace mppirl

#endif // MPPI_RL_CPP_MPPI_ORCA_CONTROLLER_HPP