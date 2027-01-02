// Find alternative suffixes with exactly matching edge and corner
// permutations. Equality of the two resulting colour rows is conditional.
#define FAMILY_DUAL_LIBRARY
#include "family_wave_dual.cpp"
#include <set>
namespace replacement {
using namespace dual;
struct Node{Site p,q;U c,w,next;};
vector<Node> nodes;
constexpr U cap=1<<20;
U start[cap];
L key(const Site& p,U c){
    L h=c;
    for(U j=24;j<36;j++)h=(h<<4)|(p[j]-24);
    return h;
}
U bucket(L h){return (h*11400714819323198485ULL)>>(64-20);}
void grow(Site p,U word,int last,int steps){
    U c=slice::index.at(head(p));
    U i=bucket(key(p,c));nodes.push_back({p,inv(p),c,word,start[i]});start[i]=nodes.size()-1;
    if(!steps)return;
    for(int m=0;m<16;m++){
        if(last>=0){
            if(last%8==m%8)continue;
            if(last%8>m%8&&applyMove(a.moves[last],a.moves[m])==applyMove(a.moves[m],a.moves[last]))continue;
        }
        grow(applyMove(p,a.moves[m]),word*16+m,m,steps-1);
    }
}
struct Option{U left,right;Site rel;};
vector<Option> fixes[C];
bool feasible(const Site& map){
    B seen[60]{};U n=0;
    for(U i=36;i<60;i++)if(!seen[i]){
        U k=i,m=0;
        do{seen[k]=1;k=map[k];m++;}while(k!=i);
        if(m>3)return false;
        n+=m==2;
    }
    return n<=8;
}
void probe(int move){
    nodes.push_back({});grow(id,1,-1,5);
    cout<<"prefixes "<<nodes.size()-1<<endl;
    U count=0,work=0,univ=0,affected=0;
    for(U x:holes){
        Site target=applyMove(a.moves[move],core[x]);
        U c=slice::index.at(head(target));
        set<Site> keys;
        for(U j=1;j<nodes.size();j++){
            auto& tail=nodes[j];
            U k=fast(c,invCore[tail.c]);
            L h=k;
            for(U i=24;i<36;i++)h=(h<<4)|(target[tail.q[i]]-24);
            for(U t=start[bucket(h)];t;t=nodes[t].next){
                auto& p=nodes[t];
                if(p.c!=k||key(p.p,k)!=h)continue;
                Site z=applyMove(p.p,tail.p);require(equal(z.begin(),z.begin()+36,target.begin()));
                auto rel=applyMove(z,inv(target));
                count++;
                if(!feasible(rel)||!keys.insert(rel).second)continue;
                work++;
                if(rel==id)univ++;
                fixes[x].push_back({p.w,tail.w,rel});
            }
        }
        if(!keys.empty())affected++;
    }
    map<pair<U,U>,U> hist;
    for(auto x:holes)for(auto& o:fixes[x]){
        U l=0,r=0;
        for(U k:ix)l+=o.rel[k]!=k;
        for(U k:bx)r+=o.rel[k]!=k;
        hist[{l,r}]++;
    }
    for(auto& h:hist)cout<<"moved "<<h.first.first<<" "<<h.first.second<<" "<<h.second<<endl;
    cout<<"holes "<<holes.size()<<" hits "<<count<<" feasible "<<work<<" universal "<<univ<<" affected "<<affected<<" elapsed "<<now()<<endl;
}
struct Rule{ U x; vector<pair<U,U>> pairs[2]; };
vector<Rule> rules;
using Bits=array<L,5>;
vector<S> labels[2];
vector<Bits> types[2];
vector<Wide> table;
U rankHole[C];
void compileRules(){
    require(holes.size()==97);
    for(U i=0;i<holes.size();i++){
        U x=holes[i];rankHole[x]=i;
        for(auto& r:fixes[x]){
            auto perm=applyMove(a.moves[8],applyMove(r.rel,a.moves[0]));
            Rule result{i,{}};
            for(int s=0;s<2;s++){
                auto row=s?bx:ix;
                for(U j=0;j<12;j++){
                    U k=find(row,row+12,perm[row[j]])-row;
                    require(k<12);
                    if(k!=j)result.pairs[s].push_back({2*j,2*k});
                }
            }
            rules.push_back(result);
        }
    }
    require(rules.size()<=320);
    for(int s=0;s<2;s++){
        labels[s].assign(1<<24,65535);
        map<Bits,U> ids;
        Row<12> digits{0,0,0,1,1,1,2,2,2,3,3,3};
        do{
            U v=0;for(B z:digits)v=4*v+z;
            Bits bits{};
            for(U k=0;k<rules.size();k++){
                bool ok=true;
                for(auto [i,j]:rules[k].pairs[s])if(((v>>i)^(v>>j))&3){ok=false;break;}
                if(ok)bits[k/64]|=1ULL<<(k%64);
            }
            auto [it,fresh]=ids.emplace(bits,ids.size());
            if(fresh)types[s].push_back(bits);
            require(it->second<65535);labels[s][v]=it->second;
        }while(next_permutation(digits.begin(),digits.end()));
    }
    L n=types[0].size()*types[1].size();
    cout<<"types "<<types[0].size()<<" "<<types[1].size()<<" cells "<<n<<" elapsed "<<now()<<endl;
    require(n<5000000);
    for(auto& x:types[0])for(auto& y:types[1]){
        Wide z=0;
        for(int j=0;j<5;j++)for(L v=x[j]&y[j];v;v&=v-1)
            z|=Wide(1)<<rules[64*j+__builtin_ctzll(v)].x;
        table.push_back(z);
    }
}
Wide repair(Record p){
    U i=labels[0][permute(p.u(),p.c(),0)],j=labels[1][p.w()];
    require(i<types[0].size()&&j<types[1].size());
    return table[i*types[1].size()+j];
}
constexpr Wide allBits=(Wide(1)<<97)-1;
Wide overlap[C];
B relative[C][97];
void prepareMasks(){
    for(U d=0;d<C;d++)for(U j=0;j<97;j++){
        U y=fast(d,holes[j]);
        if(cost[T*y]>9){
            require(holes[rankHole[y]]==y);
            overlap[d]|=Wide(1)<<j;relative[d][j]=rankHole[y];
        }
    }
}
U low(Wide z){return L(z)?__builtin_ctzll(L(z)):64+__builtin_ctzll(L(z>>64));}
U bits(Wide z){return __builtin_popcountll(L(z))+__builtin_popcountll(L(z>>64));}
struct Summary {
    L n=0,old=0,gaps=0,fixed=0,fresh=0,mixed=0,also=0,queries=0;
    vector<L> keys,updated;
    void add(const Summary& s){
        n+=s.n;old+=s.old;gaps+=s.gaps;fixed+=s.fixed;fresh+=s.fresh;
        mixed+=s.mixed;also+=s.also;queries+=s.queries;
        keys.insert(keys.end(),s.keys.begin(),s.keys.end());
        updated.insert(updated.end(),s.updated.begin(),s.updated.end());
    }
};
void batch(const vector<Record>& v,const Index& idx,Summary& s){
    for(U i=0;i<v.size();){
        U end=i+1;auto p=v[i];
        while(end<v.size()&&v[end].key()==p.key()){
            if(v[end].charge()<p.charge())p=v[end];
            end++;
        }
        s.n++;
        if(p.charge()<2){s.old++;i=end;continue;}
        Wide raw=allBits,solved=repair(p);
        for(U j=i;j<end&&raw;j++)if(v[j].c()!=p.c()){
            U d=fast(invCore[v[j].c()],p.c());
            raw&=overlap[d];
            Wide z=raw&~solved;
            if(!z)continue;
            Wide fixed=repair(v[j]);
            if(fixed)for(;z;z&=z-1){
                U k=low(z);
                if((fixed>>relative[d][k])&1)solved|=Wide(1)<<k;
            }
        }
        if(!raw){s.old++;i=end;continue;}
        Wide found=solved&raw;
        s.gaps+=bits(raw);s.fixed+=bits(found);
        if(raw==found){s.fresh++;s.updated.push_back(p.key());}
        bool ok=true;
        for(Wide z=raw&~found;z;z&=z-1){
            s.queries++;
            U y=fast(p.c(),holes[low(z)]);
            if(!idx.has(p.target(y))){ok=false;break;}
        }
        if(ok){
            if(found!=raw)s.mixed++;
            s.keys.push_back(p.key());
        }
        // Evaluate A only at the repaired gaps. This gives the exact
        // intersection with the earlier complete A-gain census.
        for(Wide z=found;z;z&=z-1)
            s.also+=idx.has(p.target(fast(p.c(),holes[low(z)])));
        i=end;
    }
}
Summary screen(int jobs){
    vector<thread> threads;atomic<U> cursor{0};
    vector<Summary> stats(jobs);
    for(int t=0;t<jobs;t++)threads.emplace_back([&,t]{
        Index idx;
        for(;;){
            U j=cursor++;if(j>=N*N)break;
            auto& rows=sectors[j].rows;
            prepareSector(rows);idx.init(rows);
            batch(rows,idx,stats[t]);
        }
    });
    for(auto& th:threads)th.join();
    Summary s;for(auto& t:stats)s.add(t);
    sort(s.keys.begin(),s.keys.end());
    return s;
}
string decode(U k){
    string s;while(k>1){s.push_back(k&15);k>>=4;}
    require(k==1);reverse(s.begin(),s.end());return s;
}
string hexPath(const string& s){
    string w;for(B m:s)w+="0123456789abcdef"[m];return w;
}
void exportRules(const string& path){
    ofstream out(path);
    for(U x:holes){
        string v;
        for(U h=x*T;h;h=parent[h])v.push_back(faces[via[h]%4]+8*(via[h]/4));
        v.push_back(0);reverse(v.begin(),v.end());
        for(const auto& r:fixes[x])out<<hexPath(v)<<" "<<hexPath(decode(r.left)+decode(r.right))<<'\n';
    }
    out.close();require(bool(out));
}
using Proof=map<L,vector<L>>;
void replay(const Proof& proof,const string& path){
    ofstream out(path);L alternate=0;
    for(const auto& [key,group]:proof){
        vector<Site> entries;
        for(L token:group){
            Site z=a.goals[frame(token,token>>60)];
            for(B m:pathTo(token))z=applyMove(z,a.moves[m]);
            require(order(entry(applyMove(z,a.moves[0]),14))>>16==key);
            entries.push_back(z);
        }
        auto head0=applyMove(entries[0],a.moves[0]);
        Site zero=applyMove(head0,back[findCore(head0)]);
        U changed=0;
        for(U y=0;y<C;y++){
            Site target=applyMove(zero,core[y]);
            string winner;U goal=12;
            // No table of colour signatures, sector keys or bitmasks.
            for(int round=0;round<2&&winner.empty();round++){
                for(U j=0;j<group.size()&&winner.empty();j++){
                    L token=group[j];auto input=entries[j];
                    U c=findCore(applyMove(input,a.moves[0]));
                    U x=compose(invCore[c],y);
                    string w=pathTo(token);
                    if(!round){
                        if(w.size()+1+cost[T*x]>23)continue;
                        string v;
                        for(U h=T*x;h;h=parent[h])v.push_back(faces[via[h]%4]+8*(via[h]/4));
                        w.push_back(0);w.append(v.rbegin(),v.rend());
                    }else{
                        bool ok=false;
                        for(auto& r:fixes[x]){
                            auto suffix=decode(r.left)+decode(r.right);Site z=input;
                            for(B m:suffix)z=applyMove(z,a.moves[m]);
                            if(z==target){w+=suffix;ok=true;break;}
                        }
                        if(!ok)continue;
                        changed++;
                    }
                    goal=frame(token,token>>60);
                    reverse(w.begin(),w.end());for(auto& m:w)m^=8;
                    require(w.size()<=23&&native.start(a,goal,w)==target);
                    require(projection.project(stickers.start(b,goal,w))==target);
                    if(round){
                        string hex="0123456789abcdef";
                        for(B v:target)out<<hex[v>>4]<<hex[v&15];
                        out<<" "<<hexPath(w)<<'\n';
                    }
                    winner=w;
                }
            }
            require(!winner.empty());
        }
        require(changed);alternate+=changed;
    }
    out.close();require(bool(out));
    cout<<"replayed "<<proof.size()*C<<" replacements "<<alternate<<endl;
}
void exportProof(const string& file,const string& path,const Summary& s,const vector<L>& data){
    Proof proof;for(auto key:s.updated)proof[key]={};
    ifstream in(file,ios::binary);ofstream out(path+".anchors");
    for(U i=0;i<data.size();i++){
        L k=order(data[i])>>16;
        auto it=proof.find(k);
        if(it==proof.end())continue;
        L token;in.seekg(i*8);load(in,token);
        it->second.push_back(token);
        out<<k<<" "<<token<<'\n';
    }
    out.close();require(bool(out));
    replay(proof,path+".answers");
}
// Compare every indexed mask with direct permutation tests on the
// actual centre colours at the start of each alternative suffix.
void direct(const vector<L>& data){
    double t=now();L counts[2]{},inputs[2]{};
    double scalar[2]{},indexed[2]{};
    thread pool[2];
    vector<pair<U,Site>> options;
    for(auto x:holes)for(auto& o:fixes[x])options.push_back({rankHole[x],o.rel});
    for(U w=0;w<2;w++)pool[w]=thread([&,w]{
        Site z=id;
        vector<Wide> ref(65536),fastResult(65536);
        for(U base=w*65536;base<data.size();base+=2*65536){
          U end=min<U>(base+65536,data.size());
          auto slow=[&]{
           double a0=now();
           for(U i=base;i<end;i++){
            if((data[i]&3)!=2)continue;
            Record p{order(data[i])};
            for(U j=36;j<60;j++)z[j]=(data[i]>>(16+2*(59-j)))&3;
            Site input=applyMove(applyMove(z,core[p.c()]),a.moves[8]);
            Wide ok=0;
            for(auto& item:options){
                auto& q=item.second;
                U j=36;while(j<60&&input[q[j]]==input[j])j++;
                if(j==60)ok|=Wide(1)<<item.first;
            }
            ref[i-base]=ok;
           }
           scalar[w]+=now()-a0;
          };
          auto quick=[&]{
            double t0=now();
            for(U i=base;i<end;i++)if((data[i]&3)==2)
                fastResult[i-base]=repair(Record{order(data[i])});
            indexed[w]+=now()-t0;
          };
          if((base/131072)%2){slow();quick();}else{quick();slow();}
          for(U i=base;i<end;i++)if((data[i]&3)==2){
            require(ref[i-base]==fastResult[i-base]);
            counts[w]+=bits(ref[i-base]);inputs[w]++;
          }
        }
    });
    for(auto& th:pool)th.join();
    cout<<"direct_inputs "<<inputs[0]+inputs[1]<<" direct_raw "<<counts[0]+counts[1]
        <<" direct_s "<<now()-t<<" scalar_workers_s "<<scalar[0]+scalar[1]
        <<" indexed_workers_s "<<indexed[0]+indexed[1]<<endl;
}
void execute(const char* file,int jobs,const string& path,bool check){
    double t=now();Site edge;auto data=read(file,jobs,0,edge,true);
    double loaded=now();
    for(auto& s:sectors)s.rows.clear();
    split(data);double ready=now();
    Summary s=screen(jobs);
    cout<<"blocks "<<s.n<<" old "<<s.old<<" gaps "<<s.gaps<<" fixed "<<s.fixed<<" fresh "<<s.fresh
        <<" mixed "<<s.mixed<<" overlap "<<s.also<<" queries "<<s.queries<<endl;
    cout<<"replay "<<loaded-t<<" split "<<ready-loaded<<" screen "<<now()-ready<<" total "<<now()-t<<endl;
    cout<<"keys";for(auto k:s.keys)cout<<" "<<k;cout<<endl;
    exportProof(file,path,s,data);
    cout<<"verified_s "<<now()-t<<endl;
    if(check)direct(data);
}
}
#ifndef FAMILY_DUAL_PROBE_LIBRARY
int main(int argc,char** argv)try{
 using namespace replacement;
 require(argc>=5);setup(argv[1],argv[2]);init();prepare();initSide();probe(0);
 string path=argv[3];
 exportRules(path+".rules");
 if(string(argv[4])=="verify"){
     require(argc>5);
     for(int i=5;i<argc;i++){
         ifstream f(argv[i]);require(bool(f));Proof proof;L key,token;
         while(f>>key){require(bool(f>>token)&&token>>60<=13);proof[key].push_back(token);}
         require(f.eof()&&!proof.empty());replay(proof,path+to_string(i-5)+".answers");
     }
 }else{
     compileRules();prepareMasks();partitions();cout<<"setup "<<now()<<endl;
     bool check=string(argv[4])=="direct";
     int k=4+check;require(argc>k);
     for(int i=k;i<argc;i++)execute(argv[i],2,path+to_string(i-k),check);
 }
}catch(const exception& e){cerr<<e.what()<<endl;return 1;}
#endif
