// Device input uses only fixed-width integers. A separate g++ process
// prepares these tables from the same two models as the CPU control.
#pragma once
#include <cstdint>
namespace wavegpu {
using Word=unsigned long long;
using UInt=unsigned;
using Byte=unsigned char;
constexpr UInt NC=11520,scale=81,lim=1<<20;
struct SourceRow {Word v,token;};
struct Span {UInt start,n;};
struct Condition {Byte n,eq[32];};
struct RuleRef {UInt a,b;};
struct Tables {
    Word map[8][NC],bmap[8],symA[8],symB[8],ap[NC];
    UInt next[8][NC],face[8],arc[NC][8],unit[4],inv[NC],tail[32];
    Byte cost[NC*scale],diff[81][81],flags[8][1024];
    UInt off[NC+1],keep[109125];
    unsigned short prod[NC][NC];
    UInt canon[8][lim];
    Span range[lim];
    RuleRef rule[651237];
    Condition cond[993340];
};
struct Hit{Word token;UInt lane,rule;};
struct Counts{Word blocks,complete,gaps,digest,newBlocks,repaired,checksum;};
}
