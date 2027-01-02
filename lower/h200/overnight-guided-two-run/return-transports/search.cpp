// Enumerate short full-puzzle transports that restore the same fixed edge
// and named palette, while allowing the other palette and corners to change.
#define GUIDE_LIBRARY
#include "../guided.cpp"
#include <map>
namespace returns {
using namespace guide;
struct Sym {unsigned id;array<B,12> edge;State p,c;};
struct Search {
    State target;vector<Sym> syms;unordered_map<L,U> edges;
    vector<U> next[17];vector<U> word;const string hex="0123456789abcdef";
    array<L,7> nodes{},edgeHits{},paletteHits{},novel{};
    map<string,pair<U,string>> actions;
    ofstream out;U limit;
    L key(const Edge12& e)const{L n=0;for(U i=0;i<12;i++)n|=L(e[i])<<(4*i);return n;}
    Search(State t,const char* path,const char* output,U d):target(t),out(output),limit(d){
        ifstream f(path,ios::binary);check(bool(f),"sym open");
        for(;;){
            unsigned char id[2];f.read((char*)id,2);if(!f){check(f.eof(),"sym read");break;}
            Sym s;s.id=id[0]+256*id[1];f.read((char*)s.edge.data(),12);
            f.read((char*)s.p.data(),60);f.read((char*)s.c.data(),60);check(bool(f),"sym row");
            Edge12 e;for(U i=0;i<12;i++)e[i]=s.edge[i]-24;
            check(edges.emplace(key(e),syms.size()).second,"duplicate requirement");syms.push_back(s);
        }
        check(syms.size()==288&&bool(out),"sym dimensions");
        for(U i=0;i<16;i++)for(U j=0;j<16;j++)
            if(i%8!=j%8&&(i%8<j%8||mul(moves[i],moves[j])!=mul(moves[j],moves[i])))
                next[i].push_back(j);
        for(U i=0;i<16;i++)next[16].push_back(i);
    }
    void visit(const Edge12& e,U last){
        U d=word.size();nodes[d]++;
        auto it=edges.find(key(e));
        if(it!=edges.end()){
            edgeHits[d]++;const Sym& s=syms[it->second];
            State perm=moves[16];string w;
            for(U m:word){perm=mul(perm,moves[m]);w+=hex[m];}
            State pos=mul(perm,s.p),y;
            for(U j=0;j<60;j++)y[j]=s.c[target[pos[j]]];
            check(equal(y.begin()+24,y.begin()+36,target.begin()+24),"edge restore");
            bool ok=true;for(U face:faces[1])for(U j=36+3*face;j<39+3*face;j++)
                if(y[j]!=target[j])ok=false;
            if(ok){
                paletteHits[d]++;string action;
                for(U j=0;j<24;j++){check(pos[j]<24&&s.c[j]<24,"corner support");action+=char(pos[j]);}
                for(U face:faces[0])for(U j=36+3*face;j<39+3*face;j++){
                    check(find_if(begin(faces[0]),end(faces[0]),[&](U f){return pos[j]>=36+3*f&&pos[j]<39+3*f;})!=end(faces[0]),"center support");
                    action+=char(pos[j]);
                }
                for(U j=0;j<24;j++)action+=char(s.c[j]);
                for(U j=36;j<44;j++)action+=char(s.c[j]);
                auto p=actions.emplace(action,make_pair(d,w));
                if(p.second||d<p.first->second.first){
                    if(p.second)novel[d]++;
                    else p.first->second={d,w};
                    out<<d<<"\t"<<s.id<<"\t"<<(w.empty()?"-":w)<<"\t";
                    const char* h="0123456789abcdef";
                    for(B v:pos)out<<h[v>>4]<<h[v&15];out<<"\t";
                    for(B v:s.c)out<<h[v>>4]<<h[v&15];out<<"\n";
                }
            }
        }
        if(d==limit)return;
        for(U m:next[last]){word.push_back(m);visit(edgeMove(e,m),m);word.pop_back();}
    }
    void report(){
        array<L,7> minimum{};for(auto& a:actions)minimum[a.second.first]++;
        cerr<<"{\"scope\":\"Canonical short words returning the fixed edge and named palette after a side-preserving paired symmetry.\",\"limit\":"<<limit<<",\"by_depth\":[";
        for(U d=0;d<=limit;d++)cerr<<(d?",":"")<<"{\"depth\":"<<d<<",\"words\":"<<nodes[d]
            <<",\"edge_hits\":"<<edgeHits[d]<<",\"palette_hits\":"<<paletteHits[d]<<",\"min_cost_actions\":"<<minimum[d]<<"}";
        cerr<<"],\"distinct_actions\":"<<actions.size()<<",\"elapsed_s\":"<<seconds()<<"}\n";
    }
};
}
int main(int argc,char**argv)try{
    using namespace returns;
    check(argc==5,"model body.hex sym.bin output.tsv");
    threads=2;many::init(argv[1],"/dev/null",0);
    ifstream bf(argv[2]);string h;bf>>h;check(h.size()==72,"body");
    State target=solved;for(U i=0;i<36;i++)target[24+i]=stoul(h.substr(2*i,2),nullptr,16);
    Search s(target,argv[3],argv[4],6);s.visit(edgeOfState(target),16);s.report();
}catch(const exception& e){cerr<<e.what()<<"\n";return 1;}
