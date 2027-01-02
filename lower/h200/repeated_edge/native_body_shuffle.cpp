// CPython integer-seeded MT19937 and shuffle, for deterministic body fixtures.
// Supported seeds are nonnegative 32-bit integers. Output is sorted lexically.
#include <algorithm>
#include <array>
#include <cstdint>
#include <cstring>
#include <set>

struct PythonMT {
    uint32_t s[624]; unsigned at=624;
    explicit PythonMT(uint32_t seed) {
        s[0]=19650218U;
        for(unsigned i=1;i<624;i++)
            s[i]=1812433253U*(s[i-1]^(s[i-1]>>30))+i;
        unsigned i=1;
        for(unsigned k=0;k<624;k++) {
            s[i]=(s[i]^((s[i-1]^(s[i-1]>>30))*1664525U))+seed;
            if(++i>=624){s[0]=s[623];i=1;}
        }
        for(unsigned k=0;k<623;k++) {
            s[i]=(s[i]^((s[i-1]^(s[i-1]>>30))*1566083941U))-i;
            if(++i>=624){s[0]=s[623];i=1;}
        }
        s[0]=0x80000000U;
    }
    uint32_t next() {
        if(at==624) {
            for(unsigned i=0;i<624;i++) {
                uint32_t y=(s[i]&0x80000000U)|(s[(i+1)%624]&0x7fffffffU);
                s[i]=s[(i+397)%624]^(y>>1)^((y&1)?0x9908b0dfU:0U);
            }
            at=0;
        }
        uint32_t y=s[at++];
        y^=y>>11;y^=(y<<7)&0x9d2c5680U;y^=(y<<15)&0xefc60000U;y^=y>>18;
        return y;
    }
    unsigned below(unsigned n) {
        unsigned bits=0;for(unsigned v=n;v;v>>=1)bits++;
        unsigned x;do{x=next()>>(32-bits);}while(x>=n);return x;
    }
};
using Body=std::array<uint8_t,36>;
extern "C" int fto_body_shuffle(const uint8_t* base,uint32_t seed,uint8_t* out) {
    if(!base||!out)return 1;
    constexpr unsigned faces[2][4]={{0,1,2,5},{3,4,6,7}};
    PythonMT rng(seed);std::set<Body> found;
    // Bound attempts so malformed input cannot hang on an insufficient orbit.
    for(unsigned attempt=0;found.size()<4096&&attempt<1000000;attempt++) {
        Body b;std::memcpy(b.data(),base,36);
        for(auto& group:faces) {
            unsigned sites[12];unsigned n=0;
            for(unsigned f:group)for(unsigned j=0;j<3;j++)sites[n++]=12+3*f+j;
            for(unsigned i=11;i>0;i--)std::swap(b[sites[i]],b[sites[rng.below(i+1)]]);
        }
        found.insert(b);
    }
    if(found.size()!=4096)return 2;
    for(auto& b:found){std::memcpy(out,b.data(),36);out+=36;}
    return 0;
}
