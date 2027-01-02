// Enumerate all distinct ≤3 physical bridge transformations after a bounded
// base walk, then use the exact costed two-run join and packed full-state union.
#define BATCH_LIBRARY
#include "../batch_edge.cpp"
namespace alternate {
using namespace batch;
struct Choices {
    vector<State> transforms;
    vector<string> words;
    vector<U> ranks,starts;
    vector<unsigned short> ids;
    Choices(Order& a,Order& b){
        unordered_set<U> seedRanks;
        for(auto* o:{&a,&b})for(auto& p:o->byEdge){
            Edge12 e;for(U j=0;j<12;j++)e[j]=B(p.first[j])-24;
            seedRanks.insert(rankEdge(e));
        }
        vector<Edge12> seeds;for(U k:seedRanks)seeds.push_back(unrank(k));
        transforms.push_back(moves[16]);words.emplace_back();
        unordered_set<string> seen{bytes(moves[16],0,60)};
        const string hex="0123456789abcdef";
        for(U i=0;i<transforms.size();i++)if(words[i].size()<3)for(U m=0;m<16;m++){
            State p=mul(transforms[i],moves[m]);string key=bytes(p,0,60);
            if(seen.insert(key).second){string w=words[i]+hex[m];transforms.push_back(p);words.push_back(w);}
        }
        check(transforms.size()<4096&&transforms.size()*seeds.size()<=60000000,"bridge size cap");
        vector<L> pairs;pairs.reserve(transforms.size()*seeds.size());
        for(U i=0;i<transforms.size();i++){
            State inv=many::inverse(transforms[i]);array<U,12> src;
            for(U j=0;j<12;j++)src[j]=inv[24+j]-24;
            for(const auto& seed:seeds){
                Edge12 e;for(U j=0;j<12;j++)e[j]=seed[src[j]];
                pairs.push_back((L(rankEdge(e))<<12)|i);
            }
        }
        sort(pairs.begin(),pairs.end());
        for(L p:pairs){
            U rank=p>>12,id=p&4095;
            if(ranks.empty()||ranks.back()!=rank){ranks.push_back(rank);starts.push_back(ids.size());}
            ids.push_back(id);
        }
        starts.push_back(ids.size());
        check(ranks.size()==7337047&&ids.size()==37702959&&transforms.size()==2913,"census agreement");
    }
    pair<U,U> range(U rank)const{
        auto it=lower_bound(ranks.begin(),ranks.end(),rank);
        if(it==ranks.end()||*it!=rank)return {0,0};
        U i=it-ranks.begin();return {starts[i],starts[i+1]};
    }
};
struct Walk {
    U depth,frame=0;Choices& choices;array<Fast*,2> orders;array<Emit*,2> emit;
    vector<U> next[17];string word;
    const string hex="0123456789abcdef";
    L nodes=0,eligible=0,alternatives=0;
    Walk(U d,Choices& c,Fast& a,Fast& b,Emit& ea,Emit& eb):
        depth(d),choices(c),orders{&a,&b},emit{&ea,&eb}{
        for(U i=0;i<16;i++)for(U j=0;j<16;j++)
            if(i%8!=j%8&&(i%8<j%8||mul(moves[i],moves[j])!=mul(moves[j],moves[i])))
                next[i].push_back(j);
        for(U i=0;i<16;i++)next[16].push_back(i);
    }
    void visit(const Edge12& e,U last){
        nodes++;auto [lo,hi]=choices.range(rankEdge(e));
        if(lo!=hi){
            eligible++;State x=mul(solved,rot[frame]);
            for(char ch:word)x=mul(x,moves[hex.find(ch)]);
            for(U i=lo;i<hi;i++){
                U id=choices.ids[i];alternatives++;
                State y=mul(x,choices.transforms[id]);string w=word+choices.words[id];
                bool matched=false;
                for(U s=0;s<2;s++){
                    auto p=orders[s]->byEdge.find(bytes(y,24,12));
                    if(p!=orders[s]->byEdge.end()){matched=true;emit[s]->run(y,frame,w,p->second);}
                }
                check(matched,"bridge endpoint");
            }
        }
        if(word.size()==depth)return;
        for(U m:next[last]){word+=hex[m];visit(edgeMove(e,m),m);word.pop_back();}
    }
};
}
int main(int argc,char**argv)try{
    using namespace alternate;
    check(argc==8,"model body.hex depth output-prefix ledger.gz frame-lo frame-hi");
    U d=stoul(argv[3]),lo=stoul(argv[6]),hi=stoul(argv[7]);
    check(d<=6&&lo<hi&&hi<=12,"bounded pilot");
    threads=2;many::init(argv[1],"/dev/null",0);
    ifstream bf(argv[2]);string h;bf>>h;check(h.size()==72,"body");
    State target=solved;for(U i=0;i<36;i++)target[24+i]=stoul(h.substr(2*i,2),nullptr,16);
    Side a(0),b(1);Fast ab(a,b,target,0),ba(b,a,target,1);
    Choices choices(ab,ba);Index ix(a,b);ix.controls(a,b);
    string out=argv[4];ofstream samples(out+".samples.tsv");
    Emit ea(ix,ab,0,1,target,samples),eb(ix,ba,1,1,target,samples);
    Walk walk(d,choices,ab,ba,ea,eb);
    for(walk.frame=lo;walk.frame<hi;walk.frame++){
        walk.visit(edgeOfState(mul(solved,rot[walk.frame])),16);
        cerr<<"{\"event\":\"frame\",\"frame\":"<<walk.frame<<",\"elapsed_s\":"<<seconds()<<"}\n";
        check(seconds()<900,"pilot time cap");
    }
    samples.close();ix.save(argv[5]);rusage usage{};getrusage(RUSAGE_SELF,&usage);
    cerr<<"{\"event\":\"stop\",\"hist\":["<<ix.hist[0]<<","<<ix.hist[1]<<","<<ix.hist[2]<<","<<ix.hist[3]
        <<"],\"nodes\":"<<walk.nodes<<",\"eligible\":"<<walk.eligible<<",\"alternatives\":"<<walk.alternatives
        <<",\"maxrss_native\":"<<usage.ru_maxrss<<",\"elapsed_s\":"<<seconds()<<"}\n";
}catch(const exception& e){cerr<<e.what()<<"\n";return 1;}
