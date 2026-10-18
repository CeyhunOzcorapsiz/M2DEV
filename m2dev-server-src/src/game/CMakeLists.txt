file(GLOB_RECURSE GAME_SOURCES CONFIGURE_DEPENDS "*.h" "*.c" "*.cpp")

add_executable(game ${GAME_SOURCES})
if(ENABLE_AUTO_RECONNECT)
    target_compile_definitions(game PRIVATE ENABLE_AUTO_RECONNECT)
endif()
if(ENABLE_CHANNEL_CHANGE)
    target_compile_definitions(game PRIVATE ENABLE_CHANNEL_CHANGE)
endif()
if(ENABLE_PVE_ONLY)
    target_compile_definitions(game PRIVATE ENABLE_PVE_ONLY)
endif()

target_compile_definitions(game PRIVATE GIT_DESCRIBE="${GIT_DESCRIBE_VERSION}")

target_link_libraries(game
	common
	libgame
	libpoly
	libsql
	libthecore
	liblua

	# external
	mariadbclient
	sodium
)

if (WIN32)
    target_link_libraries(game ws2_32)
    # Suppress C4244 from STL <utility> template instantiations with Lua number types
    target_compile_options(game PRIVATE /wd4244)
else()
    target_link_libraries(game pthread)
    if (CMAKE_SYSTEM_NAME STREQUAL "FreeBSD")
        target_link_libraries(game md)
    endif()
endif()

# Precompiled stdafx.h (MSVC): a changed shared header no longer re-parses the STL/common layer
# in every file. Files that put code before stdafx.h keep compiling without it.
if(MSVC)
    target_precompile_headers(game PRIVATE "$<$<COMPILE_LANGUAGE:CXX>:${CMAKE_CURRENT_SOURCE_DIR}/stdafx.h>")
    set_source_files_properties(ani.cpp blend_item.cpp castle.cpp cube.cpp FSM.cpp version.cpp PROPERTIES SKIP_PRECOMPILE_HEADERS ON)
endif()
