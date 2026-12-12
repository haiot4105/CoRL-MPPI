#include "adjust_distribution.hpp"
#include "orca_lines.hpp"
#include "utils.hpp"

#include <xtensor/xio.hpp>

#include <cmath>

#include <ortools/linear_solver/linear_solver.h>


xt::xtensor<double, 2> mppirl::computeLinearConstraintsForState(
    const xt::xtensor<double, 1> &state, const xt::xtensor<double, 1> &vel,
    const xt::xtensor<double, 2> &input_neighbors_states,
    const xt::xtensor<double, 2> &input_neighbors_vel,
    const xt::xtensor<double, 1> &input_neighbors_sizes,
    const ORCAParams &orca_params) {

    auto orca_lines =
        computeORCALines(orca_params, state, vel, input_neighbors_states,
                         input_neighbors_vel, input_neighbors_sizes, 0.0);

    xt::xtensor<double, 2> linear_constraints =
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

    return linear_constraints;
}

std::tuple<xt::xtensor<double, 1>, xt::xtensor<double, 1>>
mppirl::translateConstraintsToControlSpace(
    const xt::xtensor<double, 1> &state,
    const xt::xtensor<double, 2> &linear_constraints,
    const xt::xtensor<double, 1> &control_noise_std, bool control_noise_accounting,
    double control_noise_k_alpha) {
    // TODO: Generalize to common dynamics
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

        if (control_noise_accounting) {
            c = c - control_noise_k_alpha * std::abs(coefs[line_num] * control_noise_std[0]);
        }
        bounds[line_num] = -c;
    }

    return {coefs, bounds};
}

