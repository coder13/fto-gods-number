#include "runner_common.h"

#include <atomic>
#include <cstdio>
#include <fstream>
#include <thread>

#ifdef _WIN32
#include <winsock2.h>
#include <ws2tcpip.h>
#else
#include <netdb.h>
#include <sys/socket.h>
#include <sys/types.h>
#include <unistd.h>
#endif

namespace {

struct Url {
    std::string host;
    std::string port = "80";
    std::string base_path;
};

struct HttpResponse {
    int status = 0;
    std::string body;
};

constexpr const char* kDefaultFacilitatorUrl = "http://165.227.205.143";

std::string json_escape(const std::string& value) {
    std::string out;
    for (char c : value) {
        if (c == '\\') out += "\\\\";
        else if (c == '"') out += "\\\"";
        else if (c == '\n') out += "\\n";
        else out += c;
    }
    return out;
}

std::string compact_http_error(const HttpResponse& response) {
    std::string body = response.body;
    for (char& c : body) {
        if (c == '\r' || c == '\n' || c == '\t') c = ' ';
    }
    const std::string message_open = "<p>Message: ";
    const size_t message_start = body.find(message_open);
    if (message_start != std::string::npos) {
        const size_t value_start = message_start + message_open.size();
        const size_t value_end = body.find("</p>", value_start);
        if (value_end != std::string::npos) {
            body = body.substr(value_start, value_end - value_start);
        }
    }
    if (body.size() > 180) body = body.substr(0, 180) + "...";
    return "HTTP " + std::to_string(response.status) + (body.empty() ? "" : ": " + body);
}

std::string trim(const std::string& value) {
    const char* ws = " \t\r\n";
    const size_t first = value.find_first_not_of(ws);
    if (first == std::string::npos) return "";
    const size_t last = value.find_last_not_of(ws);
    return value.substr(first, last - first + 1);
}

bool shard_has_cases(const std::filesystem::path& cases_path, int case_batch_count, int case_batch_index) {
    std::ifstream in(cases_path);
    if (!in) throw std::runtime_error("could not open cases file: " + cases_path.string());

    std::string line;
    size_t case_index = 0;
    while (std::getline(in, line)) {
        const std::string cleaned = trim(line);
        if (cleaned.empty() || cleaned[0] == '#') continue;
        if (cleaned == "name|max_depth|expect_depth|expect_no_solution_through|scramble") continue;
        if (static_cast<int>(case_index % static_cast<size_t>(case_batch_count)) == case_batch_index) {
            return true;
        }
        ++case_index;
    }
    return false;
}

Url parse_http_url(const std::string& value) {
    const std::string prefix = "http://";
    if (value.rfind(prefix, 0) != 0) {
        throw std::runtime_error("Only http:// facilitator URLs are supported");
    }
    std::string rest = value.substr(prefix.size());
    std::string host_port = rest;
    std::string path;
    const size_t slash = rest.find('/');
    if (slash != std::string::npos) {
        host_port = rest.substr(0, slash);
        path = rest.substr(slash);
    }
    Url url;
    const size_t colon = host_port.rfind(':');
    if (colon != std::string::npos) {
        url.host = host_port.substr(0, colon);
        url.port = host_port.substr(colon + 1);
    } else {
        url.host = host_port;
    }
    url.base_path = path;
    if (!url.base_path.empty() && url.base_path.back() == '/') url.base_path.pop_back();
    if (url.host.empty()) throw std::runtime_error("Bad facilitator URL");
    return url;
}

#ifdef _WIN32
using socket_handle = SOCKET;
constexpr socket_handle invalid_socket_handle = INVALID_SOCKET;
void close_socket(socket_handle s) { closesocket(s); }
#else
using socket_handle = int;
constexpr socket_handle invalid_socket_handle = -1;
void close_socket(socket_handle s) { close(s); }
#endif

class SocketRuntime {
public:
    SocketRuntime() {
#ifdef _WIN32
        WSADATA data{};
        if (WSAStartup(MAKEWORD(2, 2), &data) != 0) {
            throw std::runtime_error("WSAStartup failed");
        }
#endif
    }
    ~SocketRuntime() {
#ifdef _WIN32
        WSACleanup();
#endif
    }
};

HttpResponse http_post(const Url& url, const std::string& path, const std::string& json) {
    addrinfo hints{};
    hints.ai_socktype = SOCK_STREAM;
    hints.ai_family = AF_UNSPEC;
    addrinfo* result = nullptr;
    if (getaddrinfo(url.host.c_str(), url.port.c_str(), &hints, &result) != 0) {
        throw std::runtime_error("Could not resolve facilitator host");
    }
    socket_handle sock = invalid_socket_handle;
    for (addrinfo* ptr = result; ptr != nullptr; ptr = ptr->ai_next) {
        sock = socket(ptr->ai_family, ptr->ai_socktype, ptr->ai_protocol);
        if (sock == invalid_socket_handle) continue;
        if (connect(sock, ptr->ai_addr, static_cast<int>(ptr->ai_addrlen)) == 0) break;
        close_socket(sock);
        sock = invalid_socket_handle;
    }
    freeaddrinfo(result);
    if (sock == invalid_socket_handle) throw std::runtime_error("Could not connect to facilitator");

    const std::string request_path = url.base_path + path;
    std::ostringstream req;
    req << "POST " << request_path << " HTTP/1.1\r\n"
        << "Host: " << url.host << "\r\n"
        << "Content-Type: application/json\r\n"
        << "Content-Length: " << json.size() << "\r\n"
        << "Connection: close\r\n\r\n"
        << json;
    const std::string data = req.str();
    size_t sent = 0;
    while (sent < data.size()) {
        const int n = send(sock, data.data() + sent, static_cast<int>(data.size() - sent), 0);
        if (n <= 0) {
            close_socket(sock);
            throw std::runtime_error("Failed writing HTTP request");
        }
        sent += static_cast<size_t>(n);
    }

    std::string raw;
    char buffer[4096];
    while (true) {
        const int n = recv(sock, buffer, sizeof(buffer), 0);
        if (n <= 0) break;
        raw.append(buffer, buffer + n);
    }
    close_socket(sock);
    const size_t header_end = raw.find("\r\n\r\n");
    if (header_end == std::string::npos) throw std::runtime_error("Bad HTTP response");
    std::istringstream status_line(raw.substr(0, raw.find("\r\n")));
    std::string http;
    HttpResponse response;
    status_line >> http >> response.status;
    response.body = raw.substr(header_end + 4);
    return response;
}

bool body_has_true(const std::string& body, const std::string& key) {
    return body.find("\"" + key + "\": true") != std::string::npos ||
        body.find("\"" + key + "\":true") != std::string::npos;
}

int body_int(const std::string& body, const std::string& key, int fallback) {
    const std::string needle = "\"" + key + "\"";
    size_t pos = body.find(needle);
    if (pos == std::string::npos) return fallback;
    pos = body.find(':', pos);
    if (pos == std::string::npos) return fallback;
    ++pos;
    while (pos < body.size() && std::isspace(static_cast<unsigned char>(body[pos]))) ++pos;
    size_t end = pos;
    while (end < body.size() && (std::isdigit(static_cast<unsigned char>(body[end])) || body[end] == '-')) ++end;
    if (end == pos) return fallback;
    return std::stoi(body.substr(pos, end - pos));
}

std::string body_string(const std::string& body, const std::string& key, const std::string& fallback) {
    const std::string needle = "\"" + key + "\"";
    size_t pos = body.find(needle);
    if (pos == std::string::npos) return fallback;
    pos = body.find(':', pos);
    if (pos == std::string::npos) return fallback;
    pos = body.find('"', pos);
    if (pos == std::string::npos) return fallback;
    ++pos;
    std::string out;
    bool escaped = false;
    for (; pos < body.size(); ++pos) {
        const char c = body[pos];
        if (escaped) {
            out += c;
            escaped = false;
            continue;
        }
        if (c == '\\') {
            escaped = true;
            continue;
        }
        if (c == '"') return out;
        out += c;
    }
    return fallback;
}

std::vector<std::string> body_string_array(const std::string& body, const std::string& key) {
    std::vector<std::string> out;
    const std::string needle = "\"" + key + "\"";
    size_t pos = body.find(needle);
    if (pos == std::string::npos) return out;
    pos = body.find('[', pos);
    if (pos == std::string::npos) return out;
    const size_t end_array = body.find(']', pos);
    if (end_array == std::string::npos) return out;
    while (pos < end_array) {
        pos = body.find('"', pos);
        if (pos == std::string::npos || pos >= end_array) break;
        ++pos;
        std::string value;
        bool escaped = false;
        for (; pos < end_array; ++pos) {
            const char c = body[pos];
            if (escaped) {
                value += c;
                escaped = false;
            } else if (c == '\\') {
                escaped = true;
            } else if (c == '"') {
                break;
            } else {
                value += c;
            }
        }
        out.push_back(value);
        ++pos;
    }
    return out;
}

std::vector<int> body_int_array(const std::string& body, const std::string& key) {
    std::vector<int> out;
    const std::string needle = "\"" + key + "\"";
    size_t pos = body.find(needle);
    if (pos == std::string::npos) return out;
    pos = body.find('[', pos);
    if (pos == std::string::npos) return out;
    const size_t end_array = body.find(']', pos);
    if (end_array == std::string::npos) return out;
    ++pos;
    while (pos < end_array) {
        while (pos < end_array && (std::isspace(static_cast<unsigned char>(body[pos])) || body[pos] == ',')) ++pos;
        size_t end = pos;
        while (end < end_array && (std::isdigit(static_cast<unsigned char>(body[end])) || body[end] == '-')) ++end;
        if (end > pos) out.push_back(std::stoi(body.substr(pos, end - pos)));
        pos = end + 1;
    }
    return out;
}

std::string proof_findings_json(const std::filesystem::path& proof_path, const std::string& proof_label) {
    std::ifstream in(proof_path);
    if (!in) return "[]";

    std::ostringstream out;
    out << "[";
    bool first = true;
    std::string line;
    while (std::getline(in, line)) {
        if (!body_has_true(line, "found")) continue;
        if (!first) out << ",";
        first = false;
        out << "{\"kind\":\"solution\""
            << ",\"name\":\"" << json_escape(body_string(line, "name", "")) << "\""
            << ",\"depth\":" << body_int(line, "depth", -1)
            << ",\"solution\":\"" << json_escape(body_string(line, "solution", "")) << "\""
            << ",\"scramble\":\"" << json_escape(body_string(line, "scramble", "")) << "\""
            << ",\"proof_path\":\"" << json_escape(proof_label) << "\"}";
    }
    out << "]";
    return out.str();
}

std::string env_or(const char* name, const std::string& fallback) {
    const char* value = std::getenv(name);
    return value && *value ? std::string(value) : fallback;
}

std::string default_worker_id() {
#ifdef _WIN32
    return env_or("COMPUTERNAME", "worker");
#else
    return env_or("HOSTNAME", "worker");
#endif
}

std::string default_os() {
#ifdef _WIN32
    return "windows";
#elif __APPLE__
    return "macos";
#else
    return "linux";
#endif
}

} // namespace

