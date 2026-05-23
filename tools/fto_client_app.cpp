#include "runner_common.h"

#include <atomic>
#include <mutex>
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

#ifdef _WIN32
using socket_handle = SOCKET;
constexpr socket_handle invalid_socket_handle = INVALID_SOCKET;
void close_socket(socket_handle s) { closesocket(s); }
#else
using socket_handle = int;
constexpr socket_handle invalid_socket_handle = -1;
void close_socket(socket_handle s) { close(s); }
#endif

constexpr const char* kDefaultFacilitatorUrl = "http://165.227.205.143";
constexpr int kWorkerRetrySeconds = 60;

struct SocketRuntime {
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

struct AppState {
    std::mutex mutex;
    bool running = false;
    std::string status = "idle";
    std::string facilitator;
    std::string log_path = "data/logs/client_app_worker.log";
    std::string last_error;
    std::filesystem::path app_dir;
};

struct SavedAppState {
    bool auto_start = false;
    std::string facilitator = kDefaultFacilitatorUrl;
};

std::string json_escape(const std::string& value) {
    std::string out;
    for (char c : value) {
        if (c == '\\') out += "\\\\";
        else if (c == '"') out += "\\\"";
        else if (c == '\n') out += "\\n";
        else if (c == '\r') out += "\\r";
        else out += c;
    }
    return out;
}

std::string json_string_value(const std::string& body, const std::string& key, const std::string& fallback) {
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
        } else if (c == '\\') {
            escaped = true;
        } else if (c == '"') {
            return out;
        } else {
            out += c;
        }
    }
    return fallback;
}

bool json_bool_value(const std::string& body, const std::string& key, bool fallback) {
    const std::string needle = "\"" + key + "\"";
    size_t pos = body.find(needle);
    if (pos == std::string::npos) return fallback;
    pos = body.find(':', pos);
    if (pos == std::string::npos) return fallback;
    ++pos;
    while (pos < body.size() && std::isspace(static_cast<unsigned char>(body[pos]))) ++pos;
    if (body.compare(pos, 4, "true") == 0) return true;
    if (body.compare(pos, 5, "false") == 0) return false;
    return fallback;
}

std::filesystem::path client_state_path(const std::filesystem::path& root) {
    return root / "data" / "client_app_state.json";
}

SavedAppState load_client_state(const std::filesystem::path& root) {
    SavedAppState saved;
    std::ifstream in(client_state_path(root));
    if (!in) return saved;
    std::string body((std::istreambuf_iterator<char>(in)), std::istreambuf_iterator<char>());
    saved.auto_start = json_bool_value(body, "auto_start", false);
    saved.facilitator = json_string_value(body, "facilitator", kDefaultFacilitatorUrl);
    if (saved.facilitator.empty()) saved.facilitator = kDefaultFacilitatorUrl;
    return saved;
}

void save_client_state(const std::filesystem::path& root, const std::string& facilitator, bool auto_start) {
    std::filesystem::create_directories(client_state_path(root).parent_path());
    const auto target = client_state_path(root);
    const auto tmp = target.string() + ".tmp";
    std::ofstream out(tmp, std::ios::binary);
    out << "{\n"
        << "  \"auto_start\": " << (auto_start ? "true" : "false") << ",\n"
        << "  \"facilitator\": \"" << json_escape(facilitator) << "\"\n"
        << "}\n";
    out.close();
    std::error_code ec;
    std::filesystem::remove(target, ec);
    std::filesystem::rename(tmp, target);
}

std::string url_decode(const std::string& value) {
    std::string out;
    for (size_t i = 0; i < value.size(); ++i) {
        if (value[i] == '+' ) {
            out += ' ';
        } else if (value[i] == '%' && i + 2 < value.size()) {
            const std::string hex = value.substr(i + 1, 2);
            out += static_cast<char>(std::strtol(hex.c_str(), nullptr, 16));
            i += 2;
        } else {
            out += value[i];
        }
    }
    return out;
}

std::string form_value(const std::string& body, const std::string& key) {
    size_t start = 0;
    while (start <= body.size()) {
        size_t end = body.find('&', start);
        if (end == std::string::npos) end = body.size();
        const std::string pair = body.substr(start, end - start);
        const size_t eq = pair.find('=');
        if (eq != std::string::npos && pair.substr(0, eq) == key) {
            return url_decode(pair.substr(eq + 1));
        }
        start = end + 1;
    }
    return "";
}

