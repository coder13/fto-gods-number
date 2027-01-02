// Offline positive-only join of many families to a common suffix bank.
// Store each end once and transport all 11,520 corner rows implicitly.
#define PACKED_LIBRARY
#include "twist_packed.cpp"
#include <sstream>
#include <map>
#include <tuple>
namespace batch {
using namespace std;
struct Pose {U e;S g;L centres;};
struct Match {L key; U source; S g;};
static U hop[N][16];
static B renameTurn[G][16],backTurn[G][16],legal[16][16];
static S mult[G][G];
static S undoSym[G][C];
static vector<Match> bank[N];
static vector<L> filter(1u<<20);
static U indexOf(U e,L v){return (((v^L(e)*0xbc2ad017d719504dULL)*0x9e3779b97f4a7c15ULL)>>38);}
static void init(const char *path){
    ifstream f(path,ios::binary);
    read(f,solved);read(f,D);read(f,moves);read(f,corners);
    for(int g=0;g<G;g++){read(f,pos[g]);read(f,col[g]);}
    for(U i=0;i<N;i++){read(f,edges[i]);read(f,orderH[i]);}
    read(f,control);check(f.peek()==EOF,"trailing model");
    buildMoves();buildGraph();
    map<pair<State,State>,S> id;
    for(S i=0;i<G;i++)id.emplace(make_pair(pos[i],col[i]),i);
    for(S i=0;i<G;i++){
        for(S j=0;j<C;j++)undoSym[i][symCorner[i][j]]=j;
        for(S h=0;h<G;h++){
            State p,c;
            for(int j=0;j<60;j++){p[j]=pos[i][pos[h][j]];c[j]=col[h][col[i][j]];}
            mult[i][h]=id.at({p,c});
        }
        for(B m=0;m<16;m++){
            B k=0;
            for(;k<16;k++){
                int j=0;
                while(j<60&&moves[m][pos[i][j]]==pos[i][moves[k][j]])j++;
                if(j==60)break;
            }
            check(k<16,"conjugacy");renameTurn[i][m]=k;backTurn[i][k]=m;
        }
    }
    for(B a=0;a<16;a++)for(B b=0;b<16;b++){
        bool same=true;
        for(int j=0;j<60;j++)if(moves[a][moves[b][j]]!=moves[b][moves[a][j]])same=false;
        legal[a][b]=a%8!=b%8&&(a%8<b%8||!same);
    }
    for(U e=0;e<N;e++)for(auto link:incoming[e])
        hop[link.from][link.m]=(e<<10)|link.g;
}
static int digit16(char c){
    if(c>='0'&&c<='9')return c-'0';
    if(c>='a'&&c<='f')return 10+c-'a';
    throw runtime_error("hex");
}
static Pose pose(const string& b){
    check(b.size()==72,"body");
    State x=solved;
    for(int i=0;i<36;i++)x[i+24]=16*digit16(b[2*i])+digit16(b[2*i+1]);
    Edge z;copy_n(x.begin()+24,12,z.begin());
    auto [y,g]=canonical(z);
    return {edgeId.at(edgeCode(y)),g,centre[16][g](pack(x)&MASK)};
}
static Pose advance(Pose a,B m){
    B v=renameTurn[a.g][m];
    U code=hop[a.e][v];S h=code&1023;
    return {code>>10,mult[a.g][h],centre[v][h](a.centres)};
}
// An edge tie may leave several identical normalized centre profiles.
// Keep the least corner amongst those profiles, independently on both sides.
static pair<L,S> makeKey(const Pose& a,S k){
    S g=a.g;
    L v=(a.centres<<16)|symCorner[g][k];
    for(auto h:ties[a.e]){
        S b=mult[a.g][h];
        L w=(centre[16][h](a.centres)<<16)|symCorner[b][k];
        if(w<v){v=w;g=b;}
    }
    return {v,g};
}
// On entering an edge representative, a prefix may use any of the
// tied edge transports. Insert all such images of the reverse move.
// A collision only adds a branch, followed by an exact comparison.
struct Guard {
    vector<S> bits;
    U key(U e,L v)const{
        L z=(v^(L(e)*0x9e3779b97f4a7c15ULL))*0x94d049bb133111ebULL;
        return (z^(z>>35))&(bits.size()-1);
    }
    void mark(const Pose& parent,B m){
        B ret=renameTurn[parent.g][m^8];
        bits[key(parent.e,parent.centres)]|=1u<<ret;
        for(auto h:ties[parent.e])
            bits[key(parent.e,centre[16][h](parent.centres))]|=1u<<renameTurn[h][ret];
    }
    S read(const Pose& a)const{
        U m=bits[key(a.e,a.centres)],out=0;
        while(m){
            out|=1u<<backTurn[a.g][__builtin_ctz(m)];
            m&=m-1;
        }
        return out;
    }
};
static Guard one,two;
static void guards(int layers){
    if(!layers)return;
    one.bits.resize(1u<<26);
    if(layers==2)two.bits.resize(1u<<28);
    for(U e=0;e<N;e++){
        L last=~L(0);
        for(auto& r:bank[e]){
            L v=r.key>>16;
            if(v==last)continue;
            last=v;
            for(B m=0;m<16;m++){
                Pose q=advance({e,0,v},m);
                one.mark(q,m);
                if(layers==2){
                    for(B k=0;k<16;k++){
                        // Re-enter the new edge frame before stepping back.
                        Pose t=advance({q.e,0,q.centres},k);
                        two.mark(t,k);
                    }
                }
            }
        }
    }
    cerr<<"guards "<<layers<<" guard_end "<<seconds()<<endl;
}
static string reduce(const string& seq){
    string out;
    for(char b:seq){
        B m=digit16(b);
        int j=int(out.size())-1;
        while(j>=0){
            B prev=digit16(out[j]);
            if(prev%8==m%8||legal[prev][m]==legal[m][prev])break;
            --j;
        }
        if(j<0||digit16(out[j])%8!=m%8)out.push_back(b);
        else if(out[j]==b)out[j]="0123456789abcdef"[m^8];
        else out.erase(j,1);
    }
    return out;
}
static void seed(const char* path,int depth,bool shorten){
    ifstream f(path);
    string name,body,s;
    U n=0;
    while(f>>name>>body){
        check(name=="FTO1","header");
        Pose root=pose(body);
        for(S k=0;k<C;k++){
            check(bool(f>>s)&&s.size()<=23,"solution");
            if(s=="-")s.clear();
            if(shorten)s=reduce(s);
            auto a=root;
            S c=k;
            int cut=max(0,int(s.size())+depth-23);
            for(int j=0;j<cut;j++){
                B m=digit16(s[j]);a=advance(a,m);c=moveCorner[m][c];
            }
            auto [v,g]=makeKey(a,c);
            bank[a.e].push_back({v,n++,g});
        }
    }
    check(f.eof()&&n==1448*C,"archive");
    parallel(N,[](U e){
        auto& s=bank[e];
        sort(s.begin(),s.end(),[](auto a,auto b){return tie(a.key,a.source)<tie(b.key,b.source);});
        s.erase(unique(s.begin(),s.end(),[](auto a,auto b){return a.key==b.key;}),s.end());
    });
    L rows=0,bodies=0;
    for(U e=0;e<N;e++){
        L prev=~L(0);
        for(auto& r:bank[e]){
            rows++;
            L b=r.key>>16;
            if(b==prev)continue;
            prev=b;bodies++;
            U h=indexOf(e,b);filter[h>>6]|=1ULL<<(h&63);
        }
    }
    cerr<<"archive "<<n<<" rows "<<rows<<" bodies "<<bodies<<" seed_end "<<seconds()<<endl;
}
struct Batch {
    U target=0,completed=0,supplied=0,requests=0;
    L nodes=0,probes=0,joins=0,lookups=0,mass=0;
    vector<S> missing;
    array<bool,C> active{};
    array<U,C> slots{};
    bool adaptive=false;
    L backwards=0,reverseChecks=0;
    int depth;
    B path[10];
    void emit(S k,const Match& item,S g,int n){
        cout<<target<<' '<<k<<' '<<item.source<<' '<<item.g<<' '<<g<<' ';
        if(!n)cout<<'-';
        for(int j=0;j<n;j++)cout<<"0123456789abcdef"[path[j]];
        cout<<'\n';supplied++;
        active[k]=false;
    }
    // A suffix corner determines a unique target corner for each
    // transporter matching the body. Enumerate every edge tie.
    void pull(const Pose& a,L v,int n,vector<Match>::const_iterator first,
              vector<Match>::const_iterator last){
        backwards++;
        auto apply=[&](S g){
            for(auto it=first;it!=last;it++){
                reverseChecks++;
                S c=undoSym[g][it->key&65535],k=c;
                for(int j=n;j>0;--j)k=moveCorner[path[j-1]^8][k];
                if(!active[k])continue;
                auto [key,t]=makeKey(a,c);
                check(key==it->key,"corner mismatch");
                emit(k,*it,t,n);
                U i=slots[k];missing[i]=missing.back();slots[missing[i]]=i;
                missing.pop_back();
            }
        };
        if(a.centres==v)apply(a.g);
        for(auto h:ties[a.e])if(centre[16][h](a.centres)==v)apply(mult[a.g][h]);
    }
    void visit(Pose a,int n){
        if(missing.empty())return;
        nodes++;mass+=missing.size();
        L v=a.centres;
        for(S h:ties[a.e])v=min(v,centre[16][h](a.centres));
        U bit=indexOf(a.e,v);
        if((filter[bit>>6]>>(bit&63))&1){
            probes++;
            const auto& bs=bank[a.e];
            auto comp=[](const Match& x,L key){return x.key<key;};
            auto first=lower_bound(bs.begin(),bs.end(),v<<16,comp);
            if(first!=bs.end()&&(first->key>>16)==v){
                joins++;
                auto last=lower_bound(first,bs.end(),(v<<16)|65535,comp);
                if(adaptive&&size_t(last-first)*orderH[a.e]<missing.size()){
                    pull(a,v,n,first,last);
                }else{
                    auto keep=missing.begin();
                    for(S k:missing){
                        S c=k;
                        for(int j=0;j<n;j++)c=moveCorner[path[j]][c];
                        auto [key,g]=makeKey(a,c);lookups++;
                        auto it=lower_bound(first,last,key,comp);
                        if(it==last||it->key!=key){
                            slots[k]=keep-missing.begin();*keep++=k;continue;
                        }
                        emit(k,*it,g,n);
                    }
                    missing.erase(keep,missing.end());
                }
            }
        }
        if(n>=depth||missing.empty())return;
        U options=65535;
        if(n+1==depth&&!one.bits.empty())options=one.read(a);
        if(n+2==depth&&!two.bits.empty())options=one.read(a)|two.read(a);
        while(options){
            B m=__builtin_ctz(options);options&=options-1;
            if(n&&!legal[path[n-1]][m])continue;
            path[n]=m;visit(advance(a,m),n+1);
        }
    }
    void run(const char* file,int d,const string& mode){
        bool scalar=mode=="scalar";
        adaptive=mode=="adaptive";
        ifstream input(file);string line,b;depth=d;
        while(getline(input,line)){
            istringstream in(line);U h,missingCount;
            check(bool(in>>b>>h>>missingCount),"query");
            S k;missing.clear();active.fill(false);
            auto add=[&](S j){
                check(j<C&&!active[j],"index");slots[j]=missing.size();active[j]=true;missing.push_back(j);
            };
            if(!missingCount)for(S j=0;j<C;j++)add(j);
            while(in>>k)add(k);
            check(in.eof()&&!missing.empty(),"rows");
            requests+=missing.size();
            auto a=pose(b);
            if(scalar){
                vector<S> rows=missing;missing.clear();
                for(S i:rows){
                    vector<S> saved;swap(saved,missing);
                    missing.push_back(i);visit(a,0);
                    if(!missing.empty())saved.push_back(i);
                    missing.swap(saved);
                }
            }else visit(a,0);
            completed+=missing.empty();target++;
        }
        check(input.eof()&&target,"empty batch");
        cout.flush();
        cerr<<"batches "<<target<<" requests "<<requests<<" solved "<<supplied
            <<" completed "<<completed<<" prefixes "<<nodes<<" equivalent "<<mass
            <<" probes "<<probes<<" joins "<<joins<<" lookups "<<lookups<<" backwards "<<backwards
            <<" reverse_checks "<<reverseChecks<<" end "<<seconds()<<endl;
    }
};
}
int main(int argc,char**argv)try{
    check(argc==8||argc==9,"model archive queries depth threads raw|short batch|scalar|adaptive [guards]");
    int depth=stoi(argv[4]);threads=stoi(argv[5]);check(threads>0&&threads<=4&&depth>=0&&depth<=8,"args");
    string mode=argv[6],query=argv[7];
    check((mode=="raw"||mode=="short")&&(query=="batch"||query=="scalar"||query=="adaptive"),"mode");
    batch::init(argv[1]);cerr<<"setup "<<seconds()<<endl;
    batch::seed(argv[2],depth,mode=="short");
    int layers=argc==9?stoi(argv[8]):0;
    check(layers>=0&&layers<=2&&layers<=depth,"guards");
    batch::guards(layers);
    batch::Batch().run(argv[3],depth,query);
}catch(const exception& e){cerr<<e.what()<<endl;return 1;}
