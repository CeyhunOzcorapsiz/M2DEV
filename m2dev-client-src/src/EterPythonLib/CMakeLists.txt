file(GLOB_RECURSE FILE_SOURCES CONFIGURE_DEPENDS "*.h" "*.c" "*.cpp")

add_library(EterPythonLib STATIC ${FILE_SOURCES})

target_link_libraries(EterPythonLib
	mio
)

GroupSourcesByFolder(EterPythonLib)

# Precompiled StdAfx.h (MSVC): every source here includes it first.
if(MSVC)
    target_precompile_headers(EterPythonLib PRIVATE "$<$<COMPILE_LANGUAGE:CXX>:${CMAKE_CURRENT_SOURCE_DIR}/StdAfx.h>")
endif()
