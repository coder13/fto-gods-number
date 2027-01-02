#pragma once
// Reuse the exact jump decoder of the original depth-16 search. Keep the
// short jumps in cpu.jumps, so the long arrays start at END in the host copy.
namespace extra {
struct Jump {
    U len, q;
    W word;
};
constexpr U WORDS = END - 2 * 4708368;
#ifndef ORBIT_LEN
#define ORBIT_LEN 9
#endif
constexpr U limit = ORBIT_LEN;
#define HD inline
#define OK(x) check(x)
#include "orbit_returns.cuh"
#undef OK
#undef HD
#undef ORBIT_LEN
static_assert(CODE == END);
} // namespace extra
