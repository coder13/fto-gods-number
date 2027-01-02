// Case 1136: apply one of eight colour maps, then canonicalize the result.
// Each map commutes with face turns. Use all solved-side moves for odd lengths.
#define PACKED_LIBRARY
#include "twist_packed.cpp"
constexpr U W=8;
State colors[W];
S liftCorner[W][C];
Centre liftCentre[W];
vector<Link> lifts[N];
void prepare(){
    for(U i=0;i<W;i++){
        const auto& c=colors[i];
        for(int a=0;a<C;a++){
            Corner y;
            for(int k=0;k<24;k++)y[k]=c[corners[a][D[k]]];
            S z=cornerId.at(cornerCode(y));
            check(corners[z]==y,"bad corner relabeling");
            liftCorner[i][a]=z;
        }
#if defined(__aarch64__) && !defined(TWIST_SCALAR)
        twist_fast::Mapping t;
        t.build(moves[16],moves[16],c);
        liftCentre[i].build(t);
#else
        for(int j=36;j<60;j++)for(int v=0;v<64;v++){
            int shift=2*((59-j)%3);
            int y=c[alph[part(j)][(v>>shift)&3]];
            check(y>=36&&y<44&&alph[part(j)][digit[y-36]]==y,"bad centre relabeling");
            liftCentre[i].lut[(59-j)/3][v]|=L(digit[y-36])<<(2*(59-j));
        }
#endif
    }
    auto& index=as_const(edgeId);
    vector<array<U,W>> trans(N);
    parallel(N,[&](U e){
        for(U i=0;i<W;i++){
            Edge x;
            for(int j=0;j<12;j++)x[j]=colors[i][edges[e][j]];
            auto [y,g]=canonical(x);
            trans[e][i]=(index.at(edgeCode(y))<<10)|g;
        }
    });
    for(U e=0;e<N;e++)for(B i=0;i<W;i++){
        auto t=trans[e][i];
        lifts[t>>10].push_back({e,S(t&1023),i});
    }
}
L lift(U e,L x,Link a){
    S c=symCorner[a.g][liftCorner[a.m][x>>48]];
    L v=(L(c)<<48)|centre[16][a.g](liftCentre[a.m](x));
    return orderH[e]==1?v:normalize(e,v);
}
struct Hit {Link a;U e;L x,y;};
vector<Hit> found;
Counts probe(const Layer& front){
    vector<Counts> stats(N);
    parallel(N,[&](U e){
        auto& cnt=stats[e];
        for(auto a:lifts[e])cnt.probes+=front[a.from].size();
        if(!cnt.probes)return;
        L size=front[e].size();
        for(auto a:incoming[e])size+=front[a.from].size();
        if(!size)return;
        thread_local Keys table;
        table.clear(size);
        for(L x:front[e])table.insert(x);
        for(auto b:incoming[e])
            for(L x:front[b.from])table.insert(transport<false>(e,x,b));
        for(auto a:lifts[e])for(L x:front[a.from]){
            L y=lift(e,x,a);
            if(table.has(y)){
                ++cnt.hits;
                lock_guard<mutex> guard(protect);
                if(found.size()<16)found.push_back({a,e,x,y});
            }
        }
    });
    Counts total;
    for(auto c:stats){total.probes+=c.probes;total.hits+=c.hits;}
    return total;
}
void paths(const vector<Layer>& history,const Layer& front){
    ofstream f("routes");
    for(auto h:found){
        f<<int(h.a.m)<<endl;
        recover(f,history,h.a.from,h.x);
        auto& bucket=front[h.e];
        if(find(bucket.begin(),bucket.end(),h.y)!=bucket.end()){
            recover(f,history,h.e,h.y);
            continue;
        }
        bool ok=false;
        for(auto b:incoming[h.e]){
            for(L z:front[b.from])if(transport<false>(h.e,z,b)==h.y){
                f<<h.e<<" "<<h.y<<" ";
                recover(f,history,b.from,z);ok=true;break;
            }
            if(ok)break;
        }
        check(ok,"right parent missing");
    }
    check(f.good(),"write failed");
}
// Both inputs are one step past the stored shell. The reverse
// orientation test is verified on all 8 x 576 maps by six_ball.py.
Counts evenNext(const Layer& front){
    vector<Counts> stats(N);
    atomic<U> done{0};
    parallel(N,[&](U e){
        auto& t=stats[e];
        L size=0;
        for(auto a:incoming[e])size+=front[a.from].size();
        if(!size)return;
        thread_local Keys k;
        k.clear(size);
        for(auto a:incoming[e])for(L x:front[a.from])k.insert(transport<false>(e,x,a));
        for(auto a:lifts[e]){
            if(a.from>e)continue;
            for(auto b:incoming[a.from]){
                t.probes+=front[b.from].size();
                for(L x:front[b.from]){
                    L u=transport<false>(a.from,x,b);
                    L y=lift(e,u,a);
                    if(k.has(y)){
                        ++t.hits;
                        lock_guard<mutex> guard(protect);
                        if(found.size()<16)found.push_back({a,e,u,y});
                    }
                }
            }
        }
        if((done.fetch_add(1)+1)%65536==0)
            cout<<"buckets "<<done.load()<<" elapsed_s "<<seconds()<<endl;
    });
    Counts total;
    for(auto c:stats){total.probes+=c.probes;total.hits+=c.hits;}
    return total;
}
int main(int argc,char** argv){
    check(argc==4,"arguments");
    threads=stoi(argv[1]);
    int depth=stoi(argv[2]);
    check(threads>=1&&threads<=6&&depth>=1&&depth<=9,"resource limits");
    ifstream f("model",ios::binary);
    read(f,solved);read(f,D);read(f,moves);read(f,corners);
    for(int g=0;g<G;g++){read(f,pos[g]);read(f,col[g]);}
    for(U i=0;i<N;i++){read(f,edges[i]);read(f,orderH[i]);}
    read(f,control);read(f,colors);
    buildMoves();buildGraph();prepare();
    for(int k=0;k<4;k++){
        State y;read(f,y);
        U e=edgeOf(y),src=edgeOf(control[k]);
        bool ok=false;
        for(auto a:lifts[e])if(a.from==src&&a.m==k&&lift(e,pack(control[k]),a)==pack(y))ok=true;
        check(ok,"seed lift");
        Layer seed(N);seed[src].push_back(pack(control[k]));seed[e].push_back(pack(y));
        check(probe(seed).hits,"lost control");found.clear();
    }
    check(f.peek()==EOF,"trailing bytes");
    cout<<"four lift controls passed"<<endl;
    Layer front(N),empty(N);
    vector<Layer> history;
    front[edgeOf(control[0])].push_back(pack(control[0]));
    static const L sizes[]={1,1,6,56,726,9341,120275,1545862,19851275,254942326};
    for(int d=0;d<=depth;d++){
        Counts ans=probe(front);
        check(ans.probes==W*sizes[d],"lift count");
        cout<<"radius "<<d<<" shell "<<sizes[d]<<" probes "<<ans.probes<<" hits "<<ans.hits
            <<" elapsed_s "<<seconds()<<endl;
        if(ans.hits){paths(history,front);return 0;}
        if(d==depth)break;
        Layer next(N);
        auto z=advance(front,d?history.back():empty,&next);
        check(z.probes==16*sizes[d]&&z.states==sizes[d+1],"shell count");
        history.push_back(std::move(front));front=std::move(next);
    }
    cout<<"no intersection through "<<2*depth+1<<endl;
    if(stoi(argv[3])){
        auto z=evenNext(front);
        cout<<"even "<<2*depth+2<<" probes "<<z.probes<<" hits "<<z.hits<<" elapsed_s "<<seconds()<<endl;
        if(z.hits){
            history.push_back(std::move(front));
            ofstream f("routes");
            for(auto h:found){
                f<<int(h.a.m)<<endl;
                recover(f,history,h.a.from,h.x);
                recover(f,history,h.e,h.y);
            }
            check(f.good(),"write failed");
        }
    }
}
