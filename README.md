# CoRL-MPPI: Enhancing MPPI With Learnable Behaviours for Efficient and Provably Safe Multi-Robot Collision Avoidance

<table align="center">
  <tr>
    <td align="center"><strong>Diff-drive, Circle-Layered</strong></td>
    <td align="center"><strong>Car-like, Circle-Layered</strong></td>
  </tr>
  <tr>
    <td align="center"><img src="animations/animation_diffdrive_circle_layered.gif" width="360"/></td>
    <td align="center"><img src="animations/animation_car_like_circle_layered.gif" width="360"/></td>
  </tr>
</table>

This repository contains the source code, reinforcement-learning training code, and experiment suite for evaluating CoRL-MPPI, an MPPI-based multi-robot collision avoidance method guided by a learned behavior policy.

The repository is split into three main parts:

* [`mppi-rl-src/`](mppi-rl-src/README.md) contains the controller implementation, pybind11 bindings, and ONNX policy weights.
* [`mppi-rl-training/`](mppi-rl-training/README.md) contains the reinforcement-learning training and ONNX export code used to obtain the learned proposal policies.
* [`mppi-rl-experiments/`](mppi-rl-experiments/README.md) contains Docker setup, benchmark scenarios, algorithm configurations, experiment runners, results files, and plotting utilities.

For reproducing experiments, start with the Docker instructions in [`mppi-rl-experiments/README.md`](mppi-rl-experiments/README.md). For training the learned proposal policies, see [`mppi-rl-training/README.md`](mppi-rl-training/README.md). For details about the installable controller package, see [`mppi-rl-src/README.md`](mppi-rl-src/README.md).
