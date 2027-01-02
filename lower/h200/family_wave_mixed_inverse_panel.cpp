// Transfer reconstructed positive solutions through Cayley inversion.
// Restrict credit to a supplied panel of canonical bodies.
#define FAMILY_CROSS_LIBRARY
#include "family_wave_cross.cpp"
using namespace atlas;
int main(int argc,char**argv)try{
    ios::sync_with_stdio(false);cin.tie(nullptr);
    ck(argc==6,"bodies complete targets output witnesses");
    init();ifstream in(argv[1]);string s;
    while(in>>s)roots.push_back({parseBody(s),{}});
    ck(in.eof()&&roots.size(),"bodies");partition();ledgers.load(argv[2]);
    cross::build();cross::Join join;
    cross::pairBlocks([&](int j,int a,int k,int b,int g,P y){join.add(j,a,k,b,g,y);});
    vector<cross::Found> targets;vector<P> keys;
    ifstream kf(argv[3]);while(kf>>s){
        P key=parseBody(s);auto it=join.all.find(key);ck(it!=join.all.end(),"target");
        keys.push_back(key);targets.push_back(it->second);
    }
    ck(kf.eof()&&!targets.empty(),"target file");
    struct Frame{int target,g;};
    map<P,vector<Frame>> destinations;
    int inverseG[G];
    for(int g=0;g<G;g++){
        P p=inv(action[g].p),c=inv(action[g].c);int j=0;
        while(j<G&&(action[j].p!=p||action[j].c!=c))j++;
        ck(j<G,"inverse action");inverseG[g]=j;
    }
    for(int i=0;i<int(targets.size());i++)for(int g=0;g<G;g++)
        destinations[image(targets[i].raw,g)].push_back({i,inverseG[g]});
    vector<array<B,K>> direct(targets.size()),extra(targets.size());
    struct Witness{int source,row,frame;string path;};
    map<pair<int,int>,Witness> witnesses;
    L tested=0,mapped=0,transfers=0,added=0;
    auto decode=[](char c){return c<='9'?c-'0':10+c-'a';};
    auto t=Clock::now();
    for(int z=0;z<int(targets.size());z++){
        auto& hit=targets[z];auto m=hit.m;
        cross::Side a(m.first,m.v,0),b(m.second,m.w,m.g);
        for(int i=0;i<K;i++){
            string w;
            if(!a.solve(i,w)&&!b.solve(i,w))continue;
            direct[z][i]=1;tested++;
            P x=hit.raw;copy_n(rows[i].begin(),24,x.begin());
            for(char c:w)x=prod(x,mv[decode(c)]);
            bool ok=false;for(auto& r:rot)ok|=x==prod(sol,r);
            ck(ok,"source replay");
            P y=sol;for(char c:w)y=prod(y,mv[decode(c)]);
            auto it=destinations.find(body(y));if(it==destinations.end())continue;
            mapped++;
            for(auto f:it->second){
                P yy=prod(action[f.g].c,prod(y,action[f.g].p));
                ck(body(yy)==targets[f.target].raw,"destination body");
                int j=ledgers.rank(corner(yy));
                string v;
                for(auto p=w.rbegin();p!=w.rend();++p)v+="0123456789abcdef"[twist[f.g][decode(*p)^8]];
                P check=yy;for(char c:v)check=prod(check,mv[decode(c)]);
                ok=false;for(auto& r:rot)ok|=check==prod(sol,r);
                ck(ok&&v.size()<=23,"inverse replay");transfers++;
                extra[f.target][j]=1;
                witnesses.try_emplace({f.target,j},Witness{z,i,f.g,v});
            }
        }
    }
    ofstream out(argv[4]),proof(argv[5]);ck(bool(out)&&bool(proof),"output");
    int complete=0,changed=0;
    for(int z=0;z<int(targets.size());z++){
        int n=0,e=0;
        for(int i=0;i<K;i++){
            n+=direct[z][i];
            if(extra[z][i]&&!direct[z][i]){
                e++;auto& w=witnesses.at({z,i});
                proof<<z<<" "<<i<<" "<<w.source<<" "<<w.row<<" "<<w.frame<<" "<<(w.path.empty()?"-":w.path)<<"\n";
            }
        }
        complete+=n+e==K;changed+=e>0;added+=e;
        out<<text(keys[z])<<" "<<text(targets[z].raw)<<" "<<n<<" "<<e<<"\n";
    }
    ck(bool(out)&&bool(proof),"write");
    cout<<"targets "<<targets.size()<<" direct_rows "<<tested<<" inverse_sources_in_panel "<<mapped
        <<" replayed_transfers "<<transfers<<" new_rows "<<added<<" changed "<<changed
        <<" complete "<<complete<<" transfer_ms "<<millis(t)<<endl;
}catch(exception& e){cerr<<e.what()<<endl;return 1;}
