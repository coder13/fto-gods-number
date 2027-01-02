// Exact intersection of costed physical B orbits with one fixed-body slice.
// The source anchors are verified goal-to-prefix paths, not assumed legal.
#define EXACT_LIBRARY
#include "union_balls.cpp"

#include <sstream>

using namespace exact;

string cornerString(const State& x){return string(reinterpret_cast<const char*>(x.data()),24);}
string bword(U c,U t){
    vector<U> back;
    while(c||t){
        U d=exact::distance[c*TT+t];bool found=false;
        for(U j=0;j<MM;j++){
            U nc=ct[c][j],nt=tt[t][j];
            if(exact::distance[nc*TT+nt]+1==d){
                back.push_back(face[j]^8);c=nc;t=nt;found=true;break;
            }
        }
        check(found,"descending B word");
    }
    reverse(back.begin(),back.end());string s;
    const char* hex="0123456789abcdef";
    for(U m:back)s+=hex[m];
    return s.empty()?"-":s;
}
struct Best{U cost=999,anchor=0,c=0,t=0;};
#ifndef MATCH_LIBRARY
int main(int argc,char** argv)try{
    check(argc==5,"model body.hex anchors.tsv output.tsv");
    threads=2;many::init(argv[1],"/dev/null",0);
    exact::setup();
    ifstream bf(argv[2]);string h;bf>>h;check(h.size()==72,"body hex");
    State target=solved;
    for(U j=0;j<36;j++)target[24+j]=stoul(h.substr(2*j,2),nullptr,16);
    vector<Corner> sorted(corners,corners+C);sort(sorted.begin(),sorted.end());
    unordered_map<L,U> ci;
    for(U i=0;i<C;i++)check(ci.emplace(cornerCode(sorted[i]),i).second,"corner ids");
    vector<Best> best(C);
    ifstream in(argv[3]);U id,frame;string w;
    L anchors=0,edgeMatches=0,bodyMatches=0,within=0;
    array<L,17> costHist{};
    while(in>>id>>frame>>w){
        check(frame<12&&w.size()>=13&&w.size()<=16&&id==anchors,"anchor format");
        State x=mul(solved,rot[frame]);
        for(char a:w){U m=string("0123456789abcdef").find(a);check(m<16,"move");x=mul(x,moves[m]);}
        anchors++;
        int matching=-1;
        for(U t=0;t<TT;t++){
            bool yes=true;
            for(U j=24;j<36;j++)if(x[trit[t][j]]!=target[j]){yes=false;break;}
            if(yes){check(matching<0,"trit uniqueness");matching=t;}
        }
        if(matching<0)continue;
        edgeMatches++;
        U t=matching;State xt=mul(x,trit[t]);
        for(U c=0;c<CC;c++){
            const State& p=core[c];bool yes=true;
            for(U j=36;j<60;j++)if(xt[p[j]]!=target[j]){yes=false;break;}
            if(!yes)continue;
            bodyMatches++;
            State y=mul(xt,p);
            U ix=ci.at(cornerCode(y));
            check(equal(sorted[ix].begin(),sorted[ix].end(),y.begin()),"corner state");
            U cost=w.size()+exact::distance[c*TT+t];
            if(cost>23)continue;
            within++;
            if(cost<best[ix].cost)best[ix]={cost,id,c,t};
        }
    }
    check(in.eof(),"anchor parse");
    ofstream out(argv[4]);U count=0;
    for(U ix=0;ix<C;ix++)if(best[ix].cost<=23){
        auto v=best[ix];string bw=bword(v.c,v.t);
        check((bw=="-"?0:bw.size())==exact::distance[v.c*TT+v.t],"word distance");
        out<<ix<<"\t"<<v.cost<<"\t"<<v.anchor<<"\t"<<bw<<"\n";count++;
    }
    cerr<<"{\"anchors\":"<<anchors<<",\"edge_matching_anchors\":"<<edgeMatches
        <<",\"body_matching_representations\":"<<bodyMatches
        <<",\"budget23_representations\":"<<within<<",\"distinct_corners\":"<<count
        <<",\"elapsed_s\":"<<seconds()<<"}\n";
}catch(const exception& e){cerr<<e.what()<<"\n";return 1;}

#endif // MATCH_LIBRARY
