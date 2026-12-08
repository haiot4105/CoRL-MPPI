#ifndef MPPI_RL_CPP_PARAMS_HPP
#define MPPI_RL_CPP_PARAMS_HPP

#include <cstdint>
#include <cmath>
#include <stddef.h>
#include <string>
#include <xtensor/xtensor.hpp>

namespace mppirl {

struct BaseAgentParams {
    virtual std::string modelName() const { return "base"; }
    double size  = 1.0;
    double r_vis = 1.0;
};

struct DiffDriveAgentParams : public BaseAgentParams {
    virtual std::string modelName() const override { return "diff_drive"; }
    double v_max = 1.0;
    double v_min = -1.0;
    double w_max = 2.0;
    double w_min = -2.0;
};


struct CarLikeAgentParams : public BaseAgentParams {
    virtual std::string modelName() const override { return "car_like"; }
    double v_max = 1.0;
    double v_min = -1.0;
    double phi_max = 0.785;
    double phi_min = -0.785;
    double wheel_base = 0.28;
    double width = 0.24;
    double length = 0.42;
};

struct BaseAlgParams {
    virtual std::string algName() const { return "base"; }
};

struct RLParams : public BaseAlgParams {
    virtual std::string algName() const override { return "rl"; }

    double rad_eps;
    std::string weights_path;
    double window;
};

struct MPPIORCAParams : public BaseAlgParams {
    virtual std::string algName() const override { return "mppi_orca"; }
    size_t batch_size;
    size_t time_steps;
    xt::xtensor<double, 1> sample_mean;
    xt::xtensor<double, 2> sample_cov;
    xt::xtensor<double, 2> control_limits;
    xt::xtensor<double, 1> initial_values;
    double dt;
    double mppi_lambda;
    double mppi_gamma;
    xt::xtensor<double, 1> control_noise_std;
    double rad_eps;
    bool use_ma_cost;
    double ma_av_dist_weight;
    double ma_dist_weight;
    double ma_side_weight;
    double ma_collision_value;
    double ma_dist_threshold;
    double ma_side_dist_threshold;
    double ma_close_to_goal_dist;
    size_t ma_close_to_goal_ts;
    size_t max_neighbors_num;
    double dist_to_goal_weight;
    double near_goal_distance_weight_decreased = 0.0;
    double near_goal_enter_distance = 0.3;
    double near_goal_exit_distance = 0.4;
    double near_goal_neighbor_distance = 0.9;
    double terminal_weight;
    double lookahead_distance;
    double lookahead_close_to_goal_dist;
    bool use_chebyshev_mppi;
    bool exclude_trajectories;
    double orca_time_boundary;
    double orca_responsibility_factor;
    bool orca_opt_zero_vel;
    double orca_ignore_radius;
    double k_alpha;
    double k_alpha2;
    bool noise_in_control;
    size_t jiggle_cost_max_time;
    double jiggle_close_to_goal_dist;
    double jiggle_weight;
};

struct MPPINStepParams : public MPPIORCAParams {
    virtual std::string algName() const override { return "mppi_n_step"; }
    size_t constraints_max_time = 0;
    size_t safe_constraints_batch_size = 2000;
    xt::xtensor<double, 1> infeasible_control = xt::zeros<double>({0});
};

struct MPPIRLParams : public MPPINStepParams {
    virtual std::string algName() const override { return "mppi_rl"; }

    double rl_percent;
    std::string weights_path;
    double window;
    bool use_chebyshev_rl;
};

} // namespace mppirl

#endif // MPPI_RL_CPP_PARAMS_HPP
