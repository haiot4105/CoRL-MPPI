#include "dynamics.hpp"

namespace mppirl {

auto BaseDynamics::shift(const xt::xtensor<double, 1> &state, double dt)
	-> xt::xtensor<double, 1> {
	return xt::zeros<double>({stateDim()});
}

auto BaseDynamics::dynamic(const xt::xtensor<double, 1> &state,
						   const xt::xtensor<double, 1> &control, double dt)
	-> xt::xtensor<double, 1> {

	return xt::zeros<double>({stateDim()});
}

auto BaseDynamics::shift_batch(const xt::xtensor<double, 2> &states, double dt)
	-> xt::xtensor<double, 2> {
	return xt::zeros<double>({states.shape(0), stateDim()});
}

auto BaseDynamics::dynamic_batch(const xt::xtensor<double, 2> &states,
								 const xt::xtensor<double, 2> &control,
								 double dt) -> xt::xtensor<double, 2> {

	return xt::zeros<double>({states.shape(0), stateDim()});
}

DiffDrive::DiffDrive(const std::shared_ptr<BaseAgentParams> &params)
	: BaseDynamics(params) {
	auto dd_params = std::dynamic_pointer_cast<DiffDriveAgentParams>(params);
	v_min = dd_params->v_min;
	v_max = dd_params->v_max;
	w_min = dd_params->w_min;
	w_max = dd_params->w_max;
}

auto DiffDrive::shift(const xt::xtensor<double, 1> &state, double dt)
	-> xt::xtensor<double, 1> {
	return xt::zeros<double>({stateDim()});
}

auto DiffDrive::shift_batch(const xt::xtensor<double, 2> &states, double dt)
	-> xt::xtensor<double, 2> {
	return xt::zeros<double>({states.shape(0), stateDim()});
}

auto DiffDrive::dynamic(const xt::xtensor<double, 1> &state,
						const xt::xtensor<double, 1> &control, double dt)
	-> xt::xtensor<double, 1> {
	xt::xtensor<double, 1> result = xt::empty<double>({stateDim()});
	double theta = state[2];
	double v = std::max(v_min, std::min(control[0], v_max));
	double w = std::max(w_min, std::min(control[1], w_max));
	result[0] = v * std::cos(theta) * dt;
	result[1] = v * std::sin(theta) * dt;
	result[2] = w * dt;
	return result;
}

auto DiffDrive::dynamic_batch(const xt::xtensor<double, 2> &states,
							  const xt::xtensor<double, 2> &controls, double dt)
	-> xt::xtensor<double, 2> {
	xt::xtensor<double, 2> result =
		xt::empty<double>({states.shape(0), stateDim()});

	auto thetas = xt::view(states, xt::all(), 2);
	auto v_raw = xt::view(controls, xt::all(), 0);
	auto w_raw = xt::view(controls, xt::all(), 1);

	auto v = xt::clip(v_raw, v_min, v_max);
	auto w = xt::clip(w_raw, w_min, w_max);

	xt::view(result, xt::all(), 0) = v * xt::cos(thetas) * dt;
	xt::view(result, xt::all(), 1) = v * xt::sin(thetas) * dt;
	xt::view(result, xt::all(), 2) = w * dt;

	return result;
}

std::shared_ptr<BaseDynamics>
getDynamics(const std::shared_ptr<BaseAgentParams> &ag_params) {
	if (ag_params->modelName() == DiffDriveAgentParams().modelName()) {
		return std::make_shared<DiffDrive>(ag_params);
	} else {
		return nullptr;
	}
}

} // namespace mppirl