#include "fto/pdb.h"

#include <algorithm>
#include <fstream>
#include <filesystem>
#include <iomanip>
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

EdgePdbStats edge_pdb_generate(EdgePdb& pdb, int max_depth) {
    if (pdb.format() == PdbFormat::Nibble4 && (max_depth < 0 || max_depth > 15)) {
        throw std::runtime_error("4-bit edge PDBs can only store exact distances through depth 15");
    }

    pdb.fill_unset();
    EdgePdbStats stats;

    std::vector<uint32_t> frontier;
    frontier.reserve(1024);
    const uint64_t solved_rank = rank_edges_even_12(FtoState::solved().edge_perm);
    pdb.set(solved_rank, 0);
    frontier.push_back(static_cast<uint32_t>(solved_rank));
    stats.visited = 1;

    for (int depth = 0; !frontier.empty(); ++depth) {
        if (max_depth >= 0 && depth >= max_depth) {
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
        frontier.swap(next);
        stats.max_depth_completed = depth + 1;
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

std::string edge_pdb_checksum64_hex(uint64_t checksum) {
    std::ostringstream out;
    out << "0x" << std::hex << std::setw(16) << std::setfill('0') << checksum;
    return out.str();
}

std::string edge_pdb_default_metadata_path(const std::string& pdb_path) {
    return pdb_path + ".meta.txt";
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
