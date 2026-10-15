cmake_minimum_required(VERSION 3.19)
project(unity_wire_regressions LANGUAGES CXX)
enable_testing()
add_executable(unity_wire_tests "${CMAKE_CURRENT_SOURCE_DIR}/wire_layout_tests.cpp")
target_compile_features(unity_wire_tests PRIVATE cxx_std_17)
target_include_directories(unity_wire_tests PRIVATE
    "${CMAKE_CURRENT_SOURCE_DIR}/../../../m2dev-server-src/src"
    "${CMAKE_CURRENT_SOURCE_DIR}/../../../m2dev-server-src/src/common"
)
add_test(NAME unity_wire COMMAND unity_wire_tests)
find_package(Python3 REQUIRED COMPONENTS Interpreter)
add_test(NAME unity_header_ids COMMAND "${Python3_EXECUTABLE}" "${CMAKE_CURRENT_SOURCE_DIR}/check_headers.py")
