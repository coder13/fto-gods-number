// Exact edge projection of ≤D arbitrary opening moves followed by a sequence
// of ≤6-turn words that each preserve the selected named palette.
#define GUIDE_LIBRARY
#include "../guided.cpp"
#include <cstdlib>
namespace extend_body {
using namespace guide;
struct Gen{Edge12 p;U cost;};
void run(const char* heads,const char* gens,U selected){
    ifstream h(heads,ios::binary),g(gens,ios::binary);
    check(bool(h)&&bool(g)&&selected<24,"inputs");
    vector<Gen> gen;vector<B> dist(E,255);L nhead=0;
    for(U s=0;s<24;s++){
        U n;h.read((char*)&n,4);check(bool(h)&&n<E,"heads count");
        for(U i=0;i<n;i++){
            U rank;h.read((char*)&rank,4);int d=h.get();check(bool(h)&&rank<E&&d>=0&&d<=12,"head");
            if(s==selected){check(dist[rank]==255,"duplicate head");dist[rank]=d;nhead++;}
        }
        g.read((char*)&n,4);check(bool(g)&&n<10000,"generator count");
        for(U i=0;i<n;i++){
            U rank;g.read((char*)&rank,4);int d=g.get();check(bool(g)&&rank<E&&d>=0&&d<=6,"generator");
            if(s==selected&&d)gen.push_back({unrank(rank),U(d)});
        }
    }
    check(h.peek()==EOF&&g.peek()==EOF&&!gen.empty(),"input end");
    L transitions=0;array<L,24> hist{};bool complete=true;U last=0;
    const L cap=getenv("FTO_TRANSITION_CAP")?stoull(getenv("FTO_TRANSITION_CAP")):2000000000ULL;
    const double secondsCap=getenv("FTO_SECONDS_CAP")?stod(getenv("FTO_SECONDS_CAP")):900;
    for(U d=0;d<=23&&complete;d++){
        last=d;
        for(U rank=0;rank<E;rank++){
            if(dist[rank]!=d)continue;
            hist[d]++;
            bool can=false;for(auto& a:gen)if(d+a.cost<=23){can=true;break;}
            if(!can)continue;
            Edge12 e=unrank(rank);
            for(auto& a:gen){
                U nd=d+a.cost;if(nd>23)continue;
                if(transitions>=cap){complete=false;break;}
                Edge12 p;for(U j=0;j<12;j++)p[j]=e[a.p[j]];
                U r=rankEdge(p);transitions++;
                if(nd<dist[r])dist[r]=nd;
            }
            if(!complete||seconds()>secondsCap){complete=false;break;}
        }
        cerr<<"{\"event\":\"cost\",\"slice\":"<<selected<<",\"cost\":"<<d
            <<",\"settled\":"<<hist[d]<<",\"transitions\":"<<transitions<<",\"elapsed_s\":"<<seconds()<<"}\n";
    }
    L reached=0;for(B d:dist)reached+=d<=23;
    cerr<<"{\"event\":\"stop\",\"slice\":"<<selected<<",\"complete\":"<<(complete?"true":"false")
        <<",\"last_cost\":"<<last<<",\"heads\":"<<nhead<<",\"generators\":"<<gen.size()
        <<",\"reached\":"<<reached<<",\"transitions\":"<<transitions<<",\"settled_hist\":[";
    for(U d=0;d<24;d++)cerr<<(d?",":"")<<hist[d];
    cerr<<"],\"elapsed_s\":"<<seconds()<<"}\n";
}
}
int main(int argc,char**argv)try{
    using namespace extend_body;
    check(argc==4,"heads.bin generators.bin slice");
    run(argv[1],argv[2],stoul(argv[3]));
}catch(const exception& e){cerr<<e.what()<<"\n";return 1;}
