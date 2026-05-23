#pragma once

#include <algorithm>
#include <chrono>
#include <cstdlib>
#include <cctype>
#include <filesystem>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <map>
#include <sstream>
#include <stdexcept>
#include <string>
#include <vector>

namespace fto_runner {

struct Args {
    std::map<std::string, std::vector<std::string>> values;

    explicit Args(int argc, char** argv) {
        for (int i = 1; i < argc; ++i) {
            std::string key = argv[i];
            if (key.rfind("--", 0) != 0) {
                throw std::runtime_error("Expected option starting with --, got " + key);
            }
            key = key.substr(2);
            if (i + 1 < argc && std::string(argv[i + 1]).rfind("--", 0) != 0) {
                values[key].push_back(argv[++i]);
            } else {
                values[key].push_back("true");
            }
        }
    }

    bool has(const std::string& key) const {
        return values.find(key) != values.end();
    }

    std::string str(const std::string& key, const std::string& fallback = "") const {
        const auto it = values.find(key);
        if (it == values.end() || it->second.empty()) return fallback;
        return it->second.back();
    }

    int integer(const std::string& key, int fallback) const {
        return has(key) ? std::stoi(str(key)) : fallback;
    }

    unsigned long long u64(const std::string& key, unsigned long long fallback) const {
        return has(key) ? std::stoull(str(key)) : fallback;
    }

    bool boolean(const std::string& key, bool fallback = false) const {
        if (!has(key)) return fallback;
        std::string value = str(key);
        std::transform(value.begin(), value.end(), value.begin(), [](unsigned char c) {
            return static_cast<char>(std::tolower(c));
        });
        return value == "true" || value == "1" || value == "yes" || value == "on";
    }

    std::vector<std::string> list(const std::string& key) const {
        std::vector<std::string> out;
        const auto it = values.find(key);
        if (it == values.end()) return out;
        for (const auto& value : it->second) {
            std::stringstream ss(value);
            std::string part;
            while (std::getline(ss, part, ',')) {
                const auto first = part.find_first_not_of(" \t\r\n");
                if (first == std::string::npos) continue;
                const auto last = part.find_last_not_of(" \t\r\n");
                out.push_back(part.substr(first, last - first + 1));
            }
        }
        return out;
    }
};

inline std::string now_stamp() {
    const auto now = std::chrono::system_clock::now();
    const std::time_t time = std::chrono::system_clock::to_time_t(now);
    std::tm tm{};
#ifdef _WIN32
    localtime_s(&tm, &time);
#else
    localtime_r(&time, &tm);
#endif
    std::ostringstream out;
    out << std::put_time(&tm, "%Y%m%d_%H%M%S");
    return out.str();
}

inline std::string now_iso() {
    const auto now = std::chrono::system_clock::now();
    const std::time_t time = std::chrono::system_clock::to_time_t(now);
    std::tm tm{};
#ifdef _WIN32
    localtime_s(&tm, &time);
#else
    localtime_r(&time, &tm);
#endif
    std::ostringstream out;
    out << std::put_time(&tm, "%Y-%m-%dT%H:%M:%S%z");
    return out.str();
}

inline std::string quote(const std::string& value) {
    std::string escaped = "\"";
    for (char c : value) {
        if (c == '"') escaped += "\\\"";
        else escaped += c;
    }
    escaped += "\"";
    return escaped;
}

inline std::string exe_name(const std::filesystem::path& build_dir, const std::string& name) {
#ifdef _WIN32
    return (build_dir / (name + ".exe")).string();
#else
    return (build_dir / name).string();
#endif
}

inline std::string make_command(const std::string& exe, const std::vector<std::string>& args) {
    std::ostringstream command;
    command << quote(exe);
    for (const auto& arg : args) command << " " << quote(arg);
    return command.str();
}

inline void ensure_exists(const std::filesystem::path& path, const std::string& label) {
    if (!std::filesystem::exists(path)) {
        throw std::runtime_error("Missing " + label + ": " + path.string());
    }
}

inline void log_line(const std::filesystem::path& path, const std::string& line) {
    std::filesystem::create_directories(path.parent_path());
    std::ofstream out(path, std::ios::app);
    out << line << "\n";
    std::cout << line << "\n";
}

inline int run_logged(const std::string& command, const std::filesystem::path& log_path) {
    log_line(log_path, "command=" + command);
#ifdef _WIN32
    const std::string full = "\"" + command + " >> " + quote(log_path.string()) + " 2>&1\"";
#else
    const std::string full = command + " >> " + quote(log_path.string()) + " 2>&1";
#endif
    const int code = std::system(full.c_str());
    if (code != 0) {
        log_line(log_path, "command_failed exit=" + std::to_string(code));
    }
    return code;
}

inline void run_or_throw(const std::string& command, const std::filesystem::path& log_path) {
    const int code = run_logged(command, log_path);
    if (code != 0) {
        throw std::runtime_error("Command failed with exit code " + std::to_string(code));
    }
}

inline std::filesystem::path repo_root_from_cwd() {
    return std::filesystem::current_path();
}

inline bool parse_bool_arg(const std::string& value) {
    std::string lowered = value;
    std::transform(lowered.begin(), lowered.end(), lowered.begin(), [](unsigned char c) {
        return static_cast<char>(std::tolower(c));
    });
    return lowered == "true" || lowered == "1" || lowered == "yes" || lowered == "on";
}

} // namespace fto_runner
