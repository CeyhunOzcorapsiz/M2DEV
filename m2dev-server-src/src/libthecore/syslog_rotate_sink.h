#pragma once
#include <fstream>
#include <filesystem>
#include <chrono>
#include <iomanip>
#include <ctime>
#include <cstring>

#include <spdlog/spdlog.h>
#include <spdlog/async.h>
#include <spdlog/sinks/basic_file_sink.h>
#include <spdlog/sinks/stdout_color_sinks.h>
#include <spdlog/sinks/daily_file_sink.h>

class syslog_rotate_sink : public spdlog::sinks::base_sink<std::mutex>
{
public:
    syslog_rotate_sink() {
        open_stream();

        auto now = spdlog::log_clock::now();
        m_current_day = day_string(now_tm(now));
        m_rotation_tp = next_rotation_tp(now);
    }

protected:
    void sink_it_(const spdlog::details::log_msg& msg) override {
        auto time = msg.time;
        if (!m_file.is_open()) {
            if (time < m_reopen_tp)
                throw spdlog::spdlog_ex("syslog.log reopen is backing off");
            m_reopen_tp = time + std::chrono::minutes(1);
            open_stream();
        }
        if (time >= m_rotation_tp) {
            rotate(time);
        }

        spdlog::memory_buf_t formatted;
        base_sink<std::mutex>::formatter_->format(msg, formatted);
        m_file.write(formatted.data(), static_cast<std::streamsize>(formatted.size()));
        if (!m_file) {
            throw spdlog::spdlog_ex("Cannot write syslog.log");
        }
    }

    void flush_() override {
        m_file.flush();
        if (!m_file) {
            throw spdlog::spdlog_ex("Cannot flush syslog.log");
        }
    }

protected:
    void open_stream(bool truncate = false) {
        m_file.clear();
        m_file.open("syslog.log", std::ios::out | (truncate ? std::ios::trunc : std::ios::app) | std::ios::binary);
        if (!m_file.is_open()) {
            throw spdlog::spdlog_ex("Cannot open syslog.log");
        }
    }

    void rotate(const spdlog::log_clock::time_point& now_tp) {
        m_file.close();

        std::error_code ec;
        std::filesystem::create_directories("log", ec);
        if (ec) {
            m_rotation_tp = now_tp + std::chrono::minutes(1);
            m_reopen_tp = m_rotation_tp;
            open_stream();
            throw spdlog::spdlog_ex("Cannot create log archive directory: " + ec.message());
        }
        auto archived = fmt::format("log/syslog_{}.log", m_current_day);
        // Preserve an earlier archive when several rotations share a day.
        for (unsigned suffix = 1; std::filesystem::is_regular_file(archived, ec); ++suffix)
            archived = fmt::format("log/syslog_{}_{}.log", m_current_day, suffix);
        std::filesystem::rename("syslog.log", archived, ec);
        if (ec) {
            std::filesystem::copy_file(
                "syslog.log",
                archived,
                std::filesystem::copy_options::overwrite_existing,
                ec
            );
            if (ec) {
                m_rotation_tp = now_tp + std::chrono::minutes(1);
                m_reopen_tp = m_rotation_tp;
                open_stream();
                throw spdlog::spdlog_ex("Cannot archive syslog.log: " + ec.message());
            }
            std::filesystem::remove("syslog.log", ec);
            if (ec) {
                // A complete archive exists. Truncate the active log instead of
                // appending its archived contents again on the next rotation.
                m_reopen_tp = now_tp + std::chrono::minutes(1);
                open_stream(true);
            }
        }

        try {
            purge_old_(now_tp, 7);
        }
        catch (...) {
        }

        m_current_day = day_string(now_tm(now_tp));
        m_rotation_tp = next_rotation_tp(now_tp);
        m_reopen_tp = now_tp + std::chrono::minutes(1);
        open_stream();
    }

private:
    static std::tm now_tm(spdlog::log_clock::time_point tp) {
        std::time_t t = spdlog::log_clock::to_time_t(tp);
        return spdlog::details::os::localtime(t);
    }

    static std::string day_string(const std::tm& tm) {
        char buf[16];
        std::strftime(buf, sizeof(buf), "%Y-%m-%d", &tm);
        return buf;
    }

    static spdlog::log_clock::time_point next_rotation_tp(spdlog::log_clock::time_point now) {
        std::tm tm = now_tm(now);
        tm.tm_hour = 0;
        tm.tm_min = 0;
        tm.tm_sec = 0;
        auto midnight = spdlog::log_clock::from_time_t(std::mktime(&tm));
        if (midnight > now) {
            return midnight;
        }
        return midnight + std::chrono::hours(24);
    }

    void purge_old_(const spdlog::log_clock::time_point& now_tp, int days) {
        auto cutoff_tp = now_tp - std::chrono::hours(24 * days);
        const std::string cutoff = day_string(now_tm(cutoff_tp));

        std::error_code ec;
        for (auto& entry : std::filesystem::directory_iterator("log", ec)) {
            if (ec) break;
            if (!entry.is_regular_file(ec)) continue;

            const auto name = entry.path().filename().string();
            if (name.size() < std::strlen("syslog_YYYY-MM-DD.log")) continue;
            if (name.substr(name.size() - 4) != ".log") continue;
            if (name.rfind("syslog_", 0) != 0) continue;

            const std::string date_part = name.substr(7, 10);
            if (date_part < cutoff) {
                std::filesystem::remove(entry.path(), ec);
            }
        }
    }

private:
    std::ofstream m_file;
    std::string   m_current_day;
    spdlog::log_clock::time_point m_rotation_tp;
    spdlog::log_clock::time_point m_reopen_tp{};
};
