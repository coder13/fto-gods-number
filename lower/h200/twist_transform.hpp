#pragma once
// Direct ARM64 transform of packed centres. Output bits 2*(59-i)+{0,1}
// hold the palette index of site i. The input corner bits are ignored.
// gen.pos and gen.col are FULL native 60-byte maps, not 36-byte projections.
#include <arm_neon.h>
#include <cstdint>
#include <stdexcept>

namespace twist_fast {
inline int color(unsigned x) {
    constexpr int index[]={0,1,2,0,1,3,2,3};
    if(x<36 || x>43)throw std::runtime_error("centre label");
    return index[x-36];
}
inline int palette(unsigned i) {
    return (i<=44 || (i>=51 && i<=53)) ? 0 : 1;
}
struct Mapping {
    uint8_t from[24],relabel[2][4];
    template<class M,class P,class C>
    void build(const M& move,const P& pos,const C& col){
        constexpr int labels[2][4]={{36,37,38,41},{39,40,42,43}};
        for(int k=0;k<24;++k){
            int src=move[pos[59-k]];
            if(src<36 || src>59)throw std::runtime_error("centre site");
            from[k]=59-src;
            for(int j=0;j<4;++j){
                int v=color(col[labels[palette(src)][j]]);
                int group=palette(59-k);
                if(labels[group][v]!=col[labels[palette(src)][j]])
                    throw std::runtime_error("wrong destination palette");
                if(k!=0 && k!=6 && relabel[group][j]!=v)
                    throw std::runtime_error("mixed palettes");
                relabel[group][j]=v;
            }
        }
    }
    uint64_t scalar(uint64_t x)const{
        uint64_t y=0;
        for(int k=0;k<24;++k)
            y|=uint64_t(relabel[palette(59-k)][(x>>(2*from[k]))&3])<<(2*k);
        return y;
    }
};
struct Shuffle {
    uint8x16_t lo,hi;
    int8x16_t shiftLo,shiftHi;
    uint8x16_t colors;
    void build(const Mapping& m){
        uint8_t p[32]{},c[16]{};
        int8_t shift[32]{};
        for(int k=0;k<24;++k){
            p[k]=m.from[k]/4;
            shift[k]=-2*(m.from[k]%4);
        }
        for(int j=0;j<8;++j)c[j]=m.relabel[j/4][j%4];
        lo=vld1q_u8(p);hi=vld1q_u8(p+16);
        shiftLo=vld1q_s8(shift);shiftHi=vld1q_s8(shift+16);
        colors=vld1q_u8(c);
    }
    uint64_t operator()(uint64_t x)const {
        auto src=vreinterpretq_u8_u64(vdupq_n_u64(x));
        // In reverse site order, B occupies lanes 0..5 and 9..14.
        constexpr uint8x16_t paletteBit={4,4,4,4,4,4,0,0,0,4,4,4,4,4,4,0};
        auto unpack=[&](uint8x16_t ix,int8x16_t shift){
            return vandq_u8(vshlq_u8(vqtbl1q_u8(src,ix),shift),vdupq_n_u8(3));
        };
        auto a=vqtbl1q_u8(colors,vorrq_u8(paletteBit,unpack(lo,shiftLo)));
        auto b=vqtbl1q_u8(colors,unpack(hi,shiftHi));
        const auto weights=vreinterpretq_u8_u32(vdupq_n_u32(0x40100401));
        auto pairs=vpaddq_u8(vmulq_u8(a,weights),vmulq_u8(b,weights));
        auto bytes=vpadd_u8(vget_low_u8(pairs),vget_high_u8(pairs));
        return vget_lane_u64(vreinterpret_u64_u8(bytes),0)&0xffffffffffffULL;
    }
};
}
