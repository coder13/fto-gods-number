// Reuse a solution at other corner assignments by replacing any short
// segment which has the same action on the arriving coloured body.
#define FTO_TRACE_ONLY
#include "global_inverse.cpp"
#include <chrono>
#include <numeric>
#include <sstream>
#include <set>
#include <tuple>
using Clock=chrono::steady_clock;
using Seq=vector<B>;
static int depth;
static B conjugate[G][16];
static string digits="0123456789abcdef";
static string fmt(const Seq& v){
    string s;for(B m:v)s+=digits[m];return s.empty()?"-":s;
}
static Seq parse(const string& s){
    Seq v;if(s!="-")for(char c:s){
        auto k=digits.find(c);check(k<16,"digit");v.push_back(B(k));
    }
    check(v.size()<=23,"length");return v;
}
static void add(Seq& v,B m){
    int j=int(v.size())-1;
    while(j>=0&&v[j]%8!=m%8&&commutes[v[j]][m])--j;
    if(j<0||v[j]%8!=m%8)v.push_back(m);
    else if(v[j]==m)v[j]^=8;
    else v.erase(v.begin()+j);
}
struct Entry {L key; unsigned code; array<B,24> centers;};
static vector<Entry> records;
static vector<unsigned> indexByCode;
static L edgeKey(const Body& b){
    L k=0;for(int i=0;i<12;i++)k=k*16+b[i]-24;return k;
}
static void generate(const Body& b,int prev,int d,unsigned code){
    auto& rec=records.emplace_back();
    rec.key=edgeKey(b);rec.code=code;
    for(unsigned j=0;j<24;j++)rec.centers[j]=b[12+j]-24;
    if(d==depth)return;
    for(int m=0;m<16;m++)
        if(!d||(m%8!=prev%8&&(m%8>prev%8||!commutes[prev][m])))
            generate(moved(b,m),m,d+1,16*code+m);
}
static void setup(){
    model();
    for(U g=0;g<G;g++)for(B a=0;a<16;a++){
        auto& p=group[g].p;
        int n=0;
        for(B m=0;m<16;m++){
            int j=0;
            while(j<60&&moves[a][p[j]]==p[moves[m][j]])j++;
            if(j==60){conjugate[g][a]=m;++n;}
        }
        check(n==1,"conjugation");
    }
    Body id;iota(id.begin(),id.end(),24);
    generate(id,-1,0,1);
    sort(records.begin(),records.end(),[](Entry a,Entry b){return tie(a.key,a.code)<tie(b.key,b.code);});
    indexByCode.assign(2u<<(depth*4),~0u);
    for(unsigned i=0,j;i<records.size();i=j){
        j=i;
        while(j<records.size()&&records[j].key==records[i].key){
            indexByCode[records[j].code]=i;++j;
        }
    }
}
static Seq decode(unsigned code){
    Seq v;
    while(code>1){v.push_back(code%16);code/=16;}
    reverse(v.begin(),v.end());return v;
}
static bool replay(const Body& b,U i,const Seq& v){
    Body y=b;
    for(B m:v){y=moved(y,m);i=turns[m][i];}
    for(auto& f:frames)if(equal(y.begin(),y.end(),f.begin()+24)
        &&equal(corners[i].begin(),corners[i].end(),f.begin()))return true;
    return false;
}
struct Want {U i; Seq answer;};
static L probes,matched,universal,attempts,improvements,initial;
struct Search {
    Body b;
    vector<U> stab;
    Mask gaps{},best{};
    vector<pair<U,Seq>> next;
    map<U,Want> targets;
    bool offer(U i,const Seq& v){
        if(v.size()>21||v.size()>=best[i])return false;
        best[i]=B(v.size());
        if(gaps[i]){
            for(U h:stab){
                auto it=targets.find(act[h][i]);
                if(it==targets.end())continue;
                if(!it->second.answer.empty()&&it->second.answer.size()<=v.size())continue;
                Seq u;
                for(B m:v)u.push_back(conjugate[h][m]);
                check(replay(b,it->first,u),"new solution");
                it->second.answer=std::move(u);
            }
        }
        ++improvements;
        return true;
    }
    void rewrite(U source,const Seq& v,int stage){
        if(v.size()>23)return;
        Body before=b;U pos=source;
        for(unsigned start=0;start<=v.size();start++){
            unsigned code=1;
            Body end=before;U at=pos;
            for(unsigned n=0;n<=unsigned(depth)&&start+n<=v.size();n++){
                if(n){
                    B a=v[start+n-1];code=code*16+a;
                    end=moved(end,a);at=turns[a][at];
                }
                int limit=21-int(v.size())+int(n);
                if(limit<0)continue;
                unsigned slot=indexByCode[code];
                // A nonnormal sequence may have commuting turns in the other order.
                if(slot==~0u){
                    Seq normalized;
                    for(unsigned l=start;l<start+n;l++){
                        B m=v[l];
                        normalized.push_back(m);
                        if(normalized.size()>1){
                            auto j=normalized.size()-2;
                            if(normalized[j]%8>m%8&&commutes[normalized[j]][m])
                                swap(normalized[j],normalized[j+1]);
                        }
                    }
                    unsigned k=1;for(B a:normalized)k=16*k+a;
                    slot=indexByCode[k];check(slot!=~0u,"normal segment");
                    code=k;
                }
                for(unsigned j=slot;j<records.size()&&records[j].key==records[slot].key;j++){
                    auto alt=records[j].code;
                    if(alt==code)continue;
                    if(limit<depth&&alt>=(2u<<(4*limit)))break;
                    ++probes;
#ifdef FTO_WAVE_DIRECT
                    auto u=decode(alt);
                    Body y=before;
                    for(B a:u)y=moved(y,a);
                    if(y!=end)continue;
#else
                    const auto& permutation=records[j].centers;
                    unsigned site=0;
                    while(site<24&&before[permutation[site]]==end[12+site])++site;
                    if(site!=24)continue;
                    auto u=decode(alt);
#endif
                    ++matched;
                    U k=at;
                    for(auto it=u.rbegin();it!=u.rend();++it)k=turns[*it^8][k];
                    for(unsigned l=start;l;l--)k=turns[v[l-1]^8][k];
                    if(k==source)continue;
                    Body x0,x1;
                    iota(x0.begin(),x0.end(),24);x1=x0;
                    for(B a:u)x0=moved(x0,a);
                    for(unsigned l=start;l<start+n;l++)x1=moved(x1,v[l]);
                    universal+=x0==x1;
                    ++attempts;
                    Seq w(v.begin(),v.begin()+start);
                    for(B a:u)add(w,a);
                    for(unsigned l=start+n;l<v.size();l++)add(w,v[l]);
                    if(offer(k,w)&&stage<2)next.emplace_back(k,std::move(w));
                }
            }
            if(start<v.size()){
                before=moved(before,v[start]);pos=turns[v[start]][pos];
            }
        }
    }
    void process(istream& in,U g){
        best.fill(24);
        string raw;
        vector<pair<U,Seq>> work;
        for(U i=0;i<N;i++){
            check(bool(in>>raw),"ledger");
            Seq v;
            for(B m:parse(raw))add(v,conjugate[g][m]);
            U j=act[g][i];
            check(replay(b,j,v),"input solution");
            offer(j,v);
            work.emplace_back(j,std::move(v));
        }
        for(auto& [i,target]:targets)initial+=!target.answer.empty();
        for(int stage=0;stage<3;stage++){
            for(auto& [i,v]:work)rewrite(i,v,stage);
            work.clear();work.swap(next);
            if(work.empty())break;
        }
    }
};
int main(int argc,char** argv)try{
    check(argc==5,"priority.tsv feed.txt depth count");
    depth=stoi(argv[3]);int count=stoi(argv[4]);
    check(depth>=2&&depth<=6&&count>=1&&count<=82,"options");
    auto t=Clock::now();
    setup();
    cerr<<"setup "<<records.size()<<" seconds "<<chrono::duration<double>(Clock::now()-t).count()<<endl;
    t=Clock::now();
    map<Body,Search> jobs;
    ifstream in(argv[1]),feed(argv[2]);
    string s,k,gaps,tag;
    check(bool(getline(in,s)),"header");
    for(int i=0;i<count;i++){
        check(bool(getline(in,s)),"priority");
        istringstream r(s);
        int n,added,missing;
        check(bool(r>>n>>added>>missing>>k>>gaps),"entry");
        auto b=readhex<36>(k);
        auto& job=jobs[b];job.b=b;job.stab=stabilizer(b);
        replace(gaps.begin(),gaps.end(),',',' ');
        istringstream ids(gaps);
        U index;
        while(ids>>index){
            check(index<N&&!job.gaps[index],"gap");
            job.targets[index]={index,{}};
            for(U h:job.stab)job.gaps[act[h][index]]=1;
        }
        check(int(job.targets.size())==n&&accumulate(job.gaps.begin(),job.gaps.end(),0)==missing,"gaps");
    }
    int active=0,holes=0,found=0;
    while(feed>>tag>>k){
        check(tag=="FTO1","feed");
        auto [b,g]=canon(readhex<36>(k));
        if(!jobs.count(b)){
            for(U i=0;i<N;i++)check(bool(feed>>s),"skip source");
            continue;
        }
        auto& job=jobs.at(b);++active;
        job.process(feed,g);
        for(auto& [i,target]:job.targets){
            holes++;
            if(target.answer.empty())continue;
            found++;
            for(auto x:b)cout<<digits[x/16]<<digits[x%16];
            cout<<'\t'<<i<<'\t'<<fmt(target.answer)<<'\n';
        }
        jobs.erase(b);
    }
    check(feed.eof()&&active>0&&(count!=82||active==79),"incomplete feed");
    cerr<<"sources "<<active<<" missing "<<holes<<" found "<<found<<" initial "<<initial
        <<" trials "<<probes<<" body "<<matched<<" alternatives "<<attempts
        <<" universal "<<universal<<" offers "<<improvements<<" seconds "
        <<chrono::duration<double>(Clock::now()-t).count()<<endl;
}catch(const exception& e){cerr<<e.what()<<endl;return 1;}
