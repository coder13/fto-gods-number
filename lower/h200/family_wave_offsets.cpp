// Group five-turn suffixes by the left action of the four edge triples.
// One join handles all edge offsets for a fixed preceding face turn.
#define FAMILY_DUAL_PROBE_LIBRARY
#include "family_wave_dual_probe.cpp"
namespace wheel {
using namespace replacement;
Site offset[T];
B triple[12],digitT[12],diff[T][T];
void initTr(){
    offset[0]=id;
    for(U i=0;i<T;i++)for(int m=0;m<4;m++)if(i<unit[m]){
        Site p=applyMove(a.moves[faces[m]],back[arc[0][m]]);
        offset[i+unit[m]]=applyMove(offset[i],p);
        offset[i+2*unit[m]]=applyMove(offset[i+unit[m]],p);
    }
    for(U t=0;t<T;t++)for(U r=0;r<T;r++){
        U d=0;for(U f:unit)d+=f*((t/f%3+3-r/f%3)%3);
        diff[t][r]=d;require(offset[t]==applyMove(offset[d],offset[r]));
    }
    fill_n(triple,12,255);
    for(U i=0;i<4;i++){
        auto& p=offset[unit[i]];U j=24;
        while(j<36&&p[j]==j)j++;
        require(j<36);U u=j;
        for(U k=0;k<3;k++){
            require(triple[j-24]==255);
            triple[j-24]=i;digitT[j-24]=k;j=p[j];
        }
        require(j==u);
    }
}
struct Norm{L key;U tr;};
Norm normal(const Site& s){
    L k=0;int base[4]={-1,-1,-1,-1};U t=0;
    for(int i=24;i<36;i++){
        U z=s[i]-24,r=triple[z],d=digitT[z];
        if(base[r]<0){base[r]=d;t+=d*unit[r];}
        k=k*16+r*3+(d+3-base[r])%3;
    }
    return {k,t};
}
struct Link{U j,tr;};
unordered_map<L,vector<Link>> byEdge;
struct Candidate {L key;U next,tr;};
vector<Candidate> suffixIndex;
U chains[cap];
vector<U> farCorners;
bool fastJoin=true;
struct Route{string path;Site perm;};
map<U,vector<Route>> ruleset[2];
map<U,set<Site>> distinct[2];
L tries[2]{},matches[2]{},pairs[2]{};
U invM;
void examine(const Site& p,U c,U w,int extra){
    U ix=extra>=0;
    auto n=normal(p);
    auto visit=[&](Link link){
        auto& tail=nodes[link.j];
        U t=diff[n.tr][link.tr];
        U x=fast(c,tail.c),h=x*T+t;
        tries[ix]++;
        if(cost[h]<=9+ix)return;
        pairs[ix]++;
        Site z=applyMove(a.moves[0],applyMove(p,tail.p));
        auto target=applyMove(a.moves[0],applyMove(core[x],offset[t]));
        require(equal(z.begin(),z.begin()+36,target.begin()));
        auto rel=applyMove(z,inv(target));
        if(!feasible(rel))return;
        string replacement=decode(w)+decode(tail.w);
        if(ix)replacement.insert(replacement.begin(),char(extra));
        auto store=[&](U level){
            if(!distinct[level][h].insert(rel).second)return;
            matches[level]++;
            ruleset[level][h].push_back({replacement,rel});
        };
        store(ix);
        if(!ix&&cost[h]==11)store(1);
    };
    if(ix&&fastJoin){
        // For cost eleven the corner of the suffix is forced once
        // the desired action is chosen. The edge trit remains free.
        for(auto goal:farCorners){
            U d=fast(invCore[c],goal);
            L key=(n.key<<14)|d;
            for(U j=chains[bucket(key)];j;j=suffixIndex[j].next){
                const auto& q=suffixIndex[j];
                if(q.key==key)visit({j,q.tr});
            }
        }
    }else{
        auto pos=byEdge.find(n.key);
        if(pos!=byEdge.end())for(auto link:pos->second)visit(link);
    }
}
void join(bool longer){
    nodes.push_back({});grow(id,1,-1,5);
    initTr();invM=slice::index.at(head(a.moves[8]));
    for(U j=1;j<nodes.size();j++){
        auto n=normal(nodes[j].q);byEdge[n.key].push_back({j,n.tr});
    }
    cout<<"inputs "<<nodes.size()-1<<" classes "<<byEdge.size()<<" prepared "<<now()<<endl;
    for(U j=1;j<nodes.size();j++){
        auto& p=nodes[j];
        examine(applyMove(a.moves[8],p.p),fast(invM,p.c),p.w,-1);
    }
    auto report=[](int k){
        L same=0,ea=0,eb=0;
        for(auto& item:ruleset[k])for(auto& r:item.second){
            same+=r.perm==id;
            ea+=all_of(multi::ix,multi::ix+12,[&](U j){return r.perm[j]==j;});
            eb+=all_of(bx,bx+12,[&](U j){return r.perm[j]==j;});
        }
        cout<<"level "<<k<<" joins "<<tries[k]<<" pairs "<<pairs[k]<<" rules "<<matches[k]
            <<" covered "<<ruleset[k].size()<<" exact "<<same<<" a_free "<<ea<<" b_free "<<eb<<" elapsed "<<now()<<endl;
    };
    report(0);
    if(longer){
        if(fastJoin){
            set<U> goals;for(auto h:far)goals.insert(h/T);
            farCorners.assign(goals.begin(),goals.end());
            require(farCorners.size()==2);
            suffixIndex.resize(nodes.size());
            for(auto& [key,links]:byEdge)for(auto it=links.rbegin();it!=links.rend();it++){
                U j=it->j;L h=(key<<14)|nodes[j].c;U b=bucket(h);
                suffixIndex[j]={h,chains[b],it->tr};chains[b]=j;
            }
        }
        for(U j=1;j<nodes.size();j++){
            auto& p=nodes[j];if(p.w<(1u<<20))continue;
            for(U m=0;m<16;m++){
                U n=(p.w>>16)&15;
                if(m%8==n%8)continue;
                if(m%8>n%8&&applyMove(a.moves[m],a.moves[n])==applyMove(a.moves[n],a.moves[m]))continue;
                Site t=applyMove(a.moves[8],a.moves[m]);
                static U code[16]{};
                if(!code[m])code[m]=slice::index.at(head(t))+1;
                examine(applyMove(t,p.p),fast(code[m]-1,p.c),p.w,m);
            }
        }
        report(1);
    }
}
string original(U h){
    string s;
    for(;h;h=parent[h])s.push_back(faces[via[h]%4]+8*(via[h]/4));
    s.push_back(0);reverse(s.begin(),s.end());return s;
}
void save(const string& path){
    ofstream out(path);
    for(int k=0;k<2;k++)for(auto& [h,v]:ruleset[k])for(auto& r:v){
        auto p=id;for(B m:r.path)p=applyMove(p,a.moves[m]);
        Site target=id;for(B m:original(h))target=applyMove(target,a.moves[m]);
        require(applyMove(p,inv(target))==r.perm);
        out<<k<<" "<<h<<" "<<hexPath(original(h))<<" "<<hexPath(r.path)<<"\n";
    }
    out.close();require(bool(out));
}
}
#ifndef FAMILY_OFFSETS_LIBRARY
int main(int argc,char** argv)try{
    using namespace wheel;
    require(argc==4||argc==5);
    if(argc==5){require(string(argv[4])=="direct");fastJoin=false;}
    setup(argv[1],argv[2]);init();prepare();initSide();
    join(true);save(argv[3]);
}catch(const exception& e){cerr<<e.what()<<endl;return 1;}
#endif
