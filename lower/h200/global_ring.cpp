// Carry two spare turns through the entire family graph, in two finite passes.
#define FTO_TRACE_ONLY
#define FTO_EXTRA_RING
#include "global_inverse.cpp"

static void propagate(B from,B to){
    check(!(from&to),"must not consume newly written bits");
    vector<const pair<const Body,Block>*> sources;
    for(auto& row:bank)if(any_of(row.second.flags.begin(),row.second.flags.end(),
            [from](B v){return v&from;}))sources.push_back(&row);
    cerr<<"sources "<<sources.size()<<endl;
    for(auto row:sources){
        vector<U> indices;
        for(U i=0;i<N;i++)if(row->second.flags[i]&from)indices.push_back(i);
        for(B m=0;m<16;m++){
            auto dest=plan(moved(row->first,m));
            for(U i:indices)mark(dest,turns[m][i],to);
        }
    }
    closeAll();
}
#ifndef FTO_RING_LIBRARY
int main(){
    model();rev.reserve(17000000);
    full();closeAll();
    report("catalogue",4);report("one_step");
    ifstream in("individual.tsv");
    singles(in);closeAll();report("prior",8);singles(in);closeAll();report("direct",8);
    string extra;check(!(in>>extra),"extra input");
    report("plus_individual");
    report("within_21",16);
    propagate(16,3);
    report("within_22",2);
    propagate(2,1);
    report("three_steps");
    mergeInverse();
    cerr<<"checked "<<replayed<<" solutions"<<endl;
}
#endif
