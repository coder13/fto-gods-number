// Exhaust all locally reduced base openings up to D, append the deterministic
// shortest edge bridge of length <=3, then both checkerboard runs.
// Count the exact union over all opposite palettes and corners at one edge.
#define BATCH_LIBRARY
#include "batch_edge.cpp"
namespace batch_ex {
using namespace batch;
struct Walk {
    U maxD;
    const Bridge& bridge;
    array<Fast*,2> orders;
    array<Emit*,2> emit;
    vector<U> next[17];
    array<L,9> words{},eligible{};
    array<array<L,4>,9> bridges{};
    const string hex="0123456789abcdef";
    string word;U frame=0;
    Walk(U d,const Bridge& br,Fast& a,Fast& b,Emit& ea,Emit& eb):
        maxD(d),bridge(br),orders{&a,&b},emit{&ea,&eb}{
        for(U i=0;i<16;i++)for(U j=0;j<16;j++)
            if(i%8!=j%8&&(i%8<j%8||mul(moves[i],moves[j])!=mul(moves[j],moves[i])))
                next[i].push_back(j);
        for(U i=0;i<16;i++)next[16].push_back(i);
    }
    void visit(const Edge12& e,U last){
        U d=word.size();words[d]++;
        string tail=bridge.path(e);
        if(tail!="#"){
            eligible[d]++;bridges[d][tail.size()]++;
            State x=mul(solved,rot[frame]);
            for(char ch:word)x=mul(x,moves[hex.find(ch)]);
            string w=word;
            for(char ch:tail){x=mul(x,moves[hex.find(ch)]);w+=ch;}
            for(U s=0;s<2;s++){
                auto p=orders[s]->byEdge.find(bytes(x,24,12));
                if(p!=orders[s]->byEdge.end())emit[s]->run(x,frame,w,p->second);
            }
        }
        if(d==maxD)return;
        for(U m:next[last]){
            word+=hex[m];visit(edgeMove(e,m),m);word.pop_back();
        }
    }
    void run(U lo,U hi){
        for(frame=lo;frame<hi;frame++){
            visit(edgeOfState(mul(solved,rot[frame])),16);
            cerr<<"{\"event\":\"frame\",\"frame\":"<<frame<<",\"elapsed_s\":"<<seconds()<<"}\n";
        }
    }
};
}
int main(int argc,char**argv)try{
    using namespace batch_ex;
    check(argc==6||argc==8,"model body.hex depth output-prefix ledger.gz|- [frame-lo frame-hi]");
    threads=2;many::init(argv[1],"/dev/null",0);
    ifstream bf(argv[2]);string h;bf>>h;check(h.size()==72,"body");
    State target=solved;for(U i=0;i<36;i++)target[24+i]=stoul(h.substr(2*i,2),nullptr,16);
    U d=stoul(argv[3]);check(d<=8,"base depth cap");
    U lo=argc==8?stoul(argv[6]):0,hi=argc==8?stoul(argv[7]):12;check(lo<hi&&hi<=12,"frame range");
    Side a(0),b(1);Fast ab(a,b,target,0),ba(b,a,target,1);
    Bridge bridge(ab,ba);Index ix(a,b);ix.controls(a,b);
    string out=argv[4];ofstream samples(out+".samples.tsv");
    Emit ea(ix,ab,0,1,target,samples),eb(ix,ba,1,1,target,samples);
    Walk walk(d,bridge,ab,ba,ea,eb);walk.run(lo,hi);
    for(U n=0;n<=d;n++)cerr<<"{\"event\":\"depth\",\"depth\":"<<n<<",\"words\":"<<walk.words[n]
        <<",\"eligible\":"<<walk.eligible[n]<<",\"bridge_hist\":["
        <<walk.bridges[n][0]<<","<<walk.bridges[n][1]<<","<<walk.bridges[n][2]<<","
        <<walk.bridges[n][3]<<"]}\n";
    for(U s=0;s<2;s++){
        auto& v=(s?eb:ea).stats;
        cerr<<"{\"event\":\"order\",\"side\":"<<s<<",\"edge_hits\":"<<v.edge
            <<",\"fixed_palette_hits\":"<<v.fixed<<",\"paid_representations\":"<<v.raw
            <<",\"ledger_improvements\":"<<v.improved<<"}\n";
    }
    samples.close();ix.save(argv[5]);rusage usage{};
    check(getrusage(RUSAGE_SELF,&usage)==0,"usage");
    cerr<<"{\"event\":\"stop\",\"hist\":["<<ix.hist[0]<<","<<ix.hist[1]<<","
        <<ix.hist[2]<<","<<ix.hist[3]<<"],\"maxrss_native\":"<<usage.ru_maxrss
        <<",\"elapsed_s\":"<<seconds()<<"}\n";
}catch(const exception& e){cerr<<e.what()<<"\n";return 1;}
