cmake_minimum_required(VERSION 3.19)

project(m2dev-client-src)

set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

option(ENABLE_MATERIAL_STORAGE "Enable transactional account material storage (acceptance pending)" OFF)
if(ENABLE_MATERIAL_STORAGE)
    add_compile_definitions(ENABLE_MATERIAL_STORAGE)
endif()
option(ENABLE_ACCOUNT_STORAGE "Enable transactional account item vault (acceptance pending)" OFF)
if(ENABLE_ACCOUNT_STORAGE)
    if(NOT ENABLE_MATERIAL_STORAGE)
        message(FATAL_ERROR "Account storage requires ENABLE_MATERIAL_STORAGE")
    endif()
    add_compile_definitions(ENABLE_ACCOUNT_STORAGE)
endif()
option(ENABLE_INVENTORY_SORT "Enable server-side inventory sort and stack merge (acceptance pending)" OFF)
if(ENABLE_INVENTORY_SORT)
    add_compile_definitions(ENABLE_INVENTORY_SORT)
endif()
option(ENABLE_EMBLEM_V2 "Enable the seal engine client (typed HUD/VFX packets, Tempo input)" OFF)
if(ENABLE_EMBLEM_V2)
    add_compile_definitions(ENABLE_EMBLEM_V2)
endif()
option(ENABLE_SKILL_MARKS "Enable Huner Damgalari client (Revizyon 06)" OFF)
if(ENABLE_SKILL_MARKS)
    add_compile_definitions(ENABLE_SKILL_MARKS)
endif()
option(ENABLE_SEAL_VAULT "Enable the seal vault (K20): 14 seal slots, DS window as vault, Dragon Souls retired" OFF)
if(ENABLE_SEAL_VAULT)
    add_compile_definitions(ENABLE_SEAL_VAULT)
endif()
option(ENABLE_MAILBOX "Enable identity-preserving mailbox delivery (acceptance pending)" OFF)
if(ENABLE_MAILBOX)
    if(NOT ENABLE_MATERIAL_STORAGE)
        message(FATAL_ERROR "Mailbox requires ENABLE_MATERIAL_STORAGE (shared account lock and session fences)")
    endif()
    add_compile_definitions(ENABLE_MAILBOX)
endif()

# ASan support
option(ENABLE_ASAN "Enable AddressSanitizer" OFF)
option(ENABLE_INVENTORY_OVERHAUL "Enable four-page inventory and wide cell positions" OFF)
if(ENABLE_INVENTORY_OVERHAUL)
    add_compile_definitions(ENABLE_INVENTORY_OVERHAUL)
endif()
if(ENABLE_MATERIAL_STORAGE AND NOT ENABLE_INVENTORY_OVERHAUL)
    message(FATAL_ERROR "Material storage requires ENABLE_INVENTORY_OVERHAUL")
endif()
option(ENABLE_PVE_ONLY "Disable player combat controls for the PvE server" ON)
option(ENABLE_UI_SCALE "Enable logical UI scale (acceptance pending)" OFF)
option(ENABLE_AUTO_RECONNECT "Enable bounded fresh-auth reconnect" OFF)
option(ENABLE_INPUT_CUSTOMIZATION "Enable conflict-safe shortcuts and XInput controls" OFF)
option(ENABLE_CHANNEL_CHANGE "Enable server-approved fresh-auth channel transfer" OFF)
if(ENABLE_CHANNEL_CHANGE AND NOT ENABLE_AUTO_RECONNECT)
    message(FATAL_ERROR "Channel transfer requires the validated fresh-auth reconnect flow")
endif()
option(ENABLE_WINDOW_RESIZE "Enable tested window resize and reset rollback path" OFF)

set(CMAKE_MODULE_PATH
	${CMAKE_MODULE_PATH}
	"${CMAKE_CURRENT_SOURCE_DIR}/buildtool"
)

include(Utils)

