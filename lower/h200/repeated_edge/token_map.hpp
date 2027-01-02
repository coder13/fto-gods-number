#pragma once
// Compose the suffix's relabelling once per part. A byte table maps two
// moves at a time; the original Part::token remains the reference.
struct TokenMap {
    array<array<unsigned short,256>,4> bytes;
    array<B,12> frames;
    L suffix;
    U n;
    explicit TokenMap(const Part& t):n(t.n){
        check(n<=5,"suffix size");
        L zero=t.token(Lift{0,0,{}});
        suffix=zero&((L(1)<<(4*n))-1);
        array<B,16> movesMap;
        iota(movesMap.begin(),movesMap.end(),0);
        for(U i=0;i<n;i++)
            for(auto& m:movesMap)m=renameMove[t.t[i].g][m];
        for(U b=0;b<4;b++)for(U v=0;v<256;v++)
            bytes[b][v]=movesMap[v&15]|(movesMap[v>>4]<<4);
        for(U f=0;f<12;f++){
            L z=t.token(Lift{0,L(f),{}});
            check((z&((L(1)<<(4*n))-1))==suffix,"frame dependent suffix");
            frames[f]=(z>>(4*n))&15;
        }
    }
    L encode(const Lift& x)const{return encode(x.word);}
    L encode(L word)const{
        U d=word>>60;check(d<=8&&d+n<=15,"depth");
        L mask=(L(1)<<(4*d))-1, w=word&mask;
        L z=L(bytes[0][w&255]) | L(bytes[1][(w>>8)&255])<<8 |
            L(bytes[2][(w>>16)&255])<<16 | L(bytes[3][(w>>24)&255])<<24;
        U f=(word>>(4*d))&15;check(f<12,"frame");
        return ((z&mask)<<(4*n))|suffix|(L(frames[f])<<(4*(d+n)))|(L(d+n)<<60);
    }
};