std::string read_tail(const std::filesystem::path& path, size_t max_bytes = 8192) {
    std::ifstream in(path, std::ios::binary);
    if (!in) return "";
    in.seekg(0, std::ios::end);
    const std::streamoff size = in.tellg();
    const std::streamoff start = std::max<std::streamoff>(0, size - static_cast<std::streamoff>(max_bytes));
    in.seekg(start, std::ios::beg);
    std::string data(static_cast<size_t>(size - start), '\0');
    in.read(data.data(), static_cast<std::streamsize>(data.size()));
    return data;
}

std::string read_combined_logs(const std::filesystem::path& root) {
    std::string out;
    for (const auto& rel : {
        "data/logs/client_app_worker.log",
        "data/logs/facilitator_worker.log",
        "data/logs/prepare_pdbs.log",
    }) {
        const std::string tail = read_tail(root / rel, 4096);
        if (tail.empty()) continue;
        out += "\n== ";
        out += rel;
        out += " ==\n";
        out += tail;
    }
    return out;
}

std::string html_page() {
    std::string html = R"HTML(<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>FTO Worker</title>
  <style>
    :root { color-scheme: light dark; font-family: Inter, Segoe UI, system-ui, sans-serif; }
    body { margin: 0; background: #f6f7f9; color: #17191f; }
    main { max-width: 960px; margin: 0 auto; padding: 28px; }
    h1 { font-size: 28px; margin: 0 0 16px; }
    .panel { background: white; border: 1px solid #d9dde5; border-radius: 8px; padding: 18px; margin: 14px 0; }
    label { display: block; font-size: 13px; font-weight: 650; margin-bottom: 8px; }
    input { width: min(680px, 100%); box-sizing: border-box; padding: 10px 12px; border: 1px solid #b8bfca; border-radius: 6px; font: inherit; }
    button { margin-top: 12px; padding: 10px 14px; border: 0; border-radius: 6px; background: #1f6feb; color: white; font-weight: 700; cursor: pointer; }
    button:disabled { opacity: .55; cursor: default; }
    .status { display: flex; gap: 12px; flex-wrap: wrap; align-items: center; }
    .pill { padding: 6px 10px; border-radius: 999px; background: #e9eefb; color: #12316f; font-weight: 700; }
    pre { white-space: pre-wrap; overflow-wrap: anywhere; min-height: 220px; max-height: 460px; overflow: auto; background: #10131a; color: #e8edf7; border-radius: 8px; padding: 14px; }
    @media (prefers-color-scheme: dark) {
      body { background: #111318; color: #f2f4f8; }
      .panel { background: #191d25; border-color: #303747; }
      input { background: #111318; color: #f2f4f8; border-color: #465064; }
      .pill { background: #26395f; color: #d7e4ff; }
    }
  </style>
</head>
<body>
  <main>
    <h1>FTO Worker</h1>
    <section class="panel">
      <form id="start">
        <label for="facilitator">Facilitator URL</label>
        <input id="facilitator" name="facilitator" value="__DEFAULT_FACILITATOR_URL__" required>
        <br>
        <button id="startButton" type="submit">Start Worker</button>
      </form>
    </section>
    <section class="panel">
      <div class="status">
        <span class="pill" id="state">idle</span>
        <span id="details"></span>
      </div>
    </section>
    <section class="panel">
      <label>Live Activity</label>
      <pre id="log"></pre>
    </section>
  </main>
  <script>
    const form = document.getElementById("start");
    const state = document.getElementById("state");
    const details = document.getElementById("details");
    const log = document.getElementById("log");
    const button = document.getElementById("startButton");
    form.addEventListener("submit", async (event) => {
      event.preventDefault();
      const body = new URLSearchParams(new FormData(form));
      button.disabled = true;
      await fetch("/api/start", { method: "POST", body });
      await refresh();
    });
    async function refresh() {
      const res = await fetch("/api/status", { cache: "no-store" });
      const data = await res.json();
      const text = data.log || "";
      const preparing = text.includes("prepare_pdbs started") && !text.includes("prepare_pdbs finished");
      const batch = text.match(/batch(?:=|_)(\d+)/g);
      const latestBatch = batch && batch.length ? batch[batch.length - 1].match(/\d+/)[0] : "";
      const showBatch = data.running && data.status === "running" && !data.error && !!latestBatch;
      const verifying = showBatch || (data.running && !data.error && text.includes("fto_verify_cases"));
      state.textContent = data.error ? data.status : (preparing ? "generating PDB tables" : (verifying ? "working on batch" : data.status));
      details.textContent = [
        data.facilitator ? `Connected to ${data.facilitator}` : "",
        showBatch ? `Batch ${latestBatch}` : "",
        data.error ? `Error: ${data.error}` : ""
      ].filter(Boolean).join(" | ");
      log.textContent = text;
      button.disabled = data.running;
    }
    setInterval(refresh, 1500);
    refresh();
  </script>
</body>
</html>)HTML";
    const std::string token = "__DEFAULT_FACILITATOR_URL__";
    const size_t pos = html.find(token);
    if (pos != std::string::npos) html.replace(pos, token.size(), kDefaultFacilitatorUrl);
    return html;
}

void send_response(socket_handle client, const std::string& content_type, const std::string& body, int status = 200) {
    std::ostringstream response;
    response << "HTTP/1.1 " << status << " OK\r\n"
        << "Content-Type: " << content_type << "\r\n"
        << "Cache-Control: no-store\r\n"
        << "Content-Length: " << body.size() << "\r\n"
        << "Connection: close\r\n\r\n"
        << body;
    const std::string data = response.str();
    send(client, data.data(), static_cast<int>(data.size()), 0);
}

void open_browser(const std::string& url) {
#ifdef _WIN32
    std::string command = "start \"\" " + fto_runner::quote(url);
#elif __APPLE__
    std::string command = "open " + fto_runner::quote(url);
#else
    std::string command = "xdg-open " + fto_runner::quote(url) + " >/dev/null 2>&1";
#endif
    std::system(command.c_str());
}

std::filesystem::path choose_root(const std::filesystem::path& app_dir) {
    const auto cwd = std::filesystem::current_path();
    if (std::filesystem::exists(cwd / "tests" / "cases")) return cwd;
    if (std::filesystem::exists(app_dir / "tests" / "cases")) return app_dir;
    if (std::filesystem::exists(app_dir.parent_path() / "tests" / "cases")) return app_dir.parent_path();
    return cwd;
}

void start_worker(AppState& state, const std::string& facilitator) {
    std::thread([&state, facilitator]() {
        {
            std::lock_guard<std::mutex> lock(state.mutex);
            state.running = true;
            state.status = "starting";
            state.facilitator = facilitator;
            state.last_error.clear();
        }
        try {
            std::filesystem::path app_dir;
            {
                std::lock_guard<std::mutex> lock(state.mutex);
                app_dir = state.app_dir;
            }
            const auto root = choose_root(app_dir);
            save_client_state(root, facilitator, true);
            const auto default_build = root / "build";
            const bool helper_next_to_app =
                std::filesystem::exists(app_dir / "fto_facilitator_worker.exe") ||
                std::filesystem::exists(app_dir / "fto_facilitator_worker");
            const bool default_source_layout =
                std::filesystem::exists(default_build / "fto_facilitator_worker.exe") ||
                std::filesystem::exists(default_build / "fto_facilitator_worker");
            const auto build = helper_next_to_app ? app_dir : (default_source_layout ? default_build : root);
            const auto worker = fto_runner::exe_name(build, "fto_facilitator_worker");
            fto_runner::ensure_exists(worker, "executable");
            bool prepare_pdbs = true;
            while (true) {
                std::vector<std::string> args = {
                    "--facilitator", facilitator,
                    "--build-dir", build.string(),
                    "--log", "data/logs/facilitator_worker.log"
                };
                if (!prepare_pdbs) args.push_back("--skip-prepare-pdbs");
                {
                    std::lock_guard<std::mutex> lock(state.mutex);
                    state.status = "running";
                    state.last_error.clear();
                }
                const int code = fto_runner::run_logged(
                    fto_runner::make_command(worker, args),
                    root / state.log_path);
                prepare_pdbs = false;
                {
                    std::lock_guard<std::mutex> lock(state.mutex);
                    state.status = code == 0 ? "waiting for jobs" : "waiting for facilitator";
                    state.last_error = code == 0
                        ? ""
                        : "worker exited with code " + std::to_string(code) +
                              "; retrying in " + std::to_string(kWorkerRetrySeconds) + "s";
                }
                std::this_thread::sleep_for(std::chrono::seconds(kWorkerRetrySeconds));
            }
        } catch (const std::exception& e) {
            std::filesystem::path app_dir;
            std::string facilitator_value;
            {
                std::lock_guard<std::mutex> lock(state.mutex);
                app_dir = state.app_dir;
                facilitator_value = state.facilitator.empty() ? kDefaultFacilitatorUrl : state.facilitator;
            }
            const auto root = choose_root(app_dir);
            try {
                save_client_state(root, facilitator_value, false);
            } catch (...) {
            }
            std::lock_guard<std::mutex> lock(state.mutex);
            state.running = false;
            state.status = "failed";
            state.last_error = e.what();
        }
    }).detach();
}

void handle_client(socket_handle client, AppState& state) {
    char buffer[8192];
    const int n = recv(client, buffer, sizeof(buffer), 0);
    if (n <= 0) return;
    std::string request(buffer, buffer + n);
    const size_t header_end = request.find("\r\n\r\n");
    if (header_end != std::string::npos) {
        const std::string headers = request.substr(0, header_end);
        const std::string key = "Content-Length:";
        size_t pos = headers.find(key);
        if (pos != std::string::npos) {
            pos += key.size();
            while (pos < headers.size() && std::isspace(static_cast<unsigned char>(headers[pos]))) ++pos;
            size_t end = pos;
            while (end < headers.size() && std::isdigit(static_cast<unsigned char>(headers[end]))) ++end;
            const size_t content_length = static_cast<size_t>(std::stoul(headers.substr(pos, end - pos)));
            const size_t wanted = header_end + 4 + content_length;
            while (request.size() < wanted) {
                const int extra = recv(client, buffer, sizeof(buffer), 0);
                if (extra <= 0) break;
                request.append(buffer, buffer + extra);
            }
        }
    }
    const size_t line_end = request.find("\r\n");
    const std::string first_line = line_end == std::string::npos ? request : request.substr(0, line_end);
    std::istringstream line(first_line);
    std::string method;
    std::string path;
    line >> method >> path;

    if (method == "GET" && path == "/") {
        send_response(client, "text/html; charset=utf-8", html_page());
        return;
    }
    if (method == "GET" && path == "/api/status") {
        std::lock_guard<std::mutex> lock(state.mutex);
        const std::string tail = read_combined_logs(fto_runner::repo_root_from_cwd());
        std::ostringstream body;
        body << "{\"running\":" << (state.running ? "true" : "false")
            << ",\"status\":\"" << json_escape(state.status) << "\""
            << ",\"facilitator\":\"" << json_escape(state.facilitator) << "\""
            << ",\"error\":\"" << json_escape(state.last_error) << "\""
            << ",\"log\":\"" << json_escape(tail) << "\"}";
        send_response(client, "application/json; charset=utf-8", body.str());
        return;
    }
    if (method == "POST" && path == "/api/start") {
        size_t body_start = request.find("\r\n\r\n");
        const std::string body = body_start == std::string::npos ? "" : request.substr(body_start + 4);
        std::string facilitator = form_value(body, "facilitator");
        if (facilitator.empty()) facilitator = kDefaultFacilitatorUrl;
        bool already_running = false;
        {
            std::lock_guard<std::mutex> lock(state.mutex);
            already_running = state.running;
        }
        if (!already_running && !facilitator.empty()) start_worker(state, facilitator);
        send_response(client, "application/json; charset=utf-8", "{\"ok\":true}");
        return;
    }
    send_response(client, "text/plain; charset=utf-8", "not found", 404);
}

} // namespace

int main(int argc, char** argv) {
    try {
        std::filesystem::path app_dir = std::filesystem::current_path();
        if (argc > 0) {
            app_dir = std::filesystem::weakly_canonical(std::filesystem::path(argv[0])).parent_path();
            std::filesystem::current_path(choose_root(app_dir));
        }
        SocketRuntime sockets;
        AppState state;
        state.app_dir = app_dir;
        const auto root = choose_root(app_dir);
        const SavedAppState saved = load_client_state(root);
        state.facilitator = saved.facilitator;
        socket_handle server = socket(AF_INET, SOCK_STREAM, 0);
        if (server == invalid_socket_handle) throw std::runtime_error("could not create UI socket");
        int yes = 1;
        setsockopt(server, SOL_SOCKET, SO_REUSEADDR, reinterpret_cast<const char*>(&yes), sizeof(yes));
        sockaddr_in addr{};
        addr.sin_family = AF_INET;
        addr.sin_addr.s_addr = htonl(INADDR_LOOPBACK);
        addr.sin_port = htons(8766);
        if (bind(server, reinterpret_cast<sockaddr*>(&addr), sizeof(addr)) != 0) {
            throw std::runtime_error("could not bind local UI port 8766");
        }
        if (listen(server, 16) != 0) throw std::runtime_error("could not listen on local UI port");
        open_browser("http://127.0.0.1:8766/");
        std::cout << "FTO client UI: http://127.0.0.1:8766/\n";
        if (saved.auto_start) {
            start_worker(state, saved.facilitator);
        }
        while (true) {
            socket_handle client = accept(server, nullptr, nullptr);
            if (client == invalid_socket_handle) continue;
            handle_client(client, state);
            close_socket(client);
        }
    } catch (const std::exception& e) {
        std::cerr << "error: " << e.what() << "\n";
        return 1;
    }
}
