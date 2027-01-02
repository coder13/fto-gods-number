// Two translated midpoint tests in the common orbit graph of 31 and 32.
// Interior intersections halt for investigation. The extra even layer
// records paths for independent replay. A hit alone is never a solution.
#define PACKED_LIBRARY
#include "twist_packed.cpp"
#include "six_graph.hpp"

namespace shared {
sixgraph::Graph graph;
bool positiveOnly=false;
State images[16];
S corner[16][C];
L center[16][8][64];
constexpr U size=sixgraph::N;
void setup(ifstream& f){
    read(f,images);read(f,corner);
    for(U h=0;h<16;h++){
        auto& img=images[h];
        array<B,C> seen{};
        for(auto i:corner[h]){
            check(i<C&&!seen[i],"pose map");
            seen[i]=1;
        }
        B map[60]={};
        for(int i=36;i<60;i++){
            auto& c=map[solved[i]];
            check(!c||c==img[i],"centre map");
            c=img[i];
        }
        for(int j=36;j<60;j++)for(int v=0;v<64;v++){
            int k=(59-j)%3;
            int y=map[alph[part(j)][(v>>(2*k))&3]];
            check(y>=36&&y<44&&alph[part(j)][digit[y-36]]==y,"centre orbit");
            center[h][(59-j)/3][v]|=L(digit[y-36])<<(2*(59-j));
        }
    }
    graph.build(edges,moves,pos,col,images);
}
inline L applyRow(L v,S a,B m){
    U h=a/G,g=a%G;
    L z=v;
    if(h){
        z=0;
        for(int i=0;i<8;i++)z|=center[h][i][(v>>(6*i))&63];
    }
    S c=symCorner[g][corner[h][moveCorner[m][v>>48]]];
    return (L(c)<<48)|centre[m][g](z);
}
inline L norm(U e,L v){
    L y=v;
    for(S g:graph.ties[e])y=min(y,applyRow(v,g,16));
    return y;
}
inline L alternate(L x){return (L(flipCorner[x>>48])<<48)|(x&MASK);}
struct Report{L probes=0,left=0,right=0,next=0;};
Report pass(const Layer& prev,const Layer& front,Layer* next){
    vector<Report> results(size);
    parallel(size,[&](U e){
        auto& r=results[e];
        thread_local Keys k;
        if(!front[e].empty()){
            k.clear(front[e].size());
            for(L v:front[e])check(k.insert(v),"duplicate row");
            auto probe=[&](U from,B m,S a){
                if(from>e)return;
                r.probes+=front[from].size();
                for(L x:front[from]){
                    L v=applyRow(x,a,m);
                    r.left+=k.has(norm(e,v));
                    r.right+=k.has(norm(e,alternate(v)));
                }
            };
            auto from=graph.translatedOut[e][16].to;
            probe(from,16,graph.translatedOut[from][16].g);
            for(auto a:graph.translatedIncoming[e])probe(a.from,a.m,a.g);
        }
        if(!next)return;
        L total=0;
        for(auto a:graph.incoming[e])total+=front[a.from].size();
        if(!total)return;
        k.clear(total+prev[e].size()+front[e].size());
        for(L v:prev[e])k.insert(v);
        for(L v:front[e])k.insert(v);
        thread_local Bucket buf;
        buf.clear();
        for(auto a:graph.incoming[e])for(L x:front[a.from]){
            L v=norm(e,applyRow(x,a.g,a.m));
            if(k.insert(v))buf.push_back(v);
        }
        (*next)[e]=buf;
        r.next=buf.size();
    });
    Report total;
    for(auto r:results){total.probes+=r.probes;total.left+=r.left;total.right+=r.right;total.next+=r.next;}
    return total;
}
// For length 2d+2 compare successors of shell d on both sides.
// The translated edge map is involutive, including the 484 loops.
void pathToRoot(ofstream& f,const vector<Layer>& history,S e,L v){
    for(auto it=history.rbegin();;it++){
        for(B b:graph.edges[e])f<<int(b)<<" ";
        f<<v<<" ";
        if(it==history.rend())break;
        bool ok=false;
        for(auto a:graph.incoming[e]){
            for(L x:(*it)[a.from])if(norm(e,applyRow(x,a.g,a.m))==v){
                e=a.from;v=x;ok=true;break;
            }
            if(ok)break;
        }
        check(ok,"missing predecessor");
    }
    f<<endl;
}
// For two extra layers, include both one- and two-step images of the
// last exact shell. The union covers odd and even lengths. Retain every
// intermediate representative until the final move: transports permute
// the 16 turns, so they do not change the set of final orbits.
template<class F> void sources(const Layer& front,S e,bool twice,F visit){
    for(L x:front[e])visit(x);
    if(twice)for(auto a:graph.incoming[e])for(L x:front[a.from])
        visit(applyRow(x,a.g,a.m));
}
void extendedPath(ofstream& f,const vector<Layer>& history,S e,L v,bool twice){
    if(!twice){pathToRoot(f,history,e,v);return;}
    const auto& front=history.back();
    for(auto a:graph.incoming[e]){
        for(L x:front[a.from])if(norm(e,applyRow(x,a.g,a.m))==v){
            pathToRoot(f,history,e,v);return;
        }
    }
    for(auto a:graph.incoming[e])for(auto b:graph.incoming[a.from])
        for(L x:front[b.from]){
            L parent=applyRow(x,b.g,b.m);
            if(norm(e,applyRow(parent,a.g,a.m))!=v)continue;
            for(B c:graph.edges[e])f<<int(c)<<" ";
            f<<v<<" ";
            pathToRoot(f,history,a.from,norm(a.from,parent));return;
        }
    check(false,"missing streamed predecessor");
}
void even(const vector<Layer>& history,bool twice,int controlCase=0){
    const auto& front=history.back();
    ofstream f(controlCase?"control"+to_string(controlCase):"pairs");
    vector<Report> results(size);
    atomic<U> finished{0},found{0};
    parallel(size,[&](U e){
        if(!controlCase && positiveOnly && found.load()==3)return;
        S from=graph.translatedOut[e][16].to;
        if(from>e)return;
        auto& r=results[e];
        L n=0;
        for(auto a:graph.incoming[e]){
            n+=front[a.from].size();
            if(twice)for(auto b:graph.incoming[a.from])n+=front[b.from].size();
        }
        if(!n)return;
        thread_local Keys k;
        k.clear(n);
        for(auto a:graph.incoming[e])sources(front,a.from,twice,[&](L x){
            k.insert(norm(e,applyRow(x,a.g,a.m)));
        });
        auto t=graph.translatedOut[from][16];
        check(t.to==e,"translation");
        // Fuse the ordinary move and target translation. Only a hit needs
        // an ordinary predecessor. Validate both forms on each live arc.
        for(auto b:graph.translatedIncoming[e]){
            auto a=graph.out[b.from][b.m];
            check(a.to==from,"ordinary successor bucket");
            bool first=true;
            sources(front,b.from,twice,[&](L x){
                ++r.probes;
                L y=applyRow(x,b.g,b.m);
                if(first){
                    first=false;
                    L slow=applyRow(norm(from,applyRow(x,a.g,b.m)),t.g,16);
                    check(norm(e,y)==norm(e,slow) &&
                          norm(e,alternate(y))==norm(e,alternate(slow)),"fused translation");
                }
                for(int j=0;j<2;j++){
                    L v=norm(e,j?alternate(y):y);
                    if(k.has(v)){
                        auto& hits=j?r.right:r.left;
                        if(!hits++){
                            lock_guard<mutex> guard(protect);
                            f<<(31+j)<<endl;
                            L u=norm(from,applyRow(x,a.g,b.m));
                            check(v==norm(e,j?alternate(applyRow(u,t.g,16)):applyRow(u,t.g,16)),
                                  "unrecoverable translated crossing");
                            extendedPath(f,history,from,u,twice);
                            extendedPath(f,history,e,v,twice);
                            check(f.good(),"crossing write");
                            found.fetch_or(1u<<j);
                            if(!controlCase)cout<<"candidate "<<(31+j)<<" bucket "<<e
                                <<" elapsed_s "<<seconds()<<endl;
                        }
                    }
                }
            });
        }
        U done=finished.fetch_add(1,memory_order_relaxed)+1;
        if(!controlCase && !(done%1024)){
            lock_guard<mutex> guard(protect);
            cout<<"nonempty bucket pairs "<<done<<"/26542 elapsed_s "<<seconds()<<endl;
        }
    });
    Report total;
    for(auto r:results){total.probes+=r.probes;total.left+=r.left;total.right+=r.right;}
    check(f.good(),"match write error");
    if(controlCase){
        check(controlCase==31?total.left:total.right,"missing streamed control");
        return;
    }
    if(positiveOnly)cout<<"positive-only search, no exclusion; bucket pairs "<<finished.load()<<endl;
    cout<<"streamed layers "<<(twice?2:1)<<" successor comparisons "<<total.probes<<" hits31 "<<total.left<<" hits32 "<<total.right
        <<" elapsed_s "<<seconds()<<endl;
}
void run(int d,int extra){
    ifstream f("model",ios::binary);
    read(f,solved);read(f,D);read(f,moves);read(f,corners);
    for(int g=0;g<G;g++){read(f,pos[g]);read(f,col[g]);}
    for(U i=0;i<N;i++){read(f,edges[i]);read(f,orderH[i]);}
    read(f,control);buildMoves();setup(f);
    check(f.peek()==EOF,"extra model bytes");
    check(images[0]==solved,"identity lift");
    for(int h=0;h<16;h++)check(applyRow(pack(solved),h*G,16)==pack(images[h]),"bad seed");
    cout<<"edge quotient "<<size<<" setup_s "<<seconds()<<endl;
    for(int m:{16,3}){
        S start=0;
        auto t=graph.translatedOut[start][m];
        for(int k=0;k<2;k++){
            Layer seed(size);
            L x=norm(start,pack(solved));
            L y=applyRow(x,t.g,m);
            seed[start].push_back(x);
            seed[t.to].push_back(norm(t.to,k?alternate(y):y));
            auto r=pass(seed,seed,nullptr);
            check(k?r.right:r.left,"lost positive control");
        }
    }
    // Two synthetic roots separated by a translated three-turn walk.
    // Recover both sides of a planted odd crossing using the streamed union.
    for(int j=0;j<2;j++){
        vector<Layer> seed(1,Layer(size));
        S e=0;
        L x=norm(e,pack(solved));
        seed[0][e].push_back(x);
        for(B m:{2,5,1}){
            auto a=graph.out[e][m];
            e=a.to;
            x=norm(e,applyRow(x,a.g,m));
        }
        auto a=graph.translatedOut[e][16];
        L y=applyRow(x,a.g,16);
        seed[0][a.to].push_back(norm(a.to,j?alternate(y):y));
        even(seed,true,31+j);
    }
    cout<<"both target controls passed"<<endl;
    Layer prev(size),front(size);vector<Layer> history;
    Edge edge;
    copy_n(solved.begin()+24,12,edge.begin());
    auto e=graph.index.at(sixgraph::code(edge));
    front[e].push_back(norm(e,pack(solved)));
    ofstream test("shells",ios::binary);
    L count=1;
    for(int i=0;i<=d;i++){
        if(i<=4)for(U j=0;j<size;j++)for(auto v:front[j]){
            test.write(reinterpret_cast<char*>(&graph.edges[j]),12);
            test.write(reinterpret_cast<char*>(&v),8);
        }
        Layer next(size);
        auto r=pass(prev,front,i<d?&next:nullptr);
        cout<<"radius "<<i<<" states "<<count<<" shared probes "<<r.probes<<" hits31 "<<r.left
            <<" hits32 "<<r.right<<" elapsed_s "<<seconds()<<endl;
        check(!r.left&&!r.right,"intersection needs transport and replay");
        count=r.next;
        if(extra&&i>0)history.push_back(std::move(prev));
        prev=std::move(front);front=std::move(next);
    }
    if(extra){history.push_back(std::move(prev));even(history,extra==2);}
    check(test.good(),"write error");
}
}
int main(int argc,char**argv){
    check(argc==4,"arguments");
    int d=stoi(argv[1]);threads=stoi(argv[2]);
    check(d>=4&&d<=9&&threads>=1&&threads<=6,"resource limits");
    int extra=stoi(argv[3]);
    check(extra>=0 && extra<=3,"requested mode");
    shared::positiveOnly=(extra==3);
    shared::run(d,min(2,extra));
    return 0;
}
