// Same edges as the single-turn slice test. Intersect B misses with
// every A finish from the original (one move earlier) endpoints.
#define FAMILY_FAN_LIBRARY
#include "family_wave_fan.cpp"
namespace dual {
using namespace multi;
constexpr U N=66;
constexpr U af[4]={0,1,2,5};
Site other[C],trit[T];
U step[C][8],pred[H],by[H];
B dist[H];
vector<U> holes;
MapA aa[C],bb[C];
vector<B> orbit[2];
U permute(U v,U y,int row){return transform(v,row?bb[y]:aa[y]);}
void initSide(){
    // Both groups use the same corner indexing. Reconstruct the A
    // action from its generators independently and check all transitions.
    vector<U> q{0};other[0]=id;
    for(U i=0;i<q.size();i++){
        U c=q[i];
        for(U j=0;j<8;j++){
            Site p=applyMove(other[c],a.moves[af[j%4]+8*(j/4)]);
            for(U k=24;k<60;k++)if(k<36||find(af,af+4,(k-36)/3)!=af+4)p[k]=k;
            U d=slice::index.at(head(p));
            if(other[d][0]==other[d][1]){other[d]=p;q.push_back(d);}
            require(other[d]==p);
            step[c][j]=d;
        }
    }
    require(q.size()==C);
    trit[0]=id;
    for(U i=0;i<T;i++)for(U j=0;j<4;j++)if(i<unit[j]){
        Site p=applyMove(a.moves[af[j]],other[invCore[step[0][j]]]);
        U t=i+unit[j];trit[t]=applyMove(trit[i],p);
        trit[t+unit[j]]=applyMove(trit[t],p);
    }
    q={0};fill_n(dist,H,255);dist[0]=0;
    for(U i=0;i<q.size();i++){
        U x=q[i];
        for(U m=0;m<8;m++){
            U y=step[x/T][m]*T+nextT[x%T][m];
            if(dist[y]!=255)continue;
            dist[y]=dist[x]+1;pred[y]=x;by[y]=af[m%4]+8*(m/4);q.push_back(y);
            auto raw=applyMove(other[x/T],trit[x%T]);
            require(applyMove(raw,a.moves[by[y]])==applyMove(other[y/T],trit[y%T]));
        }
    }
    require(q.size()==H);
    U maxA=0,maxB=0;
    for(U c=0;c<C;c++){
        maxA=max(maxA,U(dist[c*T+1]));maxB=max(maxB,U(cost[c*T]));
        if(cost[c*T]>9)holes.push_back(c);
        for(U i=0;i<12;i++){
            U u=find(ix,ix+12,core[c][ix[i]])-ix,v=find(bx,bx+12,other[c][bx[i]])-bx;
            require(u<12&&v<12);aa[c].site[i]=u;bb[c].site[i]=v;
        }
    }
    require(maxA==10&&maxB==10&&holes.size()==97);
}
void partitions(){
    for(int j=0;j<2;j++){
        auto& v=orbit[j];v.assign(1<<24,255);
        Row<12> digits{0,0,0,1,1,1,2,2,2,3,3,3};
        U n=0,rows=0;
        do{
            U x=0;for(B z:digits)x=4*x+z;
            if(v[x]!=255)continue;
            for(U c=0;c<C;c++){
                auto& r=v[permute(x,c,j)];
                if(r==255){r=n;rows++;}
                require(r==n);
            }
            n++;
        }while(next_permutation(digits.begin(),digits.end()));
        require(n==N&&rows==369600);
    }
}
struct Record {
    L v;
    U u()const{return (v>>16)&0xffffff;}
    U w()const{return v>>40;}
    U c()const{return (v>>2)&16383;}
    U charge()const{return v&3;}
    L key()const{return v>>16;}
    L target(U y)const{return L(permute(w(),invCore[y],1))<<24|permute(u(),y,0);}
};
struct Sector{vector<Record> rows;};
Sector sectors[N*N];
struct Index{
    vector<L> keys;
    U mask;
    U loc(L h)const{return (h*11400714819323198485ULL>>32)&mask;}
    void add(L h){
        U i=loc(h);
        while(keys[i]&&keys[i]!=h)i=(i+1)&mask;
        keys[i]=h;
    }
    bool has(L h)const{
        U i=loc(h);
        while(keys[i]){if(keys[i]==h)return true;i=(i+1)&mask;}
        return false;
    }
    void init(vector<Record>& v){
        U k=4;while(k<4*v.size())k*=2;
        mask=k-1;keys.assign(k,0);
        for(auto p:v)add(p.target(p.c()));
    }
};
struct Stats {
    vector<L> keys;
    L blocks=0,gaps=0,repairs=0,old=0,fresh=0,visits=0,digest=0,multi=0;
    void merge(const Stats& s){
        keys.insert(keys.end(),s.keys.begin(),s.keys.end());
        blocks+=s.blocks;gaps+=s.gaps;repairs+=s.repairs;old+=s.old;fresh+=s.fresh;
        visits+=s.visits;digest+=s.digest;multi+=s.multi;
    }
    void print(string name,double elapsed){
        cout<<name<<" blocks "<<blocks<<" old "<<old<<" fresh "<<fresh<<" gaps "<<gaps
            <<" repairs "<<repairs<<" multi "<<multi<<" visits "<<visits
            <<" digest "<<digest<<" elapsed "<<elapsed<<endl;
    }
};
void prepareSector(vector<Record>& v){
    sort(v.begin(),v.end(),[](Record x,Record y){return x.v<y.v;});
    v.erase(unique(v.begin(),v.end(),[](Record x,Record y){return x.v/4==y.v/4;}),v.end());
}
template<bool first> void work(const vector<Record>& v,const Index& idx,Stats& s){
    for(U i=0;i<v.size();){
        Record root=v[i];U end=i+1;
        while(end<v.size()&&v[end].key()==root.key()){
            if(v[end].charge()<root.charge())root=v[end];
            end++;
        }
        ++s.blocks;
        U count=0,found=0;
        if(root.charge()>=2){
            require(root.charge()==2);
            bool multi=(end>i+1);
            s.multi+=multi;
            for(auto x:holes){
                U y=fast(root.c(),x);
                if(multi){
                    bool covered=false;
                    for(U j=i;j<end;j++)if(cost[T*fast(invCore[v[j].c()],y)]<=9){covered=true;break;}
                    if(covered)continue;
                }
                count++;
                if(idx.has(root.target(y)))found++;
                else if(first)break;
            }
        }
        s.visits+=count;
        if(!count)++s.old;
        else if(found==count){++s.fresh;s.digest+=root.key();s.keys.push_back(root.key());}
        if(!first){s.gaps+=count;s.repairs+=found;}
        i=end;
    }
}
template<bool first> Stats scan(int jobs,bool setup){
    double t=now();
    vector<Stats> stats(jobs);vector<thread> threads;atomic<U> cursor{0};
    for(int i=0;i<jobs;i++)threads.emplace_back([&,i]{
        Index idx;
        for(;;){
            U j=cursor++;if(j>=N*N)break;
            auto& v=sectors[j].rows;
            if(setup)prepareSector(v);
            idx.init(v);
            work<first>(v,idx,stats[i]);
        }
    });
    for(auto& v:threads)v.join();
    Stats s;
    for(auto& r:stats)s.merge(r);
    sort(s.keys.begin(),s.keys.end());
    s.print(first?"first":"all",now()-t);
    return s;
}
void split(vector<L>& data){
    for(L h:data){
        Record p{order(h)};
        U i=orbit[0][p.u()],j=orbit[1][p.w()];
        require(i<N&&j<N);sectors[N*i+j].rows.push_back(p);
    }
}
// Recover short solutions for each newly complete slice. Each input
// record comes from the original ordered list, so a source index also
// identifies the full scramble and solved frame.
string pathTo(L token){
    U n=token>>60;string w;
    while(n)w.push_back((token>>(4*--n))&15);
    return w;
}
void certify(const vector<L>& data,const char* path,const vector<L>& complete,const char* dest){
    ofstream out(dest);require(bool(out));
    ifstream file(path,ios::binary);require(bool(file));
    vector<L> tokens(data.size());
    if(!complete.empty())require(bool(file.read((char*)tokens.data(),tokens.size()*8)));
    L extra=0;
    for(auto key:complete){
        vector<U> base;
        for(U i=0;i<data.size();i++)if((order(data[i])>>16)==key)base.push_back(i);
        require(!base.empty());
        Record root{order(data[base.front()])};
        U r=base.front();
        auto start=applyMove(a.goals[frame(tokens[r],tokens[r]>>60)],id);
        for(B m:pathTo(tokens[r]))start=applyMove(start,a.moves[m]);
        auto zero=applyMove(applyMove(start,a.moves[0]),back[root.c()]);
        require((order(entry(zero,14))>>16)==key);
        unordered_map<L,U> needed;
        vector<U> take(C,~0u);
        for(U y=0;y<C;y++){
            for(U i:base){
                Record p{order(data[i])};U d=compose(invCore[p.c()],y);
                if((tokens[i]>>60)+1+cost[d*T]<=23){take[y]=i;break;}
            }
            if(take[y]==~0u)needed.emplace(root.target(y),~0u);
        }
        require(!needed.empty());
        for(U i=0;i<data.size();i++){
            Record p{order(data[i])};auto it=needed.find(p.target(p.c()));
            if(it!=needed.end()&&it->second==~0u)it->second=i;
        }
        for(U y=0;y<C;y++){
            auto state=applyMove(zero,core[y]);U i=take[y];bool useA=i==~0u;
            if(useA){i=needed.at(root.target(y));extra++;}
            require(i<data.size());L tok=tokens[i];U f=frame(tok,tok>>60);
            string w=pathTo(tok),tail;
            if(useA){
                U c=slice::index.at(head(inv(a.moves[0])));
                U prev=compose(Record{order(data[i])}.c(),c);
                for(U h=T*compose(invCore[prev],y)+1;h;h=pred[h])tail.push_back(by[h]);
            }else{
                w.push_back(0);
                for(U h=T*compose(invCore[Record{order(data[i])}.c()],y);h;h=parent[h])
                    tail.push_back(faces[via[h]%4]+8*(via[h]/4));
            }
            w.append(tail.rbegin(),tail.rend());require(w.size()<=23);
            reverse(w.begin(),w.end());for(auto& m:w)m^=8;
            require(native.start(a,f,w)==state&&projection.project(stickers.start(b,f,w))==state);
            string hex="0123456789abcdef";
            for(B v:state)out<<hex[v>>4]<<hex[v&15];
            out<<" "<<(useA?'A':'B')<<" ";
            for(B m:w)out<<hex[m];
            out<<"\n";
        }
    }
    out.close();require(bool(out));cout<<"witnesses "<<complete.size()*C<<" alternate "<<extra<<endl;
}
}
#ifndef FAMILY_DUAL_LIBRARY
int main(int argc,char** argv)try{
    using namespace dual;
    require(argc==6||argc==7);
    int jobs=stoi(argv[4]);require(jobs>=1&&jobs<=4);
    setup(argv[1],argv[2]);init();prepare();initSide();partitions();
    double t=now();Site edge;
    auto data=read(argv[3],jobs,0,edge,true);
    double loaded=now();split(data);double ready=now();
    cout<<"setup "<<t<<" replay "<<loaded-t<<" split "<<ready-loaded<<endl;
    auto a1=scan<true>(jobs,true);
    if(argc==7){
        require(string(argv[6])=="all");
        auto a2=scan<false>(jobs,false);
        require(a1.old==a2.old&&a1.keys==a2.keys&&a1.blocks==a2.blocks);
    }
    certify(data,argv[3],a1.keys,argv[5]);
    cout<<"total "<<now()<<endl;
    return 0;
}catch(const exception& e){cerr<<e.what()<<endl;return 1;}
#endif
