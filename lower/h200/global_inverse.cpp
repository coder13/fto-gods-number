// Replay saved solutions, union their reverse witnesses and bounded neighbours.
// Run in the directory built by global_inverse.py. No search-miss inference.
#include <algorithm>
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <map>
#include <stdexcept>
#include <string>
#include <vector>
using namespace std;
using B=uint8_t;
using U=uint16_t;
using L=uint64_t;
constexpr unsigned N=11520, G=576;
using Row=array<B,60>;
using Body=array<B,36>;
using Edge=array<B,12>;
using Corner=array<B,24>;
using Mask=array<B,N>;
using Indices=array<U,N>;
struct Action{Row p,c;};
static Row solved,moves[16],frames[12];
static Action group[G];
static Corner corners[N];
static map<Corner,U> position;
static Indices act[G],turns[16];
static bool commutes[16][16];
static void check(bool b,const char* reason){if(!b)throw runtime_error(reason);}
template<class T> void load(istream& in,T& v){
    check(bool(in.read(reinterpret_cast<char*>(&v),sizeof(v))),"short model");
}
static void model(){
    ifstream in("model",ios::binary);
    load(in,solved);load(in,moves);load(in,frames);load(in,corners);load(in,group);
    check(in.peek()==EOF,"trailing model");
    for(U i=0;i<N;i++)check(position.emplace(corners[i],i).second,"corner repeated");
    for(int a=0;a<16;a++){
        for(int b=0;b<16;b++){
            bool ok=true;
            for(int j=0;j<60;j++)ok&=moves[a][moves[b][j]]==moves[b][moves[a][j]];
            commutes[a][b]=ok;
        }
    }
    for(unsigned g=0;g<G+16;g++){
        Mask seen{};
        for(U i=0;i<N;i++){
            Corner x;
            for(int k=0;k<24;k++)x[k]=g<G ? group[g].c[corners[i][group[g].p[k]]]
                                             : corners[i][moves[g-G][k]];
            U j=position.at(x);
            check(!seen[j]++,"corner map");
            (g<G?act[g]:turns[g-G])[i]=j;
        }
    }
}
template<size_t K> static array<B,K> readhex(const string& s){
    check(s.size()==K*2,"bad hex width");
    array<B,K> out;
    for(size_t i=0;i<K;i++){
        unsigned v=0;
        for(char c:{s[2*i],s[2*i+1]}){
            check((c>='0'&&c<='9')||(c>='a'&&c<='f'),"bad hex input");
            v=16*v+(c>='a'?10+c-'a':c-'0');
        }
        check(v<60,"site limit");out[i]=B(v);
    }
    return out;
}
template<size_t K> static array<B,K> transformRow(const array<B,K>& x,U g){
    array<B,K> b;
    auto& a=group[g];
    for(size_t j=0;j<K;j++)b[j]=a.c[x[a.p[j+24]-24]];
    return b;
}
static Body moved(const Body& x,int m){
    Body t;
    for(int j=0;j<36;j++)t[j]=x[moves[m][24+j]-24];
    return t;
}
// Only actions attaining the least edge can attain the least full body.
static const vector<U>& candidates(const Body& x){
    static map<Edge,vector<U>> cache;
    Edge e;copy_n(x.begin(),12,e.begin());
    auto [it,fresh]=cache.try_emplace(e);
    if(fresh){
        Edge best=e;
        for(U g=0;g<G;g++){
            Edge y=transformRow(e,g);
            if(y<best){it->second.clear();best=y;}
            if(y==best)it->second.push_back(g);
        }
        check(!it->second.empty(),"edge orbit");
    }
    return it->second;
}
static pair<Body,U> canon(const Body& b){
    auto& a=candidates(b);
    U g=a.front();
    Body k=transformRow(b,g);
    for(size_t j=1;j<a.size();j++){
        Body v=transformRow(b,a[j]);
        if(v<k){k=v;g=a[j];}
    }
    return {k,g};
}
static vector<U> stabilizer(const Body& key){
    vector<U> h;
    for(auto g:candidates(key))if(transformRow(key,g)==key)h.push_back(g);
    check(!h.empty()&&48%h.size()==0,"body stabilizer");
    return h;
}
struct Block{
    Mask flags{};  // bit 0 supplied, bit 1 supplied within 22, bit 2 original full family
};
static map<Body,Block> bank;
struct Hit{
    Body body;
    U corner;
    bool operator<(const Hit& b)const{
        return body<b.body||(body==b.body&&corner<b.corner);
    }
};
static vector<Hit> rev;
static L replayed;
struct Plan{
    Body key;
    U g;
    Mask* dest;
};
static Plan plan(const Body& x){
    auto [key,g]=canon(x);
    return {key,g,&bank[key].flags};
}
static void mark(const Plan& p,U i,B flag){
    (*p.dest)[act[p.g][i]]|=flag;
}
static void closeMask(Mask& flags,const vector<U>& h){
    for(U g:h)if(g!=0)for(U i=0;i<N;i++)flags[act[g][i]]|=flags[i];
}
static void closeAll(){
    for(auto& [key,block]:bank)closeMask(block.flags,stabilizer(key));
}
static B spare(size_t length){
#ifdef FTO_EXTRA_RING
    return length<=21?16:0;
#else
    (void)length;
    return 0;
#endif
}
static void replay(const Body& b,U i,const string& s,const Plan& src,Plan* next){
    size_t n=s=="-"?0:s.size();
    check(n<=23,"overlong word");
    Row permutation,tmp;
    for(B j=0;j<60;j++)permutation[j]=j;
    B w[23];
    for(size_t k=0;k<n;k++){
        char c=s[k];check((c>='0'&&c<='9')||(c>='a'&&c<='f'),"bad turn");
        w[k]=c>='a'?10+c-'a':c-'0';
        auto& m=moves[w[k]];
        for(int j=0;j<60;j++)tmp[j]=permutation[m[j]];
        permutation=tmp;
    }
    Row x,goal,y;
    copy(corners[i].begin(),corners[i].end(),x.begin());
    copy(b.begin(),b.end(),x.begin()+24);
    for(int j=0;j<60;j++){
        goal[j]=x[permutation[j]];
        y[j]=solved[permutation[j]];
    }
    check(find(begin(frames),end(frames),goal)!=end(frames),"native replay");
    replayed++;
    // Original ledger rows also carry bit 3, letting us count the old
    // direct union separately from neighbours.
    mark(src,i,B((next?5:1)|(n<23?2:0)|8|spare(n)));
    Body inverseBody;copy_n(y.begin()+24,36,inverseBody.begin());
    Corner corner;copy_n(y.begin(),24,corner.begin());
    auto [key,g]=canon(inverseBody);
    rev.push_back({key,act[g][position.at(corner)]});
    if(!next)return;
    for(B m=0;m<16;m++){
        // Cost after prepending inverse(m), combining across a commuting turn.
        size_t len=n+1;
        if(n && w[0]%8==m%8)len=n-(w[0]==m);
        else if(n>1 && commutes[m^8][w[0]] && w[1]%8==m%8)len=n-(w[1]==m);
        if(len<=23)mark(next[m],turns[m][i],B((len<23?3:1)|spare(len)));
    }
}
static void full(){
    ifstream in("complete.txt");
    string tag,hex,w;
    for(int k=0;k<1448;k++){
        check(bool(in>>tag>>hex)&&tag=="FTO1","header");
        Body b=readhex<36>(hex);
        Plan p=plan(b),next[16];
        check(!((*p.dest)[0]&4),"repeated family");
        for(int m=0;m<16;m++)next[m]=plan(moved(b,m));
        for(U i=0;i<N;i++){
            check(bool(in>>w),"truncated ledger");
            replay(b,i,w,p,next);
        }
        if((k+1)%256==0)cerr<<"families "<<k+1<<endl;
    }
    check(!(in>>tag),"extra ledger");
}
static void singles(istream& in){
    string hex,w;
    while(in>>hex){
        if(hex=="END")return;
        check(bool(in>>w),"truncated singles");
        auto x=readhex<60>(hex);
        Corner c;copy_n(x.begin(),24,c.begin());
        Body b;copy_n(x.begin()+24,36,b.begin());
        replay(b,position.at(c),w,plan(b),nullptr);
    }
    throw runtime_error("missing delimiter");
}
static void spread(){
    // Snapshot the ≤22 flags. Writes in this pass only set bit zero.
    vector<const pair<const Body,Block>*> sources;
    for(auto& row:bank)if(any_of(row.second.flags.begin(),row.second.flags.end(),
            [](B v){return v&2;}))sources.push_back(&row);
    for(auto row:sources){
        auto& flags=row->second.flags;
        for(B m=0;m<16;m++){
            auto dest=plan(moved(row->first,m));
            for(U i=0;i<N;i++)if(flags[i]&2)mark(dest,turns[m][i],1);
        }
    }
    closeAll();
}
struct Count{
    L families=0,complete=0,positions=0,classes=0;
    void add(const Mask& mask,const vector<U>& h,B bit){
        L count=0,fix=0;
        for(U i=0;i<N;i++)if(mask[i]&bit)count++;
        if(!count)return;
        for(U g:h)for(U i=0;i<N;i++)if(mask[i]&bit){
            check(mask[act[g][i]]&bit,"missing stabilizer image");
            fix+=act[g][i]==i;
        }
        check(fix%h.size()==0,"nonintegral orbits");
        families++;complete+=count==N;
        positions+=count*(48/h.size());classes+=fix/h.size();
    }
    void print(string label)const{
        cout<<label<<" "<<families<<" "<<complete<<" "<<positions<<" "<<classes<<endl;
    }
};
static void report(string label,B bit=1){
    Count c;
    for(auto& [key,block]:bank)c.add(block.flags,stabilizer(key),bit);
    c.print(label);
}
static void mergeInverse(){
    sort(rev.begin(),rev.end());
    Count c,all;
    ofstream out("completed.tsv");
    ofstream gaps("gaps.tsv");
    array<L,49> positionMass{},closedAtOrder{},partlyAtOrder{};
    auto combine=[&](const Body& key,const Mask& rows,const vector<U>& h){
        L n=all.complete;all.add(rows,h,1);
        // A corner row has full stabilizer equal to the subgroup of the
        // body stabilizer fixing it. Count actual positions before dividing
        // by the size of their full-state orbit.
        if(h.size()==1){
            for(B x:rows)if(x&1)positionMass[1]+=48;
        }else{
            array<unsigned,49> left{},known{};
            for(U i=0;i<N;i++){
                unsigned k=0;
                for(U g:h)k+=act[g][i]==i;
                check(k && h.size()%k==0,"full stabilizer order");
                if(rows[i]&1){positionMass[k]+=48/h.size();++known[k];}
                else ++left[k];
            }
            // Last two columns use a threshold (order >= k), even when
            // several stabilizer orders occur in this same family.
            unsigned missing=0,found=0;
            for(unsigned k=48;k>=2;k--){
                missing+=left[k];found+=known[k];
                if(found){
                    if(!missing)++closedAtOrder[k];
                    else ++partlyAtOrder[k];
                }
            }
        }
        if(all.complete!=n){
            for(auto x:key)out<<"0123456789abcdef"[x>>4]<<"0123456789abcdef"[x&15];
            out<<"\t"<<h.size()<<"\t"<<((rows[0]&4)?"original":"derived")<<"\n";
        }else if(h.size()>1 || count_if(rows.begin(),rows.end(),[](B v){return v&1;})>=N-128){
            // One representative of each missing corner orbit. Closing all
            // these representatives closes the family by its stabilizer.
            vector<U> missing;
            unsigned absent=0;
            for(U i=0;i<N && missing.size()<=128;i++)if(!(rows[i]&1)){
                ++absent;
                if(none_of(h.begin(),h.end(),[&](U g){return act[g][i]<i;}))
                    missing.push_back(i);
            }
            if(missing.size()<=128){
                check(!missing.empty() && missing.size()<=absent &&
                      absent<=missing.size()*h.size(),"missing orbit mass");
                for(auto x:key)gaps<<"0123456789abcdef"[x>>4]<<"0123456789abcdef"[x&15];
                gaps<<'\t'<<h.size()<<'\t'<<absent;
                for(auto i:missing)gaps<<'\t'<<i;
                gaps<<'\n';
            }
        }
    };
    auto j=bank.begin();
    for(size_t i=0;i<rev.size();){
        auto& key=rev[i].body;
        while(j!=bank.end()&&j->first<key){
            combine(j->first,j->second.flags,stabilizer(j->first));j++;
        }
        auto h=stabilizer(key);
        Mask flags{};
        do{flags[rev[i++].corner]=1;}while(i<rev.size()&&rev[i].body==key);
        closeMask(flags,h);
        c.add(flags,h,1);
        if(j!=bank.end()&&j->first==key){
            for(U k=0;k<N;k++)flags[k]|=j->second.flags[k];
            j++;
        }
        combine(key,flags,h);
    }
    for(;j!=bank.end();j++)combine(j->first,j->second.flags,stabilizer(j->first));
    out.close();check(bool(out),"body output");
    gaps.close();check(bool(gaps),"gap output");
    ofstream strata("strata.tsv");
    closedAtOrder[1]=all.complete;
    partlyAtOrder[1]=all.families-all.complete;
    L positions=0,classes=0;
    for(unsigned k=1;k<=48;k++)if(positionMass[k]){
        check(48%k==0 && positionMass[k]%(48/k)==0,"nonintegral stratum");
        positions+=positionMass[k];classes+=positionMass[k]/(48/k);
        strata<<k<<'\t'<<positionMass[k]<<'\t'<<positionMass[k]/(48/k)
              <<'\t'<<closedAtOrder[k]<<'\t'<<partlyAtOrder[k]<<'\n';
    }
    strata.close();check(bool(strata)&&positions==all.positions&&classes==all.classes,"strata");
    c.print("inverse");all.print("union");
}
#ifndef FTO_TRACE_ONLY
int main(){
    model();
    rev.reserve(17000000);
    full();closeAll();
    report("catalogue",4);
    report("one_step");
    ifstream in("individual.tsv");
    singles(in);closeAll();report("prior",8);singles(in);closeAll();report("direct",8);
    string extra;check(!(in>>extra),"extra input");
    closeAll();report("plus_individual");
    spread();report("two_steps");
    mergeInverse();
    cerr<<"checked "<<replayed<<" solutions"<<endl;
}
#endif
