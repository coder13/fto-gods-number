// Independently justify every credited packed cell in the selected fibers.
#define UNION_STREAM_LIBRARY
#include "union_stream.cpp"

using namespace std;
using namespace ret;

vector<B> packed(const char* path){
    gzFile f=gzopen(path,"rb");check(f!=nullptr,"open packed ledger");
    vector<B> data(TOTAL/4);size_t at=0;
    while(at<data.size()){
        U n=min<size_t>(1<<20,data.size()-at);
        check(gzread(f,data.data()+at,n)==int(n),"packed read");at+=n;
    }
    B extra;check(gzread(f,&extra,1)==0&&gzclose(f)==Z_OK,"packed end");return data;
}
U tier(const vector<B>& data,U ix){return (data[ix>>2]>>(2*(ix&3)))&3;}
struct Query{U ix,tier,via=0;};
int main(int argc,char**argv)try{
    check(argc==7,"model actions body baseline cheap queries");
    threads=2;many::init(argv[1],"/dev/null",0);
    auto acts=actions(argv[2]);Maps maps;
    ifstream bf(argv[3]);string hex;bf>>hex;string raw=unhex(hex);
    check(raw.size()==36,"body size");State body=solved;
    copy(raw.begin(),raw.end(),body.begin()+24);
    auto base=packed(argv[4]),cheap=packed(argv[5]);
    ifstream qf(argv[6],ios::binary|ios::ate);auto size=qf.tellg();
    check(size>=0&&size%5==0,"query size");qf.seekg(0);
    vector<Query> qs;vector<B> buf(size_t(size),0);qf.read((char*)buf.data(),size);
    for(size_t i=0;i<buf.size();i+=5){U ix;memcpy(&ix,&buf[i],4);U t=buf[i+4];
        check(ix<TOTAL&&t>=1&&t<=3,"query");qs.push_back({ix,t,tier(base,ix)>=t?1u:0u});}
    vector<U> pending;for(U i=0;i<qs.size();i++)if(!qs[i].via)pending.push_back(i);
    vector<U> cm,ic(Cc);array<array<U,256>,3> lut;
    for(auto& a:acts){
        if(!a.depth)continue;
        check(a.depth==4||a.depth==5||a.depth==6,"depth");
        for(U j=24;j<36;j++)check(a.col[body[a.pos[j]]]==body[j],"edge fixed");
        for(U j=36;j<60;j++)if(find(maps.sites.begin(),maps.sites.end(),j)==maps.sites.end())
            check(a.col[body[a.pos[j]]]==body[j],"fixed palette");
        maps.build(a,lut,cm);
        vector<B> seen(Cc,0);for(U c=0;c<Cc;c++){
            check(cm[c]<Cc&&!seen[cm[c]],"corner bijection");seen[cm[c]]=1;ic[cm[c]]=c;
        }
        array<array<U,256>,3> rev{};
        for(U k=0;k<12;k++){
            U pos=a.pos[maps.sites[k]],src=find(maps.sites.begin(),maps.sites.end(),pos)-maps.sites.begin();
            check(src<12,"palette support");
            array<U,4> invcol{};array<B,4> seen_col{};
            for(U d=0;d<4;d++){
                int dest=maps.digit[a.col[maps.colors[d]]];
                check(dest>=0&&!seen_col[dest],"color bijection");seen_col[dest]=1;invcol[dest]=d;
            }
            for(U v=0;v<256;v++)rev[k/4][v]|=invcol[(v>>(2*(k%4)))&3]<<(2*src);
        }
        auto inverse_q=[&](U q){U code=maps.codes[q];
            U src=rev[0][code&255]|rev[1][(code>>8)&255]|rev[2][code>>16];
            U r=maps.rank[src];check(r<P,"inverse palette");return r;
        };
        for(U q=0;q<P;q+=7919){U code=maps.codes[q];
            U dest=maps.rank[lut[0][code&255]|lut[1][(code>>8)&255]|lut[2][code>>16]];
            check(dest<P&&inverse_q(dest)==q,"inverse palette sample");
        }
        size_t out=0;
        for(U qi:pending){auto& q=qs[qi];U qr=inverse_q(q.ix/Cc),cr=ic[q.ix%Cc];
            U source=tier(cheap,qr*Cc+cr),credit=0;
            if(a.depth==4)credit=source;
            if(a.depth==5&&source>=2)credit=source-1;
            if(a.depth==6&&source==3)credit=1;
            if(credit>=q.tier){q.via=a.depth;continue;}
            pending[out++]=qi;
        }
        pending.resize(out);
        if(pending.empty())break;
    }
    array<U,4> counts{};for(auto q:qs)counts[q.via==0?0:q.via==1?1:q.via==4?2:3]++;
    // via == 0 denotes unresolved, and via == 1 denotes direct baseline.
    U unresolved=0,direct=0,transport=0;for(auto q:qs){
        unresolved+=q.via==0;direct+=q.via==1;transport+=q.via>1;
    }
    cout<<"{\"queries\":"<<qs.size()<<",\"direct_baseline\":"<<direct
        <<",\"linked_transport\":"<<transport<<",\"unresolved\":"<<unresolved<<"}\n";
    check(!unresolved,"unjustified packed credits");return 0;
}catch(const exception& e){cerr<<e.what()<<"\n";return 1;}
