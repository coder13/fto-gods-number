#pragma once
// Compact a C3 family of center relabelings into one exact 48-bit key.
// Input and output sites use the packing order of twist_packed.cpp.
// Initialize with palette digit permutations of the generator in the
// lookup frame. If the final transport recolors labels, conjugate first.
// Keep the two tag bits in the left hash payload, not the hash address.
#include <array>
#include <cstdint>
#include <stdexcept>
namespace six_mixed {
struct Cycle {
    using W=uint64_t;
    using Perm=std::array<unsigned,4>;
    static constexpr W mask=(W(1)<<48)-1,low=mask/3;
    W change=0,reverse=0,offset=0,fixed=0;
    Cycle(const Perm& a,const Perm& b){
        for(int k=0;k<24;k++){
            const Perm& p=(k<6||(k>=9&&k<15))?b:a;
            if(p==Perm{0,1,2,3})continue;
            unsigned f=4;
            for(unsigned j=0;j<4;j++){
                if(p[j]>=4||p.at(p.at(p[j]))!=j)throw std::runtime_error("expected cycle");
                if(p[j]==j)f=j;
            }
            if(f==4)throw std::runtime_error("missing fixed label");
            change|=W(3)<<(2*k);
            reverse|=W((p[1]^p[0])==3?3:0)<<(2*k);
            offset|=W(p[0])<<(2*k);
            fixed|=W(f)<<(2*k);
        }
        if(!change)throw std::runtime_error("expected a nonidentity generator");
    }
    inline W apply(W x)const{
        W a=x&low,b=(x>>1)&low;
        W r=(b|((a^b)<<1))^(x&reverse)^offset;
        return ((x&mask)&~change)|(r&change);
    }
    inline W key(W x)const{
        x&=mask;
        W y=apply(x),z=x^((y^fixed)&change);
        W r=y<x?y:x;
        return z<r?(z|(W(2)<<62)):(r|(W(y<x)<<62));
    }
    // If y is generator^j x, recover j from tags of the canonical images.
    static unsigned exponent(W left,W right){
        return ((left>>62)+3-(right>>62))%3;
    }
};
}
