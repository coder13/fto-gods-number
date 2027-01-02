// Price stronger, hypothetical uniform bounds at one verified body.
// Quotienting the body walk is sound since symmetry conjugates the turns.
// This calculation never adds the hypothetical neighbourhoods to coverage.
#define FTO_TRACE_ONLY
#include "global_inverse.cpp"
#include <set>
#include <sstream>
int main(int argc,char** argv){
    check(argc==3||argc==4,"anchor ledger, complete family list, optional 20-turn requests");model();
    ifstream ledger(argv[1]),list(argv[2]);string tag,s;
    set<Body> complete;
    while(getline(list,s)){
        auto b=readhex<36>(s.substr(0,72));
        check(complete.insert(b).second,"repeated family");
    }
    check(complete.size()==1752,"wrong snapshot");
    check(bool(ledger>>tag>>s)&&tag=="FTO1","root");
    Body base=readhex<36>(s);
    string label=s;
    check(canon(base).first==base&&complete.count(base),"wrong anchor");
    vector<U> h=stabilizer(base);
    array<unsigned,N> distance;
    distance.fill(24);
    for(U i=0;i<N;i++){
        check(bool(ledger>>s)&&s.size()<=21,"ledger length");
        unsigned d=s=="-"?0:s.size();
        for(U g:h){
            auto& j=distance[act[g][i]];
            j=min(j,d);
        }
    }
    check(!(ledger>>s),"trailing evidence");
    vector<Body> queue{base};
    set<Body> seen{base};
    cout<<"radius\tanchor_budget\tmissing_corner_orbits\tmissing_rows\tfamilies\tadditional_families\tpositions\n";
    size_t first=0,known=0;
    L positions=0;
    for(unsigned r=0;r<=6;r++){
        auto end=queue.size();
        for(size_t j=first;j<end;j++){
            Body x=queue[j];
            known+=complete.count(x);
            positions+=L(N)*(48/stabilizer(x).size());
            if(r==6)continue;
            for(B m=0;m<16;m++){
                auto b=canon(moved(x,m)).first;
                if(seen.insert(b).second)queue.push_back(b);
            }
        }
        first=end;
        unsigned missing=0,gaps=0;
        ostringstream indices;
        for(U i=0;i<N;i++)if(distance[i]>23-r){
            missing++;
            if(none_of(h.begin(),h.end(),[i](U g){return act[g][i]<i;})){
                gaps++;indices<<'\t'<<i;
            }
        }
        if(r==3&&argc==4){
            ofstream out(argv[3]);
            out<<label<<'\t'<<h.size()<<'\t'<<missing<<indices.str()<<'\n';
            out.close();check(bool(out),"gap export");
        }
        cout<<r<<'\t'<<23-r<<'\t'<<gaps<<'\t'<<missing<<'\t'<<end<<'\t'<<end-known<<'\t'<<positions<<endl;
        if(r<=2)check(!missing&&known==end,"missing certified family");
    }
}
