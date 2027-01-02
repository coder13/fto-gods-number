// Rectangles of normal setups and finishes sharing unnamed centre triples.
// A prefix maps every finish to a full start. The boundary may cancel.
#define FAMILY_NAMES_LIBRARY
#include "family_wave_names.cpp"
#include <unordered_map>
#include <map>
using namespace names;
using Sites=array<B,24>;
using Path=uint64_t;
static State id;
static Sites pull[16];
static Sites centres(const State& x){
    Sites y;copy_n(x.begin()+36,24,y.begin());return y;
}
static Sites moveSites(const Sites& x,int m){
    Sites y;
    for(int j=0;j<24;j++)y[j]=x[pull[m][j]];
    return y;
}
static L keyOf(const Sites& x){
    B dict[8]{};int n=0;L v=0;
    // Use the first 21 as a filter. Compare all 24 sites after a hit.
    for(int j=0;j<21;j++){
        auto& k=dict[x[j]-36];
        if(!k)k=++n;
        v=(v<<3)|(k-1);
    }
    return v;
}
static Sites canonical(const Sites& x){
    B dict[8]{};int n=0;Sites y;
    for(int j=0;j<24;j++){
        auto& k=dict[x[j]-36];
        if(!k)k=++n;
        y[j]=k-1;
    }
    check(n==8,"palette size");return y;
}
static State back(State x,const string& path){
    for(auto it=path.rbegin();it!=path.rend();++it)x=moveState(x,hexDigit(*it)^8);
    return x;
}
static string word(L code,int len){
    string s;
    for(int i=0;i<len;i++){s+=hexes[code&15];code>>=4;}
    return s;
}
struct CentreJoin{
    struct Node{L key;U code,next;};
    vector<Node> records;
    vector<U> head;
    vector<string> answers;
    int left,right;
    string start;
    bool shortOK;
    Sites a,b;
    U slot(L k)const{return (k*0x9e3779b97f4a7c15ULL)>>(right==6?41:44);}
    void build(Sites x,U code,int d){
        if(d==right||shortOK){
            L k=keyOf(x);auto& h=head[slot(k)];
            records.push_back({k,code|(U(d)<<28),h});
            h=records.size();
        }
        if(d==right)return;
        for(int m=0;m<16;m++)if(!d||allowTurn[m][code&15])
            build(moveSites(x,m^8),16*code+m,d+1);
    }
    void probe(Sites x,U code,int d,int last){
        if(d==left||shortOK){
            L k=keyOf(x);
            for(auto j=head[slot(k)];j;j=records[j-1].next){
                auto& r=records[j-1];
                int n=r.code>>28;
                if(k!=r.key||(d&&n!=right)||(last>=0&&n&&!allowTurn[last][r.code&15]))continue;
                string s=word(r.code,n);
                Sites y=b;
                for(auto it=s.rbegin();it!=s.rend();it++)y=moveSites(y,hexDigit(*it)^8);
                if(canonical(x)==canonical(y))answers.push_back(start+word(code,d)+s);
            }
        }
        if(d==left)return;
        for(int m=0;m<16;m++)if(last<0||allowTurn[last][m])
            probe(moveSites(x,m),code|(U(m)<<(4*d)),d+1,m);
    }
    CentreJoin(const State& root,const State& mid,const string& opening,bool tails):
        head(1u<<(tails?20:23)),left(tails?4:6),right(tails?5:6),start(opening),shortOK(tails),
        a(centres(root)),b(centres(mid)){
        records.reserve(tails?486945:5808384);
        build(b,0,0);check(records.size()==(tails?486945:5808384),"index size");
        for(char m:start)a=moveSites(a,hexDigit(m));
        probe(a,0,0,start.empty()?-1:hexDigit(start.back()));
    }
};
static void setup(){
    names::init();
    iota(id.begin(),id.end(),0);
    for(int m=0;m<16;m++)for(int j=0;j<24;j++){
        int t=turn[m][36+j];check(t>=36&&t<60,"centres");pull[m][j]=t-36;
    }
}
static void generate(const string& src,const string& dst){
    auto in=names::inputs(src.c_str());
    ofstream out(dst);
    for(int i=0;i<int(in.size());i++){
        auto& q=in[i];check(q.prefix.size()==14&&q.radius==9,"split");
        auto t=Clock::now();
        auto tails=CentreJoin(q.mid,solved,"",true).answers;
        double a=ms(t);
        auto prefixes=CentreJoin(q.root,q.mid,q.prefix.substr(0,2),false).answers;
        check(find(prefixes.begin(),prefixes.end(),q.prefix)!=prefixes.end(),"planted setup");
        cout<<"row "<<i<<" prefixes "<<prefixes.size()<<" tails "<<tails.size()<<" paths "
            <<L(prefixes.size())*tails.size()<<" tails_ms "<<a<<" setup_ms "<<ms(t)-a<<endl;
        out<<i<<" "<<prefixes.size()<<" "<<tails.size()<<"\n";
        for(auto& s:prefixes)out<<s<<"\n";
        for(auto& s:tails)out<<(s.empty()?"-":s)<<"\n";
    }
    out.close();check(bool(out),"output");
}
#ifndef PRODUCT_LIBRARY
int main(int argc,char** argv)try{
    check(argc==3,"queries output");setup();generate(argv[1],argv[2]);return 0;
}catch(exception& e){cerr<<e.what()<<endl;return 1;}
#endif
