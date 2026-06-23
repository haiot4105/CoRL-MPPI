# CoRL-MPPI: Enhancing MPPI With Learnable Behaviours For Efficient And Provably-Safe Multi-Robot Collision Avoidance - Source Code

This directory contains the C++/Python implementation of the CoRL-MPPI and MPPI-ORCA controllers. The package builds a Python module named `mppi_rl`. Most performance-critical logic is implemented in C++ and exposed to Python through pybind11.

## Structure

```text
mppi-rl-src/
└── mppi-rl/
    ├── CMakeLists.txt
    ├── include/          # C++ headers
    ├── src/cpp/          # controller and dynamics implementations
    ├── src/python/       # pybind11 bindings
    ├── python/           # Python package wrappers
    ├── libs/             # git submodules: pybind11, xtensor, etc.
    ├── weights/          # ONNX policy weights
    ├── test/             # lightweight tests
    └── setup.py
```

## Build and Install

The recommended build path is the Docker environment described in `../mppi-rl-experiments/README.md`. It installs system dependencies, OR-Tools, ONNX Runtime, and this package.

For a local install, initialize submodules from the repository root and install the package from this directory:

```bash
git submodule update --init --recursive
cd mppi-rl-src/mppi-rl
pip install . -v
```

The local build requires CMake, a C++20 compiler, BLAS/LAPACK, OR-Tools, ONNX Runtime, Python development headers, NumPy, and Ninja.

## Python Package

After installation, controllers and parameter classes are available from:

```python
from mppi_rl.controllers import MPPIORCAController, MPPIRLController
from mppi_rl.params import MPPIORCAParams, MPPIRLParams
```

The experiment runner resolves learned-policy weights from `mppi-rl/weights/` when an XML configuration specifies a `weights_path`.

