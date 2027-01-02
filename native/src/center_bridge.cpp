#include "fto/center_bridge.h"

#include <algorithm>
#include <array>
#include <chrono>
#include <filesystem>
#include <fstream>
#include <iomanip>
#include <sstream>
#include <stdexcept>

namespace fto {

namespace {

constexpr uint64_t kFnvOffset = 1469598103934665603ull;
constexpr uint64_t kFnvPrime = 1099511628211ull;

std::string hex64(uint64_t value) {
    std::ostringstream out;
    out << "0x" << std::hex << std::setfill('0') << std::setw(16) << value;
    return out.str();
}

void validate_spec_or_throw(const CenterBridgeSpec& spec) {
    if (!center_bridge_spec_valid(spec)) {
        throw std::runtime_error("center bridge spec must use different orbits 0/1 and mask color 0..3");
    }
}

std::array<std::array<std::array<uint8_t, 12>, kNumMoves>, 2> center_orbit_move_tables() {
    std::array<std::array<std::array<uint8_t, 12>, kNumMoves>, 2> move_dst{};
    const auto& orbits = center_orbits();
    const MoveTables& tables = move_tables();

    for (int orbit = 0; orbit < 2; ++orbit) {
        std::array<int, kNumCenters> slot_to_local{};
        slot_to_local.fill(-1);
        for (int local = 0; local < 12; ++local) {
            slot_to_local[orbits[orbit].slots[local]] = local;
        }

        for (int mi = 0; mi < kNumMoves; ++mi) {
            for (int src = 0; src < 12; ++src) {
                const int global_src = orbits[orbit].slots[src];
                const int global_dst = tables.center_dst[mi][global_src];
                const int local_dst = slot_to_local[global_dst];
                if (local_dst < 0) throw std::runtime_error("center move leaves orbit");
                move_dst[orbit][mi][src] = static_cast<uint8_t>(local_dst);
            }
        }
    }

    return move_dst;
}

std::array<uint8_t, 12> move_center_orbit(
    const std::array<uint8_t, 12>& state,
    const std::array<uint8_t, 12>& move_dst) {
    std::array<uint8_t, 12> child{};
    for (int src = 0; src < 12; ++src) {
        child[move_dst[src]] = state[src];
    }
    return child;
}

uint16_t move_mask(uint16_t mask, const std::array<uint8_t, 12>& move_dst) {
    uint16_t child = 0;
    for (int src = 0; src < 12; ++src) {
        if ((mask & (uint16_t{1} << src)) != 0) {
            child |= static_cast<uint16_t>(uint16_t{1} << move_dst[src]);
        }
    }
    return child;
}

uint64_t rank_bridge_parts(uint32_t full_rank, uint32_t mask_rank) {
    return static_cast<uint64_t>(full_rank) * kCenterMask3Count + mask_rank;
}

struct CenterBridgeRankMoveTables {
    std::array<std::array<std::vector<uint32_t>, kNumMoves>, 2> full_rank_dst;
    std::array<std::array<std::array<uint16_t, kCenterMask3Count>, kNumMoves>, 2> mask_rank_dst;
};

const CenterBridgeRankMoveTables& center_bridge_rank_move_tables() {
    static const CenterBridgeRankMoveTables tables = [] {
        CenterBridgeRankMoveTables out;
        const auto move_dst = center_orbit_move_tables();

        for (int orbit = 0; orbit < 2; ++orbit) {
            for (int mi = 0; mi < kNumMoves; ++mi) {
                auto& full_dst = out.full_rank_dst[orbit][mi];
                full_dst.resize(kRegularCenterOrbitCount);
                for (uint32_t rank = 0; rank < kRegularCenterOrbitCount; ++rank) {
                    const auto state = unrank_regular_centers_orbit(rank);
                    const auto child = move_center_orbit(state, move_dst[orbit][mi]);
                    full_dst[rank] = rank_regular_centers_orbit(child);
                }

                for (uint32_t rank = 0; rank < kCenterMask3Count; ++rank) {
                    const uint16_t mask = unrank_center_mask3(rank);
                    out.mask_rank_dst[orbit][mi][rank] =
                        static_cast<uint16_t>(rank_center_mask3(move_mask(mask, move_dst[orbit][mi])));
                }
            }
        }

        return out;
    }();
    return tables;
}

uint16_t tracked_mask_from_state(const FtoState& state, const CenterBridgeSpec& spec) {
    const auto& orbits = center_orbits();
    std::array<uint8_t, 12> colors{};
    for (int local = 0; local < 12; ++local) {
        colors[local] = state.center_color[orbits[spec.mask_orbit].slots[local]];
    }
    std::array<uint8_t, 12> sorted = colors;
    std::sort(sorted.begin(), sorted.end());
    std::array<uint8_t, 4> labels{};
    int label_count = 0;
    for (uint8_t color : sorted) {
        if (label_count == 0 || labels[label_count - 1] != color) {
            if (label_count >= 4) throw std::runtime_error("center bridge mask orbit has too many colors");
            labels[label_count++] = color;
        }
    }
    if (label_count != 4) throw std::runtime_error("center bridge mask orbit must contain four colors");

    const uint8_t tracked_color = labels[spec.mask_color];
    uint16_t mask = 0;
    for (int local = 0; local < 12; ++local) {
        if (colors[local] == tracked_color) {
            mask |= static_cast<uint16_t>(uint16_t{1} << local);
        }
    }
    return mask;
}

CenterBridgeSpec parse_metadata_spec(const std::filesystem::path& meta_path) {
    std::ifstream in(meta_path, std::ios::binary);
    if (!in) throw std::runtime_error("could not read center bridge metadata: " + meta_path.string());

    CenterBridgeSpec spec;
    bool have_full = false;
    bool have_mask = false;
    bool have_color = false;
    std::string line;
    while (std::getline(in, line)) {
        const auto eq = line.find('=');
        if (eq == std::string::npos) continue;
        const std::string key = line.substr(0, eq);
        const std::string value = line.substr(eq + 1);
        if (key == "full_orbit") {
            spec.full_orbit = std::stoi(value);
            have_full = true;
        } else if (key == "mask_orbit") {
            spec.mask_orbit = std::stoi(value);
            have_mask = true;
        } else if (key == "mask_color") {
            spec.mask_color = std::stoi(value);
            have_color = true;
        }
    }
    if (!have_full || !have_mask || !have_color) {
        throw std::runtime_error("center bridge metadata is missing projection spec");
    }
    validate_spec_or_throw(spec);
    return spec;
}

} // namespace

CenterBridgePdb::CenterBridgePdb(CenterBridgeSpec spec) : spec_(spec) {
    validate_spec_or_throw(spec_);
    table_.assign(static_cast<size_t>(kCenterBridgePdbStates), uint8_t{0xFF});
}

uint8_t CenterBridgePdb::get(uint64_t rank) const {
    if (rank >= kCenterBridgePdbStates) throw std::out_of_range("center bridge rank out of range");
    return table_[static_cast<size_t>(rank)];
}

bool CenterBridgePdb::is_set(uint64_t rank) const {
    return rank < kCenterBridgePdbStates && table_[static_cast<size_t>(rank)] != 0xFF;
}

void CenterBridgePdb::set(uint64_t rank, uint8_t distance) {
    if (rank >= kCenterBridgePdbStates) throw std::out_of_range("center bridge rank out of range");
    table_[static_cast<size_t>(rank)] = distance;
}

void CenterBridgePdb::fill_unset() {
    std::fill(table_.begin(), table_.end(), uint8_t{0xFF});
}

bool center_bridge_spec_valid(const CenterBridgeSpec& spec) {
    return spec.full_orbit >= 0 && spec.full_orbit < 2 &&
           spec.mask_orbit >= 0 && spec.mask_orbit < 2 &&
           spec.full_orbit != spec.mask_orbit &&
           spec.mask_color >= 0 && spec.mask_color < 4;
}

uint64_t rank_center_bridge_projection(const FtoState& state, const CenterBridgeSpec& spec) {
    validate_spec_or_throw(spec);
    const auto center_ranks = rank_regular_centers(state);
    const uint16_t mask = tracked_mask_from_state(state, spec);
    return rank_bridge_parts(center_ranks[spec.full_orbit], rank_center_mask3(mask));
}

int center_bridge_pdb_distance(const FtoState& state, const CenterBridgePdb& pdb) {
    const uint64_t rank = rank_center_bridge_projection(state, pdb.spec());
    if (!pdb.is_set(rank)) return -1;
    return static_cast<int>(pdb.get(rank));
}

uint64_t center_bridge_moved_rank(const CenterBridgeSpec& spec, uint64_t rank, Move move) {
    validate_spec_or_throw(spec);
    if (rank >= kCenterBridgePdbStates) {
        throw std::out_of_range("center bridge rank out of range");
    }
    const auto& move_tables = center_bridge_rank_move_tables();
    const int mi = move_index(move);
    const uint32_t full_rank = static_cast<uint32_t>(rank / kCenterMask3Count);
    const uint32_t mask_rank = static_cast<uint32_t>(rank % kCenterMask3Count);
    return rank_bridge_parts(
        move_tables.full_rank_dst[spec.full_orbit][mi][full_rank],
        move_tables.mask_rank_dst[spec.mask_orbit][mi][mask_rank]);
}

std::vector<Move> shortest_center_bridge_scramble_from_pdb(const CenterBridgePdb& pdb, uint64_t rank) {
    if (!pdb.is_set(rank)) {
        throw std::runtime_error("cannot reconstruct an unset center bridge PDB rank");
    }

    std::vector<Move> solution;
    uint64_t current = rank;
    uint8_t distance = pdb.get(current);
    while (distance > 0) {
        bool found_parent = false;
        for (int mi = 0; mi < kNumMoves; ++mi) {
            const Move move = static_cast<Move>(mi);
            const uint64_t child = center_bridge_moved_rank(pdb.spec(), current, move);
            if (pdb.is_set(child) && pdb.get(child) + 1 == distance) {
                solution.push_back(move);
                current = child;
                distance = pdb.get(child);
                found_parent = true;
                break;
            }
        }
        if (!found_parent) {
            throw std::runtime_error("center bridge PDB path reconstruction failed");
        }
    }

    std::vector<Move> scramble;
    scramble.reserve(solution.size());
    for (auto it = solution.rbegin(); it != solution.rend(); ++it) {
        scramble.push_back(invert_move(*it));
    }
    return scramble;
}

CenterBridgeStats center_bridge_pdb_generate(
    CenterBridgePdb& pdb,
    int max_depth,
    const CenterBridgeProgressCallback& progress) {
    validate_spec_or_throw(pdb.spec());
    pdb.fill_unset();

    const auto& move_tables = center_bridge_rank_move_tables();
    const FtoState solved = FtoState::solved();
    const uint64_t solved_rank = rank_center_bridge_projection(solved, pdb.spec());

    std::vector<uint32_t> frontier;
    std::vector<uint32_t> next;
    frontier.push_back(static_cast<uint32_t>(solved_rank));
    pdb.set(solved_rank, 0);

    CenterBridgeStats stats;
    stats.visited = 1;
    stats.max_depth_completed = 0;

    for (int depth = 0; !frontier.empty(); ++depth) {
        if (max_depth >= 0 && depth >= max_depth) break;

        const auto start = std::chrono::steady_clock::now();
        next.clear();
        for (uint32_t rank : frontier) {
            const uint32_t full_rank = rank / kCenterMask3Count;
            const uint32_t mask_rank = rank % kCenterMask3Count;

            for (int mi = 0; mi < kNumMoves; ++mi) {
                const uint64_t child_rank = rank_bridge_parts(
                    move_tables.full_rank_dst[pdb.spec().full_orbit][mi][full_rank],
                    move_tables.mask_rank_dst[pdb.spec().mask_orbit][mi][mask_rank]);
                if (!pdb.is_set(child_rank)) {
                    pdb.set(child_rank, static_cast<uint8_t>(depth + 1));
                    next.push_back(static_cast<uint32_t>(child_rank));
                    ++stats.visited;
                }
            }
        }

        const auto end = std::chrono::steady_clock::now();
        CenterBridgeLayerStats layer;
        layer.depth = depth + 1;
        layer.expanded_frontier = frontier.size();
        layer.new_states = next.size();
        layer.visited = stats.visited;
        layer.elapsed_ms = static_cast<uint64_t>(
            std::chrono::duration_cast<std::chrono::milliseconds>(end - start).count());
        stats.layers.push_back(layer);
        stats.max_depth_completed = layer.depth;
        if (progress) progress(layer);
        frontier.swap(next);
    }

    return stats;
}

CenterBridgeValidation center_bridge_pdb_validate(const CenterBridgePdb& pdb, int generated_depth) {
    CenterBridgeValidation validation;
    const auto& move_tables = center_bridge_rank_move_tables();
    const uint64_t solved_rank = rank_center_bridge_projection(FtoState::solved(), pdb.spec());
    if (!pdb.is_set(solved_rank) || pdb.get(solved_rank) != 0) {
        validation.ok = false;
        validation.message = "solved center bridge state is missing or not depth 0";
        return validation;
    }

    for (uint64_t rank = 0; rank < kCenterBridgePdbStates; ++rank) {
        if (!pdb.is_set(rank)) continue;
        ++validation.set_entries;
        const uint8_t distance = pdb.get(rank);
        const uint32_t full_rank = static_cast<uint32_t>(rank / kCenterMask3Count);
        const uint32_t mask_rank = static_cast<uint32_t>(rank % kCenterMask3Count);

        bool has_parent = distance == 0;
        for (int mi = 0; mi < kNumMoves; ++mi) {
            const uint64_t child_rank = rank_bridge_parts(
                move_tables.full_rank_dst[pdb.spec().full_orbit][mi][full_rank],
                move_tables.mask_rank_dst[pdb.spec().mask_orbit][mi][mask_rank]);
            ++validation.checked_edges;
            if (!pdb.is_set(child_rank)) {
                if (generated_depth < 0 || distance < generated_depth) {
                    validation.ok = false;
                    validation.message = "center bridge PDB has missing interior neighbor";
                    return validation;
                }
                continue;
            }
            const uint8_t child_distance = pdb.get(child_rank);
            if (child_distance > distance + 1 || distance > child_distance + 1) {
                validation.ok = false;
                validation.message = "center bridge PDB neighbor distances differ by more than one";
                return validation;
            }
            if (distance > 0 && child_distance + 1 == distance) {
                has_parent = true;
            }
        }
        if (!has_parent) {
            validation.ok = false;
            validation.message = "center bridge PDB state has no predecessor";
            return validation;
        }
    }

    validation.message = "ok";
    return validation;
}

uint64_t center_bridge_pdb_checksum64(const CenterBridgePdb& pdb) {
    uint64_t hash = kFnvOffset;
    for (uint8_t byte : pdb.bytes_view()) {
        hash ^= byte;
        hash *= kFnvPrime;
    }
    return hash;
}

std::string center_bridge_pdb_checksum64_hex(uint64_t checksum) {
    return hex64(checksum);
}

std::string center_bridge_pdb_default_metadata_path(const std::string& pdb_path) {
    return pdb_path + ".meta.txt";
}

CenterBridgeMetadata center_bridge_pdb_make_metadata(
    const CenterBridgePdb& pdb,
    const std::string& table_path,
    const CenterBridgeStats& stats,
    const CenterBridgeValidation* validation,
    const std::string& command) {
    CenterBridgeMetadata metadata;
    metadata.table_path = table_path;
    metadata.command = command;
    metadata.spec = pdb.spec();
    metadata.entries = kCenterBridgePdbStates;
    metadata.visited = stats.visited;
    metadata.bytes = pdb.bytes();
    metadata.max_depth_completed = stats.max_depth_completed;
    metadata.used_gpu = stats.used_gpu;
    metadata.layers = stats.layers;
    metadata.checksum64 = center_bridge_pdb_checksum64(pdb);
    if (validation != nullptr) {
        metadata.validation_run = true;
        metadata.validation = *validation;
    }
    return metadata;
}

std::string center_bridge_pdb_metadata_text(const CenterBridgeMetadata& metadata) {
    std::ostringstream out;
    out << "fto_center_bridge_pdb_metadata_version=1\n"
        << "table_path=" << metadata.table_path << "\n"
        << "format=byte\n"
        << "artifact_kind=center_bridge_pdb\n";
    if (!metadata.command.empty()) {
        out << "command=" << metadata.command << "\n";
    }
    out
        << "entries=" << metadata.entries << "\n"
        << "bytes=" << metadata.bytes << "\n"
        << "engine=" << (metadata.used_gpu ? "cuda" : "cpu") << "\n"
        << "full_orbit=" << metadata.spec.full_orbit << "\n"
        << "mask_orbit=" << metadata.spec.mask_orbit << "\n"
        << "mask_color=" << metadata.spec.mask_color << "\n"
        << "visited=" << metadata.visited << "\n"
        << "max_depth_completed=" << metadata.max_depth_completed << "\n"
        << "layer_count=" << metadata.layers.size() << "\n";
    for (const auto& layer : metadata.layers) {
        out << "layer depth=" << layer.depth
            << " expanded_frontier=" << layer.expanded_frontier
            << " new_states=" << layer.new_states
            << " visited=" << layer.visited
            << " elapsed_ms=" << layer.elapsed_ms << "\n";
    }
    out << "checksum_fn=fnv1a64\n"
        << "checksum64=" << center_bridge_pdb_checksum64_hex(metadata.checksum64) << "\n"
        << "validation_run=" << (metadata.validation_run ? "yes" : "no") << "\n";
    if (metadata.validation_run) {
        out << "validation_ok=" << (metadata.validation.ok ? "yes" : "no") << "\n"
            << "validation_set_entries=" << metadata.validation.set_entries << "\n"
            << "validation_checked_edges=" << metadata.validation.checked_edges << "\n"
            << "validation_message=" << metadata.validation.message << "\n";
    }
    return out.str();
}

void center_bridge_pdb_save_metadata(const CenterBridgeMetadata& metadata, const std::string& path) {
    const std::filesystem::path out_path(path);
    if (out_path.has_parent_path()) {
        std::filesystem::create_directories(out_path.parent_path());
    }
    std::ofstream out(path, std::ios::binary);
    if (!out) throw std::runtime_error("could not write center bridge metadata: " + path);
    const std::string text = center_bridge_pdb_metadata_text(metadata);
    out.write(text.data(), static_cast<std::streamsize>(text.size()));
}

void center_bridge_pdb_save(const CenterBridgePdb& pdb, const std::string& path) {
    const std::filesystem::path out_path(path);
    if (out_path.has_parent_path()) {
        std::filesystem::create_directories(out_path.parent_path());
    }
    std::ofstream out(path, std::ios::binary);
    if (!out) throw std::runtime_error("could not write center bridge PDB: " + path);
    const auto& bytes = pdb.bytes_view();
    out.write(reinterpret_cast<const char*>(bytes.data()), static_cast<std::streamsize>(bytes.size()));
}

CenterBridgePdb center_bridge_pdb_load(const std::string& path, CenterBridgeSpec spec) {
    CenterBridgePdb pdb(spec);
    std::ifstream in(path, std::ios::binary);
    if (!in) throw std::runtime_error("could not read center bridge PDB: " + path);
    auto& bytes = pdb.bytes_view();
    in.read(reinterpret_cast<char*>(bytes.data()), static_cast<std::streamsize>(bytes.size()));
    if (in.gcount() != static_cast<std::streamsize>(bytes.size())) {
        throw std::runtime_error("center bridge PDB has unexpected size: " + path);
    }
    if (in.peek() != std::char_traits<char>::eof()) {
        throw std::runtime_error("center bridge PDB has trailing bytes: " + path);
    }
    return pdb;
}

CenterBridgePdb center_bridge_pdb_load_auto(const std::string& path) {
    const std::filesystem::path meta_path(center_bridge_pdb_default_metadata_path(path));
    const CenterBridgeSpec spec = parse_metadata_spec(meta_path);
    return center_bridge_pdb_load(path, spec);
}

} // namespace fto
