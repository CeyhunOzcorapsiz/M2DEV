cmake_minimum_required(VERSION 3.15)
project(dungeon_journal_regressions LANGUAGES CXX)
enable_testing()
add_executable(dungeon_journal_regressions dungeon_journal_regressions.cpp)
target_compile_features(dungeon_journal_regressions PRIVATE cxx_std_20)
target_compile_definitions(dungeon_journal_regressions PRIVATE NOMINMAX)
add_test(NAME dungeon_journal_regressions COMMAND dungeon_journal_regressions)

find_package(Python3 REQUIRED COMPONENTS Interpreter)
set(TRAVEL_SOURCE "${CMAKE_CURRENT_SOURCE_DIR}/../../../m2dev-server-src/src/game/dungeon_info.cpp")
add_custom_command(OUTPUT "${CMAKE_CURRENT_BINARY_DIR}/travel_gate.cpp"
    COMMAND "${Python3_EXECUTABLE}" "${CMAKE_CURRENT_SOURCE_DIR}/generate_travel_gate.py"
        "${TRAVEL_SOURCE}" "${CMAKE_CURRENT_BINARY_DIR}/travel_gate.cpp"
    DEPENDS "${TRAVEL_SOURCE}" "${CMAKE_CURRENT_SOURCE_DIR}/generate_travel_gate.py" VERBATIM)
add_executable(dungeon_travel_gate "${CMAKE_CURRENT_BINARY_DIR}/travel_gate.cpp")
target_compile_features(dungeon_travel_gate PRIVATE cxx_std_20)
target_include_directories(dungeon_travel_gate PRIVATE "${CMAKE_CURRENT_SOURCE_DIR}/../../../m2dev-server-src/src/common")
add_test(NAME dungeon_travel_gate COMMAND dungeon_travel_gate)
