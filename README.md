# CoRL-MPPI: Enhancing MPPI With Learnable Behaviours for Efficient and Provably Safe Multi-Robot Collision Avoidance

This repository contains the source code and experiment suite for evaluating CoRL-MPPI, an MPPI-based multi-robot collision avoidance method guided by learned behavior policy.

The repository is split into two main parts:

* [`mppi-rl-src/`](mppi-rl-src/README.md) contains the C++ implementation of the controllers, pybind11 bindings and ONNX policy weights.
* [`mppi-rl-experiments/`](mppi-rl-experiments/README.md) contains Docker setup, benchmark scenarios, algorithm configurations, experiment runners, results files, and plotting utilities.

For reproducing experiments, start with the Docker instructions in [`mppi-rl-experiments/README.md`](mppi-rl-experiments/README.md). For details about the installable controller package, see [`mppi-rl-src/README.md`](mppi-rl-src/README.md).
