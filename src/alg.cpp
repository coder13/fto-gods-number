#include "fto/alg.h"

#include <algorithm>
#include <sstream>
#include <stdexcept>

namespace fto {

std::vector<Move> parse_alg(const std::string& alg) {
    std::vector<Move> moves;
    std::istringstream in(alg);
    std::string token;
    while (in >> token) {
        moves.push_back(parse_move_token(token));
    }
    return moves;
}

std::string format_alg(const std::vector<Move>& moves) {
    std::string out;
    for (size_t i = 0; i < moves.size(); ++i) {
        if (i != 0) out.push_back(' ');
        out += move_name(moves[i]);
    }
    return out;
}

std::vector<Move> invert_alg(const std::vector<Move>& moves) {
    std::vector<Move> out;
    out.reserve(moves.size());
    for (auto it = moves.rbegin(); it != moves.rend(); ++it) {
        out.push_back(invert_move(*it));
    }
    return out;
}

} // namespace fto
