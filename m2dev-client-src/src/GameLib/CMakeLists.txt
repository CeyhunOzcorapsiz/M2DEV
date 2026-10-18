file(GLOB_RECURSE FILE_SOURCES CONFIGURE_DEPENDS "*.h" "*.c" "*.cpp")

add_library(GameLib STATIC ${FILE_SOURCES})

target_link_libraries(GameLib
	lzo2
	mio
)

GroupSourcesByFolder(GameLib)

# Precompiled StdAfx.h (MSVC): every source here includes it first.
if(MSVC)
    target_precompile_headers(GameLib PRIVATE "$<$<COMPILE_LANGUAGE:CXX>:${CMAKE_CURRENT_SOURCE_DIR}/StdAfx.h>")
endif()