set(CMAKE_CONFIGURATION_TYPES "Debug;RelWithDebInfo;Release" CACHE STRING "Configurations" FORCE)
set(CMAKE_MSVC_DEBUG_INFORMATION_FORMAT "$<$<CONFIG:Debug,RelWithDebInfo,Release>:ProgramDatabase>")

set_property(GLOBAL PROPERTY USE_FOLDERS ON)
set(CMAKE_MSVC_RUNTIME_LIBRARY "MultiThreaded$<$<CONFIG:Debug>:Debug>")
set(CMAKE_CXX_FLAGS_RELEASE "${CMAKE_CXX_FLAGS_RELEASE} /Zi")
set(CMAKE_EXE_LINKER_FLAGS_RELEASE "${CMAKE_EXE_LINKER_FLAGS_RELEASE} /DEBUG")

add_compile_options("$<$<CXX_COMPILER_ID:MSVC>:/utf-8>")
add_compile_options(/MP)

if(MSVC)
	add_compile_definitions(UNICODE _UNICODE)
endif()

add_compile_options(
	$<$<CXX_COMPILER_ID:MSVC>:/wd4828>
	$<$<CXX_COMPILER_ID:MSVC>:/wd4996>
	$<$<CXX_COMPILER_ID:MSVC>:/wd5033>
)

# ASan flags
if(ENABLE_ASAN)
	if(MSVC)
		add_compile_options(/fsanitize=address)
		add_link_options(/fsanitize=address)
		add_definitions(-D_DISABLE_VECTOR_ANNOTATION)
		add_definitions(-D_DISABLE_STRING_ANNOTATION)
	else()
		add_compile_options(-fsanitize=address -fno-omit-frame-pointer)
		add_link_options(-fsanitize=address)
	endif()
endif()

add_definitions(-DNOMINMAX)
add_definitions(-DWIN32_LEAN_AND_MEAN)
add_definitions(-D_CRT_SECURE_NO_WARNINGS)
add_definitions(-DWINDOWS_IGNORE_PACKING_MISMATCH)

add_definitions(-DUSE_LOD)
add_definitions(-DDUNGEON_WORK)
add_definitions(-DBUILDING_GRANNY_STATIC)
add_definitions(-DGRANNY_THREADED)
add_definitions(-DPy_NO_ENABLE_SHARED)

add_compile_definitions("$<$<CONFIG:Debug>:DEBUG>")
add_compile_definitions("$<$<CONFIG:RelWithDebInfo>:_DISTRIBUTE>")
add_compile_definitions("$<$<CONFIG:Release>:_DISTRIBUTE>")

include_directories("src")
include_directories("extern/include")
include_directories("vendor/libsodium/src/libsodium/include")
include_directories("vendor/freetype-2.13.3/include")

# Add subdirectories for libraries and executables
add_subdirectory(vendor)
add_subdirectory(src)
add_subdirectory(extern)

if(ENABLE_WINDOW_RESIZE)
	foreach(target IN ITEMS EterLib EterPythonLib UserInterface)
		target_compile_definitions(${target} PRIVATE ENABLE_WINDOW_RESIZE)
	endforeach()
endif()

if(ENABLE_UI_SCALE)
    if(NOT ENABLE_WINDOW_RESIZE)
        message(FATAL_ERROR "UI scale requires the validated ENABLE_WINDOW_RESIZE layout path")
    endif()
    target_compile_definitions(EterPythonLib PRIVATE ENABLE_UI_SCALE)
    target_compile_definitions(UserInterface PRIVATE ENABLE_UI_SCALE)
endif()
if(ENABLE_AUTO_RECONNECT)
    target_compile_definitions(UserInterface PRIVATE ENABLE_AUTO_RECONNECT)
endif()
if(ENABLE_INPUT_CUSTOMIZATION)
    target_compile_definitions(UserInterface PRIVATE ENABLE_INPUT_CUSTOMIZATION)
endif()
if(ENABLE_CHANNEL_CHANGE)
    target_compile_definitions(UserInterface PRIVATE ENABLE_CHANNEL_CHANGE)
endif()
