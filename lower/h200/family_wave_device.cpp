#define FAMILY_STRIP_SCAN_LIBRARY
#include "family_wave_strip_scan.cpp"
#include "family_wave_device.hpp"
#include <memory>
namespace wavegpu {
using namespace scan6;
Word pack(const MapA& p){
    Word v=0;for(UInt j=0;j<12;j++)v|=Word(p.site[j])<<(4*j);return v;
}
void save(const string& file,const void* buf,size_t bytes){
    ofstream out(file,ios::binary);
    out.write((const char*)buf,bytes);out.close();require(bool(out));
}
void tables(const char* name){
    unique_ptr<Tables> t(new Tables{});
    for(UInt i=0;i<8;i++){
        for(UInt j=0;j<NC;j++){
            auto& p=fold::forward[i][j];t->map[i][j]=pack(p);t->next[i][j]=p.c;
        }
        t->face[i]=fold::laneB[i];t->bmap[i]=pack(fold::brow[i]);
        t->symA[i]=pack(sym[i].row[0]);t->symB[i]=pack(sym[i].row[1]);
        for(UInt k=0;k<1024;k++)t->flags[i][k]=fold::plans[i][k>>8][k&255][2];
        for(UInt k=0;k<lim;k++)t->canon[i][k]=scan6::table[k][i];
    }
    for(UInt i=0;i<NC;i++){
        t->ap[i]=pack(aa[i]);t->inv[i]=invCore[i];
        for(UInt j=0;j<8;j++)t->arc[i][j]=arc[i][j];
        auto& v=keep[0][0][i];
        t->off[i+1]=t->off[i]+v.size();require(t->off[i+1]<=109125);
        copy(v.begin(),v.end(),t->keep+t->off[i]);
        for(UInt j=0;j<NC;j++)t->prod[i][j]=fast(i,j);
    }
    require(t->off[NC]==109125);
    copy(unit.begin(),unit.end(),t->unit);
    copy(far.begin(),far.end(),t->tail);
    copy_n(cost,H,t->cost);
    for(UInt i=0;i<81;i++)copy_n(diff[i],81,t->diff[i]);
    for(UInt i=0;i<lim;i++)t->range[i]={spans[i].start,spans[i].count};
    for(UInt i=0;i<scan6::rules.size();i++)t->rule[i]={scan6::rules[i].j,scan6::rules[i].k};
    for(UInt i=0;i<choices.size();i++){
        auto& r=choices[i];t->cond[i].n=r.n;
        copy_n(r.eq.begin(),32,t->cond[i].eq);
    }
    save(name,t.get(),sizeof(Tables));
}
void panel(string file){
    double start=now();Site edge;
    auto data=read(file,4,-1,edge,true,1);
    ifstream in(file,ios::binary);
    vector<SourceRow> out(data.size());vector<L> buf(65536);
    for(UInt k=0;k<data.size();k+=buf.size()){
        UInt n=min<UInt>(buf.size(),data.size()-k);
        require(bool(in.read((char*)buf.data(),n*8)));
        for(UInt j=0;j<n;j++){
            L x=buf[j];bool normal=(x>>60)==13;
            for(int h=1;normal&&h<13;h++)normal=ok[(x>>(4*h))&15][(x>>(4*h-4))&15];
            out[k+j]={order(data[k+j]),x};
            // Replace the old cost field with the normal flag.
            out[k+j].v=(out[k+j].v&~3ULL)|normal;
        }
    }
    save(file+".packed",out.data(),out.size()*sizeof(SourceRow));
    cout<<"packed "<<file<<" count "<<out.size()<<" seconds "<<now()-start<<endl;
}
void replay(string file){
    ifstream f(file,ios::binary);
    Hit h;vector<Answer> ans;
    while(f.read((char*)&h,sizeof h)){
        require(h.lane<8&&h.rule<scan6::rules.size());
        auto r=scan6::rules[h.rule];ans.push_back({h.token,h.lane,r.j,r.k});
    }
    require(f.eof()&&!f.gcount());
    sort(ans.begin(),ans.end(),[](auto a,auto b){return tie(a.lane,a.token)<tie(b.lane,b.token);});
    ofstream out(file+".txt");
    for(auto x:ans)emit(out,x);
    out.close();require(bool(out));cout<<"verified "<<ans.size()<<endl;
}
}
#ifndef WAVE_DEVICE_HOST_LIBRARY
int main(int argc,char** argv)try{
    using namespace scan6;
    require(argc==8);setup(argv[1],argv[2]);init();prepare();initSide();initTr();slice::compile();fold::setupFold();
    compileBook(argv[3],string(argv[4])+".universal");readBook(argv[4]);
    if(string(argv[5])=="pack"){
        wavegpu::tables("tables");cout<<"tables_s "<<now()<<endl;
        for(int j=6;j<8;j++)wavegpu::panel(argv[j]);
    }else{
        require(string(argv[5])=="verify");for(int j=6;j<8;j++)wavegpu::replay(argv[j]);
    }
}catch(const exception& e){cerr<<e.what()<<endl;return 1;}
#endif
