file(GLOB_RECURSE FILE_SOURCES CONFIGURE_DEPENDS "*.h" "*.c" "*.cpp")

add_library(EffectLib STATIC ${FILE_SOURCES})

target_link_libraries(EffectLib
	mio
)

GroupSourcesByFolder(EffectLib)

# Precompiled StdAfx.h (MSVC): every source here includes it first.
if(MSVC)
    target_precompile_headers(EffectLib PRIVATE "$<$<COMPILE_LANGUAGE:CXX>:${CMAKE_CURRENT_SOURCE_DIR}/StdAfx.h>")
endif()
