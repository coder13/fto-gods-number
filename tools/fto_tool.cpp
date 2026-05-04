#include <chrono>
#include <iostream>
#include <memory>
#include <optional>
#include <stdexcept>
#include <string>

#include "fto/alg.h"
#include "fto/ida.h"
#include "fto/rank.h"

using namespace fto;

namespace {

std::string arg_value(int argc, char** argv, const std::string& key, const std::string& fallback = "") {
    for (int i = 2; i + 1 < argc; ++i) {
        if (argv[i] == key) return argv[i + 1];
    }
    return fallback;
}

bool has_arg(int argc, char** argv, const std::string& key) {
    for (int i = 2; i < argc; ++i) {
        if (argv[i] == key) return true;
    }
    return false;
}

void print_usage() {
    std::cout
        << "fto_tool commands:\n"
        << "  info\n"
        << "  apply --scramble \"R U F'\"\n"
        << "  solve --scramble \"R U F\" --max-depth 8 [--edge-pdb path]\n"
        << "        [--no-vertex-pdb] [--no-center-pdb] [--no-move-ordering]\n"
        << "        [--expect-depth N] [--expect-no-solution-through N]\n"
        << "  edge-pdb --max-depth 4 --out data\\edge_d4.pdb [--byte|--nibble] [--gpu]\n"
        << "        [--validate] [--meta path] [--no-meta]\n";
}

FtoState state_from_scramble(const std::string& scramble) {
    FtoState state = FtoState::solved();
    for (Move move : parse_alg(scramble)) apply_move(state, move);
    return state;
}

std::optional<int> optional_int_arg(int argc, char** argv, const std::string& key) {
    const std::string value = arg_value(argc, argv, key);
    if (value.empty()) return std::nullopt;
    return std::stoi(value);
}

} // namespace

