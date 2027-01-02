// Transfer the 71 high-capacity sources into the entire existing cross panel.
#define FAMILY_CROSS_LIBRARY
#include "family_wave_cross.cpp"
using namespace atlas;
L bodyhash(const P& p){
    L h=0xcbf29ce484222325ULL;
    for(int j=24;j<60;j++){h^=p[j];h*=0x100000001b3ULL;}
    return h;
}
int main(int argc,char**argv)try{
    ios::sync_with_stdio(false);cin.tie(nullptr);
    ck(argc==7,"bodies complete sources destinations output witnesses");
    init();ifstream in(argv[1]);string s;
    while(in>>s)roots.push_back({parseBody(s),{}});
    ck(in.eof()&&roots.size(),"bodies");partition();ledgers.load(argv[2]);
    cross::build();cross::Join join;
    cross::pairBlocks([&](int j,int a,int k,int b,int g,P y){join.add(j,a,k,b,g,y);});
    auto read=[&](const char* path){
        vector<pair<P,cross::Found>> out;ifstream f(path);
        while(f>>s){auto it=join.all.find(parseBody(s));ck(it!=join.all.end(),"key");out.push_back(*it);}
        ck(f.eof()&&!out.empty(),"keys");return out;
    };
    auto sources=read(argv[3]),targets=read(argv[4]);
    int inverseG[G];
    for(int g=0;g<G;g++){
        P p=inv(action[g].p),c=inv(action[g].c);int j=0;
        while(j<G&&(action[j].p!=p||action[j].c!=c))j++;
        ck(j<G,"inverse action");inverseG[g]=j;
    }
    struct Frame{int target,g;};
    unordered_map<L,vector<Frame>> dest;dest.reserve(targets.size()*G);
    auto setup=Clock::now();
    for(int i=0;i<int(targets.size());i++)for(int g=0;g<G;g++)
        dest[bodyhash(image(targets[i].second.raw,g))].push_back({i,inverseG[g]});
    cout<<"destination_hashes "<<dest.size()<<" setup_ms "<<millis(setup)<<endl;
    auto alternatives=[](const cross::Side& side,int i){
        C c;for(int j=0;j<24;j++)c[j]=side.col[rows[i][side.pos[j]]];
        int idx=ledgers.rank(c);auto& m=metric[0];
        auto path=[&](int k,string& out){
            auto& src=side.src[k];Ball b=src.get(idx);
            auto& p=m.path[m.walk(side.base,b.a)];
            if(p.n>b.r)return false;
            auto& w=ledgers.data[src.source*K+src.index(idx)];
            auto append=[&](int v){out+="0123456789abcdef"[twist[side.g][v]];};
            for(int j=0;j<p.n;j++){int d=p.steps[j];append(F[0][d%4]+8*(d/4));}
            int j=0;
            while(j<w.len&&m.alphabet[twist[src.g][w.move[j]]]>=0)++j;
            while(j<w.len)append(twist[src.g][w.move[j++]]);
            ck(out.size()<=23,"alternative cost");return true;
        };
        vector<string> result;
        for(int dir:{0,1}){
            for(int j=0;j<int(side.src.size());j++){
                int k=dir?int(side.src.size())-1-j:j;string w;
                if(!path(k,w))continue;
                if(find(result.begin(),result.end(),w)==result.end())result.push_back(w);
                break;
            }
        }
        return result;
    };
    struct Sides{
        cross::Side a,b;
        explicit Sides(cross::Match m):a(m.first,m.v,0),b(m.second,m.w,m.g){}
        bool solve(int i,string& w)const{return a.solve(i,w)||b.solve(i,w);}
    };
    vector<unique_ptr<Sides>> cache(targets.size());
    auto sides=[&](int i)->Sides&{
        if(!cache[i])cache[i]=make_unique<Sides>(targets[i].second.m);
        return *cache[i];
    };
    struct Witness{int source,row,frame;string path;};
    map<pair<int,int>,Witness> added;
    L tested=0,mapped=0,transfers=0,directOverlap=0;
    auto decode=[](char c){return c<='9'?c-'0':10+c-'a';};
    auto t=Clock::now();
    for(int z=0;z<int(sources.size());z++){
        auto& hit=sources[z].second;Sides source(hit.m);
        for(int i=0;i<K;i++){
            auto choices=alternatives(source.a,i);
            auto right=alternatives(source.b,i);
            for(auto& w:right)if(find(choices.begin(),choices.end(),w)==choices.end())choices.push_back(w);
            if(choices.empty())continue;tested++;
            for(auto& w:choices){
            P y=sol;for(char c:w)y=prod(y,mv[decode(c)]);
            auto it=dest.find(bodyhash(y));if(it==dest.end())continue;
            bool found=false;
            for(auto f:it->second){
                P yy=prod(action[f.g].c,prod(y,action[f.g].p));
                if(body(yy)!=targets[f.target].second.raw)continue; // hash collision
                found=true;transfers++;
                int j=ledgers.rank(corner(yy));
                auto key=make_pair(f.target,j);
                if(added.count(key))continue;
                string direct;
                if(sides(f.target).solve(j,direct)){directOverlap++;continue;}
                string v;
                for(auto p=w.rbegin();p!=w.rend();++p)v+="0123456789abcdef"[twist[f.g][decode(*p)^8]];
                P check=yy;for(char c:v)check=prod(check,mv[decode(c)]);
                bool ok=false;for(auto& r:rot)ok|=check==prod(sol,r);
                ck(ok&&v.size()<=23,"transferred replay");
                added.emplace(key,Witness{z,i,f.g,v});
            }
            mapped+=found;
            }
        }
    }
    ofstream out(argv[5]),proof(argv[6]);ck(bool(out)&&bool(proof),"output");
    map<int,int> gains;
    for(auto& [k,w]:added){
        auto [z,i]=k;gains[z]++;
        proof<<z<<" "<<i<<" "<<w.source<<" "<<w.row<<" "<<w.frame<<" "
             <<(w.path.empty()?"-":w.path)<<"\n";
    }
    for(auto [z,n]:gains)out<<text(targets[z].first)<<" "<<text(targets[z].second.raw)<<" "<<n<<"\n";
    ck(bool(out)&&bool(proof),"write");
    cout<<"sources "<<sources.size()<<" destinations "<<targets.size()<<" direct_rows "<<tested
        <<" mapped_sources "<<mapped<<" transfers "<<transfers<<" direct_overlap "<<directOverlap
        <<" added_rows "<<added.size()<<" changed "<<gains.size()<<" transfer_ms "<<millis(t)<<endl;
}catch(exception& e){cerr<<e.what()<<endl;return 1;}
