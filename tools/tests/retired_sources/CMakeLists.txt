cmake_minimum_required(VERSION 3.19)
project(retired_source_regressions LANGUAGES C CXX)
enable_testing()
find_package(Python3 REQUIRED COMPONENTS Interpreter)
set_property(DIRECTORY APPEND PROPERTY CMAKE_CONFIGURE_DEPENDS
    "${CMAKE_CURRENT_SOURCE_DIR}/generate_fixtures.py"
    "${CMAKE_CURRENT_SOURCE_DIR}/../../../m2dev-server-src/src/game/questmanager.cpp"
    "${CMAKE_CURRENT_SOURCE_DIR}/../../../m2dev-server-src/src/game/questlua_pc.cpp"
    "${CMAKE_CURRENT_SOURCE_DIR}/../../../m2dev-server-src/src/game/item_manager.cpp"
    "${CMAKE_CURRENT_SOURCE_DIR}/../../../m2dev-server-src/src/game/char_item.cpp"
    "${CMAKE_CURRENT_SOURCE_DIR}/../../../m2dev-server-src/src/game/shop.cpp"
    "${CMAKE_CURRENT_SOURCE_DIR}/../../../m2dev-server-src/src/game/shopEx.cpp"
    "${CMAKE_CURRENT_SOURCE_DIR}/../../../m2dev-server/share/locale/english/quest/training_mount.quest")
execute_process(COMMAND "${Python3_EXECUTABLE}" "${CMAKE_CURRENT_SOURCE_DIR}/generate_fixtures.py"
    "${CMAKE_CURRENT_BINARY_DIR}/production_gates.cpp" COMMAND_ERROR_IS_FATAL ANY)
add_subdirectory(../../../m2dev-server-src/src/liblua lua EXCLUDE_FROM_ALL)
add_executable(retired_source_tests "${CMAKE_CURRENT_BINARY_DIR}/production_gates.cpp")
target_compile_features(retired_source_tests PRIVATE cxx_std_17)
target_link_libraries(retired_source_tests PRIVATE liblua ${CMAKE_DL_LIBS})
if(UNIX)
    target_link_libraries(retired_source_tests PRIVATE m)
endif()
add_test(NAME retired_production_gates COMMAND retired_source_tests)
add_test(NAME retired_source_data COMMAND "${Python3_EXECUTABLE}" "${CMAKE_CURRENT_SOURCE_DIR}/source_data.py" "$<TARGET_FILE:retired_source_tests>")

add_executable(retired_source_tests_on "${CMAKE_CURRENT_BINARY_DIR}/production_gates.cpp")
target_compile_features(retired_source_tests_on PRIVATE cxx_std_17)
target_compile_definitions(retired_source_tests_on PRIVATE ENABLE_BIOLOGIST_SYSTEM ENABLE_SEAL_VAULT)
target_link_libraries(retired_source_tests_on PRIVATE liblua ${CMAKE_DL_LIBS})
if(UNIX)
    target_link_libraries(retired_source_tests_on PRIVATE m)
endif()
add_test(NAME retired_production_gates_flags_on COMMAND retired_source_tests_on)
