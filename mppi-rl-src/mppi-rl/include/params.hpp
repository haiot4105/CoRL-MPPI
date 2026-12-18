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
    double control_limits_relax_radius = 2.0;
    xt::xtensor<double, 1> initial_values;
    double dt;
    double mppi_lambda;
    double mppi_gamma;
    bool mppi_enable_control_cost = false;
    xt::xtensor<double, 1> control_noise_std;
    double rad_eps;
    double ma_dist_decay = 5.0;
    size_t ma_steps_stride = 3;
    double ma_av_dist_weight;
    double ma_min_dist_weight;
    double ma_side_weight;
    double ma_collision_weight;
    double ma_ignore_radius;
    double ma_near_goal_radius;
    size_t ma_near_goal_steps_horizon;
    size_t max_neighbors_num;
    double goal_weight;
    size_t goal_steps_stride = 3;
    double decreased_goal_multiplier = 0.0;
    double decreased_goal_enter_radius = 0.3;
    double decreased_goal_exit_radius = 0.4;
    double decreased_goal_neighbor_radius = 0.9;
    double terminal_weight;
    double velocity_weight = 10.0;
    double velocity_reference_speed = 1.0;
    double velocity_disable_radius = 0.5;
    size_t velocity_steps_stride = 3;
    double goal_lookahead_distance;
    double goal_lookahead_disable_radius;
    bool smpl_adj_use_chebyshev;
    double smpl_adj_std_distance_weight = 0.01;
    double smpl_adj_limits_multiplier = 50.0;
    bool exclude_unsafe;
    size_t safe_constraints_max_num;
    double orca_time_boundary;
    double orca_responsibility_factor;
    bool orca_opt_zero_vel;
    double orca_ignore_radius;
    double smpl_adj_k_alpha;
    double control_noise_k_alpha;
    bool control_noise_accounting;
    size_t jiggle_steps_horizon;
    double jiggle_disable_radius;
    double jiggle_weight;
    double jiggle_speed_threshold = 0.01;
    double jiggle_angle_threshold = 2.6179938779914944; // radians
};

struct MPPINStepParams : public MPPIORCAParams {
    virtual std::string algName() const override { return "mppi_n_step"; }
    size_t guide_constraints_steps_horizon = 0;
    size_t safe_constraints_steps_horizon = 0;
    size_t safe_constraints_batch_size = 2000;
    xt::xtensor<double, 1> fallback_control = xt::zeros<double>({2});
};

struct MPPIRLParams : public MPPINStepParams {
    virtual std::string algName() const override { return "mppi_rl"; }

    double rl_sample_fraction;
    std::string rl_weights_path;
    double rl_obs_window;
};

} // namespace mppirl

#endif // MPPI_RL_CPP_PARAMS_HPP