std::tuple<bool, const xt::xtensor<double, 1>, const xt::xtensor<double, 1>>
mppirl::computeNewDistribution(int agent_id,
                               const xt::xtensor<double, 1> &state,
                               const xt::xtensor<double, 1> &mean,
                               const xt::xtensor<double, 1> &std,
                               const xt::xtensor<double, 2> &linear_constraints,
                               const xt::xtensor<double, 2> &control_limits,
                               const xt::xtensor<double, 1> &control_noise_std,
                               bool control_noise_accounting, double smpl_adj_k_alpha,
                               double control_noise_k_alpha, bool smpl_adj_use_chebyshev,
                               double smpl_adj_std_distance_weight,
                               double smpl_adj_limits_multiplier) {
    // TODO: Generalize to common dynamics using SOCP
    using operations_research::MPConstraint;
    using operations_research::MPObjective;
    using operations_research::MPSolver;
    using operations_research::MPSolverParameters;
    using operations_research::MPVariable;
    xt::xtensor<double, 1> coefs;
    xt::xtensor<double, 1> bounds;
    std::tie(coefs, bounds) = mppirl::translateConstraintsToControlSpace(
        state, linear_constraints, control_noise_std, control_noise_accounting,
        control_noise_k_alpha);

    double mu0    = mean[0];
    double sigma0 = std[0];
    double v_min  = control_limits[{0, 0}];
    double v_max  = control_limits[{0, 1}];

    std::unique_ptr<MPSolver> solver(MPSolver::CreateSolver("GLOP"));
    if (not solver) {
        std::cout << "GLOP solver unavailable.";
        exit(-1);
    }

    solver->SetNumThreads(1);

    solver->SetSolverSpecificParametersAsString(R"pb(
  random_seed: 1
  use_preprocessing: false
  use_scaling: true
  use_dual_simplex: true
  perturb_costs_in_dual_simplex: false
  relative_cost_perturbation: 0
  relative_max_cost_perturbation: 0
  provide_strong_optimal_guarantee: true
  primal_feasibility_tolerance: 1e-8
  dual_feasibility_tolerance: 1e-8
  solution_feasibility_tolerance: 1e-8
)pb");
    const double infinity = solver->infinity();
    std::vector<MPVariable *> variables;

    if (smpl_adj_use_chebyshev) {
        variables    = std::vector<MPVariable *>(4);
        variables[0] = solver->MakeNumVar(-infinity, infinity, "v");
        variables[1] = solver->MakeNumVar(-0.00001, infinity, "std");
        variables[2] = solver->MakeNumVar(-infinity, infinity, "t");

        auto n_constr = coefs.shape(0);
        for (size_t i = 0; i < n_constr; ++i) {
            MPConstraint *const c0 =
                solver->MakeRowConstraint(-infinity, bounds[i]);
            c0->SetCoefficient(variables[0], coefs[i]);
            c0->SetCoefficient(variables[1], std::abs(coefs[i]) * -smpl_adj_k_alpha);
        }
        MPConstraint *const c1 =
            solver->MakeRowConstraint(-infinity, smpl_adj_limits_multiplier * v_max);
        c1->SetCoefficient(variables[0], 1.0);
        c1->SetCoefficient(variables[1], -smpl_adj_k_alpha);
        MPConstraint *const c2 =
            solver->MakeRowConstraint(-infinity, -smpl_adj_limits_multiplier * v_min);
        c2->SetCoefficient(variables[0], -1.0);
        c2->SetCoefficient(variables[1], -smpl_adj_k_alpha);

        MPConstraint *const c3 = solver->MakeRowConstraint(-infinity, mu0);
        c3->SetCoefficient(variables[0], 1.0);
        c3->SetCoefficient(variables[1], 0.0);
        c3->SetCoefficient(variables[2], -1.0);

        MPConstraint *const c4 =
            solver->MakeRowConstraint(-infinity, smpl_adj_std_distance_weight * sigma0);
        c4->SetCoefficient(variables[0], 0.0);
        c4->SetCoefficient(variables[1], smpl_adj_std_distance_weight);
        c4->SetCoefficient(variables[2], -1.0);

        MPConstraint *const c5 = solver->MakeRowConstraint(-infinity, -mu0);
        c5->SetCoefficient(variables[0], -1.0);
        c5->SetCoefficient(variables[1], 0.0);
        c5->SetCoefficient(variables[2], -1.0);

        MPConstraint *const c6 =
            solver->MakeRowConstraint(-infinity, -smpl_adj_std_distance_weight * sigma0);
        c6->SetCoefficient(variables[0], 0.0);
        c6->SetCoefficient(variables[1], -smpl_adj_std_distance_weight);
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
            c0->SetCoefficient(variables[1], std::abs(coefs[i]) * -smpl_adj_k_alpha);
        }
        MPConstraint *const c1 = solver->MakeRowConstraint(-infinity, v_max);
        c1->SetCoefficient(variables[0], 1.0);
        c1->SetCoefficient(variables[1], -smpl_adj_k_alpha);
        MPConstraint *const c2 = solver->MakeRowConstraint(-infinity, -v_min);
        c2->SetCoefficient(variables[0], -1.0);
        c2->SetCoefficient(variables[1], -smpl_adj_k_alpha);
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

    MPSolverParameters params;
    params.SetIntegerParam(MPSolverParameters::PRESOLVE,
                           MPSolverParameters::PRESOLVE_OFF);
    params.SetIntegerParam(MPSolverParameters::SCALING,
                           MPSolverParameters::SCALING_ON);
    params.SetIntegerParam(MPSolverParameters::LP_ALGORITHM,
                           MPSolverParameters::DUAL);

    const MPSolver::ResultStatus result_status = solver->Solve(params);

    if (result_status != MPSolver::OPTIMAL and
        result_status != MPSolver::FEASIBLE) {
        return {false, {0.0, mean[1]}, {0.0, std[1]}};
    }
    double result_linear_mean = variables[0]->solution_value();
    double result_linear_std  = variables[1]->solution_value();
    if (result_linear_std < 0)
        result_linear_std = 0.0;

    result_linear_mean = snapDistributionValue(result_linear_mean, 1e-12);
    result_linear_std  = snapDistributionValue(result_linear_std, 1e-12);

    return {true, {result_linear_mean, mean[1]}, {result_linear_std, std[1]}};
}
