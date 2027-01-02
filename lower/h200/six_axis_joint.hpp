#pragma once
// Multiple flip pairs can use the same center join even when their
// corner actions differ. Keep independent balls and re-expand the
// full source rows for EACH pair on a center match.
namespace axisjoin {
using namespace hsample;
sixhalf::Spec other;
bool joint=false;
vector<Layer> otherHist;
Layer united;
const vector<Layer>& history(B group){return group?otherHist:hist;}
const sixhalf::Spec& config(B group){return group?other:spec;}
L payload(B group,L x,A a){
    S c=symCorner[a.g%G][config(group).corner[a.g/G][moveCorner[a.m][x>>48]]];
    return (L(c)<<48)|shuf[a.m][a.g](x);
}
L minimum(B group,U e,L x){
    L v=x;
    for(auto g:graph.ties[e])v=min(v,payload(group,x,{e,g,16}));
    return v;
}
void prepare(){
    ifstream f("other",ios::binary);
    joint=bool(f);
    if(joint){
        read(f,other);check(f.peek()==EOF,"second payload tail");
        check(other.expected==spec.expected&&other.fixed==spec.fixed&&
              equal(begin(spec.active),end(spec.active),begin(other.active)),"different symmetry");
        for(U i=0;i<8;i++)
            check(equal(spec.lifts[i].begin()+24,spec.lifts[i].end(),other.lifts[i].begin()+24),"different body lift");
        swap(spec,other);
        build();otherHist.swap(hist);
        swap(spec,other);
    }
    build();
    if(!joint)return;
    united.resize(spec.expected);
    parallel(spec.expected,[&](U e){
        thread_local Keys keys;
        thread_local Bucket tmp;
        tmp.clear();
        keys.clear(hist.back()[e].size()+otherHist.back()[e].size());
        for(auto* path:{&hist,&otherHist})for(L x:path->back()[e])
            if(keys.insert(x&MASK))tmp.push_back(x&MASK);
        united[e]=tmp;
    });
    L n=0;
    for(auto& b:united)n+=b.size();
    cout<<"shared center rows "<<n<<" elapsed_s "<<seconds()<<endl;
}
void checkShort(){
    for(B group=0;group<=joint;group++){
        vector<L> totals(spec.expected);
        for(int d=0;d<8;d++){
            const auto& shell=history(group)[d];
            parallel(spec.expected,[&](U e){
                if(shell[e].empty())return;
                thread_local Keys table;
                table.clear(shell[e].size());
                for(L x:shell[e])table.insert(x);
                auto probe=[&](A a){
                    for(L x:shell[a.from]){
                        L y=payload(group,x,a);
                        L z=(L(flipCorner[y>>48])<<48)|(y&MASK);
                        check(!table.has(minimum(group,e,y))&&!table.has(minimum(group,e,z)),"short intersection");
                        totals[e]++;
                    }
                };
                for(auto a:graph.translatedIncoming[e])probe(a);
                U src=graph.translatedOut[e][16].to;
                auto a=graph.translatedOut[src][16];
                check(a.to==e,"translation inverse");
                probe({src,a.g,16});
            });
        }
        cout<<"through 15 group "<<int(group)<<" checks "<<accumulate(totals.begin(),totals.end(),L(0))<<" elapsed_s "<<seconds()<<endl;
    }
}
void pathBack(ofstream& out,B group,U e,L v,int d){
    record(out,e,v);
    if(!d){out<<endl;return;}
    for(auto a:graph.incoming[e])for(L x:history(group)[d-1][a.from]){
        if(minimum(group,e,payload(group,x,a))==v){pathBack(out,group,a.from,x,d-1);return;}
    }
    check(false,"missing parent");
}
// Independently verify that the chosen task roots and all lifted phase
// cells cover every canonical (edge,axis) incidence. Ties at a cell need
// not be applied mid-stream: they permute its full off-axis move set.
void checkCells(){
    vector<B> seen(parent.size());
    for(U id:roots)for(B side:{0,1})for(B cell=0;cell<9;cell++){
        auto p=beginRoute(id,side,cell);
        auto add=[&](S g){
            U i=4*p.src+mapped(g,p.blocked);
            check(parent[i]==id,"cell crosses tasks");
            seen[i]=1;
        };
        add(0);for(S g:graph.ties[p.src])add(g);
    }
    check(find(seen.begin(),seen.end(),0)==seen.end(),"unvisited cell");
    cout<<"covered edge-axis cells "<<seen.size()<<endl;
}
}
