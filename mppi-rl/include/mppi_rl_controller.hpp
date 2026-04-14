#ifndef MPPI_RL_CPP_MPPI_RL_CONTROLLER_HPP
#define MPPI_RL_CPP_MPPI_RL_CONTROLLER_HPP

#include "dynamics.hpp"
#include "params.hpp"

#include "mppi_orca_controller.hpp"

#include <cstddef>
#include <onnxruntime_cxx_api.h>
#include <vector>
#include <xtensor/xtensor.hpp>

namespace mppirl {

using std::cout;
using std::endl;
using namespace xt::placeholders;

class MPPIRLController : public MPPIORCAController {
  public:
    explicit MPPIRLController(size_t a_id);

    void
    setAgentParams(const std::shared_ptr<BaseAgentParams> &ag_params) override;

    void
    setAlgParams(const std::shared_ptr<BaseAlgParams> &alg_params) override;

#if MPPI_RL_ENABLE_DEBUG_TRACE
    xt::xtensor<double, 2> getRLMeansTrace();
    xt::xtensor<double, 2> getRLStdsTrace();
    xt::xtensor<float, 2> getRLRnnOutputsTrace();
#endif

    // void reset() override;

  protected:
    void resetControlSeq() override;


#if MPPI_RL_ENABLE_DEBUG_TRACE
    void resetDebugRLTrace();
    void appendDebugRLTrace(const xt::xtensor<double, 1> &mean,
                            const xt::xtensor<double, 1> &std,
                            const xt::xtensor<float, 1> &rnn_output);
#endif

    void resetTrajectories() override;

    void setupModel();

    void updateSamplingParameters() override;

    std::tuple<xt::xtensor<double, 1>, xt::xtensor<double, 1>>
    doRLStep(size_t t, const xt::xtensor<double, 1> &state,
             const xt::xtensor<double, 2> neighbors_states);

    void computeInitialControlSequence(
        xt::xtensor<double, 2> &curr_control_sequence,
        xt::xtensor<double, 2> &curr_control_sequence_std, bool use_rl);

    void controlCost() override;

    void generateSamples() override;

    void updateControl() override;

    xt::xtensor<double, 2> control_sequence_rl;
    xt::xtensor<double, 2> control_sequence_rl_std;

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

    size_t constraints_max_time;
    std::string weights_path;
    int32_t max_obs;

    size_t rl_batches;
    size_t mppi_batches;

    bool use_chebyshev_rl;

#if MPPI_RL_ENABLE_DEBUG_TRACE
    std::vector<double> debug_rl_means_trace_flat;
    std::vector<double> debug_rl_stds_trace_flat;
    std::vector<float> debug_rl_rnn_outputs_trace_flat;
#endif
};

} // namespace mppirl

#endif // MPPI_RL_CPP_MPPI_RL_CONTROLLER_HPP