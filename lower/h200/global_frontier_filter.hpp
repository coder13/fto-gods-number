#pragma once
#include "global_frontier.hpp"

namespace frontier {
// Rank codes y=floor(v/64). Encode each quotient as a run of ones
// followed by a zero, with the R low bits stored in quotient order.
// Directory slots point at groups of 64 quotients, in bits. The next
// slot determines the number of entries, so no separate sizes are needed.
template<U R> struct Filter:Layout<R>{
    static constexpr U groups=Layout<R>::groups, mask=(1u<<R)-1;
    static_assert(R>0 && R<16);
    static_assert(L(groups)*64+L((range+63)/64)*(1+R)<UINT32_MAX);
    vector<U> start;
    vector<L> bits;
    void write(U p,L v){
        U i=p/64,b=p%64;
        bits[i]|=v<<b;
        if(b)bits[i+1]|=v>>(64-b);
    }
    L load(U p)const{
        U i=p/64,b=p%64;
        return (bits[i]>>b)|(b?bits[i+1]<<(64-b):0);
    }
    U entries(U g)const{return (start[g+1]-start[g]-64)/(R+1);}
    // codes must be distinct, as returned by Seen.
    explicit Filter(const vector<U>& codes){
        vector<U> cursor(64*groups);
        for(U y:codes){
            check(y<=(range-1)/64,"code range");
            cursor[y>>R]++;
        }
        start.resize(groups+1);
        for(U g=0;g<groups;g++){
            U n=0;
            for(U j=0;j<64;j++){
                U& item=cursor[g*64+j];U k=item;item=n;n+=k;
            }
            start[g+1]=start[g]+64+n*(1+R);
        }
        bits.resize(1+(start.back()+63)/64);
        check(8+4*start.size()+8*bits.size()==Layout<R>::bytes(codes.size()),"encoded size");
        for(U y:codes){
            U q=y>>R,g=q/64,p=start[g],i=cursor[q]++;
            write(p+(q%64)+i,1);
            write(p+64+entries(g)+R*i,y&mask);
        }
    }
    // Zero-based position of the k-th zero from p. The requested
    // delimiter always exists before the packed remainders.
    U delimiter(U p,U k)const{
        U skip=0;
        for(;;){
            L z=~load(p+skip);
            U n=__builtin_popcountll(z);
            if(k<n){
                while(k){z&=z-1;k--;}
                return skip+__builtin_ctzll(z);
            }
            skip+=64;k-=n;
        }
    }
    bool has(U v)const{
        U y=v>>6,q=y>>R,j=q%64,g=q/64,p=start[g];
        U first=j?delimiter(p,j-1)-(j-1):0;
        U rem=p+64+entries(g);
        for(U i=first;load(p+j+i)&1;i++)
            if((load(rem+R*i)&mask)==(y&mask))return true;
        return false;
    }
};
}
