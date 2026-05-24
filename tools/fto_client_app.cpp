#include "runner_common.h"

#include <atomic>
#include <array>
#include <cstdio>
#include <deque>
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

struct BatchRecord {
    int batch_id = -1;
    std::string case_file;
    std::string proof_path;
    double seconds = 0.0;
};

struct ClientTelemetry {
    int current_batch = -1;
    std::string current_case;
    std::string current_case_file;
    std::string batch_started_at;
    long long batch_elapsed_seconds = -1;
    double recent_batches_per_sec = 0.0;
    std::deque<BatchRecord> history;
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

std::string env_or(const char* name, const std::string& fallback) {
    const char* value = std::getenv(name);
    return value && *value ? std::string(value) : fallback;
}

std::string first_command_line(const std::string& command) {
#ifdef _WIN32
    FILE* pipe = _popen(command.c_str(), "r");
#else
    FILE* pipe = popen(command.c_str(), "r");
#endif
    if (!pipe) return "";
    std::array<char, 512> buffer{};
    std::string line;
    if (fgets(buffer.data(), static_cast<int>(buffer.size()), pipe)) {
        line = buffer.data();
    }
#ifdef _WIN32
    _pclose(pipe);
#else
    pclose(pipe);
#endif
    while (!line.empty() && (line.back() == '\r' || line.back() == '\n')) line.pop_back();
    return line;
}

std::string detect_gpu_name() {
    std::string gpu = first_command_line("nvidia-smi --query-gpu=name --format=csv,noheader 2>NUL");
    if (gpu.empty()) gpu = first_command_line("nvidia-smi --query-gpu=name --format=csv,noheader 2>/dev/null");
    return gpu.empty() ? "unknown" : gpu;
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

int parse_int_after(const std::string& text, const std::string& needle, int fallback = -1) {
    size_t pos = text.find(needle);
    if (pos == std::string::npos) return fallback;
    pos += needle.size();
    while (pos < text.size() && !std::isdigit(static_cast<unsigned char>(text[pos])) && text[pos] != '-') ++pos;
    size_t end = pos;
    while (end < text.size() && (std::isdigit(static_cast<unsigned char>(text[end])) || text[end] == '-')) ++end;
    if (end == pos) return fallback;
    return std::stoi(text.substr(pos, end - pos));
}

double parse_double_after(const std::string& text, const std::string& needle, double fallback = 0.0) {
    size_t pos = text.find(needle);
    if (pos == std::string::npos) return fallback;
    pos += needle.size();
    while (pos < text.size() && !std::isdigit(static_cast<unsigned char>(text[pos])) && text[pos] != '-') ++pos;
    size_t end = pos;
    while (end < text.size() && (std::isdigit(static_cast<unsigned char>(text[end])) || text[end] == '-' || text[end] == '.')) ++end;
    if (end == pos) return fallback;
    return std::stod(text.substr(pos, end - pos));
}

std::string parse_quoted_after(const std::string& text, const std::string& needle) {
    size_t pos = text.find(needle);
    if (pos == std::string::npos) return "";
    pos += needle.size();
    if (pos >= text.size() || text[pos] != '"') return "";
    ++pos;
    std::string out;
    bool escaped = false;
    for (; pos < text.size(); ++pos) {
        const char c = text[pos];
        if (escaped) {
            out += c;
            escaped = false;
        } else if (c == '\\') {
            escaped = true;
        } else if (c == '"') {
            break;
        } else {
            out += c;
        }
    }
    return out;
}

std::string parse_command_arg(const std::string& text, const std::string& key) {
    const std::string quoted_key = "\"" + key + "\"";
    size_t pos = text.find(quoted_key);
    if (pos == std::string::npos) pos = text.find(key);
    if (pos == std::string::npos) return "";
    pos += (text.compare(pos, quoted_key.size(), quoted_key) == 0) ? quoted_key.size() : key.size();
    while (pos < text.size() && std::isspace(static_cast<unsigned char>(text[pos]))) ++pos;
    if (pos < text.size() && text[pos] == '"') {
        return parse_quoted_after(text.substr(pos), "");
    }
    const size_t end = text.find(' ', pos);
    return text.substr(pos, end == std::string::npos ? std::string::npos : end - pos);
}

std::time_t local_time_from_iso(const std::string& iso) {
    if (iso.size() < 19) return 0;
    std::tm tm{};
    const int count = std::sscanf(
        iso.c_str(),
        "%d-%d-%dT%d:%d:%d",
        &tm.tm_year,
        &tm.tm_mon,
        &tm.tm_mday,
        &tm.tm_hour,
        &tm.tm_min,
        &tm.tm_sec);
    if (count != 6) return 0;
    tm.tm_year -= 1900;
    tm.tm_mon -= 1;
    tm.tm_isdst = -1;
    return std::mktime(&tm);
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

ClientTelemetry read_client_telemetry(const std::filesystem::path& root) {
    ClientTelemetry telemetry;
    const std::string worker_log = read_tail(root / "data/logs/facilitator_worker.log", 131072);
    std::istringstream in(worker_log);
    std::string line;
    std::string active_case_file;
    while (std::getline(in, line)) {
        if (line.find("fto_verify_cases") != std::string::npos && line.find("_batch_") != std::string::npos) {
            telemetry.current_batch = parse_int_after(line, "_batch_");
            active_case_file = parse_command_arg(line, "--cases");
            telemetry.current_case_file = active_case_file;
            telemetry.current_case.clear();
            telemetry.batch_started_at.clear();
            telemetry.batch_elapsed_seconds = -1;
        }
        if (line.find("verifier_start timestamp=") != std::string::npos) {
            const size_t pos = line.find("timestamp=");
            if (pos != std::string::npos && line.size() >= pos + 10 + 19) {
                telemetry.batch_started_at = line.substr(pos + 10, 19);
                const std::time_t started = local_time_from_iso(telemetry.batch_started_at);
                if (started > 0) {
                    telemetry.batch_elapsed_seconds = static_cast<long long>(std::difftime(std::time(nullptr), started));
                }
            }
        }
        if (line.find("verifier_case_start") != std::string::npos) {
            telemetry.current_case = parse_quoted_after(line, "name=");
        }
        if (line.find("batch_complete batch=") != std::string::npos) {
            BatchRecord record;
            record.batch_id = parse_int_after(line, "batch=");
            record.case_file = active_case_file;
            record.proof_path = parse_quoted_after(line, "proof=");
            if (record.proof_path.empty()) {
                const size_t pos = line.find(" proof=");
                if (pos != std::string::npos) {
                    const size_t start = pos + 7;
                    const size_t end = line.find(' ', start);
                    record.proof_path = line.substr(start, end == std::string::npos ? std::string::npos : end - start);
                }
            }
            record.seconds = parse_double_after(line, "seconds=");
            telemetry.history.push_back(record);
            if (telemetry.history.size() > 50) telemetry.history.pop_front();
            if (record.batch_id == telemetry.current_batch) {
                telemetry.current_batch = -1;
                telemetry.current_case.clear();
                telemetry.batch_started_at.clear();
                telemetry.batch_elapsed_seconds = -1;
            }
        }
    }
    double recent_seconds = 0.0;
    int recent_completed = 0;
    for (const BatchRecord& record : telemetry.history) {
        if (record.seconds > 0.0 && !telemetry.current_case_file.empty() && record.case_file == telemetry.current_case_file) {
            recent_seconds += record.seconds;
            ++recent_completed;
        }
    }
    telemetry.recent_batches_per_sec = recent_seconds > 0.0 ? static_cast<double>(recent_completed) / recent_seconds : 0.0;
    return telemetry;
}

std::string hardware_json() {
    const std::string hostname =
#ifdef _WIN32
        env_or("COMPUTERNAME", "unknown");
#else
        env_or("HOSTNAME", "unknown");
#endif
    const std::string os =
#ifdef _WIN32
        "windows";
#elif __APPLE__
        "macos";
#else
        "linux";
#endif
    std::ostringstream out;
    out << "{\"hostname\":\"" << json_escape(hostname)
        << "\",\"os\":\"" << os
        << "\",\"cpu_threads\":" << std::max(1u, std::thread::hardware_concurrency())
        << ",\"gpu\":\"" << json_escape(detect_gpu_name()) << "\""
        << ",\"worker_version\":\"release-worker-v1\"}";
    return out.str();
}

std::string telemetry_json(const ClientTelemetry& telemetry) {
    std::ostringstream out;
    out << "{\"current_batch\":";
    if (telemetry.current_batch >= 0) out << telemetry.current_batch; else out << "null";
    out << ",\"current_case\":\"" << json_escape(telemetry.current_case) << "\""
        << ",\"current_case_file\":\"" << json_escape(telemetry.current_case_file) << "\""
        << ",\"batch_started_at\":\"" << json_escape(telemetry.batch_started_at) << "\""
        << ",\"batch_elapsed_seconds\":";
    if (telemetry.batch_elapsed_seconds >= 0) out << telemetry.batch_elapsed_seconds; else out << "null";
    out << ",\"recent_batches_per_sec\":" << telemetry.recent_batches_per_sec
        << ",\"history\":[";
    bool first = true;
    for (auto it = telemetry.history.rbegin(); it != telemetry.history.rend(); ++it) {
        if (!first) out << ",";
        first = false;
        out << "{\"batch_id\":" << it->batch_id
            << ",\"seconds\":" << it->seconds
            << ",\"case_file\":\"" << json_escape(it->case_file) << "\""
            << ",\"proof_path\":\"" << json_escape(it->proof_path) << "\"}";
    }
    out << "]}";
    return out.str();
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
    main { max-width: 1080px; margin: 0 auto; padding: 28px; }
    h1 { font-size: 28px; margin: 0 0 16px; }
    .panel { background: white; border: 1px solid #d9dde5; border-radius: 8px; padding: 18px; margin: 14px 0; }
    label { display: block; font-size: 13px; font-weight: 650; margin-bottom: 8px; }
    input { width: min(680px, 100%); box-sizing: border-box; padding: 10px 12px; border: 1px solid #b8bfca; border-radius: 6px; font: inherit; }
    button { margin-top: 12px; padding: 10px 14px; border: 0; border-radius: 6px; background: #1f6feb; color: white; font-weight: 700; cursor: pointer; }
    button:disabled { opacity: .55; cursor: default; }
    .status { display: flex; gap: 12px; flex-wrap: wrap; align-items: center; }
    .pill { padding: 6px 10px; border-radius: 999px; background: #e9eefb; color: #12316f; font-weight: 700; }
    .grid { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 12px; }
    .metric { border: 1px solid #e0e4ec; border-radius: 8px; padding: 14px; min-height: 82px; background: #fbfcfe; }
    .metric span, th { color: #576071; font-size: 12px; font-weight: 700; text-transform: uppercase; }
    .metric strong { display: block; margin-top: 6px; font-size: 24px; }
    .metric small { display: block; margin-top: 4px; color: #606a7a; overflow-wrap: anywhere; }
    table { width: 100%; border-collapse: collapse; font-size: 14px; }
    th, td { padding: 9px 8px; border-bottom: 1px solid #e0e4ec; text-align: left; vertical-align: top; }
    td:nth-child(3) { overflow-wrap: anywhere; }
    pre { white-space: pre-wrap; overflow-wrap: anywhere; min-height: 220px; max-height: 460px; overflow: auto; background: #10131a; color: #e8edf7; border-radius: 8px; padding: 14px; }
    @media (prefers-color-scheme: dark) {
      body { background: #111318; color: #f2f4f8; }
      .panel { background: #191d25; border-color: #303747; }
      input { background: #111318; color: #f2f4f8; border-color: #465064; }
      .pill { background: #26395f; color: #d7e4ff; }
      .metric { background: #151922; border-color: #303747; }
      .metric small, .metric span, th { color: #aab5c8; }
      th, td { border-bottom-color: #303747; }
    }
    @media (max-width: 760px) {
      main { padding: 16px; }
      .grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
    }
    @media (max-width: 480px) {
      .grid { grid-template-columns: 1fr; }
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
      <div class="grid">
        <article class="metric">
          <span>Current Batch</span>
          <strong id="currentBatch">n/a</strong>
          <small id="currentBatchDetail"></small>
        </article>
        <article class="metric">
          <span>Elapsed</span>
          <strong id="batchElapsed">n/a</strong>
          <small id="batchStarted"></small>
        </article>
        <article class="metric">
          <span>Throughput</span>
          <strong id="throughput">0.00 / sec</strong>
          <small id="throughputDetail"></small>
        </article>
        <article class="metric">
          <span>Hardware</span>
          <strong id="hardwareHost">n/a</strong>
          <small id="hardwareDetail"></small>
        </article>
      </div>
    </section>
    <section class="panel">
      <label>Batch History</label>
      <table>
        <thead><tr><th>Batch</th><th>Time</th><th>Case File</th><th>Proof</th></tr></thead>
        <tbody id="history"><tr><td colspan="4">No completed batches yet</td></tr></tbody>
      </table>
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
    const fmtSeconds = (seconds) => {
      if (seconds === null || seconds === undefined || Number.isNaN(Number(seconds))) return "n/a";
      const value = Math.max(0, Number(seconds));
      if (value < 60) return `${Math.floor(value)}s`;
      if (value < 3600) return `${Math.floor(value / 60)}m ${Math.floor(value % 60)}s`;
      return `${Math.floor(value / 3600)}h ${Math.floor((value % 3600) / 60)}m`;
    };
    const fmtRate = (value) => {
      const rate = Number(value || 0);
      if (rate >= 10) return rate.toFixed(1);
      return rate.toFixed(2);
    };
    const setText = (id, value) => {
      const node = document.getElementById(id);
      if (node) node.textContent = value ?? "";
    };
    const renderHistory = (history) => {
      const body = document.getElementById("history");
      body.replaceChildren();
      if (!history || !history.length) {
        const row = document.createElement("tr");
        const cell = document.createElement("td");
        cell.colSpan = 4;
        cell.textContent = "No completed batches yet";
        row.appendChild(cell);
        body.appendChild(row);
        return;
      }
      for (const item of history.slice(0, 12)) {
        const row = document.createElement("tr");
        for (const value of [
          item.batch_id ?? "n/a",
          fmtSeconds(item.seconds),
          item.case_file || "n/a",
          item.proof_path || "n/a",
        ]) {
          const cell = document.createElement("td");
          cell.textContent = value;
          row.appendChild(cell);
        }
        body.appendChild(row);
      }
    };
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
      const telemetry = data.telemetry || {};
      const hardware = data.hardware || {};
      const preparing = text.includes("prepare_pdbs started") && !text.includes("prepare_pdbs finished");
      const batch = text.match(/(?:batch_complete batch=|worker_[^\\s"]+_batch_)(\d+)/g);
      const latestBatch = batch && batch.length ? batch[batch.length - 1].match(/\d+/)[0] : "";
      const activeBatch = telemetry.current_batch ?? latestBatch;
      const showBatch = data.running && data.status === "running" && !data.error && activeBatch !== "";
      const verifying = showBatch || (data.running && !data.error && text.includes("fto_verify_cases"));
      state.textContent = data.error ? data.status : (preparing ? "generating PDB tables" : (verifying ? "working on batch" : data.status));
      details.textContent = [
        data.facilitator ? `Connected to ${data.facilitator}` : "",
        showBatch ? `Batch ${activeBatch}` : "",
        data.error ? `Error: ${data.error}` : ""
      ].filter(Boolean).join(" | ");
      setText("currentBatch", telemetry.current_batch ?? (showBatch ? activeBatch : "n/a"));
      setText("currentBatchDetail", [telemetry.current_case, telemetry.current_case_file].filter(Boolean).join(" | ") || (showBatch ? "verifier running" : "waiting for a claim"));
      setText("batchElapsed", fmtSeconds(telemetry.batch_elapsed_seconds));
      setText("batchStarted", telemetry.batch_started_at ? `started ${telemetry.batch_started_at}` : "");
      setText("throughput", `${fmtRate(telemetry.recent_batches_per_sec)} / sec`);
      setText("throughputDetail", telemetry.current_case_file ? "completed batches for the active case file" : "waiting for active campaign completions");
      setText("hardwareHost", hardware.hostname || "unknown");
      setText("hardwareDetail", `${hardware.os || "unknown"} | ${hardware.cpu_threads || "?"} CPU threads | GPU ${hardware.gpu || "unknown"} | ${hardware.worker_version || "worker"}`);
      renderHistory(telemetry.history || []);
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
                    "--gpu", detect_gpu_name(),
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
        const auto root = fto_runner::repo_root_from_cwd();
        const std::string tail = read_combined_logs(root);
        const ClientTelemetry telemetry = read_client_telemetry(root);
        const bool effective_running = state.running || telemetry.current_batch >= 0;
        const std::string effective_status = effective_running && state.status == "idle" ? "running" : state.status;
        std::ostringstream body;
        body << "{\"running\":" << (effective_running ? "true" : "false")
            << ",\"status\":\"" << json_escape(effective_status) << "\""
            << ",\"facilitator\":\"" << json_escape(state.facilitator) << "\""
            << ",\"error\":\"" << json_escape(state.last_error) << "\""
            << ",\"hardware\":" << hardware_json()
            << ",\"telemetry\":" << telemetry_json(telemetry)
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
        fto_runner::log_line(root / "data/logs/client_ui_debug.log", "startup root=" + root.string());
        const SavedAppState saved = load_client_state(root);
        fto_runner::log_line(root / "data/logs/client_ui_debug.log", "loaded_state auto_start=" + std::string(saved.auto_start ? "true" : "false"));
        state.facilitator = saved.facilitator;
        const ClientTelemetry initial_telemetry = read_client_telemetry(root);
        fto_runner::log_line(root / "data/logs/client_ui_debug.log", "initial_telemetry batch=" + std::to_string(initial_telemetry.current_batch));
        if (initial_telemetry.current_batch >= 0) {
            state.running = true;
            state.status = "running";
        }
        socket_handle server = invalid_socket_handle;
        int selected_port = 0;
        for (int port = 8766; port <= 8770; ++port) {
            server = socket(AF_INET, SOCK_STREAM, 0);
            if (server == invalid_socket_handle) throw std::runtime_error("could not create UI socket");
#ifndef _WIN32
            int yes = 1;
            setsockopt(server, SOL_SOCKET, SO_REUSEADDR, reinterpret_cast<const char*>(&yes), sizeof(yes));
#endif
            sockaddr_in addr{};
            addr.sin_family = AF_INET;
            addr.sin_addr.s_addr = htonl(INADDR_LOOPBACK);
            addr.sin_port = htons(static_cast<unsigned short>(port));
            if (bind(server, reinterpret_cast<sockaddr*>(&addr), sizeof(addr)) == 0) {
                selected_port = port;
                break;
            }
            close_socket(server);
            server = invalid_socket_handle;
        }
        if (server == invalid_socket_handle || selected_port == 0) {
            throw std::runtime_error("could not bind local UI port 8766-8770");
        }
        if (listen(server, 16) != 0) throw std::runtime_error("could not listen on local UI port");
        fto_runner::log_line(root / "data/logs/client_ui_debug.log", "listening port=" + std::to_string(selected_port));
        if (saved.auto_start && initial_telemetry.current_batch < 0) {
            fto_runner::log_line(root / "data/logs/client_ui_debug.log", "auto_start_worker");
            start_worker(state, saved.facilitator);
        }
        fto_runner::log_line(root / "data/logs/client_ui_debug.log", "accept_loop");
        while (true) {
            socket_handle client = accept(server, nullptr, nullptr);
            if (client == invalid_socket_handle) continue;
            fto_runner::log_line(root / "data/logs/client_ui_debug.log", "accepted_client");
            std::thread([client, &state]() {
                handle_client(client, state);
                close_socket(client);
            }).detach();
        }
    } catch (const std::exception& e) {
        std::cerr << "error: " << e.what() << "\n";
        return 1;
    }
}
