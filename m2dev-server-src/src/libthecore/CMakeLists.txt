file(GLOB_RECURSE LIBTHECORE_SOURCES CONFIGURE_DEPENDS "*.h" "*.cpp")

add_library(libthecore STATIC ${LIBTHECORE_SOURCES})

target_link_libraries(libthecore 
	common
	spdlog
)
