// Exact pair counts for arbitrary oriented bodies, modulo site rotations.
// Compare paths on the same unknown input. Colour relabellings are excluded.
#include <algorithm>
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <map>
#include <numeric>
#include <stdexcept>
#include <tuple>
#include <vector>
using namespace std;
using B=uint8_t;
using L=uint64_t;
using P=array<B,60>;
static P moves[16],rot[12],id;
static B ok[16][16],cls[60];
struct Entry {L edges; uint32_t digits; B r,d;};
static vector<Entry> entries;
static void check(bool x){if(!x)throw runtime_error("collision model");}
static P join(const P& a,const P& b){
    P c;for(int i=0;i<60;i++)c[i]=a[b[i]];
    return c;
}
static void add(const P& a,int d,uint32_t code){
    L best=~L(0);B r=0;
    for(B j=0;j<12;j++){
        if((best>>44)<L(a[rot[j][24]]-24))continue;
        L key=0;
        for(int i=24;i<36;i++)key=key*16+a[rot[j][i]]-24;
        if(key<best){best=key;r=j;}
    }
    entries.push_back({best,code,r,B(d)});
}
static void visit(const P& a,int last,int d,int maxD,uint32_t code){
    add(a,d,code);
    if(d==maxD)return;
    for(int m=0;m<16;m++)if(!d||ok[last][m])
        visit(join(a,moves[m]),m,d+1,maxD,code|(m<<(4*d)));
}
static P action(const Entry& e){
    P a=id;
    for(int i=0;i<e.d;i++)a=join(a,moves[(e.digits>>(4*i))&15]);
    return join(a,rot[e.r]);
}
// For x*a = x*b the source colours must be constant on the cycles
// of a*b^-1. Any cycle longer than three makes agreement impossible.
static pair<int,int> type(const P& a,const P& b){
    P c{};
    for(int i=36;i<60;i++)c[b[i]]=a[i];
    int code[2]={0,0};
    for(B i=36;i<60;i++)if(c[i]){
        int k=0;
        for(B j=i;c[j];){B t=c[j];c[j]=0;j=t;++k;}
        if(k>3)return {-1,-1};
        if(k>1)code[cls[i]]+=k==2?1:10;
    }
    return {min(code[0],code[1]),max(code[0],code[1])};
}
int main(int argc,char** argv){
    check(argc==2);
    int r=stoi(argv[1]);check(r>0&&r<=6);
    iota(id.begin(),id.end(),0);
    cin.read((char*)moves,sizeof moves);cin.read((char*)rot,sizeof rot);
    cin.read((char*)ok,sizeof ok);cin.read((char*)cls,sizeof cls);
    check(cin&&cin.peek()==EOF);
    for(auto& p:moves)for(int i=36;i<60;i++)check(cls[p[i]]==cls[i]);
    for(auto& p:rot)for(int i=36;i<60;i++)check(cls[p[i]]==cls[i]);
    entries.reserve(6295329);
    visit(id,0,0,r,0);
    sort(entries.begin(),entries.end(),[](const Entry& x,const Entry& y){
        return tie(x.edges,x.d,x.digits)<tie(y.edges,y.d,y.digits);
    });
    map<tuple<int,int,int,int,int>,L> counts;
    ofstream pairs("universal.tsv");
    size_t groups=0;
    for(size_t i=0,j;i<entries.size();i=j){
        ++groups;
        j=i+1;
        while(j<entries.size()&&entries[j].edges==entries[i].edges)j++;
        if(j-i<2)continue;
        vector<P> paths;
        for(size_t k=i;k<j;k++)paths.push_back(action(entries[k]));
        for(size_t k=i;k<j;k++)for(size_t l=i;l<k;l++){
            auto& a=paths[k-i];auto& b=paths[l-i];
            check(equal(a.begin()+24,a.begin()+36,b.begin()+24));
            auto [x,y]=type(a,b);
            bool diff=!equal(a.begin(),a.begin()+24,b.begin());
            if(!x&&!y&&diff){
                for(size_t h:{l,k}){
                    auto& q=entries[h];
                    for(int m=0;m<q.d;m++)pairs<<"0123456789abcdef"[(q.digits>>(4*m))&15];
                    pairs<<'\t'<<int(q.r)<<(h==l?'\t':'\n');
                }
            }
            ++counts[{entries[k].d,entries[l].d,x,y,int(diff)}];
        }
    }
    pairs.close();check(bool(pairs));
    cout<<entries.size()<<" "<<groups<<'\n';
    for(auto& [k,v]:counts){
        auto [d,e,x,y,diff]=k;
        cout<<d<<' '<<e<<' '<<x<<' '<<y<<' '<<diff<<' '<<v<<'\n';
    }
}
