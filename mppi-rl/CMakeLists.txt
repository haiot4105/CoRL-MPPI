cmake_minimum_required(VERSION 3.20)
project(mppi-rl-cpp)

set(CMAKE_CXX_STANDARD 20)
# set(CMAKE_POLICY_DEFAULT_CMP0077 NEW)


# add_compile_options(-O0 -g -fno-omit-frame-pointer)

# add_compile_options(-O3 -march=native -ffast-math)




find_package(Threads REQUIRED)
find_package(Python REQUIRED COMPONENTS Interpreter Development NumPy)
find_package(BLAS REQUIRED)
find_package(LAPACK REQUIRED)

find_package(onnxruntime CONFIG REQUIRED)
find_package(ortools CONFIG REQUIRED)


set(BUILD_SHARED_LIBS OFF)

message(STATUS "BLAS VENDOR:    " ${BLA_VENDOR})
message(STATUS "BLAS LIBRARIES: " ${BLAS_LIBRARIES})




set(XTENSOR_USE_XSIMD 1)

add_subdirectory(libs/pybind11)
add_subdirectory(libs/xsimd)
add_subdirectory(libs/xtl)
add_subdirectory(libs/xtensor)
add_subdirectory(libs/xtensor-blas)
add_subdirectory(libs/xtensor-python)



add_library(mppi_rl_controller_library
        src/cpp/dynamics.cpp
        src/cpp/adjust_distribution.cpp
        src/cpp/rl_controller.cpp
        src/cpp/mppi_orca_controller.cpp
        src/cpp/mppi_rl_controller.cpp
        src/cpp/mppi_rl_controller_old.cpp
        src/cpp/utils.cpp
        src/cpp/orca_lines.cpp

)

set_target_properties(mppi_rl_controller_library PROPERTIES POSITION_INDEPENDENT_CODE ON)


target_include_directories(mppi_rl_controller_library
        PUBLIC
        ${PROJECT_SOURCE_DIR}/include
        )

target_compile_definitions(mppi_rl_controller_library PUBLIC -DUSE_CBLAS)

if(CMAKE_CXX_COMPILER_ID STREQUAL "GNU")
    target_link_options(mppi_rl_controller_library PUBLIC -static-libgcc -static-libstdc++)
endif()


target_link_libraries(mppi_rl_controller_library PUBLIC onnxruntime::onnxruntime)


target_link_libraries(mppi_rl_controller_library PUBLIC onnxruntime)
target_link_libraries(mppi_rl_controller_library PUBLIC ${LAPACK_LIBRARIES})
target_link_libraries(mppi_rl_controller_library PUBLIC xtensor)
target_link_libraries(mppi_rl_controller_library PUBLIC xtensor-blas)
target_link_libraries(mppi_rl_controller_library PUBLIC xsimd)
target_link_libraries(mppi_rl_controller_library PUBLIC ortools::ortools)


target_compile_options(mppi_rl_controller_library PRIVATE -O2 -fno-fast-math -ffp-contract=off -fexcess-precision=standard)


pybind11_add_module(_mppi_rl src/python/mppi_rl.cpp NO_EXTRAS)
target_link_options(_mppi_rl PUBLIC -static-libgcc -static-libstdc++)

target_link_libraries(_mppi_rl PUBLIC xtensor-python Python::NumPy)
target_link_libraries(_mppi_rl PUBLIC onnxruntime::onnxruntime)
target_link_libraries(_mppi_rl PRIVATE mppi_rl_controller_library ortools::ortools)

target_compile_options(_mppi_rl PRIVATE -O2 -fno-fast-math -ffp-contract=off -fexcess-precision=standard)


target_compile_definitions(_mppi_rl PRIVATE MPPI_RL_ENABLE_DEBUG_TRACE=1)
target_compile_definitions(mppi_rl_controller_library PRIVATE MPPI_RL_ENABLE_DEBUG_TRACE=1)






# target_compile_definitions(mppi_rl_controller_library PRIVATE XTENSOR_USE_XSIMD XTENSOR_ENABLE_SIMD)
# target_compile_definitions(_mppi_rl PRIVATE XTENSOR_USE_XSIMD XTENSOR_ENABLE_SIMD)



add_custom_target(mppi_rl_all)
add_dependencies(mppi_rl_all
        mppi_rl_controller_library
        _mppi_rl)





