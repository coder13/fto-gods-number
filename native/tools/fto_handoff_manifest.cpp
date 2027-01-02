#include <algorithm>
#include <cstdint>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <map>
#include <optional>
#include <sstream>
#include <stdexcept>
#include <string>
#include <vector>

#include "fto/center_bridge.h"
#include "fto/pdb.h"

using namespace fto;

namespace {

namespace fs = std::filesystem;

struct Artifact {
    std::string type;
    fs::path path;
    uint64_t bytes = 0;
    std::optional<uint64_t> checksum64;
    fs::path metadata_path;
    bool metadata_found = false;
    std::map<std::string, std::string> metadata;
    bool checksum_match = false;
    bool checksum_checked = false;
    std::string status = "ok";
    std::string note;
};

std::string arg_value(int argc, char** argv, const std::string& key, const std::string& fallback = "") {
    for (int i = 1; i + 1 < argc; ++i) {
        if (argv[i] == key) return argv[i + 1];
    }
    return fallback;
}

bool has_arg(int argc, char** argv, const std::string& key) {
    for (int i = 1; i < argc; ++i) {
        if (argv[i] == key) return true;
    }
    return false;
}

void print_usage() {
    std::cout
        << "fto_handoff_manifest [--root .] [--out data\\handoff_manifest.txt]\n"
        << "                     [--verify] [--jsonl]\n\n"
        << "Inventories data\\*.pdb, data\\bridges\\*.pdb, and tests\\cases\\*.txt for transfer.\n"
        << "--verify streams every PDB and checks it against its sidecar checksum.\n";
}

std::string trim(const std::string& value) {
    const char* ws = " \t\r\n";
    const size_t first = value.find_first_not_of(ws);
    if (first == std::string::npos) return "";
    const size_t last = value.find_last_not_of(ws);
    return value.substr(first, last - first + 1);
}

std::string json_escape(const std::string& value) {
    std::string out;
    out.reserve(value.size() + 8);
    for (char ch : value) {
        switch (ch) {
        case '\\': out += "\\\\"; break;
        case '"': out += "\\\""; break;
        case '\n': out += "\\n"; break;
        case '\r': out += "\\r"; break;
        case '\t': out += "\\t"; break;
        default: out += ch; break;
        }
    }
    return out;
}

std::string path_string(const fs::path& path) {
    return path.generic_string();
}

std::string relative_path_string(const fs::path& root, const fs::path& path) {
    std::error_code ec;
    const fs::path rel = fs::relative(path, root, ec);
    return path_string(ec ? path : rel);
}

uint64_t parse_u64_hex_or_decimal(const std::string& value) {
    const std::string cleaned = trim(value);
    size_t pos = 0;
    const int base = cleaned.rfind("0x", 0) == 0 || cleaned.rfind("0X", 0) == 0 ? 16 : 10;
    const uint64_t parsed = std::stoull(cleaned, &pos, base);
    if (pos != cleaned.size()) throw std::runtime_error("bad integer: " + value);
    return parsed;
}

uint64_t file_checksum64(const fs::path& path) {
    std::ifstream in(path, std::ios::binary);
    if (!in) throw std::runtime_error("could not open for checksum: " + path_string(path));

    uint64_t hash = 1469598103934665603ull;
    std::vector<char> buffer(1024 * 1024);
    while (in) {
        in.read(buffer.data(), static_cast<std::streamsize>(buffer.size()));
        const std::streamsize got = in.gcount();
        for (std::streamsize i = 0; i < got; ++i) {
            hash ^= static_cast<uint64_t>(static_cast<unsigned char>(buffer[static_cast<size_t>(i)]));
            hash *= 1099511628211ull;
        }
    }
    return hash;
}

fs::path resolve_artifact_path(const fs::path& root, const fs::path& path) {
    return path.is_absolute() ? path : root / path;
}

fs::path resolve_checkpoint_member_path(const fs::path& checkpoint_dir, const fs::path& path) {
    return path.is_absolute() ? path : checkpoint_dir / path;
}

std::map<std::string, std::string> load_metadata(const fs::path& path) {
    std::ifstream in(path);
    if (!in) throw std::runtime_error("could not open metadata: " + path_string(path));

    std::map<std::string, std::string> out;
    std::string line;
    while (std::getline(in, line)) {
        const std::string cleaned = trim(line);
        if (cleaned.empty() || cleaned[0] == '#') continue;
        const size_t eq = cleaned.find('=');
        if (eq == std::string::npos) continue;
        out[cleaned.substr(0, eq)] = cleaned.substr(eq + 1);
    }
    return out;
}

std::string infer_pdb_type(uint64_t bytes, const std::map<std::string, std::string>& metadata) {
    const auto kind = metadata.find("artifact_kind");
    if (kind != metadata.end() && kind->second == "center_bridge_pdb") {
        return "center_bridge_pdb_byte";
    }
    if (metadata.find("fto_center_bridge_pdb_metadata_version") != metadata.end()) {
        return "center_bridge_pdb_byte";
    }
    if (bytes == kCenterBridgePdbStates) return "center_bridge_pdb_byte";

    const uint64_t nibble_bytes = (kEvenEdgeCount + 1) / 2;
    const uint64_t byte_bytes = kEvenEdgeCount;
    if (bytes == nibble_bytes) return "edge_pdb_nibble4";
    if (bytes == byte_bytes) return "edge_pdb_byte";
    return "pdb_unknown_size";
}

void append_note(Artifact& artifact, const std::string& note) {
    artifact.note = artifact.note.empty() ? note : artifact.note + "; " + note;
}

void add_pdb_artifact_path(const fs::path& path, bool verify, std::vector<Artifact>& out) {
    Artifact artifact;
    artifact.bytes = static_cast<uint64_t>(fs::file_size(path));
    artifact.path = path;
    artifact.metadata_path = fs::path(path_string(path) + ".meta.txt");

    if (fs::exists(artifact.metadata_path)) {
        artifact.metadata_found = true;
        artifact.metadata = load_metadata(artifact.metadata_path);
    } else {
        artifact.status = "warning";
        artifact.note = "missing metadata sidecar";
    }

    artifact.type = infer_pdb_type(artifact.bytes, artifact.metadata);

    if (artifact.type == "pdb_unknown_size") {
        artifact.status = "warning";
        append_note(artifact, "PDB size does not match known table formats");
    }

    if (artifact.type == "center_bridge_pdb_byte") {
        if (artifact.bytes != kCenterBridgePdbStates) {
            artifact.status = "failed";
            append_note(artifact, "center bridge PDB has unexpected byte count");
        }
        const auto full = artifact.metadata.find("full_orbit");
        const auto mask = artifact.metadata.find("mask_orbit");
        const auto color = artifact.metadata.find("mask_color");
        if (full == artifact.metadata.end() ||
            mask == artifact.metadata.end() ||
            color == artifact.metadata.end()) {
            artifact.status = artifact.status == "failed" ? "failed" : "warning";
            append_note(artifact, "center bridge metadata is missing projection spec");
        }
        const auto validation = artifact.metadata.find("validation_ok");
        if (validation == artifact.metadata.end()) {
            artifact.status = artifact.status == "failed" ? "failed" : "warning";
            append_note(artifact, "center bridge metadata has no validation result");
        } else if (validation->second != "yes" && validation->second != "true") {
            artifact.status = "failed";
            append_note(artifact, "center bridge validation did not pass");
        }
    }

    if (verify) {
        artifact.checksum64 = file_checksum64(path);
        artifact.checksum_checked = true;
        const auto it = artifact.metadata.find("checksum64");
        if (it == artifact.metadata.end()) {
            artifact.status = artifact.status == "failed" ? "failed" : "warning";
            append_note(artifact, "checksum computed but metadata has no checksum64");
        } else {
            const uint64_t expected = parse_u64_hex_or_decimal(it->second);
            artifact.checksum_match = expected == *artifact.checksum64;
            if (!artifact.checksum_match) {
                artifact.status = "failed";
                append_note(artifact, "checksum mismatch");
            }
        }
    } else {
        const auto it = artifact.metadata.find("checksum64");
        if (it != artifact.metadata.end()) {
            artifact.checksum64 = parse_u64_hex_or_decimal(it->second);
        }
    }

    out.push_back(std::move(artifact));
}

void add_pdb_artifacts_from_dir(const fs::path& dir, bool verify, std::vector<Artifact>& out) {
    if (!fs::exists(dir)) return;
    for (const fs::directory_entry& entry : fs::directory_iterator(dir)) {
        if (!entry.is_regular_file()) continue;
        const fs::path path = entry.path();
        if (path.extension() != ".pdb") continue;
        add_pdb_artifact_path(path, verify, out);
    }
}

void add_pdb_artifacts(const fs::path& root, bool verify, std::vector<Artifact>& out) {
    add_pdb_artifacts_from_dir(root / "data", verify, out);
    add_pdb_artifacts_from_dir(root / "data" / "bridges", verify, out);
}

void add_case_artifacts(const fs::path& root, bool verify, std::vector<Artifact>& out) {
    const fs::path cases_dir = root / "tests" / "cases";
    if (!fs::exists(cases_dir)) return;

    for (const fs::directory_entry& entry : fs::directory_iterator(cases_dir)) {
        if (!entry.is_regular_file()) continue;
        const fs::path path = entry.path();
        if (path.extension() != ".txt") continue;

        Artifact artifact;
        artifact.type = "verification_cases";
        artifact.path = path;
        artifact.bytes = static_cast<uint64_t>(fs::file_size(path));
        artifact.checksum_checked = verify;
        if (verify) {
            artifact.checksum64 = file_checksum64(path);
            artifact.checksum_match = true;
        }
        out.push_back(std::move(artifact));
    }
}

void add_proof_report_artifacts(const fs::path& root, bool verify, std::vector<Artifact>& out) {
    const fs::path proofs_dir = root / "data" / "proofs";
    if (!fs::exists(proofs_dir)) return;

    for (const fs::directory_entry& entry : fs::directory_iterator(proofs_dir)) {
        if (!entry.is_regular_file()) continue;
        const fs::path path = entry.path();
        if (path.extension() != ".txt" && path.extension() != ".jsonl") continue;

        Artifact artifact;
        artifact.type = "proof_report";
        artifact.path = path;
        artifact.bytes = static_cast<uint64_t>(fs::file_size(path));
        artifact.checksum_checked = verify;
        if (verify) {
            artifact.checksum64 = file_checksum64(path);
            artifact.checksum_match = true;
        }
        out.push_back(std::move(artifact));
    }
}

void add_candidate_report_artifacts(const fs::path& root, bool verify, std::vector<Artifact>& out) {
    const fs::path candidates_dir = root / "data" / "candidates";
    if (!fs::exists(candidates_dir)) return;

    for (const fs::directory_entry& entry : fs::directory_iterator(candidates_dir)) {
        if (!entry.is_regular_file()) continue;
        const fs::path path = entry.path();
        if (path.extension() != ".txt" && path.extension() != ".jsonl") continue;

        Artifact artifact;
        artifact.type = "candidate_report";
        artifact.path = path;
        artifact.bytes = static_cast<uint64_t>(fs::file_size(path));
        artifact.checksum_checked = verify;
        if (verify) {
            artifact.checksum64 = file_checksum64(path);
            artifact.checksum_match = true;
        }
        out.push_back(std::move(artifact));
    }
}

void add_checkpoint_artifacts(const fs::path& root, bool verify, std::vector<Artifact>& out) {
    const fs::path checkpoints_dir = root / "data" / "checkpoints";
    if (!fs::exists(checkpoints_dir)) return;

    for (const fs::directory_entry& entry : fs::directory_iterator(checkpoints_dir)) {
        if (!entry.is_directory()) continue;
        const fs::path checkpoint_dir = entry.path();
        const fs::path metadata_path = checkpoint_dir / "checkpoint.meta.txt";
        if (!fs::exists(metadata_path)) continue;

        Artifact artifact;
        artifact.type = "edge_pdb_checkpoint";
        artifact.path = checkpoint_dir;
        artifact.metadata_path = metadata_path;
        artifact.metadata_found = true;
        artifact.metadata = load_metadata(metadata_path);
        artifact.bytes = static_cast<uint64_t>(fs::file_size(metadata_path));

        const auto table_it = artifact.metadata.find("table_path");
        const auto frontier_it = artifact.metadata.find("frontier_path");
        const fs::path table_path = table_it == artifact.metadata.end()
            ? checkpoint_dir / "edge_table.pdb"
            : resolve_checkpoint_member_path(checkpoint_dir, fs::path(table_it->second));
        const fs::path frontier_path = frontier_it == artifact.metadata.end()
            ? checkpoint_dir / "frontier.bin"
            : resolve_checkpoint_member_path(checkpoint_dir, fs::path(frontier_it->second));

        if (!fs::exists(table_path)) {
            artifact.status = "failed";
            artifact.note = "missing checkpoint table";
        } else {
            artifact.bytes += static_cast<uint64_t>(fs::file_size(table_path));
        }
        if (!fs::exists(frontier_path)) {
            artifact.status = "failed";
            artifact.note = artifact.note.empty()
                ? "missing checkpoint frontier"
                : artifact.note + "; missing checkpoint frontier";
        } else {
            artifact.bytes += static_cast<uint64_t>(fs::file_size(frontier_path));
        }

        if (verify && artifact.status != "failed") {
            artifact.checksum_checked = true;
            const uint64_t table_checksum = file_checksum64(table_path);
            const uint64_t frontier_checksum = file_checksum64(frontier_path);
            const auto expected_table = artifact.metadata.find("table_checksum64");
            const auto expected_frontier = artifact.metadata.find("frontier_checksum64");
            if (expected_table == artifact.metadata.end() || expected_frontier == artifact.metadata.end()) {
                artifact.status = "warning";
                artifact.note = "checkpoint metadata missing checksum";
            } else if (table_checksum != parse_u64_hex_or_decimal(expected_table->second)) {
                artifact.status = "failed";
                artifact.note = "checkpoint table checksum mismatch";
            } else if (frontier_checksum != parse_u64_hex_or_decimal(expected_frontier->second)) {
                artifact.status = "failed";
                artifact.note = "checkpoint frontier checksum mismatch";
            } else {
                artifact.checksum_match = true;
            }
        }

        out.push_back(std::move(artifact));
    }
}

std::string artifact_text(const fs::path& root, const Artifact& artifact) {
    std::ostringstream out;
    out << "artifact"
        << " type=" << artifact.type
        << " status=" << artifact.status
        << " path=" << relative_path_string(root, artifact.path)
        << " bytes=" << artifact.bytes;
    if (artifact.checksum64.has_value()) {
        out << " checksum64=" << edge_pdb_checksum64_hex(*artifact.checksum64);
    }
    if (!artifact.metadata_path.empty()) {
        out << " metadata_path=" << relative_path_string(root, artifact.metadata_path)
            << " metadata_found=" << (artifact.metadata_found ? "yes" : "no");
    }
    if (artifact.checksum_checked) {
        out << " checksum_checked=yes";
        if (artifact.metadata_found) {
            out << " checksum_match=" << (artifact.checksum_match ? "yes" : "no");
        }
    }
    const auto format = artifact.metadata.find("format");
    if (format != artifact.metadata.end()) out << " meta_format=" << format->second;
    const auto depth = artifact.metadata.find("max_depth_completed");
    if (depth != artifact.metadata.end()) out << " meta_depth=" << depth->second;
    const auto checkpoint_depth = artifact.metadata.find("completed_depth");
    if (checkpoint_depth != artifact.metadata.end()) out << " checkpoint_depth=" << checkpoint_depth->second;
    const auto frontier_size = artifact.metadata.find("frontier_size");
    if (frontier_size != artifact.metadata.end()) out << " frontier_size=" << frontier_size->second;
    const auto engine = artifact.metadata.find("engine");
    if (engine != artifact.metadata.end()) out << " meta_engine=" << engine->second;
    const auto device = artifact.metadata.find("cuda_device_name");
    if (device != artifact.metadata.end()) out << " meta_cuda_device=\"" << device->second << "\"";
    const auto kind = artifact.metadata.find("artifact_kind");
    if (kind != artifact.metadata.end()) out << " artifact_kind=" << kind->second;
    const auto entries = artifact.metadata.find("entries");
    if (entries != artifact.metadata.end()) out << " meta_entries=" << entries->second;
    const auto full_orbit = artifact.metadata.find("full_orbit");
    const auto mask_orbit = artifact.metadata.find("mask_orbit");
    const auto mask_color = artifact.metadata.find("mask_color");
    if (full_orbit != artifact.metadata.end() &&
        mask_orbit != artifact.metadata.end() &&
        mask_color != artifact.metadata.end()) {
        out << " bridge_spec=full:" << full_orbit->second
            << ",mask:" << mask_orbit->second
            << ",color:" << mask_color->second;
    }
    const auto validation = artifact.metadata.find("validation_ok");
    if (validation != artifact.metadata.end()) out << " validation_ok=" << validation->second;
    if (!artifact.note.empty()) out << " note=\"" << artifact.note << "\"";
    out << "\n";
    return out.str();
}

std::string artifact_json(const fs::path& root, const Artifact& artifact) {
    std::ostringstream out;
    out << "{\"type\":\"" << json_escape(artifact.type) << "\""
        << ",\"status\":\"" << json_escape(artifact.status) << "\""
        << ",\"path\":\"" << json_escape(relative_path_string(root, artifact.path)) << "\""
        << ",\"bytes\":" << artifact.bytes;
    if (artifact.checksum64.has_value()) {
        out << ",\"checksum64\":\"" << edge_pdb_checksum64_hex(*artifact.checksum64) << "\"";
    }
    if (!artifact.metadata_path.empty()) {
        out << ",\"metadata_path\":\"" << json_escape(relative_path_string(root, artifact.metadata_path)) << "\""
            << ",\"metadata_found\":" << (artifact.metadata_found ? "true" : "false");
    }
    if (artifact.checksum_checked) {
        out << ",\"checksum_checked\":true";
        if (artifact.metadata_found) out << ",\"checksum_match\":" << (artifact.checksum_match ? "true" : "false");
    }
    if (!artifact.note.empty()) out << ",\"note\":\"" << json_escape(artifact.note) << "\"";
    if (!artifact.metadata.empty()) {
        out << ",\"metadata\":{";
        bool first = true;
        for (const auto& kv : artifact.metadata) {
            if (!first) out << ",";
            first = false;
            out << "\"" << json_escape(kv.first) << "\":\"" << json_escape(kv.second) << "\"";
        }
        out << "}";
    }
    out << "}";
    return out.str();
}

std::string make_manifest(const fs::path& root, const std::vector<Artifact>& artifacts, bool verify, bool jsonl) {
    const auto devices = cuda_device_infos();
    int failed = 0;
    int warnings = 0;
    uint64_t total_bytes = 0;
    for (const Artifact& artifact : artifacts) {
        total_bytes += artifact.bytes;
        if (artifact.status == "failed") ++failed;
        if (artifact.status == "warning") ++warnings;
    }

    std::ostringstream out;
    if (jsonl) {
        out << "{\"manifest\":{\"root\":\"" << json_escape(path_string(root)) << "\""
            << ",\"verify\":" << (verify ? "true" : "false")
            << ",\"artifact_count\":" << artifacts.size()
            << ",\"total_bytes\":" << total_bytes
            << ",\"warnings\":" << warnings
            << ",\"failed\":" << failed
            << ",\"cuda_devices\":[";
        for (size_t i = 0; i < devices.size(); ++i) {
            if (i != 0) out << ",";
            out << "\"" << json_escape(cuda_device_summary(devices[i])) << "\"";
        }
        out << "]}}\n";
        for (const Artifact& artifact : artifacts) {
            out << artifact_json(root, artifact) << "\n";
        }
        return out.str();
    }

    out << "fto_handoff_manifest_version=1\n";
    out << "root=" << path_string(root) << "\n";
    out << "verify=" << (verify ? "yes" : "no") << "\n";
    out << "artifact_count=" << artifacts.size() << "\n";
    out << "total_bytes=" << total_bytes << "\n";
    out << "warnings=" << warnings << "\n";
    out << "failed=" << failed << "\n";
    out << "cuda_device_count=" << devices.size() << "\n";
    for (const CudaDeviceInfo& info : devices) {
        out << "cuda_device " << cuda_device_summary(info) << "\n";
    }
    for (const Artifact& artifact : artifacts) {
        out << artifact_text(root, artifact);
    }
    return out.str();
}

} // namespace

