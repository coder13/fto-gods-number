// Meet at equal edges and equal unnamed triples. The two halves can
// disagree on corners and on the colour permutation of either palette.
// Keep only positive witnesses. The count never assumes completeness.
#include "global_frontier.hpp"
using namespace frontier;
using Path=vector<B>;
struct Entry{State x;Path w;};
unordered_map<L,vector<Entry>> rows;
map<State,Path> answer;
B renamed[G][16];
State act(const State& x,U g){
    State y;
    for(int i=0;i<60;i++)y[i]=col[g][x[pos[g][i]]];
    return y;
}
State stepSite(const State& x,B m){
    State y;
    for(int i=0;i<60;i++)y[i]=x[moves[m][i]];
    return y;
}
State playSite(State x,const Path& w){
    for(auto m:w)x=stepSite(x,m);
    return x;
}
void add(const State& x,const Path& path,U e,U g,U h,U key){
    auto y=act(act(x,g),h);
    Path w;
    for(auto it=path.rbegin();it!=path.rend();it++)
        w.push_back(renamed[h][renamed[g][*it^8]]);
    auto& bucket=rows[L(e)*range+key];
    for(auto& z:bucket)if(z.x==y){
        if(w.size()<z.w.size())z.w=w;
        return;
    }
    bucket.push_back({y,w});
}
void walk(const State& x,Path& path,U bound){
    Edge edge;copy_n(x.begin()+24,12,edge.begin());
    auto [rep,g]=canonical(edge);
    U e=edgeId.at(edgeCode(rep)),v=0;
    for(int s:{0,1}){
        Pattern p;
        for(int j=0;j<12;j++)p[j]=digit[x[slots[s][j]]-36];
        v=v*P+rankPattern(p);
    }
    v=sh[16][g]->apply(v);
    U k=normKey(e,v);
    if(v==k)add(x,path,e,g,0,k);
    for(S h:ties[e])if(sh[16][h]->apply(v)==k)add(x,path,e,g,h,k);
    if(path.size()==bound)return;
    // A subset suffices. Restrict the first turn and avoid immediate
    // repeats of a face. No absence claim relies on these restrictions.
    for(B m=0;m<(path.empty()?1:16);m++){
        if(!path.empty()&&m%8==path.back()%8)continue;
        path.push_back(m);
        walk(stepSite(x,m),path,bound);
        path.pop_back();
    }
}
void join(){
    map<State,U> toSolved;
    for(U g=0;g<G;g++)toSolved[act(solved,g)]=G;
    check(toSolved.size()==12,"frames");
    for(auto& [x,g]:toSolved){
        for(U t=0;t<G;t++)if(act(x,t)==solved){g=t;break;}
        check(g<G,"unreachable frame");
    }
    for(auto& [k,b]:rows){
        if(b.size()<2)continue;
        for(auto& a:b){
            U g=toSolved.at(playSite(a.x,a.w));
            for(auto& y:b)if(a.x!=y.x){
                State z=act(playSite(y.x,a.w),g);
                auto [it,newRow]=answer.try_emplace(z);
                auto& w=it->second;
                if(!newRow&&w.size()<=a.w.size()+y.w.size())continue;
                w.clear();
                for(auto m=a.w.rbegin();m!=a.w.rend();m++)w.push_back(renamed[g][*m^8]);
                for(auto m:y.w)w.push_back(renamed[g][m]);
                check(toSolved.count(playSite(z,w))&&query(z)==query(solved),"return");
                check(equal(z.begin()+24,z.begin()+36,solved.begin()+24),"return frame");
            }
        }
    }
}
int main(int argc,char** argv)try{
    check(argc==2,"half-depth");
    U d=stoi(argv[1]);check(d>0&&d<=7,"half-depth range");
    init();
    for(U g=0;g<G;g++)for(U i=0;i<16;i++){
        U hits=0;
        for(U j=0;j<16;j++){
            bool ok=true;
            for(int a=0;a<60;a++)ok&=moves[i][pos[g][a]]==pos[g][moves[j][a]];
            if(ok){renamed[g][i]=j;hits++;}
        }
        check(hits==1,"move conjugation");
    }
    Path p;walk(solved,p,d);join();
    constexpr char hex[]="0123456789abcdef";
    for(auto& [x,w]:answer){
        for(B b:x)cout<<hex[b/16]<<hex[b%16];
        cout<<'\t';for(B m:w)cout<<hex[m];cout<<'\n';
    }
    cerr<<rows.size()<<" templates "<<answer.size()<<" witnesses "<<seconds()<<" sec"<<endl;
}catch(const exception& e){cerr<<e.what()<<endl;return 1;}
