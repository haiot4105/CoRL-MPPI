# CoRL-MPPI: Enhancing MPPI With Learnable Behaviours for Efficient and Provably Safe Multi-Robot Collision Avoidance

<p align="center">
  <img src="animations/animation_diffdrive_circle_layered.gif" />
</p>

This repository contains the source code, reinforcement-learning training code, and experiment suite for evaluating CoRL-MPPI, an MPPI-based multi-robot collision avoidance method guided by a learned behavior policy.

The repository is split into three main parts:

* [`mppi-rl-src/`](mppi-rl-src/README.md) contains the controller implementation, pybind11 bindings, and ONNX policy weights.
* [`mppi-rl-training/`](mppi-rl-training/README.md) contains the reinforcement-learning training and ONNX export code used to obtain the learned proposal policies.
* [`mppi-rl-experiments/`](mppi-rl-experiments/README.md) contains Docker setup, benchmark scenarios, algorithm configurations, experiment runners, results files, and plotting utilities.

For reproducing experiments, start with the Docker instructions in [`mppi-rl-experiments/README.md`](mppi-rl-experiments/README.md). For training the learned proposal policies, see [`mppi-rl-training/README.md`](mppi-rl-training/README.md). For details about the installable controller package, see [`mppi-rl-src/README.md`](mppi-rl-src/README.md).
