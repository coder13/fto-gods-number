// Find replacement prefixes to archived solutions for groups of missing corners.
// A negative lookup is never a distance certificate.
#define FTO_TRACE_ONLY
#include "global_inverse.cpp"
#include <sstream>
#include <unordered_map>
struct Hash{
    size_t operator()(const Body& b)const{
        uint64_t h=0;
        for(auto x:b)h=(h^x)*0x100000001b3ULL;
        return h^(h>>32);
    }
};
struct Target{Body b;U corner;string answer;};
struct Probe{U family,g;unsigned code;};
static vector<array<int,N>> lookup;
static Indices undoAct[G];
static vector<Target> targets;
static unordered_map<Body,vector<Probe>,Hash> probes;
static B forwardTurn[G][16],backwardTurn[G][16];
static string hexOf(const Row& x){
    string s;
    for(B v:x){s+="0123456789abcdef"[v>>4];s+="0123456789abcdef"[v&15];}
    return s;
}
static Row rowOf(const Body& b,U i){
    Row x;
    copy(corners[i].begin(),corners[i].end(),x.begin());
    copy(b.begin(),b.end(),x.begin()+24);
    return x;
}
static void tables(){
    for(int g=0;g<G;g++)for(U i=0;i<N;i++)undoAct[g][act[g][i]]=i;
    for(int g=0;g<G;g++)for(int m=0;m<16;m++){
        const auto& p=group[g].p;
        int count=0;
        for(int a=0;a<16;a++){
            int j=0;
            while(j<60&&moves[m][p[j]]==p[moves[a][j]])++j;
            if(j==60){forwardTurn[g][m]=a;backwardTurn[g][a]=m;count++;}
        }
        check(count==1,"turn transport");
    }
}
static int depth,strip;
static uint64_t probeCount;
// Save each prefix once per body. A match can recover the requested
// corner by undoing the transport and prefix, regardless of the number
// of missing corners. The leading 1 preserves initial zero move codes.
static void visit(const Body& b,U family,int d,unsigned code){
    auto [k,g]=canon(b);
    probes[k].push_back({family,g,code});probeCount++;
    if(d==depth)return;
    int prev=code%16;
    for(int m=0;m<16;m++){
        if(d&&(prev%8==m%8||(prev%8>m%8&&commutes[prev][m])))continue;
        visit(moved(b,m),family,d+1,16*code+m);
    }
}
static void indexGoals(const string& file,unsigned cutoff){
    ifstream f(file);string line;
    while(getline(f,line)){
        istringstream in(line);string s;
        unsigned h,n,i;
        check(bool(in>>s>>h>>n),"target row");
        auto b=readhex<36>(s);
        vector<U> rows;
        while(in>>i){check(i<N,"corner");rows.push_back(i);}
        if(rows.size()>cutoff)continue;
        check(lookup.size()<65535&&!rows.empty(),"invalid family");
        lookup.emplace_back();lookup.back().fill(-1);
        for(auto r:rows){
            check(lookup.back()[r]<0,"duplicate corner");
            lookup.back()[r]=targets.size();targets.push_back({b,r,{}});
        }
        visit(b,lookup.size()-1,0,1);
    }
    check(!targets.empty(),"no targets");
    cerr<<"targets "<<targets.size()<<" probes "<<probeCount<<" buckets "<<probes.size()<<endl;
}
static int firstHits[2][8][8];
static vector<unsigned> changed;
static bool recycle;
static void offer(const Probe& p,U u,int g,int h,const string& w,int j,int direction){
    int n=(31-__builtin_clz(p.code))/4;
    if(n+w.size()-j>23)return;
    U r=undoAct[p.g][u];
    for(unsigned k=p.code;k>1;k>>=4)r=turns[(k&15)^8][r];
    int tId=lookup[p.family][r];
    if(tId<0)return;
    auto& t=targets[tId];
    if(!t.answer.empty()&&n+w.size()-j>=t.answer.size())return;
    string a;
    for(int k=n-1;k>=0;k--)a+=char((p.code>>(k*4))&15);
    for(size_t k=j;k<w.size();k++)
        a+=char(backwardTurn[p.g][forwardTurn[h][forwardTurn[g][B(w[k])]]]);
    Row x=rowOf(t.b,t.corner);
    for(B m:a){
        Row y;
        for(int l=0;l<60;l++)y[l]=x[moves[m][l]];
        x=y;
    }
    check(find(begin(frames),end(frames),x)!=end(frames),"splice failed");
    if(t.answer.empty())firstHits[direction][n][j]++;
    t.answer=a;
    if(recycle)changed.push_back(tId);
}
// Check all body stabilizers, since equal body keys need not use the
// same transporter. Only the corner index and move labels are transported.
static void match(const Body& b,U i,const string& w,int j,int dir){
    auto [key,g]=canon(b);
    auto it=probes.find(key);
    if(it==probes.end())return;
    auto& p=it->second;
    for(auto h:candidates(key))if(transformRow(key,h)==key){
        U u=act[h][act[g][i]];
        for(const auto& a:p)offer(a,u,g,h,w,j,dir);
    }
}
static void scan(Body b,U i,string w,int dir){
    for(int j=0;j<=strip&&j<=int(w.size());j++){
        match(b,i,w,j,dir);
        if(j<int(w.size())){int m=w[j];b=moved(b,m);i=turns[m][i];}
    }
}
static void process(const Body& b,U i,string s,int direction){
    if(s=="-")s.clear();
    check(s.size()<=23,"too long");
    for(auto& c:s){
        check((c>='0'&&c<='9')||(c>='a'&&c<='f'),"invalid move");
        c=c>='a'?c-'a'+10:c-'0';
    }
    if(direction!=2)scan(b,i,s,0);
    if(direction){
        Body y;copy_n(solved.begin()+24,36,y.begin());
        Corner r;copy_n(solved.begin(),24,r.begin());
        U t=position.at(r);
        for(B m:s){y=moved(y,m);t=turns[m][t];}
        std::reverse(s.begin(),s.end());for(auto& c:s)c^=8;
        scan(y,t,s,1);
    }
}
int main(int argc,char** argv){
    check(argc>=6,"gaps cutoff radius strip direction (0 forward, 1 both, 2 inverse) [solution files...]");
    depth=stoi(argv[3]);strip=stoi(argv[4]);int inv=stoi(argv[5]);
    check(inv>=0&&inv<=2,"direction");
    check(depth>=0&&depth<=6&&strip>=0&&strip<=7,"limits");
    model();tables();indexGoals(argv[1],stoi(argv[2]));
    string tag,text,w;
    recycle=argc>6;
    if(!recycle){
        ifstream f("complete.txt");
        for(int k=0;k<1448;k++){
            check(bool(f>>tag>>text)&&tag=="FTO1","header");
            Body b=readhex<36>(text);
            for(U i=0;i<N;i++){
                check(bool(f>>w),"short body");
                process(b,i,w,inv);
            }
            if(k%128==127)cerr<<"families "<<k+1<<endl;
        }
        check(!(f>>tag),"extra family");
    }
    for(int file=6;file<max(argc,7);file++){
        ifstream more(recycle?argv[file]:"individual.tsv");int ends=0;
        check(bool(more),"missing supplement");
        while(more>>text){
            if(text=="END"){ends++;continue;}
            check(bool(more>>w),"missing solution");
            auto x=readhex<60>(text);Body b;Corner c;
            copy_n(x.begin()+24,36,b.begin());copy_n(x.begin(),24,c.begin());
            process(b,position.at(c),w,inv);
        }
        check(ends==(recycle?0:2),"individual source");
    }
    // A newly discovered solution may itself supply a different suffix.
    // Only strict improvements enqueue a row, so this pass terminates.
    for(size_t j=0;j<changed.size();j++){
        auto& t=targets[changed[j]];
        string raw;
        for(B m:t.answer)raw+="0123456789abcdef"[m];
        process(t.b,t.corner,raw,inv);
    }
    for(auto& t:targets)if(!t.answer.empty()){
        cout<<hexOf(rowOf(t.b,t.corner))<<"\t";
        for(B m:t.answer)cout<<"0123456789abcdef"[m];
        cout<<"\n";
    }
    for(int dir=0;dir<2;dir++)for(int n=0;n<=depth;n++)for(int j=0;j<=strip;j++)
        if(firstHits[dir][n][j])cerr<<"first "<<dir<<" "<<n<<" "<<j<<" "<<firstHits[dir][n][j]<<endl;
}