int main(int argc, char** argv) {
    try {
        if (has_arg(argc, argv, "--help")) {
            print_usage();
            return 0;
        }

        const fs::path root = fs::weakly_canonical(arg_value(argc, argv, "--root", "."));
        const bool verify = has_arg(argc, argv, "--verify");
        const bool jsonl = has_arg(argc, argv, "--jsonl");
        const std::string out_path = arg_value(argc, argv, "--out");

        std::vector<Artifact> artifacts;
        add_pdb_artifacts(root, verify, artifacts);
        add_checkpoint_artifacts(root, verify, artifacts);
        add_case_artifacts(root, verify, artifacts);
        add_proof_report_artifacts(root, verify, artifacts);
        add_candidate_report_artifacts(root, verify, artifacts);
        std::sort(artifacts.begin(), artifacts.end(), [](const Artifact& a, const Artifact& b) {
            if (a.type != b.type) return a.type < b.type;
            return a.path < b.path;
        });

        const std::string manifest = make_manifest(root, artifacts, verify, jsonl);
        if (!out_path.empty()) {
            std::ofstream out(out_path, std::ios::binary);
            if (!out) throw std::runtime_error("could not write manifest: " + out_path);
            out.write(manifest.data(), static_cast<std::streamsize>(manifest.size()));
        }
        std::cout << manifest;

        for (const Artifact& artifact : artifacts) {
            if (artifact.status == "failed") return 4;
        }
        return 0;
    } catch (const std::exception& e) {
        std::cerr << "error: " << e.what() << "\n";
        return 1;
    }
}
