#include "syslog_rotate_sink.h"
#include <iostream>
#include <stdexcept>

std::string contents() {
    std::ifstream file("syslog.log");
    return {std::istreambuf_iterator<char>(file), std::istreambuf_iterator<char>()};
}

void send(syslog_rotate_sink& sink, const char* text, bool future = false) {
    spdlog::details::log_msg msg(spdlog::source_loc{}, "test", spdlog::level::info, text);
    if (future) msg.time += std::chrono::hours(48);
    sink.log(msg);
    sink.flush();
}

int main() {
    const auto root = std::filesystem::current_path();
    for (int mode = 0; mode < 5; ++mode) {
        const auto dir = root / ("case-" + std::to_string(mode));
        std::filesystem::create_directories(dir);
        std::filesystem::current_path(dir);
        if (mode == 3) {
            std::filesystem::create_directory("syslog.log");
            bool failed = false;
            try { syslog_rotate_sink sink; } catch (const spdlog::spdlog_ex&) { failed = true; }
            if (!failed) throw std::runtime_error("Open failure was silent");
            continue;
        }
        syslog_rotate_sink sink;
        send(sink, "preserve-me");
        if (mode == 1) { std::ofstream obstruction("log"); obstruction << "blocked"; }
        if (mode == 2) {
            const auto tm = spdlog::details::os::localtime();
            char date[16]; std::strftime(date, sizeof(date), "%Y-%m-%d", &tm);
            std::filesystem::create_directories(std::filesystem::path("log") / (std::string("syslog_") + date + ".log"));
        }
        if (mode == 4) {
            const auto tm = spdlog::details::os::localtime();
            char date[16]; std::strftime(date, sizeof(date), "%Y-%m-%d", &tm);
            std::filesystem::create_directories("log");
            std::ofstream archive(std::filesystem::path("log") / (std::string("syslog_") + date + ".log"));
            archive << "earlier-archive";
        }
        bool failed = false;
        try { send(sink, "after-rotation", true); } catch (const spdlog::spdlog_ex&) { failed = true; }
        if (mode == 0 || mode == 4) {
            if (failed || contents().find("after-rotation") == std::string::npos)
                throw std::runtime_error("Rotation failed");
            bool preserved = false;
            for (const auto& entry : std::filesystem::directory_iterator("log")) {
                std::ifstream file(entry.path());
                const std::string text{std::istreambuf_iterator<char>(file), std::istreambuf_iterator<char>()};
                preserved |= text.find("preserve-me") != std::string::npos;
            }
            if (!preserved) throw std::runtime_error("Archive lost contents");
            if (mode == 4) {
                bool earlier=false;
                for (const auto& entry : std::filesystem::directory_iterator("log")) {
                    std::ifstream file(entry.path());
                    const std::string text{std::istreambuf_iterator<char>(file),std::istreambuf_iterator<char>()};
                    earlier |= text.find("earlier-archive") != std::string::npos;
                }
                if (!earlier) throw std::runtime_error("Existing archive overwritten");
            }
        } else if (!failed || contents().find("preserve-me") == std::string::npos) {
            throw std::runtime_error("Failed archive removed original log");
        } else {
            send(sink, "retained-during-backoff", true);
            if (contents().find("retained-during-backoff") == std::string::npos)
                throw std::runtime_error("Rotation failure backoff dropped new logs");
        }
    }
    std::filesystem::current_path(root);
    std::cout << "Five log rotation/error preservation checks passed\n";
}
