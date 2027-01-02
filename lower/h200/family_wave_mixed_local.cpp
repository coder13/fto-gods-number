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
    auto canonical=[&](Site start){
        U smallest=*min_element(sites.begin(),sites.end(),[&](U j,U k){return start[j]<start[k];});
        U best=candidates[smallest][0];
        auto corners=[&](U c){Row<24> v;for(U j=0;j<24;j++)v[j]=start[core[c][j]];return v;};
        auto key=corners(best);
        for(U j:sites)if(start[j]==start[smallest])for(U c:candidates[j]){
            auto k=corners(c);if(k<key||(k==key&&c<best)){key=k;best=c;}
        }
        Site state=applyMove(start,core[best]),align=core[best],raw=state;
        for(U t=1;t<T;t++){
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
            map<Site,vector<EntrySample>> buckets;
            for(U variant:variants){
                constexpr U af[4]={0,1,2,5};
                U first=variant<64?af[(variant/8)%4]+8*((variant/32)%2)
                                   :faces[(variant/8)%4]+8*((variant/32)%2);
                U second=af[variant%4]+8*((variant/4)%2);
                auto start=applyMove(applyMove(x,a.moves[first]),a.moves[second]);
                auto [key,align]=canonical(start);
                buckets[key].push_back({start,align,n,variant>=64,token,variant});entries++;
            }
            for(auto& [key,vs]:buckets)for(U i=0;i<vs.size();i++)for(U j=0;j<i;j++){
                auto& l=vs[i];auto& r=vs[j];
                if(l.state==r.state)continue;
                auto h=applyMove(l.align,inv(r.align));
                require(applyMove(l.state,h)==r.state);
                if(equal(h.begin()+24,h.begin()+36,id.begin()+24)||!cornerSafe(h))continue;
                pairs++;
                if(!emitted.insert(key).second)continue;
                constexpr char hex[]="0123456789abcdef";
                receipts<<token<<" "<<l.variant<<" "<<token<<" "<<r.variant<<" ";
                for(B x:h)receipts<<hex[x>>4]<<hex[x&15];receipts<<"\n";
                for(B x:key)keys<<hex[x>>4]<<hex[x&15];keys<<"\n";
            }
        }
        require(f.eof());
    }
    require(bool(receipts)&&bool(keys));
    cout<<"sources "<<sources<<" entries "<<entries<<" mixed_pairs "<<pairs
        <<" unique_mixed "<<emitted.size()<<endl;
}catch(exception& e){cerr<<e.what()<<endl;return 1;}
