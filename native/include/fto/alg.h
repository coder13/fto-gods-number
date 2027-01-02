#pragma once

#include <string>
#include <vector>

#include "fto/move.h"

namespace fto {

std::vector<Move> parse_alg(const std::string& alg);
std::string format_alg(const std::vector<Move>& moves);
std::vector<Move> invert_alg(const std::vector<Move>& moves);

} // namespace fto
