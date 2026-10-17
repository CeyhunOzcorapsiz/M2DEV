// Exercise the production socket implementation, not a copied address parser.
#include "libthecore/stdafx.h"
#include <cstdlib>

// Logging is unrelated to binding. No other production network function is stubbed.
std::string_view _format(std::string_view text, ...) { return text; }
void _sys_err(std::string_view, const std::source_location&) {}
void _sys_log(int, std::string_view) {}

static void Require(bool condition, const char* message) {
    if (!condition) { fprintf(stderr, "%s\n", message); std::exit(1); }
}
static void BoundAndReachable(const char* address, unsigned long expected) {
    const int listener = socket_tcp_bind(address, 0);
    Require(listener >= 0, "Binding failed");
    sockaddr_in actual{}; socklen_t length = sizeof(actual);
    Require(getsockname(listener, reinterpret_cast<sockaddr*>(&actual), &length) == 0, "getsockname failed");
    Require(actual.sin_addr.s_addr == expected, "Unexpected listening interface");
    socket_t client = socket(AF_INET, SOCK_STREAM, 0);
    Require(client != INVALID_SOCKET, "Client socket failed");
    actual.sin_addr.s_addr = inet_addr("127.0.0.1");
    Require(connect(client, reinterpret_cast<sockaddr*>(&actual), sizeof(actual)) == 0, "Loopback cannot reach listener");
    socket_close(client); socket_close(listener);
}
int main() {
#ifdef OS_WINDOWS
    WSADATA data{}; Require(WSAStartup(MAKEWORD(2, 2), &data) == 0, "WSAStartup failed");
#endif
    BoundAndReachable(nullptr, INADDR_ANY);
    BoundAndReachable("", INADDR_ANY);
    BoundAndReachable("0", INADDR_ANY);
    BoundAndReachable("0.0.0.0", INADDR_ANY);
    BoundAndReachable("127.0.0.1", inet_addr("127.0.0.1"));
    Require(socket_tcp_bind("not-an-ip", 0) == -1, "Invalid bind address must not fall back to wildcard");
#ifdef OS_WINDOWS
    WSACleanup();
#endif
    puts("Production sockets: default/wildcard/loopback reachable; invalid bind rejected");
}
