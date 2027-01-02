#include "fto/pdb.h"

#include <algorithm>
#include <chrono>
#include <fstream>
#include <filesystem>
#include <iomanip>
#include <map>
#include <queue>
#include <sstream>
#include <stdexcept>
#include <unordered_set>

#include "fto/rank.h"

namespace fto {

EdgePdb::EdgePdb(PdbFormat format) : format_(format) {
    const size_t bytes = format == PdbFormat::Nibble4
        ? static_cast<size_t>((kEvenEdgeCount + 1) / 2)
        : static_cast<size_t>(kEvenEdgeCount);
    table_.resize(bytes);
    fill_unset();
}

void EdgePdb::fill_unset() {
    std::fill(table_.begin(), table_.end(), uint8_t{0xFF});
}

uint8_t EdgePdb::get(uint64_t rank) const {
    if (rank >= kEvenEdgeCount) throw std::out_of_range("edge PDB rank out of range");
    if (format_ == PdbFormat::Byte) {
        return table_[static_cast<size_t>(rank)];
    }
    const uint8_t byte = table_[static_cast<size_t>(rank / 2)];
    return static_cast<uint8_t>((rank & 1) ? (byte >> 4) : (byte & 0x0F));
}

bool EdgePdb::is_set(uint64_t rank) const {
    return get(rank) != 0x0F && get(rank) != 0xFF;
}

void EdgePdb::set(uint64_t rank, uint8_t distance) {
    if (rank >= kEvenEdgeCount) throw std::out_of_range("edge PDB rank out of range");
    if (format_ == PdbFormat::Byte) {
        table_[static_cast<size_t>(rank)] = distance;
        return;
    }
    if (distance > 0x0F) throw std::runtime_error("4-bit PDB distance overflow");
    uint8_t& byte = table_[static_cast<size_t>(rank / 2)];
    if (rank & 1) {
        byte = static_cast<uint8_t>((byte & 0x0F) | (distance << 4));
    } else {
        byte = static_cast<uint8_t>((byte & 0xF0) | distance);
    }
}

EdgePdbStats edge_pdb_generate(
    EdgePdb& pdb,
    int max_depth,
    const EdgePdbProgressCallback& progress) {
    EdgePdbGenerationOptions options;
    options.max_depth = max_depth;
    return edge_pdb_generate(pdb, options, progress);
}

namespace {

int effective_stop_depth(const EdgePdbGenerationOptions& options) {
    if (options.stop_after_depth < 0) return options.max_depth;
    if (options.max_depth < 0) return options.stop_after_depth;
    return std::min(options.max_depth, options.stop_after_depth);
}

void validate_generation_options(const EdgePdb& pdb, const EdgePdbGenerationOptions& options) {
    if (pdb.format() == PdbFormat::Nibble4 &&
        (options.max_depth < 0 || options.max_depth > 15)) {
        throw std::runtime_error("4-bit edge PDBs can only store exact distances through depth 15");
    }
    if (options.stop_after_depth >= 0 && options.max_depth >= 0 &&
        options.stop_after_depth > options.max_depth) {
        throw std::runtime_error("--stop-after-depth cannot be greater than --max-depth");
    }
    if (options.resume && options.checkpoint_dir.empty()) {
        throw std::runtime_error("--resume requires --checkpoint-dir");
    }
    if (options.checkpoint_every_layer && options.checkpoint_dir.empty()) {
        throw std::runtime_error("--checkpoint-every-layer requires --checkpoint-dir");
    }
    if (options.checkpoint_from_depth < 0) {
        throw std::runtime_error("--checkpoint-from-depth must be nonnegative");
    }
}

} // namespace

EdgePdbStats edge_pdb_generate(
    EdgePdb& pdb,
    const EdgePdbGenerationOptions& options,
    const EdgePdbProgressCallback& progress) {
    validate_generation_options(pdb, options);

    EdgePdbStats stats;
    const auto start = std::chrono::steady_clock::now();

    std::vector<uint32_t> frontier;
    int start_depth = 0;
    if (options.resume) {
        const EdgePdbCheckpoint checkpoint = edge_pdb_load_checkpoint(pdb, options.checkpoint_dir);
        frontier = checkpoint.frontier;
        stats.visited = checkpoint.visited;
        stats.max_depth_completed = checkpoint.completed_depth;
        stats.layers = checkpoint.layers;
        start_depth = checkpoint.completed_depth;
    } else {
        pdb.fill_unset();
        frontier.reserve(1024);
        const uint64_t solved_rank = rank_edges_even_12(FtoState::solved().edge_perm);
        pdb.set(solved_rank, 0);
        frontier.push_back(static_cast<uint32_t>(solved_rank));
        stats.visited = 1;
    }

    const int stop_depth = effective_stop_depth(options);

    for (int depth = start_depth; !frontier.empty(); ++depth) {
        if (stop_depth >= 0 && depth >= stop_depth) {
            stats.max_depth_completed = depth;
            break;
        }

        std::vector<uint32_t> next;
        for (uint32_t rank : frontier) {
            FtoState edge_state = FtoState::solved();
            edge_state.edge_perm = unrank_edges_even_12(rank);
            for (int mi = 0; mi < kNumMoves; ++mi) {
                FtoState child = edge_state;
                apply_move(child, static_cast<Move>(mi));
                const uint64_t child_rank = rank_edges_even_12(child.edge_perm);
                if (!pdb.is_set(child_rank)) {
                    pdb.set(child_rank, static_cast<uint8_t>(depth + 1));
                    next.push_back(static_cast<uint32_t>(child_rank));
                    ++stats.visited;
                }
            }
        }
        const uint64_t new_states = static_cast<uint64_t>(next.size());
        stats.max_depth_completed = depth + 1;
        const auto now = std::chrono::steady_clock::now();
        const auto elapsed_ms = std::chrono::duration_cast<std::chrono::milliseconds>(now - start).count();
        EdgePdbLayerStats layer{
            depth + 1,
            static_cast<uint64_t>(frontier.size()),
            new_states,
            stats.visited,
            static_cast<uint64_t>(elapsed_ms),
        };
        stats.layers.push_back(layer);
        if (progress) progress(layer);
        frontier.swap(next);
        if (options.checkpoint_every_layer &&
            stats.max_depth_completed >= options.checkpoint_from_depth) {
            edge_pdb_save_checkpoint(pdb, frontier, stats, options);
        }
        if (stats.visited == kEvenEdgeCount) break;
    }

    return stats;
}

EdgePdbValidation edge_pdb_validate(const EdgePdb& pdb, int generated_depth) {
    EdgePdbValidation validation;

    const uint64_t solved_rank = rank_edges_even_12(FtoState::solved().edge_perm);
    if (!pdb.is_set(solved_rank) || pdb.get(solved_rank) != 0) {
        validation.ok = false;
        validation.message = "solved edge state is not distance zero";
        return validation;
    }

    if (generated_depth >= 0) {
        std::vector<uint32_t> frontier{static_cast<uint32_t>(solved_rank)};
        std::unordered_set<uint32_t> seen;
        seen.reserve(1024);
        seen.insert(static_cast<uint32_t>(solved_rank));

        for (int depth = 0; depth <= generated_depth; ++depth) {
            std::vector<uint32_t> next;
            for (uint32_t rank : frontier) {
                if (!pdb.is_set(rank)) {
                    validation.ok = false;
                    validation.message = "bounded validation found a missing reached state";
                    return validation;
                }
                const uint8_t distance = pdb.get(rank);
                if (distance > depth) {
                    validation.ok = false;
                    validation.message = "bounded validation found a state with excessive distance";
                    return validation;
                }
                ++validation.set_entries;

                FtoState state = FtoState::solved();
                state.edge_perm = unrank_edges_even_12(rank);
                for (int mi = 0; mi < kNumMoves; ++mi) {
                    FtoState child = state;
                    apply_move(child, static_cast<Move>(mi));
                    const uint32_t child_rank = static_cast<uint32_t>(rank_edges_even_12(child.edge_perm));
                    ++validation.checked_edges;

                    if (!pdb.is_set(child_rank)) {
                        if (depth < generated_depth) {
                            validation.ok = false;
                            validation.message = "bounded validation found a missing child";
                            return validation;
                        }
                        continue;
                    }

                    const uint8_t child_distance = pdb.get(child_rank);
                    if (child_distance > distance + 1) {
                        validation.ok = false;
                        validation.message = "bounded validation found a local monotonicity violation";
                        return validation;
                    }

                    if (depth < generated_depth && seen.insert(child_rank).second) {
                        next.push_back(child_rank);
                    }
                }
            }
            frontier.swap(next);
        }

        validation.message = "ok";
        return validation;
    }

    for (uint64_t rank = 0; rank < kEvenEdgeCount; ++rank) {
        if (!pdb.is_set(rank)) continue;
        ++validation.set_entries;
        const uint8_t distance = pdb.get(rank);
        FtoState state = FtoState::solved();
        state.edge_perm = unrank_edges_even_12(rank);

        for (int mi = 0; mi < kNumMoves; ++mi) {
            FtoState child = state;
            apply_move(child, static_cast<Move>(mi));
            const uint64_t child_rank = rank_edges_even_12(child.edge_perm);
            ++validation.checked_edges;

            if (pdb.is_set(child_rank)) {
                const uint8_t child_distance = pdb.get(child_rank);
                if (child_distance > distance + 1) {
                    validation.ok = false;
                    validation.message = "edge PDB violates local distance monotonicity";
                    return validation;
                }
            } else if (generated_depth < 0 || distance < generated_depth) {
                validation.ok = false;
                validation.message = "edge PDB is missing a required neighbor";
                return validation;
            }
        }
    }

    validation.message = "ok";
    return validation;
}

EdgePdbSummary edge_pdb_summarize(const EdgePdb& pdb) {
    EdgePdbSummary summary;
    for (uint64_t rank = 0; rank < kEvenEdgeCount; ++rank) {
        if (!pdb.is_set(rank)) {
            ++summary.unset_entries;
            continue;
        }
        const uint8_t distance = pdb.get(rank);
        ++summary.set_entries;
        ++summary.distance_counts[distance];
        summary.max_distance = std::max(summary.max_distance, distance);
    }
    return summary;
}

std::string pdb_format_name(PdbFormat format) {
    switch (format) {
    case PdbFormat::Nibble4:
        return "nibble4";
    case PdbFormat::Byte:
        return "byte";
    }
    throw std::runtime_error("unknown PDB format");
}

uint64_t edge_pdb_checksum64(const EdgePdb& pdb) {
    uint64_t hash = 1469598103934665603ull;
    for (uint8_t byte : pdb.bytes_view()) {
        hash ^= static_cast<uint64_t>(byte);
        hash *= 1099511628211ull;
    }
    return hash;
}

uint64_t edge_frontier_checksum64(const std::vector<uint32_t>& frontier) {
    uint64_t hash = 1469598103934665603ull;
    for (uint32_t rank : frontier) {
        for (int shift = 0; shift < 32; shift += 8) {
            hash ^= static_cast<uint64_t>((rank >> shift) & 0xFFu);
            hash *= 1099511628211ull;
        }
    }
    return hash;
}

std::string edge_pdb_checksum64_hex(uint64_t checksum) {
    std::ostringstream out;
    out << "0x" << std::hex << std::setw(16) << std::setfill('0') << checksum;
    return out.str();
}

std::string edge_pdb_default_metadata_path(const std::string& pdb_path) {
    return pdb_path + ".meta.txt";
}

std::string edge_pdb_checkpoint_metadata_path(const std::string& checkpoint_dir) {
    return (std::filesystem::path(checkpoint_dir) / "checkpoint.meta.txt").string();
}

namespace {

std::string edge_pdb_checkpoint_table_path(const std::string& checkpoint_dir) {
    return (std::filesystem::path(checkpoint_dir) / "edge_table.pdb").string();
}

std::string edge_pdb_checkpoint_frontier_path(const std::string& checkpoint_dir) {
    return (std::filesystem::path(checkpoint_dir) / "frontier.bin").string();
}

std::string clean_metadata_value(std::string value) {
    std::replace(value.begin(), value.end(), '\r', ' ');
    std::replace(value.begin(), value.end(), '\n', ' ');
    return value;
}

uint64_t parse_u64_metadata(const std::string& value) {
    size_t pos = 0;
    const int base = value.rfind("0x", 0) == 0 || value.rfind("0X", 0) == 0 ? 16 : 10;
    const uint64_t parsed = std::stoull(value, &pos, base);
    if (pos != value.size()) throw std::runtime_error("bad checkpoint integer: " + value);
    return parsed;
}

std::map<std::string, std::string> read_key_value_metadata(const std::string& path) {
    std::ifstream in(path);
    if (!in) throw std::runtime_error("could not open checkpoint metadata: " + path);
    std::map<std::string, std::string> out;
    std::string line;
    while (std::getline(in, line)) {
        if (line.empty() || line[0] == '#') continue;
        const size_t eq = line.find('=');
        if (eq == std::string::npos) continue;
        out[line.substr(0, eq)] = line.substr(eq + 1);
    }
    return out;
}

std::vector<EdgePdbLayerStats> read_checkpoint_layers(const std::string& path) {
    std::ifstream in(path);
    if (!in) throw std::runtime_error("could not open checkpoint metadata: " + path);
    std::vector<EdgePdbLayerStats> layers;
    std::string line;
    while (std::getline(in, line)) {
        if (line.rfind("layer ", 0) != 0) continue;
        EdgePdbLayerStats layer;
        std::istringstream words(line);
        std::string word;
        words >> word;
        while (words >> word) {
            const size_t eq = word.find('=');
            if (eq == std::string::npos) continue;
            const std::string key = word.substr(0, eq);
            const std::string value = word.substr(eq + 1);
            if (key == "depth") layer.depth = std::stoi(value);
            if (key == "expanded_frontier") layer.expanded_frontier = std::stoull(value);
            if (key == "new_states") layer.new_states = std::stoull(value);
            if (key == "visited") layer.visited = std::stoull(value);
            if (key == "elapsed_ms") layer.elapsed_ms = std::stoull(value);
        }
        layers.push_back(layer);
    }
    return layers;
}

std::vector<uint32_t> load_frontier_file(const std::string& path, uint64_t expected_size) {
    const uint64_t bytes = std::filesystem::file_size(path);
    if (bytes != expected_size * sizeof(uint32_t)) {
        throw std::runtime_error("checkpoint frontier has unexpected size: " + path);
    }
    std::vector<uint32_t> frontier(static_cast<size_t>(expected_size));
    std::ifstream in(path, std::ios::binary);
    if (!in) throw std::runtime_error("could not open checkpoint frontier: " + path);
    if (!frontier.empty()) {
        in.read(reinterpret_cast<char*>(frontier.data()),
                static_cast<std::streamsize>(frontier.size() * sizeof(uint32_t)));
        if (in.gcount() != static_cast<std::streamsize>(frontier.size() * sizeof(uint32_t))) {
            throw std::runtime_error("could not read complete checkpoint frontier: " + path);
        }
    }
    return frontier;
}

std::filesystem::path resolve_checkpoint_member(
    const std::string& checkpoint_dir,
    const std::string& member_path) {
    const std::filesystem::path path(member_path);
    if (path.is_absolute()) return path;
    return std::filesystem::path(checkpoint_dir) / path;
}

} // namespace

void edge_pdb_save_checkpoint(
    const EdgePdb& pdb,
    const std::vector<uint32_t>& frontier,
    const EdgePdbStats& stats,
    const EdgePdbGenerationOptions& options) {
    if (options.checkpoint_dir.empty()) {
        throw std::runtime_error("checkpoint directory is empty");
    }
    std::filesystem::create_directories(options.checkpoint_dir);
    const std::string table_path = edge_pdb_checkpoint_table_path(options.checkpoint_dir);
    const std::string frontier_path = edge_pdb_checkpoint_frontier_path(options.checkpoint_dir);
    const std::string metadata_path = edge_pdb_checkpoint_metadata_path(options.checkpoint_dir);

    edge_pdb_save(pdb, table_path);
    {
        std::ofstream out(frontier_path, std::ios::binary);
        if (!out) throw std::runtime_error("could not write checkpoint frontier: " + frontier_path);
        if (!frontier.empty()) {
            out.write(reinterpret_cast<const char*>(frontier.data()),
                      static_cast<std::streamsize>(frontier.size() * sizeof(uint32_t)));
        }
    }

    std::ofstream meta(metadata_path, std::ios::binary);
    if (!meta) throw std::runtime_error("could not write checkpoint metadata: " + metadata_path);
    meta << "fto_edge_pdb_checkpoint_version=1\n";
    meta << "checkpoint_dir=" << options.checkpoint_dir << "\n";
    meta << "table_path=edge_table.pdb\n";
    meta << "frontier_path=frontier.bin\n";
    meta << "format=" << pdb_format_name(pdb.format()) << "\n";
    meta << "target_max_depth=" << options.max_depth << "\n";
    meta << "checkpoint_from_depth=" << options.checkpoint_from_depth << "\n";
    meta << "completed_depth=" << stats.max_depth_completed << "\n";
    meta << "visited=" << stats.visited << "\n";
    meta << "frontier_size=" << frontier.size() << "\n";
    meta << "table_checksum_fn=fnv1a64\n";
    meta << "table_checksum64=" << edge_pdb_checksum64_hex(edge_pdb_checksum64(pdb)) << "\n";
    meta << "frontier_checksum_fn=fnv1a64_le_u32\n";
    meta << "frontier_checksum64=" << edge_pdb_checksum64_hex(edge_frontier_checksum64(frontier)) << "\n";
    meta << "engine=" << (stats.used_gpu ? "cuda" : "cpu") << "\n";
    meta << "layer_count=" << stats.layers.size() << "\n";
    for (const EdgePdbLayerStats& layer : stats.layers) {
        meta << "layer depth=" << layer.depth
             << " expanded_frontier=" << layer.expanded_frontier
             << " new_states=" << layer.new_states
             << " visited=" << layer.visited
             << " elapsed_ms=" << layer.elapsed_ms
             << "\n";
    }
    if (stats.used_gpu) {
        const std::vector<CudaDeviceInfo> devices = cuda_device_infos();
        if (!devices.empty()) {
            meta << "cuda_device_id=" << devices.front().device_id << "\n";
            meta << "cuda_device_name=" << clean_metadata_value(devices.front().name) << "\n";
            meta << "cuda_compute_capability="
                 << devices.front().compute_capability_major << "."
                 << devices.front().compute_capability_minor << "\n";
        }
    }
}

EdgePdbCheckpoint edge_pdb_load_checkpoint(
    EdgePdb& pdb,
    const std::string& checkpoint_dir) {
    const std::string metadata_path = edge_pdb_checkpoint_metadata_path(checkpoint_dir);
    const std::map<std::string, std::string> meta = read_key_value_metadata(metadata_path);
    auto required = [&](const std::string& key) -> const std::string& {
        const auto it = meta.find(key);
        if (it == meta.end()) throw std::runtime_error("checkpoint metadata missing " + key);
        return it->second;
    };

    const std::string format = required("format");
    if (format != pdb_format_name(pdb.format())) {
        throw std::runtime_error("checkpoint PDB format does not match requested format");
    }

    EdgePdbCheckpoint checkpoint;
    checkpoint.checkpoint_dir = checkpoint_dir;
    checkpoint.table_path = resolve_checkpoint_member(checkpoint_dir, required("table_path")).string();
    checkpoint.frontier_path = resolve_checkpoint_member(checkpoint_dir, required("frontier_path")).string();
    checkpoint.metadata_path = metadata_path;
    checkpoint.format = pdb.format();
    checkpoint.completed_depth = std::stoi(required("completed_depth"));
    checkpoint.target_max_depth = std::stoi(required("target_max_depth"));
    checkpoint.visited = parse_u64_metadata(required("visited"));
    checkpoint.table_checksum64 = parse_u64_metadata(required("table_checksum64"));
    checkpoint.frontier_checksum64 = parse_u64_metadata(required("frontier_checksum64"));
    const auto engine_it = meta.find("engine");
    checkpoint.used_gpu = engine_it != meta.end() && engine_it->second == "cuda";
    checkpoint.layers = read_checkpoint_layers(metadata_path);

    pdb = edge_pdb_load(checkpoint.table_path, pdb.format());
    const uint64_t actual_table_checksum = edge_pdb_checksum64(pdb);
    if (actual_table_checksum != checkpoint.table_checksum64) {
        throw std::runtime_error("checkpoint table checksum mismatch");
    }

    const uint64_t frontier_size = parse_u64_metadata(required("frontier_size"));
    checkpoint.frontier = load_frontier_file(checkpoint.frontier_path, frontier_size);
    const uint64_t actual_frontier_checksum = edge_frontier_checksum64(checkpoint.frontier);
    if (actual_frontier_checksum != checkpoint.frontier_checksum64) {
        throw std::runtime_error("checkpoint frontier checksum mismatch");
    }

    return checkpoint;
}

EdgePdbMetadata edge_pdb_make_metadata(
    const EdgePdb& pdb,
    const std::string& table_path,
    const EdgePdbStats& stats,
    const EdgePdbValidation* validation) {

    EdgePdbMetadata metadata;
    metadata.table_path = table_path;
    metadata.format = pdb.format();
    metadata.entries = kEvenEdgeCount;
    metadata.visited = stats.visited;
    metadata.bytes = pdb.bytes();
    metadata.max_depth_completed = stats.max_depth_completed;
    metadata.used_gpu = stats.used_gpu;
    metadata.layers = stats.layers;
    if (stats.used_gpu) {
        const std::vector<CudaDeviceInfo> devices = cuda_device_infos();
        if (!devices.empty()) {
            metadata.cuda_device_recorded = true;
            metadata.cuda_device = devices.front();
        }
    }
    metadata.checksum64 = edge_pdb_checksum64(pdb);
    if (validation != nullptr) {
        metadata.validation_run = true;
        metadata.validation = *validation;
    }
    return metadata;
}

std::string edge_pdb_metadata_text(const EdgePdbMetadata& metadata) {
    std::string message = metadata.validation.message;
    std::replace(message.begin(), message.end(), '\r', ' ');
    std::replace(message.begin(), message.end(), '\n', ' ');

    std::ostringstream out;
    out << "fto_edge_pdb_metadata_version=1\n";
    out << "table_path=" << metadata.table_path << "\n";
    out << "format=" << pdb_format_name(metadata.format) << "\n";
    out << "entries=" << metadata.entries << "\n";
    out << "bytes=" << metadata.bytes << "\n";
    out << "visited=" << metadata.visited << "\n";
    out << "max_depth_completed=" << metadata.max_depth_completed << "\n";
    out << "engine=" << (metadata.used_gpu ? "cuda" : "cpu") << "\n";
    out << "layer_count=" << metadata.layers.size() << "\n";
    for (const EdgePdbLayerStats& layer : metadata.layers) {
        out << "layer depth=" << layer.depth
            << " expanded_frontier=" << layer.expanded_frontier
            << " new_states=" << layer.new_states
            << " visited=" << layer.visited
            << " elapsed_ms=" << layer.elapsed_ms
            << "\n";
    }
    if (metadata.cuda_device_recorded) {
        out << "cuda_device_id=" << metadata.cuda_device.device_id << "\n";
        out << "cuda_device_name=" << metadata.cuda_device.name << "\n";
        out << "cuda_compute_capability="
            << metadata.cuda_device.compute_capability_major << "."
            << metadata.cuda_device.compute_capability_minor << "\n";
        out << "cuda_global_mem_bytes=" << metadata.cuda_device.total_global_mem << "\n";
        out << "cuda_multiprocessors=" << metadata.cuda_device.multiprocessor_count << "\n";
        out << "cuda_warp_size=" << metadata.cuda_device.warp_size << "\n";
        out << "cuda_max_threads_per_block=" << metadata.cuda_device.max_threads_per_block << "\n";
        out << "cuda_clock_khz=" << metadata.cuda_device.clock_rate_khz << "\n";
        out << "cuda_memory_clock_khz=" << metadata.cuda_device.memory_clock_rate_khz << "\n";
        out << "cuda_memory_bus_width_bits=" << metadata.cuda_device.memory_bus_width_bits << "\n";
    }
    out << "checksum_fn=fnv1a64\n";
    out << "checksum64=" << edge_pdb_checksum64_hex(metadata.checksum64) << "\n";
    out << "validation_run=" << (metadata.validation_run ? "yes" : "no") << "\n";
    if (metadata.validation_run) {
        out << "validation_ok=" << (metadata.validation.ok ? "yes" : "no") << "\n";
        out << "validation_message=" << message << "\n";
        out << "validation_set_entries=" << metadata.validation.set_entries << "\n";
        out << "validation_checked_edges=" << metadata.validation.checked_edges << "\n";
    }
    return out.str();
}

void edge_pdb_save_metadata(const EdgePdbMetadata& metadata, const std::string& path) {
    std::ofstream out(path, std::ios::binary);
    if (!out) throw std::runtime_error("could not open PDB metadata for write: " + path);
    const std::string text = edge_pdb_metadata_text(metadata);
    out.write(text.data(), static_cast<std::streamsize>(text.size()));
}

void edge_pdb_save(const EdgePdb& pdb, const std::string& path) {
    std::ofstream out(path, std::ios::binary);
    if (!out) throw std::runtime_error("could not open PDB for write: " + path);
    const auto& bytes = pdb.bytes_view();
    out.write(reinterpret_cast<const char*>(bytes.data()), static_cast<std::streamsize>(bytes.size()));
}

EdgePdb edge_pdb_load(const std::string& path, PdbFormat format) {
    EdgePdb pdb(format);
    std::ifstream in(path, std::ios::binary);
    if (!in) throw std::runtime_error("could not open PDB for read: " + path);
    auto& bytes = pdb.bytes_view();
    in.read(reinterpret_cast<char*>(bytes.data()), static_cast<std::streamsize>(bytes.size()));
    if (in.gcount() != static_cast<std::streamsize>(bytes.size())) {
        throw std::runtime_error("PDB file has unexpected size: " + path);
    }
    return pdb;
}

EdgePdb edge_pdb_load_auto(const std::string& path) {
    const auto size = std::filesystem::file_size(path);
    const size_t nibble_bytes = static_cast<size_t>((kEvenEdgeCount + 1) / 2);
    const size_t byte_bytes = static_cast<size_t>(kEvenEdgeCount);
    if (size == nibble_bytes) {
        return edge_pdb_load(path, PdbFormat::Nibble4);
    }
    if (size == byte_bytes) {
        return edge_pdb_load(path, PdbFormat::Byte);
    }
    throw std::runtime_error("could not infer edge PDB format from file size: " + path);
}

} // namespace fto