int main(int argc, char** argv) {
    try {
        if (argc < 2) {
            print_usage();
            return 0;
        }

        const std::string cmd = argv[1];

        if (cmd == "info") {
            std::cout << "Full FTO foundation\n";
            std::cout << "Moves: 16 face turns\n";
            std::cout << "Even edge states: " << kEvenEdgeCount << "\n";
            std::cout << "Raw vertex states: " << vertex_raw_count() << "\n";
            std::cout << "Canonical vertex states: " << vertex_canonical_count() << "\n";
            std::cout << "Vertex PDB diameter: " << vertex_pdb_diameter() << "\n";
            const auto center_diameters = center_orbit_pdb_diameters();
            std::cout << "Center orbit PDB diameters: " << center_diameters[0] << ", " << center_diameters[1] << "\n";
            std::cout << "CUDA runtime available: " << (cuda_runtime_available() ? "yes" : "no") << "\n";
            const auto& orbits = center_orbits();
            std::cout << "Center orbit sizes: " << orbits[0].slots.size() << ", " << orbits[1].slots.size() << "\n";
            std::cout << "Exact edge PDB format: byte (" << kEvenEdgeCount << " bytes)\n";
            std::cout << "4-bit edge PDB format: shallow/debug only through depth 15\n";
            return 0;
        }

        if (cmd == "apply") {
            const std::string scramble = arg_value(argc, argv, "--scramble");
            FtoState state = state_from_scramble(scramble);
            std::cout << "edge_rank=" << rank_edges_even_12(state.edge_perm) << "\n";
            std::cout << "vertex_rank=" << rank_vertices(state) << "\n";
            const auto center_ranks = rank_regular_centers(state);
            std::cout << "center_ranks=" << center_ranks[0] << "," << center_ranks[1] << "\n";
            std::cout << "solved=" << (state.is_solved() ? "yes" : "no") << "\n";
            return 0;
        }

        if (cmd == "solve") {
            const std::string scramble = arg_value(argc, argv, "--scramble");
            const int max_depth = std::stoi(arg_value(argc, argv, "--max-depth", "8"));
            FtoState state = state_from_scramble(scramble);

            HeuristicSet heuristics;
            heuristics.vertex_pdb = !has_arg(argc, argv, "--no-vertex-pdb");
            heuristics.center_pdb = !has_arg(argc, argv, "--no-center-pdb");
            IdaOptions options;
            options.move_ordering = !has_arg(argc, argv, "--no-move-ordering");
            const std::optional<int> expect_depth = optional_int_arg(argc, argv, "--expect-depth");
            const std::optional<int> expect_no_solution_through =
                optional_int_arg(argc, argv, "--expect-no-solution-through");
            if (expect_depth.has_value() && expect_no_solution_through.has_value()) {
                throw std::runtime_error("choose only one of --expect-depth or --expect-no-solution-through");
            }
            std::unique_ptr<EdgePdb> loaded;
            const std::string pdb_path = arg_value(argc, argv, "--edge-pdb");
            if (!pdb_path.empty()) {
                loaded = std::make_unique<EdgePdb>(edge_pdb_load_auto(pdb_path));
                heuristics.edge_pdb = loaded.get();
            }

            const int initial_h = admissible_heuristic(state, heuristics);
            const auto start = std::chrono::steady_clock::now();
            IdaProof proof = ida_search(state, max_depth, heuristics, options);
            const auto end = std::chrono::steady_clock::now();
            const auto ms = std::chrono::duration_cast<std::chrono::milliseconds>(end - start).count();

            std::cout << "initial_heuristic=" << initial_h << "\n";
            std::cout << "vertex_pdb=" << (heuristics.vertex_pdb ? "on" : "off") << "\n";
            std::cout << "center_pdb=" << (heuristics.center_pdb ? "on" : "off") << "\n";
            std::cout << "edge_pdb=" << (heuristics.edge_pdb != nullptr ? "on" : "off") << "\n";
            std::cout << "move_ordering=" << (options.move_ordering ? "on" : "off") << "\n";
            if (!proof.found) {
                std::cout << "found=no\n";
                std::cout << "proved_no_solution_through=" << max_depth << "\n";
                std::cout << "nodes=" << proof.nodes << "\n";
                std::cout << "time_ms=" << ms << "\n";
                if (expect_no_solution_through.has_value()) {
                    if (max_depth < *expect_no_solution_through) {
                        std::cout << "expectation=failed\n";
                        std::cout << "expected_no_solution_through=" << *expect_no_solution_through << "\n";
                        return 4;
                    }
                    std::cout << "expectation=ok\n";
                    std::cout << "expected_no_solution_through=" << *expect_no_solution_through << "\n";
                    return 0;
                }
                if (expect_depth.has_value()) {
                    std::cout << "expectation=failed\n";
                    std::cout << "expected_depth=" << *expect_depth << "\n";
                    return 4;
                }
                return 2;
            }

            std::cout << "found=yes\n";
            std::cout << "proved_optimal=yes\n";
            std::cout << "depth=" << proof.depth << "\n";
            std::cout << "solution=" << format_alg(proof.solution) << "\n";
            std::cout << "nodes=" << proof.nodes << "\n";
            std::cout << "nodes_by_depth=";
            for (size_t i = 0; i < proof.nodes_by_depth.size(); ++i) {
                if (i != 0) std::cout << ",";
                std::cout << proof.nodes_by_depth[i];
            }
            std::cout << "\n";
            std::cout << "time_ms=" << ms << "\n";
            if (expect_depth.has_value()) {
                const bool ok = proof.depth == *expect_depth;
                std::cout << "expectation=" << (ok ? "ok" : "failed") << "\n";
                std::cout << "expected_depth=" << *expect_depth << "\n";
                if (!ok) return 4;
            }
            if (expect_no_solution_through.has_value()) {
                const bool ok = proof.depth > *expect_no_solution_through;
                std::cout << "expectation=" << (ok ? "ok" : "failed") << "\n";
                std::cout << "expected_no_solution_through=" << *expect_no_solution_through << "\n";
                if (!ok) return 4;
            }
            return 0;
        }

        if (cmd == "edge-pdb") {
            const int max_depth = std::stoi(arg_value(argc, argv, "--max-depth", "-1"));
            const std::string out_path = arg_value(argc, argv, "--out", "data\\edge.pdb");
            const bool use_gpu = has_arg(argc, argv, "--gpu");
            const bool use_nibble = has_arg(argc, argv, "--nibble");
            const bool use_byte = has_arg(argc, argv, "--byte");
            if (use_nibble && use_byte) {
                throw std::runtime_error("choose only one of --byte or --nibble");
            }
            const PdbFormat format = use_nibble ? PdbFormat::Nibble4 : PdbFormat::Byte;
            if (use_gpu && format != PdbFormat::Byte) {
                throw std::runtime_error("--gpu currently requires byte PDB format");
            }
            EdgePdb pdb(format);
            const auto start = std::chrono::steady_clock::now();
            const EdgePdbStats stats = use_gpu
                ? edge_pdb_generate_cuda(pdb, max_depth)
                : edge_pdb_generate(pdb, max_depth);
            const auto end = std::chrono::steady_clock::now();

            std::optional<EdgePdbValidation> validation_result;
            if (has_arg(argc, argv, "--validate")) {
                validation_result = edge_pdb_validate(pdb, max_depth);
                std::cout << "validation=" << (validation_result->ok ? "ok" : "failed") << "\n";
                std::cout << "validation_message=" << validation_result->message << "\n";
                std::cout << "validation_set_entries=" << validation_result->set_entries << "\n";
                std::cout << "validation_checked_edges=" << validation_result->checked_edges << "\n";
                if (!validation_result->ok) return 3;
            }

            edge_pdb_save(pdb, out_path);
            const EdgePdbMetadata metadata = edge_pdb_make_metadata(
                pdb,
                out_path,
                stats,
                validation_result.has_value() ? &*validation_result : nullptr);
            if (!has_arg(argc, argv, "--no-meta")) {
                const std::string metadata_path = arg_value(
                    argc,
                    argv,
                    "--meta",
                    edge_pdb_default_metadata_path(out_path));
                edge_pdb_save_metadata(metadata, metadata_path);
                std::cout << "metadata=" << metadata_path << "\n";
            }
            const auto ms = std::chrono::duration_cast<std::chrono::milliseconds>(end - start).count();
            std::cout << "format=" << pdb_format_name(format) << "\n";
            std::cout << "engine=" << (stats.used_gpu ? "cuda" : "cpu") << "\n";
            std::cout << "visited=" << stats.visited << "\n";
            std::cout << "max_depth_completed=" << stats.max_depth_completed << "\n";
            std::cout << "bytes=" << pdb.bytes() << "\n";
            std::cout << "checksum_fn=fnv1a64\n";
            std::cout << "checksum64=" << edge_pdb_checksum64_hex(metadata.checksum64) << "\n";
            std::cout << "time_ms=" << ms << "\n";
            std::cout << "saved=" << out_path << "\n";
            return 0;
        }

        print_usage();
        return 1;
    } catch (const std::exception& e) {
        std::cerr << "error: " << e.what() << "\n";
        return 1;
    }
}
