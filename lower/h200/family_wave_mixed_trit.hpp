// Normalize the four independent B edge trits before reading centre sites.
struct MixedTritNormalizer {
    const Site* units;
    array<U,4> edge{};
    explicit MixedTritNormalizer(const Site* u):units(u){
        bool used[12]{};
        for(U j=0;j<4;j++){
            U t=slice::unit[j],n=0,first=12;
            for(U i=0;i<12;i++)if(units[t][24+i]!=24+i){
                require(!used[i]);used[i]=true;n++;first=min(first,i);
            }
            require(n==3);edge[j]=24+first;
            require(applyMove(units[t],units[t])==units[2*t]);
            require(applyMove(units[2*t],units[t])==slice::id);
        }
        for(U t=0;t<slice::T;t++){
            for(U i=0;i<24;i++)require(units[t][i]==i);
            Site p=slice::id;
            for(U j=0;j<4;j++)for(U k=0;k<(t/slice::unit[j])%3;k++)
                p=applyMove(p,units[slice::unit[j]]);
            for(U i=24;i<36;i++)require(p[i]==units[t][i]);
        }
    }
    U choose(const Site& x)const{
        U result=0;
        for(U j=0;j<4;j++){
            U t=slice::unit[j],i=edge[j],best=0;
            for(U k=1;k<3;k++)if(x[units[k*t][i]]<x[units[best*t][i]])best=k;
            result+=best*t;
        }
        return result;
    }
};
