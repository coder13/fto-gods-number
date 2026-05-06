#include <filesystem>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <string>

#include "fto/center_bridge.h"

using namespace fto;

namespace {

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

int int_arg(int argc, char** argv, const std::string& key, int fallback) {
    const std::string value = arg_value(argc, argv, key);
    if (value.empty()) return fallback;
    return std::stoi(value);
}

void print_usage() {
    std::cout
        << "fto_center_bridge_pdb --out path [--full-orbit 0|1] [--mask-orbit 0|1]\n"
        << "                      [--mask-color 0..3] [--max-depth N]\n"
        << "                      [--gpu] [--progress] [--validate] [--meta path] [--no-meta]\n\n"
        << "Builds a byte PDB for one center-bridge projection.\n";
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

std::string quote(const std::string& value) {
    return "\"" + json_escape(value) + "\"";
}

std::string command_line(int argc, char** argv) {
    std::string out;
    for (int i = 0; i < argc; ++i) {
        if (i != 0) out += ' ';
        out += argv[i];
    }
    return out;
}

void append_progress(const std::string& path, const CenterBridgeLayerStats& layer) {
    if (path.empty()) return;
    const std::filesystem::path out_path(path);
    if (out_path.has_parent_path()) {
        std::filesystem::create_directories(out_path.parent_path());
    }
    std::ofstream out(path, std::ios::binary | std::ios::app);
    if (!out) throw std::runtime_error("could not write progress log: " + path);
    out << "center_bridge_progress depth=" << layer.depth
        << " expanded_frontier=" << layer.expanded_frontier
        << " new_states=" << layer.new_states
        << " visited=" << layer.visited
        << " elapsed_ms=" << layer.elapsed_ms << "\n";
}

} // namespace

int main(int argc, char** argv) {
    try {
        if (has_arg(argc, argv, "--help")) {
            print_usage();
            return 0;
        }

        const std::string out_path = arg_value(argc, argv, "--out");
        if (out_path.empty()) {
            print_usage();
            return 1;
        }

        CenterBridgeSpec spec;
        spec.full_orbit = int_arg(argc, argv, "--full-orbit", 0);
        spec.mask_orbit = int_arg(argc, argv, "--mask-orbit", spec.full_orbit == 0 ? 1 : 0);
        spec.mask_color = int_arg(argc, argv, "--mask-color", 0);
        if (!center_bridge_spec_valid(spec)) {
            throw std::runtime_error("invalid center bridge spec");
        }

        const int max_depth = int_arg(argc, argv, "--max-depth", -1);
        const bool progress = has_arg(argc, argv, "--progress");
        const bool validate = has_arg(argc, argv, "--validate");
        const bool use_gpu = has_arg(argc, argv, "--gpu");
        const bool write_meta = !has_arg(argc, argv, "--no-meta");
        const std::string meta_path = arg_value(argc, argv, "--meta",
            center_bridge_pdb_default_metadata_path(out_path));
        const std::string progress_log = arg_value(argc, argv, "--progress-log");

        CenterBridgePdb pdb(spec);
        const auto progress_cb = [&](const CenterBridgeLayerStats& layer) {
                if (progress) {
                    std::cout
                        << "layer depth=" << layer.depth
                        << " expanded_frontier=" << layer.expanded_frontier
                        << " new_states=" << layer.new_states
                        << " visited=" << layer.visited
                        << " elapsed_ms=" << layer.elapsed_ms << "\n";
                }
                append_progress(progress_log, layer);
            };
        CenterBridgeStats stats = use_gpu
            ? center_bridge_pdb_generate_cuda(pdb, max_depth, progress_cb)
            : center_bridge_pdb_generate(pdb, max_depth, progress_cb);

        CenterBridgeValidation validation;
        CenterBridgeValidation* validation_ptr = nullptr;
        if (validate) {
            validation = center_bridge_pdb_validate(pdb, stats.max_depth_completed);
            validation_ptr = &validation;
        }

        center_bridge_pdb_save(pdb, out_path);
        if (write_meta) {
        center_bridge_pdb_save_metadata(
                center_bridge_pdb_make_metadata(
                    pdb,
                    out_path,
                    stats,
                    validation_ptr,
                    quote(command_line(argc, argv))),
                meta_path);
        }

        std::cout
            << "center_bridge_pdb=" << out_path << "\n"
            << "full_orbit=" << spec.full_orbit << "\n"
            << "mask_orbit=" << spec.mask_orbit << "\n"
            << "mask_color=" << spec.mask_color << "\n"
            << "visited=" << stats.visited << "\n"
            << "max_depth_completed=" << stats.max_depth_completed << "\n"
            << "engine=" << (stats.used_gpu ? "cuda" : "cpu") << "\n"
            << "checksum64=" << center_bridge_pdb_checksum64_hex(center_bridge_pdb_checksum64(pdb)) << "\n";
        if (validate) {
            std::cout
                << "validation_ok=" << (validation.ok ? "yes" : "no") << "\n"
                << "validation_message=" << validation.message << "\n";
            return validation.ok ? 0 : 2;
        }

        return 0;
    } catch (const std::exception& e) {
        std::cerr << "error: " << e.what() << "\n";
        return 1;
    }
}
