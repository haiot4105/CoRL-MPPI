#ifndef MPPI_RL_CPP_PARAMS_HPP
#define MPPI_RL_CPP_PARAMS_HPP

#include <cstdint>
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
    int32_t max_obs;
    double window;
};

struct MPPIRLOldParams : public BaseAlgParams {
    virtual std::string algName() const override { return "mppi_rl_old"; }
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
    double terminal_weight;
    double lookahead_distance;
    double lookahead_close_to_goal_dist;
    double rl_percent;
    std::string weights_path;
    int32_t max_obs;
    double window;
    bool use_chebyshev_mppi;
    bool use_chebyshev_rl;
    bool exclude_trajectories;
    double orca_time_boundary;
    double orca_responsibility_factor;
    bool orca_opt_zero_vel;
    double orca_ignore_radius;
    double k_alpha;
    double k_alpha2;
    size_t constraints_max_time;
    bool noise_in_control;
    size_t jiggle_cost_max_time;
    double jiggle_close_to_goal_dist;
    double jiggle_weight;
    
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

struct MPPIRLParams : public MPPIORCAParams {
    virtual std::string algName() const override { return "mppi_rl"; }

    double rl_percent;
    std::string weights_path;
    double window;
    int32_t max_obs;
    int32_t constraints_max_time;
    bool use_chebyshev_rl;
};

} // namespace mppirl

#endif // MPPI_RL_CPP_PARAMS_HPP