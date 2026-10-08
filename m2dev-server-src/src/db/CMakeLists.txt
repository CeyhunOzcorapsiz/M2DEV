file(GLOB_RECURSE DB_SOURCES "*.h" "*.cpp")

add_executable(db ${DB_SOURCES})
if(ENABLE_OFFLINE_SHOP_TRANSACTIONS)
    target_compile_definitions(db PRIVATE ENABLE_OFFLINE_SHOP_TRANSACTIONS)
endif()
if(ENABLE_PLAYER_SAVE_SESSION_GUARD)
    target_compile_definitions(db PRIVATE ENABLE_PLAYER_SAVE_SESSION_GUARD)
endif()

target_compile_definitions(db PRIVATE GIT_DESCRIBE="${GIT_DESCRIBE_VERSION}")

target_link_libraries(db 
	common
	libgame 
	libpoly 
	libsql 
	libthecore

	# external
	mariadbclient
)

if (WIN32)
    target_link_libraries(db ws2_32)
else()
    target_link_libraries(db pthread)
    if (CMAKE_SYSTEM_NAME STREQUAL "FreeBSD")
        target_link_libraries(db md)
    endif()
endif()