int main(int argc, char** argv) {
    try {
        const fto_runner::Args args(argc, argv);
        const std::string facilitator = args.str("facilitator", kDefaultFacilitatorUrl);
        SocketRuntime sockets;
        const Url url = parse_http_url(facilitator);
        const auto root = fto_runner::repo_root_from_cwd();
        const auto build = root / args.str("build-dir", "build");
        const auto verify = fto_runner::exe_name(build, "fto_verify_cases");
        const auto prepare = fto_runner::exe_name(build, "fto_prepare_pdbs");
        fto_runner::ensure_exists(verify, "executable");

        const std::string worker_id = args.str("worker-id", default_worker_id());
        const int max_batches = args.integer("max-batches", -1);
        const bool prepare_pdbs = !args.boolean("skip-prepare-pdbs");
        const std::string gpu = args.str("gpu", "unknown");
        const std::string proof_dir = args.str("proof-dir", "data/proofs");
        const auto log = root / args.str("log", "data/logs/facilitator_worker.log");
        std::filesystem::create_directories(root / proof_dir);
        std::filesystem::create_directories(root / "data/logs");

        if (prepare_pdbs) {
            fto_runner::ensure_exists(prepare, "executable");
            std::vector<std::string> prepare_args = {"--build-dir", args.str("build-dir", "build")};
            if (args.boolean("cpu-pdbs")) {
                prepare_args.push_back("--gpu");
                prepare_args.push_back("false");
            }
            if (args.has("edge-max-depth")) {
                prepare_args.push_back("--edge-max-depth");
                prepare_args.push_back(args.str("edge-max-depth"));
            }
            if (args.has("bridge-max-depth")) {
                prepare_args.push_back("--bridge-max-depth");
                prepare_args.push_back(args.str("bridge-max-depth"));
            }
            fto_runner::run_or_throw(fto_runner::make_command(prepare, prepare_args), log);
        }

        int completed = 0;
        auto heartbeat = [&](const std::string& status, int current_batch, double rate) {
            std::ostringstream body;
            body << "{\"worker_id\":\"" << json_escape(worker_id)
                << "\",\"hostname\":\"" << json_escape(default_worker_id())
                << "\",\"os\":\"" << default_os()
                << "\",\"gpu\":\"" << json_escape(gpu)
                << "\",\"version\":\"release-worker-v1"
                << "\",\"current_batch\":";
            if (current_batch >= 0) body << current_batch; else body << "null";
            body << ",\"batches_per_sec\":" << rate
                << ",\"status\":\"" << status << "\"}";
            const HttpResponse response = http_post(url, "/api/workers/heartbeat", body.str());
            if (response.status < 200 || response.status >= 300) {
                throw std::runtime_error("heartbeat failed: " + compact_http_error(response));
            }
        };

        const auto started = std::chrono::steady_clock::now();
        heartbeat("idle", -1, 0.0);
        while (max_batches < 0 || completed < max_batches) {
            const HttpResponse claim = http_post(url, "/api/batches/claim",
                "{\"worker_id\":\"" + json_escape(worker_id) + "\"}");
            if (claim.status < 200 || claim.status >= 300) {
                throw std::runtime_error("claim failed: " + compact_http_error(claim));
            }
            if (body_has_true(claim.body, "done")) {
                fto_runner::log_line(log, "worker_done reason=no_batches");
                break;
            }
            const std::string cases = body_string(claim.body, "case_file", args.str("cases", "tests/cases/shallow_cases.txt"));
            const int batch_count = body_int(claim.body, "case_batch_count", args.integer("case-batch-count", 1));
            std::vector<std::string> job_verifier_args = body_string_array(claim.body, "verifier_args");
            std::vector<int> batch_ids = body_int_array(claim.body, "batch_ids");
            const int fallback_batch_id = body_int(claim.body, "batch_id", -1);
            if (batch_ids.empty() && fallback_batch_id >= 0) batch_ids.push_back(fallback_batch_id);
            if (batch_ids.empty()) throw std::runtime_error("claim response did not include batch_id");
            std::vector<int> batch_indices = body_int_array(claim.body, "case_batch_indices");

            for (size_t bundle_index = 0; bundle_index < batch_ids.size(); ++bundle_index) {
                const int batch_id = batch_ids[bundle_index];
                const int batch_index = bundle_index < batch_indices.size()
                    ? batch_indices[bundle_index]
                    : batch_id % std::max(1, batch_count);
                const auto batch_started = std::chrono::steady_clock::now();
                heartbeat("working", batch_id, 0.0);
                const std::string proof = proof_dir + "/worker_" + worker_id + "_batch_" + std::to_string(batch_id) + ".jsonl";
                const bool has_cases = shard_has_cases(root / cases, batch_count, batch_index);
                if (!has_cases) {
                    std::filesystem::create_directories(root / proof_dir);
                    {
                        std::ofstream out(root / proof);
                        out << "{\"summary\":{\"total\":0,\"passed\":0,\"failed\":0,\"partial\":0,"
                            << "\"case_batch_count\":" << batch_count
                            << ",\"case_batch_index\":" << batch_index
                            << ",\"empty_shard\":true}}\n";
                    }
                    fto_runner::log_line(log, "empty_shard batch=" + std::to_string(batch_id) +
                        " proof=" + proof + " case_batch_count=" + std::to_string(batch_count) +
                        " case_batch_index=" + std::to_string(batch_index));
                    ++completed;
                    const auto now = std::chrono::steady_clock::now();
                    const double batch_seconds = std::chrono::duration<double>(now - batch_started).count();
                    const double total_seconds = std::chrono::duration<double>(now - started).count();
                    const double rate = total_seconds > 0.0 ? static_cast<double>(completed) / total_seconds : 0.0;
                    heartbeat("idle", -1, rate);
                    std::ostringstream complete;
                    complete << "{\"worker_id\":\"" << json_escape(worker_id)
                        << "\",\"batch_id\":" << batch_id
                        << ",\"proof_path\":\"" << json_escape(proof)
                        << "\",\"seconds\":" << batch_seconds
                        << ",\"findings\":[]}";
                    const HttpResponse done = http_post(url, "/api/batches/complete", complete.str());
                    if (done.status < 200 || done.status >= 300) {
                        throw std::runtime_error("complete failed: " + compact_http_error(done));
                    }
                    fto_runner::log_line(log, "batch_complete batch=" + std::to_string(batch_id) +
                        " proof=" + proof + " seconds=" + std::to_string(batch_seconds));
                    continue;
                }
                std::vector<std::string> verify_args = {
                    "--cases", cases,
                    "--jsonl",
                    "--proof-out", proof,
                    "--case-batch-count", std::to_string(batch_count),
                    "--case-batch-index", std::to_string(batch_index)
                };
                verify_args.insert(verify_args.end(), job_verifier_args.begin(), job_verifier_args.end());
                if (args.boolean("gpu-recursive-ida")) {
                    verify_args.push_back("--gpu-prefix-depth");
                    verify_args.push_back(args.str("gpu-prefix-depth", "5"));
                    verify_args.push_back("--gpu-prefix-batch");
                    verify_args.push_back(args.str("gpu-prefix-batch", "262144"));
                    verify_args.push_back("--gpu-recursive-ida");
                    verify_args.push_back("--gpu-recursive-depth");
                    verify_args.push_back(args.str("gpu-recursive-depth", "12"));
                    verify_args.push_back("--gpu-recursive-batch");
                    verify_args.push_back(args.str("gpu-recursive-batch", "262144"));
                }
                if (args.boolean("gpu-legacy-heuristic")) verify_args.push_back("--gpu-legacy-heuristic");
                std::atomic<bool> heartbeat_stop{false};
                std::thread heartbeat_thread([&]() {
                    while (!heartbeat_stop.load()) {
                        for (int i = 0; i < 30 && !heartbeat_stop.load(); ++i) {
                            std::this_thread::sleep_for(std::chrono::seconds(1));
                        }
                        if (heartbeat_stop.load()) break;
                        try {
                            heartbeat("working", batch_id, 0.0);
                        } catch (const std::exception& e) {
                            fto_runner::log_line(
                                log,
                                "heartbeat_warning batch=" + std::to_string(batch_id) + " error=" + e.what());
                        }
                    }
                });
                const int code = fto_runner::run_logged(fto_runner::make_command(verify, verify_args), log);
                heartbeat_stop.store(true);
                heartbeat_thread.join();
                if (code != 0) {
                    heartbeat("failed", batch_id, 0.0);
                    return code;
                }

                ++completed;
                const auto now = std::chrono::steady_clock::now();
                const double batch_seconds = std::chrono::duration<double>(now - batch_started).count();
                const double total_seconds = std::chrono::duration<double>(now - started).count();
                const double rate = total_seconds > 0.0 ? static_cast<double>(completed) / total_seconds : 0.0;
                heartbeat("idle", -1, rate);
                std::ostringstream complete;
                complete << "{\"worker_id\":\"" << json_escape(worker_id)
                    << "\",\"batch_id\":" << batch_id
                    << ",\"proof_path\":\"" << json_escape(proof)
                    << "\",\"seconds\":" << batch_seconds
                    << ",\"findings\":" << proof_findings_json(root / proof, proof) << "}";
                const HttpResponse done = http_post(url, "/api/batches/complete", complete.str());
                if (done.status < 200 || done.status >= 300) {
                    throw std::runtime_error("complete failed: " + compact_http_error(done));
                }
                fto_runner::log_line(log, "batch_complete batch=" + std::to_string(batch_id) +
                    " proof=" + proof + " seconds=" + std::to_string(batch_seconds));
            }
        }
        heartbeat("idle", -1, 0.0);
        return 0;
    } catch (const std::exception& e) {
        std::cerr << "error: " << e.what() << "\n";
        return 1;
    }
}
