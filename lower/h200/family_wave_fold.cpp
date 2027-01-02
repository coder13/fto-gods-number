// Compare eight continuations in one replay. Reuse the B palette groups.
// Stage 0 charges every turn. Stage 1 merges terminal equal faces.
// Stage 2 also transfers commuting B turns to the flexible finish.
#ifndef FAMILY_FOLD_EXTERNAL_DUAL
#define FAMILY_DUAL_LIBRARY
#include "family_wave_dual.cpp"
#endif
namespace fold {
using namespace dual;
constexpr U movesA[8]={0,1,2,5,8,9,10,13};
constexpr U opp[4]={7,6,3,4};
constexpr U ALL=1,TEN=2,PLUS=4,MINUS=8,NINE=16;
constexpr U width=5;
B plans[8][4][256][3];
U stepB[8],tAdd[8][T];
MapA forward[8][C],brow[8];
U laneB[8];
U charge(int length){return length<=12?ALL:length==13?TEN:NINE;}
void setupFold(){
    for(U i=0;i<8;i++){
        stepB[i]=arc[0][i];for(U t=0;t<T;t++)tAdd[i][t]=nextT[t][i];
        U m=movesA[i],f=m%8,g=opp[i%4];
        laneB[i]=find(faces.begin(),faces.end(),g)-faces.begin();require(laneB[i]<4);
        auto p=a.moves[m];
        require(applyMove(p,a.moves[g])==applyMove(a.moves[g],p));
        for(U j=0;j<12;j++){
            U z=find(bx,bx+12,p[bx[j]])-bx;require(z<12);brow[i].site[j]=z;
        }
        for(U j=0;j<C;j++){
            auto x=applyMove(core[j],p);
            auto& plan=forward[i][j];
            plan.c=slice::index.at(head(x));auto y=applyMove(x,back[plan.c]);
            for(U k=0;k<12;k++){
                U l=find(ix,ix+12,y[ix[k]])-ix;require(l<12);
                plan.site[k]=l;require(y[bx[k]]==p[bx[k]]);
            }
        }
        for(int n=10;n<=13;n++)for(U key=0;key<256;key++){
            int used=0,x=(m>=8?2:1),y=0;
            for(U k=0;k<2;k++){
                U u=(key>>(4*k))&15;
                if(u%8==f)x+=u>=8?2:1;
                else if(u%8==g)y+=u>=8?2:1;
                else break;
                used++;
            }
            x%=3;y%=3;
            int shortened=n-used+(x!=0);
            auto row=plans[i][n-10][key];
            row[0]=charge(n+1);row[1]=charge(shortened+(y!=0));
            row[2]=charge(shortened);
            if(y&&row[2]==TEN)row[2]=y==1?PLUS:MINUS;
            // Check the shortened tail as a permutation, including B transport.
            auto verify=[&](auto& model){
                auto old=model.goals[0],reduced=old;
                iota(old.begin(),old.end(),0);reduced=old;
                for(int k=used-1;k>=0;k--)old=applyMove(old,model.moves[(key>>(4*k))&15]);
                old=applyMove(old,model.moves[m]);
                if(x)reduced=applyMove(reduced,model.moves[f+8*(x-1)]);
                if(y)reduced=applyMove(reduced,model.moves[g+8*(y-1)]);
                require(old==reduced);
            };
            verify(a);verify(b);
        }
    }
}
struct Point{U c,t;};
struct Stats{
    L blocks=0,entries=0,pairs=0,mixed=0,okMixed=0,direct=0,extra=0,gaps=0,hash=0;
    void merge(const Stats& s){
        blocks+=s.blocks;entries+=s.entries;pairs+=s.pairs;mixed+=s.mixed;okMixed+=s.okMixed;
        direct+=s.direct;extra+=s.extra;gaps+=s.gaps;hash^=s.hash;
    }
    void print(U lane,U stage){
        cout<<"lane "<<lane<<" stage "<<stage<<" blocks "<<blocks<<" entries "<<entries<<" pairs "<<pairs
            <<" mixed "<<mixed<<" mixed_done "<<okMixed<<" direct "<<direct<<" combined "<<extra
            <<" complete "<<direct+extra<<" gaps "<<gaps<<" digest "<<hash<<endl;
    }
};
L mix(L k){
    k=(k^(k>>30))*0xbf58476d1ce4e5b9ULL;
    k=(k^(k>>27))*0x94d049bb133111ebULL;
    return k^(k>>31);
}
struct Entry{U c,bits;};
struct Query{
    vector<Point> ten;
    vector<U> nine;
    U misses(U i,Entry* p,U n,U stage,Stats& s){
        ten.clear();nine.clear();
        for(U j=0;j<n;j++){
            U bits=(p[j].bits>>(width*stage))&31,c=p[j].c;
            if(bits&ALL){s.direct++;return 0;}
            if(bits&TEN)ten.push_back({c,0});
            U f=laneB[i];
            // Stripping B moves the entry by the inverse B turn.
            if(bits&PLUS)ten.push_back({arc[c][f+4],unit[f]*2});
            if(bits&MINUS)ten.push_back({arc[c][f],unit[f]});
            if(bits==NINE)nine.push_back(c);
        }
        s.pairs+=n==2;
        bool mixed=n==2&&ten.size()==1&&nine.size()==1;
        s.mixed+=mixed;
        U gaps=0;
        if(!ten.empty()){
            if(ten.size()+nine.size()==1)return far.size();
            auto root=ten[0];
            for(U h:far){
                U x=fast(root.c,h/T),t=h%T;
                U f=laneB[i];
                if(root.t)t=tAdd[f+4*(root.t!=unit[f])][t];
                bool covered=false;
                for(U j=1;j<ten.size()&&!covered;j++){
                    auto q=ten[j];
                    U z=q.t?tAdd[f+4*(q.t==unit[f])][t]:t;
                    covered=cost[fast(invCore[q.c],x)*T+z]<=10;
                }
                for(U c:nine)if(cost[fast(invCore[c],x)*T+t]<=9){covered=true;break;}
                gaps+=!covered;
            }
        }else{
            require(!nine.empty());
            if(nine.size()==1)return Len;
            auto& first=keep[0][0][fast(invCore[nine[1]],nine[0])];
            if(nine.size()==2)gaps=first.size();
            else for(U h:first){
                U x=fast(nine[0],h/T);bool hit=false;
                for(U j=2;j<nine.size();j++)if(cost[fast(invCore[nine[j]],x)*T+h%T]<=9){hit=true;break;}
                gaps+=!hit;
            }
        }
        s.extra+=!gaps;s.okMixed+=mixed&&!gaps;return gaps;
    }
};
using Summary=array<array<Stats,3>,8>;
struct RowEntry{L v;U suffix;};
struct Scan{
    Query query;
    vector<L> packed;
    vector<Entry> group;
    void scan(const RowEntry* rows,U n,Summary& stats){
        for(U i=0;i<8;i++){
            U b=transform(rows[0].v>>40,brow[i]);
            packed.clear();
            for(U j=0;j<n;j++){
                Record p{rows[j].v};
                auto& plan=forward[i][p.c()];
                auto r=plans[i][rows[j].suffix>>8][rows[j].suffix%256];
                U flags=r[0]+(r[1]<<width)+(r[2]<<(2*width));
                packed.push_back((L(transform(p.u(),plan))<<32)|(plan.c<<16)|flags);
            }
            sort(packed.begin(),packed.end());
            for(U j=0;j<n;){
                U u=packed[j]>>32;group.clear();
                do{
                    U c=(packed[j]>>16)&65535,flags=0;
                    do{flags|=packed[j++]&65535;}while(j<n&&(packed[j]>>16)==((L(u)<<16)|c));
                    group.push_back({c,flags});
                }while(j<n&&packed[j]>>32==u);
                U prev=Len;
                for(U stage=0;stage<3;stage++){
                    auto& s=stats[i][stage];s.blocks++;s.entries+=group.size();
                    U gaps=query.misses(i,group.data(),group.size(),stage,s);
                    require(gaps<=prev);prev=gaps;s.gaps+=gaps;
                    s.hash^=mix((L(b)<<40)|(L(u)<<16)|gaps);
                }
            }
        }
    }
};
void run(const string& file){
    double t=now();Site edge;
    auto data=read(file,2,-1,edge,true,1);
    double replay=now();
    // Same B row before a fixed continuation iff same B row afterwards.
    vector<U> rank(1<<24),offsets(369601);
    U k=0;
    for(auto& x:data){
        x=order(x);U b=x>>40;
        if(!rank[b])rank[b]=++k;
        offsets[rank[b]]++;
    }
    partial_sum(offsets.begin(),offsets.end(),offsets.begin());
    vector<RowEntry> entries(data.size());
    ifstream in(file,ios::binary);
    vector<L> input(65536);
    for(U j=0;j<data.size();j+=input.size()){
        U n=min<U>(input.size(),data.size()-j);
        require(bool(in.read((char*)input.data(),n*8)));
        for(U l=0;l<n;l++){
            U len=input[l]>>60;L x=data[j+l];
            U suffix=(max(10u,len)-10)*256+(input[l]&255);
            entries[offsets[rank[x>>40]-1]++]={x,suffix};
        }
    }
    double ready=now();
    atomic<U> cursor{0};Summary stats[2]{};
    thread workers[2];
    for(U id=0;id<2;id++)workers[id]=thread([&,id]{
        Scan scan;
        for(;;){
            U j=cursor.fetch_add(32);if(j>=k)break;
            for(U r=j;r<min(j+32,k);r++){
                U start=r?offsets[r-1]:0;
                scan.scan(entries.data()+start,offsets[r]-start,stats[id]);
            }
        }
    });
    for(auto& worker:workers)worker.join();
    for(U i=0;i<8;i++)for(U j=0;j<3;j++){
        stats[0][i][j].merge(stats[1][i][j]);stats[0][i][j].print(i,j);
    }
    cout<<"replay "<<replay-t<<" rows "<<k<<" group "<<ready-replay<<" search "<<now()-ready<<" elapsed "<<now()-t<<endl;
}
}
#ifndef FAMILY_FOLD_LIBRARY
int main(int argc,char** argv)try{
    using namespace fold;require(argc>=4);
    setup(argv[1],argv[2]);init();prepare();slice::compile();setupFold();
    cout<<"setup "<<now()<<endl;
    for(int j=3;j<argc;j++)run(argv[j]);
}catch(const exception& e){cerr<<e.what()<<endl;return 1;}
#endif
