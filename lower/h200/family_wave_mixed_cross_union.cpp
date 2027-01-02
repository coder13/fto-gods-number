// Union all cross-side certificates after transporting corners into one frame.
#define FAMILY_CROSS_LIBRARY
#include "family_wave_cross.cpp"
using namespace atlas;
struct SideKey {
    int cell,h,g;
    bool operator<(const SideKey& o)const{return tie(cell,h,g)<tie(o.cell,o.h,o.g);}
};
struct Ref {
    SideKey side;int frame;
    bool operator<(const Ref& o)const{
        return tie(side,frame)<tie(o.side,o.frame);
    }
};
bool covers(const cross::Side& side,int i){
    C c;
    for(int j=0;j<24;j++)c[j]=side.col[rows[i][side.pos[j]]];
    auto idx=ledgers.rank(c);
    auto& metricA=metric[0];
    for(auto& s:side.src){
        Ball b=s.get(idx);
        int delta=metricA.walk(side.base,b.a);
        if(metricA.path[delta].n<=b.r)return true;
    }
    return false;
}
int main(int argc,char**argv)try{
    ios::sync_with_stdio(false);cin.tie(nullptr);
    ck(argc==4||argc==5,"bodies complete prior [output]");
    init();ifstream in(argv[1]);string s;
    while(in>>s)roots.push_back({parseBody(s),{}});
    ck(in.eof()&&roots.size(),"bodies");partition();ledgers.load(argv[2]);
    // Load the rank table before constructing the inverse frame maps.
    vector<array<uint16_t,K>> inverseFrame(G);
    for(int g=0;g<G;g++){
        P p=inv(action[g].p),c=inv(action[g].c);
        array<bool,K> seen{};
        for(int i=0;i<K;i++){
            C x;
            for(int j=0;j<24;j++)x[j]=c[rows[i][p[j]]];
            int k=ledgers.rank(x);ck(!seen[k],"frame not bijective");seen[k]=true;
            inverseFrame[g][i]=k;
        }
    }
    auto t=Clock::now();cross::build();
    map<P,set<Ref>> all;map<P,pair<Ref,Ref>> first;
    L pairs=0,frames=0;
    cross::pairBlocks([&](int j,int a,int k,int b,int g,P r){
        auto left=at(cells[j].base,a);
        for(int p:A)r[p]=left[p];
        int v=classes.at(code(palette(r))).lifts.front()*81+a;
        int w=classes.at(code(palette(image(r,cross::back[g])))).lifts.front()*81+b;
        ck(body(at(cells[j].base,v))==r&&image(at(cells[k].base,w),g)==r,"pair");
        P key=canonical(r);
        for(int f=0;f<G;f++)if(image(r,f)==key){
            Ref a{{j,v,0},f},b{{k,w,g},f};
            first.try_emplace(key,a,b);
            all[key].insert(a);all[key].insert(b);frames++;
        }
        pairs++;
    });
    cout<<"canonical "<<all.size()<<" pairs "<<pairs<<" frames "<<frames
        <<" join_ms "<<millis(t)<<endl;
    if(argc==4)return 0;
    set<P> known;ifstream prior(argv[3]);string line;
    while(prior>>line)known.insert(parseBody(line));
    ck(prior.eof(),"prior");
    map<SideKey,unique_ptr<cross::Side>> sides;
    auto side=[&](SideKey k)->const cross::Side&{
        auto [it,fresh]=sides.try_emplace(k);
        if(fresh)it->second=make_unique<cross::Side>(k.cell,k.h,k.g);
        return *it->second;
    };
    ofstream out(argv[4]);ck(bool(out),"output");
    int sample=getenv("WAVE_CROSS_PROBES")?stoi(getenv("WAVE_CROSS_PROBES")):0;
    ck(sample>=0&&sample<=K,"sample size");
    int tested=0,closed=0;L probes=0,sideTests=0,baseHits=0,unionHits=0,improved=0;
    for(auto& [key,refs]:all){
        if(known.count(key))continue;
        tested++;int gap=-1;
        if(sample){
            auto [a,b]=first.at(key);int old=0,now=0;
            for(int z=0;z<sample;z++){
                int i=(7919*z+137)%K;
                bool was=covers(side(a.side),inverseFrame[a.frame][i])||
                         covers(side(b.side),inverseFrame[b.frame][i]);
                bool yes=was;
                for(auto& ref:refs)if(!yes){
                    sideTests++;
                    yes=covers(side(ref.side),inverseFrame[ref.frame][i]);
                }
                old+=was;now+=yes;probes++;
            }
            baseHits+=old;unionHits+=now;improved+=now>old;
            continue;
        }
        for(int z=0;z<K;z++){
            int i=(7919*z+137)%K;bool ok=false;probes++;
            for(auto& ref:refs){
                sideTests++;
                if(covers(side(ref.side),inverseFrame[ref.frame][i])){ok=true;break;}
            }
            if(!ok){gap=i;break;}
        }
        if(gap<0){closed++;out<<text(key)<<" "<<refs.size()<<"\n";}
    }
    ck(bool(out),"write");
    if(sample){
        cout<<"sample "<<sample<<" base_hits "<<baseHits<<" union_hits "<<unionHits
            <<" improved_blocks "<<improved<<" sampled_blocks "<<tested
            <<" union_ms "<<millis(t)<<endl;
        return 0;
    }
    cout<<"tested "<<tested<<" closed "<<closed<<" probes "<<probes
        <<" side_tests "<<sideTests<<" distinct_sides "<<sides.size()
        <<" union_ms "<<millis(t)<<endl;
}catch(exception& e){cerr<<e.what()<<endl;return 1;}
