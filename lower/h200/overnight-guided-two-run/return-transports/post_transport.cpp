// Extend the existing 16-move transport with a charged, destination-local
// edge-kernel word. All target edge buckets already occur in routes.bin.
#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <cstdio>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <string>
#include <unordered_map>
#include <vector>
#include <zlib.h>
using namespace std;
using B=uint8_t;using U=uint32_t;using L=uint64_t;
constexpr U C=11520,P=369600,A=4608,ROW=C/4;
using Corner=array<B,24>;
struct Hash{size_t operator()(const Corner& a)const{L h=1469598103934665603ULL;for(B b:a){h^=b;h*=1099511628211ULL;}return h;}};
struct Action{Corner pos,col;};
struct Route{U q,s,e,r,a;};
void need(bool ok,const char* msg){if(!ok)throw runtime_error(msg);}
template<class T>vector<T> read(const string& path){
    ifstream f(path,ios::binary|ios::ate);need(bool(f),"open input");auto n=f.tellg();
    need(n>=0&&size_t(n)%sizeof(T)==0,"input size");vector<T> a(size_t(n)/sizeof(T));
    f.seekg(0);f.read((char*)a.data(),n);need(bool(f),"input read");return a;
}
struct Kernel{
    U cost;array<uint16_t,C> corner;array<array<U,256>,3> lut{};
    U apply(U x)const{return lut[0][x&255]|lut[1][(x>>8)&255]|lut[2][x>>16];}
};
struct Counts{L raw=0,distinct23=0,distinct22=0,over23=0,over22=0;};
int main(int argc,char**argv)try{
    need(argc==6||argc==7,"routes-dir palettes.bin kernel.tsv cheap.ledger.gz source-union.ledger.gz [heldout.bin]");
    auto start=chrono::steady_clock::now();string dir=argv[1];
    auto corners=read<Corner>(dir+"/corners.bin");auto actions=read<Action>(dir+"/actions.bin");
    auto routes=read<Route>(dir+"/routes.bin");auto named=read<B>(argv[2]);
    need(corners.size()==C&&actions.size()==A&&routes.size()==110592&&named.size()==24*12,"dimensions");
    ifstream ef(dir+"/edges.bin",ios::binary|ios::ate);auto eb=ef.tellg();
    need(eb>0&&eb%12==0,"edges");U ne=U(eb/12);
    unordered_map<Corner,U,Hash> ci;ci.reserve(2*C);
    for(U i=0;i<C;i++)need(ci.emplace(corners[i],i).second,"corner duplicate");
    vector<uint16_t> forward(size_t(A)*C),reverse(size_t(A)*C);
    for(U a=0;a<A;a++){
        array<bool,C> seen{};
        for(U c=0;c<C;c++){
            Corner z;for(U j=0;j<24;j++)z[j]=actions[a].col[corners[c][actions[a].pos[j]]];
            auto it=ci.find(z);need(it!=ci.end()&&!seen[it->second],"route corner action");
            U v=it->second;seen[v]=true;forward[size_t(a)*C+c]=v;reverse[size_t(a)*C+v]=c;
        }
    }
    vector<vector<Route>> byq(P);unordered_map<L,Route> back;back.reserve(routes.size()*2);
    auto bodykey=[&](U s,U e,U r){return (L(s)*ne+e)*P+r;};
    for(auto r:routes){
        need(r.q<P&&r.s<24&&r.e>0&&r.e<ne&&r.r<P&&r.a<A,"route bounds");
        byq[r.q].push_back(r);need(back.emplace(bodykey(r.s,r.e,r.r),r).second,"nonunique body route");
    }
    const U fixed[12]={45,46,47,48,49,50,54,55,56,57,58,59};
    const U freepos[12]={36,37,38,39,40,41,42,43,44,51,52,53};
    array<int,60> digit;digit.fill(-1);
    digit[36]=0;digit[37]=1;digit[38]=2;digit[41]=3;
    vector<U> codes,rank(1<<24,UINT32_MAX);codes.reserve(P);
    for(U v=0;v<(1<<24);v++){
        U lo=v&0x555555,hi=(v>>1)&0x555555;
        if(__builtin_popcount((~lo&~hi)&0x555555)!=3||__builtin_popcount((lo&~hi)&0x555555)!=3||
           __builtin_popcount((~lo&hi)&0x555555)!=3||__builtin_popcount((lo&hi)&0x555555)!=3)continue;
        rank[v]=codes.size();codes.push_back(v);
    }
    need(codes.size()==P,"palette ranks");
    array<int,60> fi,fr;fi.fill(-1);fr.fill(-1);
    for(U j=0;j<12;j++){fi[fixed[j]]=j;fr[freepos[j]]=j;}
    array<vector<Kernel>,24> kernels;
    ifstream kin(argv[3]);need(bool(kin),"kernel open");U cost;string word,hex;
    while(kin>>cost>>word>>hex){
        if(cost!=4&&cost!=5)continue;
        need(hex.size()==120,"kernel hex");array<B,60> p;
        for(U j=0;j<60;j++)p[j]=stoul(hex.substr(2*j,2),nullptr,16);
        for(U j=24;j<36;j++)need(p[j]==j,"kernel edge");
        for(U s=0;s<24;s++){
            bool ok=true;
            for(U j=0;j<12;j++){
                int k=fi[p[fixed[j]]];if(k<0||named[s*12+k]!=named[s*12+j])ok=false;
            }
            if(!ok)continue;
            Kernel g{};g.cost=cost;
            for(U j=0;j<12;j++){
                int src=fr[p[freepos[j]]];need(src>=0,"kernel center");
                for(U v=0;v<256;v++)g.lut[src/4][v]|=((v>>(2*(src%4)))&3)<<(2*j);
            }
            for(U c=0;c<C;c++){
                Corner z;for(U j=0;j<24;j++)z[j]=corners[c][p[j]];
                auto it=ci.find(z);need(it!=ci.end(),"kernel corner");g.corner[c]=it->second;
            }
            kernels[s].push_back(std::move(g));
        }
    }
    for(auto& ks:kernels){U n4=0,n5=0;for(auto& g:ks){n4+=g.cost==4;n5+=g.cost==5;}need(n4>=48&&n5>=48,"kernel census");}
    vector<L> held;if(argc==7){held=read<L>(argv[6]);sort(held.begin(),held.end());}
    vector<L> keys;keys.reserve(12000000);constexpr size_t CAP=160000000;
    array<Counts,24> counts{};
    gzFile src=gzopen(argv[4],"rb");need(src!=nullptr,"source open");
    vector<B> buf(128*ROW);L sourceCells=0,routeHits=0;
    for(U q=0;q<P;){
        U n=min<U>(128,P-q),sz=n*ROW;need(gzread(src,buf.data(),sz)==int(sz),"source read");
        for(U j=0;j<n;j++){
            auto& rr=byq[q+j];if(rr.empty())continue;
            const B* row=buf.data()+j*ROW;
            for(U b=0;b<ROW;b++){
                B value=row[b];if(!(value&0xaa))continue;
                for(U k=0;k<4;k++){
                    U v=(value>>(2*k))&3;if(v<2)continue;U c=4*b+k;sourceCells++;
                    for(auto r:rr){
                        routeHits++;U c0=forward[size_t(r.a)*C+c],code=codes[r.r];
                        for(auto& g:kernels[r.s]){
                            if(g.cost==5&&v<3)continue;
                            U tier=(v==3&&g.cost==4)?2:1;
                            U dest=rank[g.apply(code)];need(dest<P,"center rank");
                            L key=(bodykey(r.s,r.e,dest)*C)+g.corner[c0];
                            need(keys.size()<CAP,"candidate cap");keys.push_back((key<<2)|tier);
                            counts[r.s].raw++;
                        }
                    }
                }
            }
        }
        q+=n;
        if(chrono::duration<double>(chrono::steady_clock::now()-start).count()>600)throw runtime_error("time cap");
    }
    B extra;need(gzread(src,&extra,1)==0&&gzclose(src)==Z_OK,"source end");
    sort(keys.begin(),keys.end());
    for(L h:held){
        auto it=lower_bound(keys.begin(),keys.end(),h&~L(3));bool ok=false;
        for(;it!=keys.end()&&(*it>>2)==(h>>2);++it)ok|=(*it&3)>=(h&3);
        need(ok,"heldout membership");
    }
    // Source union uses 0 absent, 1 <=23, 2 <=22, 3 <=21.
    vector<B> packed((L(P)*C+3)/4);gzFile base=gzopen(argv[5],"rb");need(base!=nullptr,"baseline open");
    for(size_t i=0;i<packed.size();i+=1<<20){
        U n=min<size_t>(1<<20,packed.size()-i);need(gzread(base,packed.data()+i,n)==int(n),"baseline read");
    }
    need(gzread(base,&extra,1)==0&&gzclose(base)==Z_OK,"baseline end");
    for(size_t i=0;i<keys.size();){
        L key=keys[i]>>2;U tier=0;
        do{tier=max<U>(tier,keys[i]&3);i++;}while(i<keys.size()&&(keys[i]>>2)==key);
        U c=key%C;L bkey=key/C;U r=bkey%P;bkey/=P;U e=bkey%ne;U s=bkey/ne;
        need(s<24&&e>0&&e<ne,"key bounds");auto& n=counts[s];n.distinct23++;n.distinct22+=tier>=2;
        auto it=back.find(bodykey(s,e,r));U old=0;
        if(it!=back.end()){
            auto rt=it->second;U c0=reverse[size_t(rt.a)*C+c];L ix=L(rt.q)*C+c0;
            U v=(packed[ix>>2]>>(2*(ix&3)))&3;old=v==3?2:v==2?1:0;
        }
        n.over23+=old>=1;n.over22+=old>=2&&tier>=2;
    }
    cout<<"{\"source_cells_in_routed_rows\":"<<sourceCells<<",\"source_route_hits\":"<<routeHits
        <<",\"raw_records\":"<<keys.size()<<",\"heldout_checks\":"<<held.size()<<",\"targets\":[";
    for(U s=0;s<24;s++){
        auto n=counts[s];cout<<(s?",":"")<<"{\"slice\":"<<s<<",\"raw\":"<<n.raw
            <<",\"distinct23\":"<<n.distinct23<<",\"distinct22\":"<<n.distinct22
            <<",\"overlap23\":"<<n.over23<<",\"overlap22\":"<<n.over22
            <<",\"new23\":"<<n.distinct23-n.over23<<",\"new22\":"<<n.distinct22-n.over22<<"}";
    }
    cout<<"],\"seconds\":"<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<"}\n";
}catch(const exception& e){cerr<<e.what()<<"\n";return 1;}
