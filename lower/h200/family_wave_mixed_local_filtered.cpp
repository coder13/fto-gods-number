// Generate mixed certificates from two extensions of the same source scramble.
#define MIXED_SAMPLE_LIBRARY
#include "family_wave_mixed_sample.cpp"
int main(int argc,char**argv)try{
    using namespace slice;
    require(argc>=7);setup(argv[1],argv[2]);verifyMoveProjection();init();prepare();
    ifstream vf(argv[3]);require(bool(vf));vector<U> variants;set<U> unique;
    U v;while(vf>>v){require(v<128&&unique.insert(v).second);variants.push_back(v);}
    require(vf.eof()&&!variants.empty());
    Site units[T];units[0]=id;
    for(U i=0;i<T;i++)for(U j=0;j<4;j++)if(i<unit[j]){
        Site p=applyMove(a.moves[faces[j]],back[arc[0][j]]);
        U t=i+unit[j];units[t]=applyMove(units[i],p);
        units[t+unit[j]]=applyMove(units[t],p);
    }
    array<vector<U>,24> candidates;
    for(U c=0;c<C;c++)candidates[core[c][0]].push_back(c);
    vector<U> sites;
    for(U j=0;j<24;j++)if(!candidates[j].empty())sites.push_back(j);
    MixedTritNormalizer normalizer(units);
    // A source has distinct edge labels. Thus a same-source match
    // requires P^-1 Q on the edges to lie in the B edge subgroup.
    set<Row<12>> edgeActions;
    for(U t=0;t<T;t++){
        Row<12> e;for(U i=0;i<12;i++)e[i]=units[t][24+i];
        edgeActions.insert(e);
    }
    require(edgeActions.size()==T);
    for(U c=0;c<C;c++)for(U i=24;i<36;i++)require(core[c][i]==i);
    map<U,Site> suffix;
    constexpr U af[4]={0,1,2,5};
    for(U variant:variants){
        U first=variant<64?af[(variant/8)%4]+8*((variant/32)%2)
                            :faces[(variant/8)%4]+8*((variant/32)%2);
        U second=af[variant%4]+8*((variant/4)%2);
        suffix[variant]=applyMove(a.moves[first],a.moves[second]);
    }
    vector<pair<U,U>> candidatesPairs;set<U> active;
    for(U i=0;i<variants.size();i++)for(U j=0;j<i;j++){
        U v=variants[i],w=variants[j];
        Site relative=applyMove(inv(suffix[v]),suffix[w]);
        Row<12> e;copy_n(relative.begin()+24,12,e.begin());
        if(edgeActions.count(e)&&!equal(e.begin(),e.end(),id.begin()+24)){
            candidatesPairs.emplace_back(v,w);active.insert(v);active.insert(w);
        }
    }
    auto canonical=[&](Site start){
        U smallest=*min_element(sites.begin(),sites.end(),[&](U j,U k){return start[j]<start[k];});
        U best=candidates[smallest][0];
        auto corners=[&](U c){Row<24> v;for(U j=0;j<24;j++)v[j]=start[core[c][j]];return v;};
        auto key=corners(best);
        for(U j:sites)if(start[j]==start[smallest])for(U c:candidates[j]){
            auto k=corners(c);if(k<key||(k==key&&c<best)){key=k;best=c;}
        }
        Site state=applyMove(start,core[best]),align=core[best],raw=state;
        if(getenv("WAVE_MIXED_FAST_CANON")){
            U t=normalizer.choose(raw);
            state=applyMove(raw,units[t]);align=applyMove(core[best],units[t]);
        }else for(U t=1;t<T;t++){
            auto z=applyMove(raw,units[t]);
            if(z<state){state=z;align=applyMove(core[best],units[t]);}
        }
        require(applyMove(start,align)==state);
        return pair{state,align};
    };
    ofstream receipts(argv[4]),keys(argv[5]);require(bool(receipts)&&bool(keys));
    set<Site> emitted;L sources=0,entries=0,pairs=0;
    for(int arg=6;arg<argc;arg++){
        ifstream f(argv[arg],ios::binary);require(bool(f));L token;
        while(f.read((char*)&token,8)){
            U n=token>>60,frame=(token&((1ULL<<60)-1))>>(4*n);
            if(n!=13)continue;
            require(frame<12);sources++;
            Site x=a.goals[frame];
            for(int j=int(n)-1;j>=2;j--)x=applyMove(x,a.moves[(token>>(4*j))&15]);
            require(set< B >(x.begin()+24,x.begin()+36).size()==12);
            map<U,tuple<Site,Site,Site>> entriesByVariant;
            for(U variant:active){
                auto start=applyMove(x,suffix[variant]);
                auto [key,align]=canonical(start);
                entriesByVariant.emplace(variant,tuple{start,key,align});entries++;
            }
            for(auto [v,w]:candidatesPairs){
                auto [left,key,la]=entriesByVariant.at(v);
                auto [right,other,ra]=entriesByVariant.at(w);
                if(key!=other||left==right)continue;
                auto h=applyMove(la,inv(ra));
                require(applyMove(left,h)==right);
                if(equal(h.begin()+24,h.begin()+36,id.begin()+24)||!cornerSafeFast(h))continue;
                pairs++;
                if(!emitted.insert(key).second)continue;
                constexpr char hex[]="0123456789abcdef";
                receipts<<token<<" "<<v<<" "<<token<<" "<<w<<" ";
                for(B z:h)receipts<<hex[z>>4]<<hex[z&15];receipts<<"\n";
                for(B z:key)keys<<hex[z>>4]<<hex[z&15];keys<<"\n";
            }
        }
        require(f.eof());
    }
    require(bool(receipts)&&bool(keys));
    cout<<"sources "<<sources<<" entries "<<entries<<" mixed_pairs "<<pairs
        <<" unique_mixed "<<emitted.size()<<" compatible_variant_pairs "
        <<candidatesPairs.size()<<" active_variants "<<active.size()<<endl;
}catch(exception& e){cerr<<e.what()<<endl;return 1;}
