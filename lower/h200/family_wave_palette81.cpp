// Compile conditional shortcuts on unnamed palettes. One pair of
// colour signatures determines the entire set of repaired actions.
#define FAMILY_OFFSETS_LIBRARY
#include "family_wave_offsets.cpp"
namespace cover81 {
using namespace wheel;
struct Test {
    vector<pair<U,U>> eq;
    bool pass(U x)const{
        for(auto [i,j]:eq)if(((x>>i)^(x>>j))&3)return false;
        return true;
    }
};
struct Repair{U h,k,x,y;string path;};
vector<Test> conditions[2];
vector<Repair> all;
vector<U> options[2][Len];
U at[H];
string unhex(string w){
    string out;
    for(auto c:w){
        U k=string("0123456789abcdef").find(c);require(k<16);out+=char(k);
    }
    return out;
}
void readRules(const string& path){
    for(U i=0;i<Len;i++)at[miss[i]]=i;
    map<Row<12>,U> idOf[2];
    auto cond=[&](U s,const Site& p){
        auto row=s?bx:multi::ix;Row<12> labels;
        Test test;
        for(U i=0;i<12;i++){
            U j=row[i],k=j;
            do{k=min(k,j);j=p[j];}while(j!=row[i]);
            U l=find(row,row+12,k)-row;require(l<12);labels[i]=l;
            if(i!=l)test.eq.push_back({2*i,2*l});
        }
        auto [it,fresh]=idOf[s].emplace(labels,idOf[s].size());
        if(fresh)conditions[s].push_back(test);
        return it->second;
    };
    ifstream f(path);require(bool(f));U k,h;string w,z;
    while(f>>k){
        require(bool(f>>h>>w>>z)&&k<2&&h<H&&cost[h]>9+k);
        string repl=unhex(z);
        require(unhex(w)==original(h)&&repl.size()<=10+k);
        Site target=applyMove(core[h/T],offset[h%T]);
        Site p=a.moves[8];for(B m:repl)p=applyMove(p,a.moves[m]);
        auto rel=applyMove(p,inv(target));
        require(equal(rel.begin(),rel.begin()+36,id.begin()));
        for(U i=36;i<60;i++)require((find(bx,bx+12,i)!=bx+12)==(find(bx,bx+12,rel[i])!=bx+12));
        U x=cond(0,rel),y=cond(1,rel);
        options[k][at[h]].push_back(all.size());
        all.push_back({h,k,x,y,repl});
    }
    require(f.eof()&&all.size()==8052);
}
struct Palette{
    vector<S> lookup;
    vector<vector<U>> pass;
    vector<U> rep;
    void init(U s){
        lookup.assign(1<<24,65535);
        map<vector<U>,U> tags;
        auto& v=conditions[s];
        pass.resize(v.size());U n=0;
        Row<12> digits{0,0,0,1,1,1,2,2,2,3,3,3};
        do{
            U row=0;for(B z:digits)row=4*row+z;
            if(lookup[row]!=65535)continue;
            n++;
            vector<U> ok;
            for(U i=0;i<v.size();i++)if(v[i].pass(row))ok.push_back(i);
            auto [it,fresh]=tags.emplace(ok,tags.size());
            U tag=it->second;
            if(fresh){for(auto k:ok)pass[k].push_back(tag);rep.push_back(row);}
            Row<4> re{0,1,2,3};
            do{
                U z=0;for(B x:digits)z=4*z+re[x];
                require(lookup[z]==65535);lookup[z]=tag;
            }while(next_permutation(re.begin(),re.end()));
        }while(next_permutation(digits.begin(),digits.end()));
        require(n==15400);
        cout<<"side "<<s<<" conditions "<<v.size()<<" signatures "<<tags.size()<<endl;
    }
};
Palette rows[2];
void analyse(){
    rows[0].init(0);rows[1].init(1);
    L joins=0,base=0;
    for(auto& r:all){
        auto x=rows[0].pass[r.x].size(),y=rows[1].pass[r.y].size();
        if(y==rows[1].rep.size())base+=x*y;else joins+=x*y;
    }
    cout<<"cells "<<rows[0].rep.size()*rows[1].rep.size()<<" base "<<base<<" joins "<<joins<<" prepared "<<now()<<endl;
}
using Flags=array<L,40>;
vector<Flags> pool;
vector<array<S,3>> gain;
vector<S> tags;
U ordinal[H];
U bit(U k,U h){return k?2496+ordinal[h]:at[h];}
void mark(Flags& z,U b){z[b>>6]|=1ULL<<(b%64);}
void indexMasks(){
    for(U j=0;j<far.size();j++)ordinal[far[j]]=j;
    U n=rows[0].rep.size(),m=rows[1].rep.size();
    vector<Flags> base(n);
    vector<vector<pair<U,U>>> joins(n);
    for(auto& r:all){
        auto& ys=rows[1].pass[r.y];U b=bit(r.k,r.h);
        for(U x:rows[0].pass[r.x]){
            if(ys.size()==m)mark(base[x],b);
            else for(U y:ys)joins[x].emplace_back(y,b);
        }
    }
    map<Flags,U> ids;
    U max9=0,max10=0;
    auto add=[&](const Flags& z){
        auto [it,fresh]=ids.emplace(z,ids.size());U k=it->second;
        if(fresh){
            require(k<65535);pool.push_back(z);
            U a=0,b=__builtin_popcountll(z[39]);
            for(U i=0;i<39;i++)a+=__builtin_popcountll(z[i]);
            max9=max(max9,a);max10=max(max10,b);
            U zero=0;
            for(U i=0;i<Len;i++)if(miss[i]%T==0)zero+=(z[i/64]>>(i%64))&1;
            gain.push_back({S(a),S(b),S(zero)});
        }
        return S(k);
    };
    tags.resize(n*m);
    for(U i=0;i<n;i++){
        auto& v=joins[i];sort(v.begin(),v.end());
        fill_n(tags.data()+i*m,m,add(base[i]));
        for(U j=0;j<v.size();){
            U y=v[j].first;Flags z=base[i];
            do{mark(z,v[j++].second);}while(j<v.size()&&v[j].first==y);
            tags[i*m+y]=add(z);
        }
    }
    cout<<"masks "<<pool.size()<<" max9 "<<max9<<" max10 "<<max10<<" built "<<now()<<endl;
}
U label(Record p){
    U i=rows[0].lookup[permute(p.u(),p.c(),0)],j=rows[1].lookup[p.w()];
    require(i<rows[0].rep.size()&&j<rows[1].rep.size());
    return tags[i*rows[1].rep.size()+j];
}
// Optional closure-only scan. This prunes whole blocks, so never
// use it for counting individual repairs or for negative evidence.
bool onlyClosed=false,possible[2][2][C];
void loadPairs(const string& path){
    for(auto& g:gain)require(g[0]<Len&&g[1]<32);
    onlyClosed=true;
    if(path=="singles-only"){
        for(auto& row:possible)for(auto& v:row)fill_n(v,C,true);
        return;
    }
    ifstream f(path);require(bool(f));
    U i,j,d,n,count=0;
    while(f>>i){
        require(bool(f>>j>>d>>n)&&i<=j&&j<2&&d&&d<C&&n&&n<=15400u*15400u);
        require(!possible[i][j][d]&&!keep[i][j][d].empty());
        possible[i][j][d]=true;
        if(i!=j)possible[j][i][invCore[d]]=true;
        count++;
    }
    require(f.eof()&&count==1985);
}
struct Result{
    L blocks=0,old=0,gaps=0,hits=0,added=0,starts=0,single=0,multi=0,zero=0;
    L skipped=0,rejected=0,lookups=0;
    vector<L> fresh;
    void merge(const Result& s){
        blocks+=s.blocks;old+=s.old;gaps+=s.gaps;hits+=s.hits;added+=s.added;
        starts+=s.starts;single+=s.single;multi+=s.multi;zero+=s.zero;
        skipped+=s.skipped;rejected+=s.rejected;lookups+=s.lookups;
        fresh.insert(fresh.end(),s.fresh.begin(),s.fresh.end());
    }
};
void work(vector<Record>& v,Result& s){
    prepareSector(v);
    s.starts+=v.size();
    vector<U> delta,labs;
    for(U i=0;i<v.size();){
        U end=i+1;
        while(end<v.size()&&v[end].key()==v[i].key()){
            if(v[end].charge()<v[i].charge())swap(v[end],v[i]);
            end++;
        }
        Record p=v[i];s.blocks++;
        if(!p.charge()){s.old++;i=end;continue;}
        U k=2-p.charge(),n=0,count=0;
        if(onlyClosed){
            if(end==i+1){s.skipped++;i=end;continue;}
            U l=2-v[i+1].charge(),d=fast(invCore[v[i+1].c()],p.c());
            if(keep[k][l][d].empty()){s.old++;i=end;continue;}
            if(end==i+2&&!possible[k][l][d]){s.rejected++;i=end;continue;}
        }
        s.lookups+=end-i;
        if(end==i+1){
            const auto& g=gain[label(p)];
            n=k?32:Len;count=g[k];s.single+=count;if(!k)s.zero+=g[2];
        }else{
            delta.clear();labs.clear();
            for(U j=i;j<end;j++){
                delta.push_back(fast(invCore[v[j].c()],p.c()));labs.push_back(label(v[j]));
            }
            auto& list=keep[k][2-v[i+1].charge()][delta[1]];
            for(U h:list){
                bool live=true,done=false;
                for(U j=0;j<delta.size();j++){
                    U y=fast(delta[j],h/T)*T+h%T;
                    U l=2-v[i+j].charge();
                    if(cost[y]<=9+l){live=false;break;}
                    U b=bit(l,y);done|=bool((pool[labs[j]][b>>6]>>(b%64))&1);
                }
                if(live){n++;count+=done;s.zero+=done&&h%T==0;}
                if(onlyClosed&&live&&!done)break;
            }
            s.multi+=count;
        }
        if(!n)s.old++;
        else if(count==n){s.fresh.push_back(p.key());s.added++;}
        s.gaps+=n;s.hits+=count;i=end;
    }
}
void runOne(const string& path,const string& out){
    double t=now();Site edge;
    for(auto& v:sectors)v.rows.clear();
    auto data=read(path,2,0,edge,true);
    double prep=now();split(data);
    Result part[2],s;atomic<U> cursor{0};
    thread workers[2];
    for(U i=0;i<2;i++)workers[i]=thread([&,i]{
        for(;;){U j=cursor++;if(j>=N*N)break;work(sectors[j].rows,part[i]);}
    });
    for(auto& th:workers)th.join();
    for(auto& r:part)s.merge(r);
    if(onlyClosed)cout<<"tested "<<s.blocks<<" starts "<<s.starts<<" old "<<s.old<<" new "<<s.added
        <<" singles "<<s.skipped<<" pairs "<<s.rejected<<" lookups "<<s.lookups<<endl;
    else cout<<"blocks "<<s.blocks<<" starts "<<s.starts<<" old "<<s.old<<" gaps "<<s.gaps<<" hits "<<s.hits
        <<" new "<<s.added<<" single "<<s.single<<" multi "<<s.multi<<" zero "<<s.zero<<" lookups "<<s.lookups<<endl;
    cout<<"replay "<<prep-t<<" index "<<now()-prep<<" total "<<now()-t<<endl;
    unordered_set<L> want(s.fresh.begin(),s.fresh.end());
    require(want.size()==s.added);
    ifstream in(path,ios::binary);ofstream f(out);
    for(U i=0;i<data.size();i++){
        L key=order(data[i])>>16;
        if(want.count(key)){
            in.seekg(i*8);L token;load(in,token);f<<key<<" "<<token<<'\n';
        }
    }
    f.close();require(bool(f));cout<<"extracted "<<now()-t<<endl;
}
}
#ifndef FAMILY_PALETTE81_LIBRARY
int main(int argc,char** argv)try{
    using namespace cover81;
    require(argc>=4);setup(argv[1],argv[2]);init();prepare();initSide();initTr();
    readRules(argv[3]);analyse();indexMasks();partitions();slice::compile();
    require(argc==7||argc==8);
    if(argc==8)loadPairs(argv[7]);
    for(int i=5;i<7;i++)runOne(argv[i],string(argv[4])+to_string(i-5));
}catch(const exception& e){cerr<<e.what()<<endl;return 1;}
#endif
