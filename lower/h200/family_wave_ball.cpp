// Complete bodies under the supplied checkerboard prefix and suffix policy.
// No inference about optimal distance follows from a missing body.
#define main volume_main
#include "six_axis_volume.cpp"
#undef main
#include <iomanip>
#include <stdexcept>
using Clock=chrono::steady_clock;
static double millis(Clock::time_point t){
    return chrono::duration<double,milli>(Clock::now()-t).count();
}
static constexpr int N=933120, K=11520;
struct Path{array<B,11> steps{};B n=0;};
struct Metric{
    int side;
    int trit[81][8];
    int alphabet[16];
    vector<Path> path;
    vector<int> bfs;
    int volume[12]{};
    int step(int a,int j)const{
        return 81*H[side].arcs[a/81][j]+trit[a%81][j];
    }
    int walk(int x,int y)const{
        auto& p=path[y];
        for(int i=0;i<p.n;i++)x=step(x,p.steps[i]);
        return x;
    }
    int inverse(int x)const{
        auto& p=path[x];
        int a=0;
        for(int i=p.n-1;i>=0;i--)a=step(a,p.steps[i]^4);
        return a;
    }
    void init(int s){
        side=s;fill_n(alphabet,16,-1);
        for(int j=0;j<8;j++){
            alphabet[F[s][j%4]+8*(j/4)]=j;
            int f=array<int,4>{1,3,9,27}[j%4];
            for(int a=0;a<81;a++){
                int d=a/f%3;
                trit[a][j]=a+((d+1+j/4)%3-d)*f;
            }
        }
        path.resize(N);bfs.reserve(N);bfs.push_back(0);
        for(size_t i=0;i<bfs.size();i++){
            int x=bfs[i];
            ++volume[path[x].n];
            for(int j=0;j<8;j++){
                int y=step(x,j);
                if(y==0||path[y].n)continue;
                path[y]=path[x];
                ck(path[y].n<11,"diameter");
                path[y].steps[path[y].n++]=j;
                bfs.push_back(y);
            }
        }
        ck(bfs.size()==N,"orbit");
        for(int d=0;d<=11;d++){
            ck(volume[d]==H[s].total[d],"histogram");
            if(d)volume[d]+=volume[d-1];
        }
    }
} metric[2];
struct Ball{int a,r;};
using Lane=vector<Ball>;
using Block=vector<Lane>;
static Block loadBlock(Metric& m,U count,int lanes){
    Block block(lanes);
    for(auto& lane:block)lane.reserve(count);
    for(unsigned z=0;z<count;z++){
        U start;cin.read((char*)&start,4);
        ck(start<N,"anchor");
        vector<array<B,23>> rows(lanes);
        cin.read((char*)rows.data(),23*lanes);ck(bool(cin),"truncated row");
        for(int i=0;i<lanes;i++){
            auto& lane=block[i];
            auto& digits=rows[i];
            int a=start,d=0,j=0;
            while(j<23&&digits[j]<16&&m.alphabet[digits[j]]>=0)
                a=m.step(a,m.alphabet[digits[j++]]);
            while(j<23&&digits[j]<16){d++;j++;}
            while(j<23)ck(digits[j++]==255,"bad padding");
            lane.push_back({a,min(11,23-d)});
        }
    }
    return block;
}
struct Query{
    const Metric& m;
    const Block& block;
    // Generation tags avoid clearing tables between queries and candidates.
    vector<int> distances=vector<int>(N,-1),marks=vector<int>(N,0);
    int gen=0,from=0;
    L probes=0;
    bool test(const Lane& lane){
        for(auto b:lane){
            ++probes;
            if(b.r==11)return true;
            if(marks[b.a]!=gen){
                marks[b.a]=gen;
                distances[b.a]=m.path[m.walk(from,b.a)].n;
            }
            if(distances[b.a]<=b.r)return true;
        }
        return false;
    }
    vector<int> run(bool gate,int slack,bool order=true){
        probes=0;
        vector<int> idx(block.size()),out;
        iota(idx.begin(),idx.end(),0);
        if(order){
            vector<L> sizes(block.size());
            for(int i:idx)for(auto b:block[i])sizes[i]+=m.volume[b.r];
            sort(idx.begin(),idx.end(),[&](int i,int j){return tie(sizes[i],i)<tie(sizes[j],j);});
        }
        auto begin=Clock::now();
        vector<int> candidates;
        if(gate){
            ++gen;
            L work=0;
            for(int j=0;j<=slack;j++)for(auto b:block[idx[j]])work+=m.volume[b.r];
            if(work>N){
                candidates.resize(N);iota(candidates.begin(),candidates.end(),0);
            }else for(int j=0;j<=slack;j++)for(auto b:block[idx[j]])for(int i=0;i<m.volume[b.r];i++){
                int v=m.walk(b.a,m.bfs[i]);
                if(marks[v]!=gen){marks[v]=gen;candidates.push_back(v);}
            }
        }else{
            candidates.resize(N);iota(candidates.begin(),candidates.end(),0);
        }
        double enumerate=millis(begin);
        L tested=0;
        for(int v:candidates){
            ++gen;from=m.inverse(v);
            int missed=0;
            for(int i:idx){
                ++tested;
                if(!test(block[i])&&++missed>slack)break;
            }
            if(missed<=slack)out.push_back(v);
        }
        sort(out.begin(),out.end());
        cout<<(gate?" gate":order?" ordered":" scan")<<" candidates "<<candidates.size()<<" tests "<<tested
            <<" probes "<<probes<<" enumerate_ms "<<enumerate;
        return out;
    }
};
static vector<int> audit(const Metric& m,const Block& block,const vector<int>& complete,int slack){
    vector<int> missed;
    // Independent BFS for each surviving body verifies all 11,520 requests.
    for(int x:complete){
        vector<B> d(N,255);
        vector<int> q{x};d[x]=0;
        for(size_t i=0;i<q.size();i++)for(int j=0;j<8;j++){
            int v=m.step(q[i],j);
            if(d[v]==255){d[v]=d[q[i]]+1;q.push_back(v);}
        }
        ck(q.size()==N,"short BFS");
        int gaps=0;
        for(auto& lane:block)
            gaps+=none_of(lane.begin(),lane.end(),[&](Ball b){return d[b.a]<=b.r;});
        ck(gaps<=slack,"bad completion");
        missed.push_back(gaps);
    }
    return missed;
}
#ifndef FAMILY_WAVE_LIBRARY
int main(int argc,char**argv)try{
    ios::sync_with_stdio(false);cin.tie(nullptr);
    int slack=argc>1?stoi(argv[1]):0;
    bool controls=argc>2&&string(argv[2])=="--compare";
    bool probe=argc==4&&string(argv[2])=="--probe";
    ck(argc<=2||(argc==3&&controls)||probe,"usage: ball [slack [--compare | --probe rows]]");
    int lanes=probe?stoi(argv[3]):K;
    ck(slack>=0&&slack<lanes&&lanes<=K,"slack");
    auto start=Clock::now();
    setup();
    for(int s:{0,1})metric[s].init(s);
    cout<<fixed<<setprecision(3)<<"setup_ms "<<millis(start)<<endl;
    for(int id=1438;id<=1445;id++){
        B s;U n;cin.read((char*)&s,1);cin.read((char*)&n,4);
        ck(cin&&s<2&&n<=576&&n>0,"input");
        auto& m=metric[s];
        auto t=Clock::now();
        auto block=loadBlock(m,n,lanes);
        vector<B> seen(N);
        int anchors=0;
        for(auto& lane:block)for(auto b:lane)if(!seen[b.a]){seen[b.a]=1;anchors++;}
        Query q{m,block};
        cout<<"id "<<id<<" sources "<<n<<" anchors "<<anchors<<" read_ms "<<millis(t);
        vector<int> fast,full;
        for(int k:{0,slack}){
            t=Clock::now();fast=q.run(true,k);cout<<" gate_ms "<<millis(t)<<flush;
            if(controls)for(bool order:{true,false}){
                t=Clock::now();auto control=q.run(false,k,order);
                cout<<(order?" ordered_ms ":" scan_ms ")<<millis(t)<<flush;
                ck(control==fast,"mismatch");
            }
            if(k==0)full=fast;
            if(!slack)break;
        }
        if(probe){
            cout<<" possible "<<fast.size();
            for(int v:fast)cout<<" "<<v;
            cout<<endl;
            continue;
        }
        t=Clock::now();auto gaps=audit(m,block,fast,slack);
        cout<<" replay_ms "<<millis(t)<<" within "<<fast.size();
        vector<int> exact;
        for(size_t i=0;i<fast.size();i++){
            cout<<" "<<fast[i]<<"/"<<gaps[i];
            if(!gaps[i])exact.push_back(fast[i]);
        }
        ck(exact==full,"audit mismatch");
        cout<<endl;
    }
    ck(cin.peek()==EOF,"unexpected input");
}catch(exception& ex){cerr<<ex.what()<<endl;return 1;}
#endif
