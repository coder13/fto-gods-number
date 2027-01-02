// Validate the exact mixed left frontier by carrying labeled center sites
// and canonicalizing the full (colored row, center sites) under edge ties.
// The final layer can be consumed one edge at a time.
#define SIX_MIXED_LIBRARY
#include "six_mixed_probe.cpp"
#include <sys/resource.h>

namespace labeled {
bool lessKey(const Lift& a,const Lift& b){
    return a.row!=b.row?a.row<b.row:a.site<b.site;
}
bool equalKey(const Lift& a,const Lift& b){
    return a.row==b.row&&a.site==b.site;
}
Lift arc(const Lift& x,U depth,Link a){
    return {applyRow(x.row,a),append(x.word,depth,a),lift(x.site,a)};
}
template<class F>void expand(U depth,F consume){
    Front prev(N),now(N);
    Lift root{pack(solved),0,{}};
    iota(root.site.begin(),root.site.end(),0);
    now[edgeOf(solved)].push_back(root);
    vector<vector<pair<L,U>>> colored(N);
    colored[edgeOf(solved)].emplace_back(root.row,0);
    constexpr U counts[]={1,1,6,56,726,9341,120275,1545862,19851275};
    constexpr U upper[]={1,1,6,56,726,9360,121016,1564416,20225128};
    check(depth>=1&&depth<=8,"unsupported depth");
    for(U d=1;d<=depth;d++){
        Front next(N);
        L count=0,overlap=0;
        array<L,9> earliest{};
        vector<Lift> tmp;
        for(U e=0;e<N;e++){
            tmp.clear();
            for(auto a:incoming[e])for(auto& x:now[a.from]){
                Lift y=arc(x,d-1,a);
                Lift best=y;
                for(S g:ties[e]){
                    Lift z=arc(y,d,{e,g,16});
                    if(lessKey(z,best))best=z;
                }
                tmp.push_back(best);
            }
            if(tmp.empty())continue;
            sort(tmp.begin(),tmp.end(),lessKey);
            tmp.erase(unique(tmp.begin(),tmp.end(),equalKey),tmp.end());
            auto seen=[&](const Lift& x){
                for(auto bucket:{&prev[e],&now[e]})
                    if(binary_search(bucket->begin(),bucket->end(),x,lessKey))return true;
                return false;
            };
            tmp.erase(remove_if(tmp.begin(),tmp.end(),seen),tmp.end());
            for(U j=0;j<tmp.size();j++){
                verify(tmp[j],d,e);
                if(j&&tmp[j].row==tmp[j-1].row){
                    if(!overlap)cout<<"example "<<d<<" "<<tmp[j-1].word<<" "<<tmp[j].word<<endl;
                    overlap++;
                    continue;
                }
                auto& colors=colored[e];
                auto i=lower_bound(colors.begin(),colors.end(),tmp[j].row,
                    [](const auto& y,L row){return y.first<row;});
                earliest[i!=colors.end()&&i->first==tmp[j].row?i->second:d]++;
            }
            if(d<depth){
                auto& colors=colored[e];
                for(const auto& y:tmp)colors.emplace_back(y.row,d);
                sort(colors.begin(),colors.end());
                colors.erase(unique(colors.begin(),colors.end(),[](auto a,auto b){
                    return a.first==b.first;
                }),colors.end());
            }
            count+=tmp.size();
            if(d==depth)consume(e,tmp);
            else next[e]=tmp;
        }
        check(count<=upper[d],"normal word bound");
        check(count==overlap+accumulate(earliest.begin(),earliest.end(),L(0)),"accounting");
        check(counts[d]==earliest[d],"color projection");
        cout<<"depth "<<d<<" rows "<<count<<" same-layer extra "<<overlap<<" first colored";
        for(U i=0;i<=d;i++)cout<<" "<<earliest[i];
        cout<<" elapsed_s "<<seconds()<<endl;
        prev=std::move(now);now=std::move(next);
    }
}
}

int main(int argc,char** argv){
    check(argc==2,"depth");threads=1;
    ifstream f("model",ios::binary);
    read(f,solved);read(f,D);read(f,moves);read(f,corners);
    for(int g=0;g<G;g++){read(f,pos[g]);read(f,col[g]);}
    for(U i=0;i<N;i++){read(f,edges[i]);read(f,orderH[i]);}
    read(f,control);read(f,rot);read(f,A);
    check(f.peek()==EOF,"trailing model bytes");
    buildMoves();buildGraph();setup();
    labeled::expand(stoul(argv[1]),[](U,const vector<Lift>&){});
    rusage usage{};
    check(getrusage(RUSAGE_SELF,&usage)==0,"usage");
    cout<<"maxrss "<<usage.ru_maxrss<<endl;
}
