// Count whole-axis joins on the shared 31/32 edge graph. No shell required.
#define PACKED_LIBRARY
#include "twist_packed.cpp"
#include "six_graph.hpp"
sixgraph::Graph q;
State images[16];
constexpr U M=sixgraph::N;
constexpr int opp[]={7,6,3,2,5,4,1,0};
constexpr int faces[]={0,1,2,4};
int axis(int m){constexpr int ids[]={0,1,2,2,3,3,1,0};return ids[m&7];}
int tr(int g,int m){return m==16?16:q.undoMove[g%576][m]^8;}
int id(int e,int m){return 4*e+axis(m);}
int parent[4*M];
int root(int i){return parent[i]==i?i:parent[i]=root(parent[i]);}
void join(int i,int j){
    i=root(i);j=root(j);parent[max(i,j)]=min(i,j);
}
int main(){
    ifstream f("model",ios::binary);
    read(f,solved);read(f,D);read(f,moves);read(f,corners);
    for(int g=0;g<G;g++){read(f,pos[g]);read(f,col[g]);}
    for(U i=0;i<N;i++){read(f,edges[i]);read(f,orderH[i]);}
    read(f,control);read(f,images);
    q.build(edges,moves,pos,col,images);
    iota(parent,parent+4*M,0);
    for(int e=0;e<M;e++)for(int a:faces){
        int i=id(e,a);
        for(auto g:q.ties[e])join(i,id(e,tr(g,a)));
        for(auto b:{q.out[e][a],q.out[e][opp[a]],q.translatedOut[e][16]})
            join(i,id(b.to,tr(b.g,a)));
    }
    vector<int> counts(M*17*4);
    int groups=0,plain=0,visits=0,shorts=0,peak=0;
    for(int i=0;i<4*M;i++)if(root(i)==i){
        ++groups;
        int a=faces[i%4],b=opp[a],n=0;
        for(int side:{0,1})for(int u:{16,a,a+8})for(int v:{16,b,b+8}){
            // Walk from the representative to an unaligned shell-d source.
            // For each cell enumerate every parent-edge lift. In production
            // invert this whole walk in a single fused payload shuffle.
            auto p=(side?q.translatedOut:q.out)[i/4][u];
            auto r=q.out[p.to][tr(p.g,v)];
            int w=tr(r.g,tr(p.g,a));
            check(root(id(r.to,w))==i,"wrong component");
            for(int m=0;m<=16;m++){
                if(m!=16&&axis(m)==axis(w))continue;
                auto l=q.out[r.to][m];
                auto record=[&](int g){
                    int x=tr(g,tr(l.g,w));
                    int y=m==16?16:tr(g,tr(l.g,m))^8;
                    check(y==16||axis(x)!=axis(y),"axis error");
                    counts[(17*l.to+y)*4+axis(x)]++;
                    n++;visits++;shorts+=(m==16);
                };
                record(0);
                for(auto g:q.ties[l.to])record(g);
            }
        }
        plain+=n==234;peak=max(peak,n);
    }
    int seen=0;
    for(int e=0;e<M;e++)for(int m=0;m<=16;m++)for(int a=0;a<4;a++){
        int k=counts[(17*e+m)*4+a];
        check((k>0)==(m==16||axis(m)!=a),"missed incidence");
        seen+=k>0;
    }
    cout<<"groups "<<groups<<" plain "<<plain<<" peak "<<peak
        <<" incidences "<<seen<<" visits "<<visits<<" direct "<<shorts
        <<" mean "<<double(visits)/M<<endl;
}
