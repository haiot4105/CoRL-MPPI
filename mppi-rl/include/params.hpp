#ifndef MPPI_RL_CPP_PARAMS_HPP
#define MPPI_RL_CPP_PARAMS_HPP

#include <stddef.h>
#include <string>

namespace mppirl {

struct BaseAgentParams {
	virtual std::string modelName() const { return "base"; }
	double size = 1.0;
	double r_vis = 1.0; // TODO: exclude neighbors outside radius
};

struct DiffDriveAgentParams : public BaseAgentParams {
	virtual std::string modelName() const override { return "diff_drive"; }
	double v_max = 1.0;
	double v_min = -1.0;
	double w_max = 2.0;
	double w_min = -2.0;
};

struct BaseAlgParams {
	virtual std::string algName() const { return "base"; }
};

struct RLParams : public BaseAlgParams {
	virtual std::string algName() const override { return "rl"; }

	std::string weights_path;
	int32_t max_obs;
};

} // namespace mppirl

#endif // MPPI_RL_CPP_PARAMS_HPP