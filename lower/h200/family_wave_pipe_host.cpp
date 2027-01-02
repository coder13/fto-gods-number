#define WAVE_DEVICE_HOST_LIBRARY
#include "family_wave_device.cpp"
#include "family_wave_pipe_replay.hpp"
namespace wavegpu {
template<size_t N>void mapSites(Replay& t,const Model<N>& m,UInt off){
    for(UInt f=0;f<12;f++)for(UInt j=0;j<N;j++)t.goals[f][j+off]=m.goals[f][j];
    for(UInt k=0;k<4369;k++){
        UInt len=k<4096?3:k<4352?2:k<4368?1:0;
        Row<N> p{};iota(p.begin(),p.end(),0);
        for(int i=int(len)-1;i>=0;i--)p=applyMove(p,m.moves[(k>>(4*i))&15]);
        for(UInt i=0;i<N;i++){
            t.fwd[k][i+off]=p[i]+off;t.rev[k][p[i]+off]=i+off;
        }
    }
}
void initReplay(Replay& t){
    mapSites(t,a,0);mapSites(t,b,60);
    for(UInt i=0;i<24;i++){
        t.site[i]=60+projection.corner[i];t.site[i+36]=60+projection.centre[i];
    }
    for(UInt i=0;i<12;i++){
        t.site[i+24]=60+projection.edge[i][0];t.site[i+60]=60+projection.edge[i][1];
    }
    for(UInt i=0;i<8;i++){
        t.colour[i]=projection.native[i];
        for(UInt j=0;j<8;j++)t.edge[8*i+j]=projection.label[i][j];
    }
    for(UInt i=0;i<256;i++)t.normal[i]=ok[i>>4][i&15];
    copy_n(rankTable,248832,t.rank);
    for(auto& v:t.digit)fill_n(v,64,300000);
    for(UInt c=0;c<NC;c++){
        auto z=applyMove(a.goals[0],core[c]);
        UInt w=1;
        for(int k=4;k>=0;k--,w*=12){
            UInt pair=8*z[4*k]+z[4*k+1];
            UInt v=w*slice::digit[k][core[c][4*k]];
            auto& dst=t.digit[k][pair];require(dst==300000||dst==v);dst=v;
        }
        for(UInt k=0;k<12;k++){
            t.dest[c][slice::back[c][multi::ix[k]]-36]=16+2*k;
            t.dest[c][slice::back[c][multi::bx[k]]-36]=40+2*k;
        }
    }
}
Site startOf(Word tok){
    auto p=pathTo(tok);reverse(p.begin(),p.end());for(auto& x:p)x^=8;
    auto f=frame(tok,tok>>60);
    auto v=native.start(a,f,p);require(v==projection.project(stickers.start(b,f,p)));return v;
}
Word edgeOfSite(const Site& v){
    Word y=0;for(UInt j=0;j<12;j++)y|=Word(v[j+24]-24)<<(4*j);return y;
}
void compare(const Replay& r,Word tok,Word e){
    auto s=decodeToken(r,tok);bool pass=s.valid;UInt ab[32];
    for(UInt i=0;i<32;i++)ab[i]=checkSites(r,s,i,e,pass);
    UInt u=0;
    for(UInt i=0;i<20;i+=4)u+=r.digit[i/4][8*(ab[i]&7)+(ab[i+1]&7)];
    require(pass&&u<248832&&r.rank[u]<NC);
    UInt c=r.rank[u];Word v=c<<2;
    for(UInt i=0;i<32;i++)v|=packSite(r,c,i,ab[i]);
    require(v==(order(entry(startOf(tok),12))&~3ULL));
}
void prep(int argc,char** argv){
    unique_ptr<Replay> t(new Replay{});initReplay(*t);
    save("replay.bin",t.get(),sizeof(Replay));ofstream edges("edgekeys");
    for(int j=6;j<argc;j++){
        ifstream in(argv[j],ios::binary|ios::ate);auto n=in.tellg()/8;require(n>4096);
        Word tok;in.seekg(0);require(bool(in.read((char*)&tok,8)));
        Word e=edgeOfSite(startOf(tok));edges<<e<<endl;
        for(int k=0;k<1024;k++){
            in.seekg((k*(n-1)/1023)*8);require(bool(in.read((char*)&tok,8)));compare(*t,tok,e);
        }
    }
    require(bool(edges));
    cout<<"sampled "<<1024*(argc-6)<<" ok "<<now()<<endl;
}
}
int main(int argc,char** argv)try{
    using namespace scan6;
    require(argc>=7);setup(argv[1],argv[2]);init();prepare();initSide();initTr();slice::compile();fold::setupFold();
    compileBook(argv[3],string(argv[4])+".universal");readBook(argv[4]);
    string mode=argv[5];
    if(mode=="init"){
        wavegpu::tables("tables");wavegpu::prep(argc,argv);
    }else if(mode=="pack"){
        for(int j=6;j<argc;j++)wavegpu::panel(argv[j]);
    }else if(mode=="verify"){
        for(int j=6;j<argc;j++){
            double start=now();wavegpu::replay(argv[j]);cout<<"cert_s "<<argv[j]<<" "<<now()-start<<endl;
        }
    }else require(false);
}catch(const exception& e){cerr<<e.what()<<endl;return 1;}
