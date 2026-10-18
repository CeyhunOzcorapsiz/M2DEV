cmake_minimum_required(VERSION 3.15)
project(m2dev-server-src)

set(CMAKE_CXX_STANDARD 20)
set(CMAKE_C_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

option(ENABLE_MATERIAL_STORAGE "Enable transactional account material storage (acceptance pending)" OFF)
option(ENABLE_STARTER_FLOW "Enable bound starter items and atomic account starter reward (018)" OFF)
if(ENABLE_STARTER_FLOW)
    if(NOT ENABLE_MATERIAL_STORAGE)
        message(FATAL_ERROR "ENABLE_STARTER_FLOW requires ENABLE_MATERIAL_STORAGE")
    endif()
    add_compile_definitions(ENABLE_STARTER_FLOW)
endif()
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
option(ENABLE_SEAL_VAULT "Enable the seal vault (K20): 14 seal slots, DS window as vault, Dragon Souls retired" OFF)
if(ENABLE_SEAL_VAULT)
    add_compile_definitions(ENABLE_SEAL_VAULT)
endif()
if(ENABLE_STARTER_FLOW AND NOT ENABLE_SEAL_VAULT)
    message(FATAL_ERROR "ENABLE_STARTER_FLOW requires ENABLE_SEAL_VAULT")
endif()
option(ENABLE_EMBLEM_V2 "Enable the seal engine (Revizyon 05): 16 school cores, supports, resonance, oaths; replaces Alternative Arts" OFF)
if(ENABLE_EMBLEM_V2)
    if(NOT ENABLE_SEAL_VAULT)
        message(FATAL_ERROR "The seal engine reads seals from the seal vault slots (ENABLE_SEAL_VAULT)")
    endif()
    add_compile_definitions(ENABLE_EMBLEM_V2)
endif()
option(ENABLE_SKILL_MARKS "Enable Huner Damgalari (Revizyon 06): three deterministic mark stages per attack skill" OFF)
if(ENABLE_SKILL_MARKS)
    if(NOT ENABLE_EMBLEM_V2)
        message(FATAL_ERROR "Skill marks apply through the seal engine (ENABLE_EMBLEM_V2)")
    endif()
    add_compile_definitions(ENABLE_SKILL_MARKS)
endif()
option(ENABLE_CRAFT_ROUTE "Enable Zanaat Rotasi K14: refines never break or downgrade; failures fill a guaranteed-success bar" OFF)
if(ENABLE_CRAFT_ROUTE)
    add_compile_definitions(ENABLE_CRAFT_ROUTE)
endif()
option(ENABLE_CONTRACTS "Enable Rota Sozlesmeleri (Revizyon 08): deterministic daily contracts, no blind draw" OFF)
if(ENABLE_CONTRACTS)
    if(NOT ENABLE_SEAL_VAULT)
        message(FATAL_ERROR "Contracts share the seal packet block and reward seals (ENABLE_SEAL_VAULT)")
    endif()
    add_compile_definitions(ENABLE_CONTRACTS)
endif()
option(ENABLE_BASE_LOOT "Enable K18 base looting: yang for everyone, owned materials and seals straight to the bag" OFF)
if(ENABLE_BASE_LOOT)
    add_compile_definitions(ENABLE_BASE_LOOT)
endif()
option(ENABLE_EVENT_CALENDAR "Enable C4.1 weekly event calendar backed by all-empire privs" OFF)
if(ENABLE_EVENT_CALENDAR)
    add_compile_definitions(ENABLE_EVENT_CALENDAR)
endif()
option(ENABLE_DUNGEON_FLOW "Enable K17 dungeon stage goals, HUD and 1.5 s auto advance" OFF)
if(ENABLE_DUNGEON_FLOW)
    add_compile_definitions(ENABLE_DUNGEON_FLOW)
endif()
option(ENABLE_MASTERY_INSCRIPTION "Enable K6 Ustalik Yaziti: +2 effective skill levels for the subclass, cap 50" OFF)
if(ENABLE_MASTERY_INSCRIPTION)
    add_compile_definitions(ENABLE_MASTERY_INSCRIPTION)
endif()
option(ENABLE_MARKET_HISTORY "Enable Pazar Aynasi+ price history: per-day median and volume of offline shop sales" OFF)
if(ENABLE_MARKET_HISTORY)
    add_compile_definitions(ENABLE_MARKET_HISTORY)
endif()
option(ENABLE_ATTR_REFINE "Enable K14 bonus line refinement with a per-item budget; worse results keep the old value" OFF)
if(ENABLE_ATTR_REFINE)
    add_compile_definitions(ENABLE_ATTR_REFINE)
endif()
option(ENABLE_SHOUT_GUARD "Reject the same shout advert within 2 minutes" OFF)
if(ENABLE_SHOUT_GUARD)
    add_compile_definitions(ENABLE_SHOUT_GUARD)
endif()
option(ENABLE_MEMORIES "Enable K10/K22 account-wide boss Memories: four theme passives per character" OFF)
if(ENABLE_MEMORIES)
    add_compile_definitions(ENABLE_MEMORIES)
endif()
option(ENABLE_ACHIEVEMENTS "Enable K26 achievements: server counters, power-free rewards" OFF)
if(ENABLE_ACHIEVEMENTS)
    add_compile_definitions(ENABLE_ACHIEVEMENTS)
endif()
option(ENABLE_SEAL_DROPS "Enable K27 drop sources for seals, oaths, drafts, ink, dust and the mastery inscription" OFF)
if(ENABLE_SEAL_DROPS)
    add_compile_definitions(ENABLE_SEAL_DROPS)
endif()
option(ENABLE_DEV_TEST_LAB "Enable isolated GM dev test lab (U02): stations, dummies, DPS monitor, mini dungeon" OFF)
if(ENABLE_DEV_TEST_LAB)
    if(NOT ENABLE_SEAL_VAULT OR NOT ENABLE_EMBLEM_V2)
        message(FATAL_ERROR "ENABLE_DEV_TEST_LAB requires ENABLE_SEAL_VAULT and ENABLE_EMBLEM_V2")
    endif()
    add_compile_definitions(ENABLE_DEV_TEST_LAB)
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
option(ENABLE_OFFLINE_SHOP_TRANSACTIONS "Compile offline shop transaction worker foundation (no live integration)" OFF)
option(ENABLE_PLAYER_SAVE_SESSION_GUARD "Reject stale player saves after successful character loads" ON)
if(ENABLE_MATERIAL_STORAGE AND NOT ENABLE_INVENTORY_OVERHAUL)
    message(FATAL_ERROR "Material storage requires ENABLE_INVENTORY_OVERHAUL")
endif()
if(ENABLE_MATERIAL_STORAGE AND NOT ENABLE_PLAYER_SAVE_SESSION_GUARD)
    message(FATAL_ERROR "Material storage requires the player session guard")
endif()
option(ENABLE_PVE_ONLY "Disable player combat, duels and guild war requests" ON)
option(ENABLE_AUTO_RECONNECT "Keep authenticated dungeon reconnect grace (90 seconds)" OFF)
option(ENABLE_CHANNEL_CHANGE "Enable server-approved fresh-auth channel transfer" OFF)
if(ENABLE_CHANNEL_CHANGE AND NOT ENABLE_AUTO_RECONNECT)
    message(FATAL_ERROR "Channel transfer requires the validated reconnect lifecycle")
endif()

set(CMAKE_MODULE_PATH
	${CMAKE_MODULE_PATH}
	"${CMAKE_CURRENT_SOURCE_DIR}/buildtool"
)

set(CMAKE_INSTALL_PREFIX "${CMAKE_BINARY_DIR}/_install")

if(WIN32)
	set_property(GLOBAL PROPERTY USE_FOLDERS ON)
	
	set(CMAKE_MSVC_RUNTIME_LIBRARY "MultiThreaded$<$<CONFIG:Debug>:Debug>")
	
	add_compile_options(
		$<$<AND:$<CXX_COMPILER_ID:MSVC>,$<COMPILE_LANGUAGE:CXX>>:/utf-8>
		$<$<AND:$<CXX_COMPILER_ID:MSVC>,$<COMPILE_LANGUAGE:CXX>>:/Zc:preprocessor>
	)
	
	if (MSVC)
		add_compile_options(/MP)
	endif()
else()
	include_directories(${MARIADB_INCLUDE_DIR})
	
	add_compile_options("$<$<CXX_COMPILER_ID:GNU>:-finput-charset=UTF-8>")
endif()

add_compile_definitions(
  $<$<PLATFORM_ID:Windows>:OS_WINDOWS>
  $<$<PLATFORM_ID:FreeBSD>:OS_FREEBSD>
  $<$<PLATFORM_ID:Linux>:OS_LINUX>
  $<$<PLATFORM_ID:Darwin>:OS_MACOS>
)

set(CMAKE_ARCHIVE_OUTPUT_DIRECTORY ${CMAKE_BINARY_DIR}/lib)
set(CMAKE_LIBRARY_OUTPUT_DIRECTORY ${CMAKE_BINARY_DIR}/lib)
set(CMAKE_RUNTIME_OUTPUT_DIRECTORY ${CMAKE_BINARY_DIR}/bin)

# Derive a version string from git for the db target
find_package(Git QUIET)
if(GIT_FOUND)
	execute_process(
		COMMAND ${GIT_EXECUTABLE} -C ${CMAKE_SOURCE_DIR} describe --always --dirty --tags
		OUTPUT_VARIABLE GIT_DESCRIBE_VERSION
		OUTPUT_STRIP_TRAILING_WHITESPACE
		ERROR_QUIET
	)
endif()

if(NOT GIT_DESCRIBE_VERSION)
	if(GIT_FOUND)
		execute_process(
			COMMAND ${GIT_EXECUTABLE} -C ${CMAKE_SOURCE_DIR} rev-parse --short HEAD
			OUTPUT_VARIABLE GIT_DESCRIBE_VERSION
			OUTPUT_STRIP_TRAILING_WHITESPACE
			ERROR_QUIET
		)
	else()
		set(GIT_DESCRIBE_VERSION "unknown")
	endif()
endif()

if(NOT GIT_DESCRIBE_VERSION)
	set(GIT_DESCRIBE_VERSION "unknown")
endif()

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

include_directories(src)
include_directories(include)

# MariDB includes
include_directories(${CMAKE_BINARY_DIR}/vendor/mariadb-connector-c-3.4.5/include)
include_directories(${CMAKE_CURRENT_SOURCE_DIR}/vendor/mariadb-connector-c-3.4.5/include)

add_subdirectory(src)
add_subdirectory(vendor)
