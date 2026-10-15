cmake_minimum_required(VERSION 3.19)
project(pve_balance LANGUAGES CXX)
enable_testing()
add_executable(balance_probe production_probe.cpp)
target_compile_features(balance_probe PRIVATE cxx_std_17)
target_include_directories(balance_probe PRIVATE ../../../m2dev-server-src/src)
find_package(Python3 REQUIRED COMPONENTS Interpreter)
add_test(NAME pve_production_balance COMMAND "${Python3_EXECUTABLE}"
    "${CMAKE_CURRENT_SOURCE_DIR}/check_pve_balance.py" --probe "$<TARGET_FILE:balance_probe>")
