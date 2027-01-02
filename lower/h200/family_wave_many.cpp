// Shared meet table for many families. Positive discovery only.
#ifdef __clang__
#pragma clang diagnostic ignored "-Wreturn-type"
#endif
#define main unused_lifted_shell_program
#include "six_lifted_shell.cpp"
#undef main
#include "six_incidence_counts.hpp"
#include <set>
#include <map>
namespace many {
State inverse(const State& p){
    State q{};
    for(int j=0;j<60;j++){check(p[j]<60,"permutation");q[p[j]]=j;}
    check(mul(q,p)==moves[16],"not invertible");return q;
}
State ic[G],ip[G],ia[G];
vector<S> colour;
struct Family{
    State body;
};
vector<Family> targets;
void init(const char* path,const char* queries,U count){
    ifstream f(path,ios::binary);
    read(f,solved);read(f,D);read(f,moves);read(f,corners);
    for(int g=0;g<G;g++){read(f,pos[g]);read(f,col[g]);}
    for(U i=0;i<N;i++){read(f,edges[i]);read(f,orderH[i]);}
    read(f,control);read(f,rot);read(f,A);check(f.peek()==EOF,"model");
    buildMoves();buildGraph();setup();
    set<State> distinct;
    for(S i=0;i<G;i++){
        ic[i]=inverse(col[i]);ip[i]=inverse(pos[i]);ia[i]=inverse(A[i]);
        if(distinct.insert(col[i]).second)colour.push_back(i);
    }
    check(colour.size()==48,"colours");
    ifstream in(queries);
    for(U i=0;i<count;i++){
        string s;check(bool(in>>s)&&s.size()==72,"body");
        State t=solved;
        for(int j=0;j<36;j++)t[24+j]=stoul(s.substr(2*j,2),nullptr,16);
        pack(t);
        Edge e;copy_n(t.begin()+24,12,e.begin());
        sort(e.begin(),e.end());
        for(int k=0;k<12;k++)check(e[k]==k+24,"edge input");
        targets.push_back({t});
    }
}
struct Work{
    U e;S g,h;
    State lab,site;
};
// c_g T V p_g = R. Force the edges of V, canonicalize them by h,
// and replace V with A_h^-1 U p_h^-1. Other site choices with the
// same colour map differ by a pure rotation on the right.
vector<Work> back(U f,const State& t){
    State ti=moves[16];
    for(int j=24;j<36;j++)ti[t[j]]=j;
    vector<Work> out;
    for(auto g:colour){
        Edge x;
        for(int j=0;j<12;j++)x[j]=ti[ic[g][edges[f][ip[g][j+24]-24]]];
        vector<S> others;
        auto [y,k]=canonical(x,&others);
        U e=edgeId.at(edgeCode(y));others.push_back(k);
        check(orderH[e]==others.size(),"ties");
        for(auto h:others){
            auto lab=mul(col[g],mul(t,ia[h])),site=mul(ip[h],pos[g]);
            for(int j=0;j<12;j++)check(lab[y[site[24+j]-24]]==edges[f][j],"inverse incidence");
            out.push_back({e,g,h,lab,site});
        }
    }
    return out;
}
// Compare against enumerating all normalized target images of all
// 416,888 source edges. Charge tied destination transports separately.
void audit(const State& t,U limit){
    set<State> images;
    for(int g=0;g<G;g++){
        auto s=mul(col[g],mul(t,pos[g]));
        if(s[24]==24)images.insert(s);
    }
    check(images.size()==48,"audit requires a free body");
    vector<vector<pair<U,State>>> left(limit);
    for(U e=0;e<N;e++)for(auto& s:images){
        Edge x;
        for(int j=0;j<12;j++)x[j]=s[edges[e][j]];
        auto [y,g]=canonical(x);U f=edgeId.at(edgeCode(y));
        if(f<limit)left[f].push_back({e,s});
    }
    double mid=seconds();
    L count=0;
    for(U f=0;f<limit;f++){
        multiset<pair<U,State>> wanted,got;
        for(auto& x:left[f])for(U k=0;k<orderH[f];k++)wanted.insert(x);
        for(auto& a:back(f,t)){
            S g=0;
            while(g<G&&(pos[g]!=a.site||ic[g][a.lab[24]]!=24))++g;
            check(g<G,"normal target image");
            got.emplace(a.e,mul(ic[g],a.lab));
        }
        check(got==wanted,"inverse and forward incidences differ");
        count+=got.size();
    }
    cerr<<"checked "<<count<<" forward_end "<<mid<<" audit_end "<<seconds()<<endl;
}
Front ball(N);
// An oriented corner row fixes its 24-site permutation. Tabulate
// y U^-1 by taking a predecessor of U and undoing its last turn first.
vector<array<S,C>> pull;
S reverseSym[G],strip[G];
void cornersInit(){
    pull.resize(C);
    map<pair<State,State>,S> index;
    for(S g=0;g<G;g++)index[{pos[g],col[g]}]=g;
    for(S g=0;g<G;g++){
        reverseSym[g]=index.at({ip[g],ic[g]});strip[g]=index.at({A[g],ic[g]});
    }
    S home=pack(solved)>>48;
    iota(pull[home].begin(),pull[home].end(),0);
    vector<S> queue{home};
    vector<bool> seen(C);seen[home]=true;
    vector<Corner> sites(C);iota(sites[home].begin(),sites[home].end(),0);
    for(U i=0;i<queue.size();i++){
        S x=queue[i];
        for(B m=0;m<16;m++){
            S y=moveCorner[m][x];
            Corner map;
            for(int j=0;j<24;j++)map[j]=sites[x][moves[m][j]];
            if(seen[y]){check(map==sites[y],"ambiguous corners");continue;}
            sites[y]=map;queue.push_back(y);seen[y]=true;
            for(U z=0;z<C;z++)pull[y][z]=pull[x][moveCorner[m^8][z]];
        }
    }
    check(queue.size()==C,"corner group");
    for(auto& r:rot){
        S k=pack(mul(solved,r))>>48;
        check(equal(sites[k].begin(),sites[k].end(),r.begin()),"rotated corners");
    }
}
void build(){
    Lift root{pack(solved),0,{}};
    iota(root.site.begin(),root.site.end(),0);
    ball[edgeOf(solved)].push_back(root);
    for(U d=1;d<=8;d++){
        labeled::expand(d,[&](U e,const vector<Lift>& s){
            auto& a=ball[e];
            for(auto x:s){x.word|=L(d)<<60;a.push_back(x);}
        });
    }
    L n=0;for(auto& a:ball)n+=a.size();
    check(n==21531553,"ball");
}
U leftDepth=1,rightDepth=3;
bool screened=false;
using Tail=array<Link,5>;
struct Part{
    U e,n;Tail t;
    L token(const Lift& x)const{
        L w=x.word&((L(1)<<60)-1);U d=x.word>>60;
        for(U i=0;i<n;i++)w=append(w,d++,t[i]);
        return w|(L(d)<<60);
    }
    Plan plan(State lab,State site)const{
        for(int i=int(n)-1;i>=0;i--)lab=mul(lab,A[t[i].g]);
        for(int i=int(n)-1;i>=0;i--)site=mul(moves[t[i].m],mul(pos[t[i].g],site));
        Plan out;
        for(int j=0;j<24;j++){
            out.left[j]=digit[lab[36+j]-36];
            out.src[j]=site[59-j]-36;
        }
#ifdef __aarch64__
        out.lookup.val[0]=vld1q_u8(out.left.data());
        out.lookup.val[1]=vcombine_u8(vld1_u8(out.left.data()+16),vdup_n_u8(0));
        out.low=vld1q_u8(out.src.data());out.high=vld1_u8(out.src.data()+16);
#endif
        return out;
    }
};
template<class Func> void enumerate(U e,U n,Part& a,Func& fun){
    if(!n){
        if(ball[e].empty())return;
        a.e=e;fun(a);return;
    }
    for(auto link:incoming[e]){
        if(n<a.n){
            U m=link.m&7,here=renameMove[link.g][link.m]&7,next=a.t[n].m&7;
            if(here==next)continue;
            if(next==opposite[here]){
                if(m>opposite[m])continue;
                if(n+1<a.n&&opposite[renameMove[a.t[n].g][a.t[n].m]&7]==(a.t[n+1].m&7))continue;
            }
        }
        a.t[n-1]=link;enumerate(link.from,n-1,a,fun);
    }
}
template<class Func> void pathsFor(U e,U n,Func fun){
    fun(Part{e,0,{}});
    Part a{e,n,{}};enumerate(e,n,a,fun);
}
struct Right {
    struct Row{L key;U part,idx;};
    vector<Row> all;
    vector<Part> paths;
    vector<U> heads,next,unique;
    vector<L> bits;
    U slot(L x)const{
        return ((x^(x>>24))*0xd6e8feb86659fd93ULL)>>(64-6-__builtin_ctzll(bits.size()));
    }
    U hash(L x)const{return ((x^(x>>21))*0x9e3779b97f4a7c15ULL)>>(64-__builtin_ctzll(heads.size()));}
    void init(U f){
        paths.clear();all.clear();
        pathsFor(f,rightDepth,[&](const Part& t){paths.push_back(t);});
        size_t n=0;for(auto& t:paths)n+=ball[t.e].size();
        check(n<(1u<<26),"choose a smaller right bucket");
        U len=2;while(len<n)len*=2;
        heads.assign(len,~U(0));next.resize(n);all.reserve(n);
        if(screened)bits.assign(max(1024U,len/4),0);
        else unique.assign(len*2,~U(0));
        for(U i=0;i<paths.size();i++){
            auto& t=paths[i];auto& a=ball[t.e];
            auto p=t.plan(solved,moves[16]);
            for(U j=0;j<a.size();j++){
                if(screened){
                    L centres=p.fast(a[j].site);
                    U ix=slot(centres);bits[ix>>6]|=L(1)<<(ix&63);
                    all.push_back({centres,i,j});continue;
                }
                S corner=a[j].row>>48;
                for(U b=0;b<t.n;b++){
                    auto q=t.t[b];
                    corner=symCorner[q.g][moveCorner[q.m][corner]];
                }
                L key=p.fast(a[j].site)|(L(corner)<<48);
                U b=((key^(key>>29))*0x9e3779b97f4a7c15ULL)>>(64-__builtin_ctzll(unique.size()));
                while(unique[b]!=~U(0)&&all[unique[b]].key!=key)b=(b+1)&(unique.size()-1);
                if(unique[b]!=~U(0))continue;
                unique[b]=all.size();all.push_back({key,i,j});
            }
        }
        for(U i=0;i<all.size();i++){
            U k=hash(all[i].key&MASK);next[i]=heads[k];heads[k]=i;
        }
    }
};
struct Stats{L left=0,right=0,matched=0,distinct=0;double prep=0,rbuild=0,join=0;};
struct Result{S k;L left,right;S g,h;};
struct Output{
    vector<Result> records;
    vector<B> seen=vector<B>(C);
};
State perm(L w){return permutation(w&((L(1)<<60)-1),w>>60);}
void scan(const Work& a,const Right& r,Output& out,Stats& stat){
    pathsFor(a.e,leftDepth,[&](Part t){
        if(ball[t.e].empty())return;
        auto p=t.plan(a.lab,a.site);
        stat.left+=ball[t.e].size();
        for(auto& x:ball[t.e]){
            L key=p.fast(x.site);
            if(screened){
                U ix=r.slot(key);
                if(!(r.bits[ix>>6]&(L(1)<<(ix&63))))continue;
            }
            S l=C;
            for(U i=r.heads[r.hash(key)];i!=~U(0);i=r.next[i]){
                auto& b=r.all[i];if(key!=(b.key&MASK))continue;
                stat.matched++;
                if(l==C){
                    l=x.row>>48;
                    for(U j=0;j<t.n;j++){
                        auto q=t.t[j];
                        l=symCorner[q.g][moveCorner[q.m][l]];
                    }
                }
                auto& u=r.paths[b.part];
                S rightCorner=b.key>>48;
                if(screened){
                    rightCorner=ball[u.e][b.idx].row>>48;
                    for(U j=0;j<u.n;j++){
                        auto q=u.t[j];
                        rightCorner=symCorner[q.g][moveCorner[q.m][rightCorner]];
                    }
                }
                S y0=symCorner[a.h][symCorner[reverseSym[a.g]][rightCorner]];
                S k=symCorner[strip[a.h]][pull[l][y0]];
                if(out.seen[k])continue;
                L v=t.token(x),w=u.token(ball[u.e][b.idx]);
                auto z=mul(ia[a.h],mul(perm(v),a.site));
                auto y=mul(ic[a.g],mul(solved,perm(w)));
                Corner startCorner;
                for(int j=0;j<24;j++)startCorner[z[j]]=y[j];
                check(corners[k]==startCorner,"corner recovery");
                out.seen[k]=1;out.records.push_back({k,v,w,a.g,a.h});stat.distinct++;
            }
        }
    });
}
void run(U first,U count,U stride,U width,int mode){
    auto begin=seconds();
    Right r;Stats stats;
    vector<Output> out(targets.size());
    for(U j=0;j<count;j++){
        U f=first+j*stride;
        if((mode==1&&orderH[f]!=1)||(mode==2&&orderH[f]==1))continue;
        for(U i=0;i<targets.size();i+=width){
            double t=seconds();
            r.init(f);stats.rbuild+=seconds()-t;stats.right+=r.all.size();
            for(U k=i;k<min(U(targets.size()),i+width);k++){
                t=seconds();auto work=back(f,targets[k].body);stats.prep+=seconds()-t;
                t=seconds();
                for(auto& a:work)scan(a,r,out[k],stats);
                stats.join+=seconds()-t;
            }
        }
        if(j<10||j%32==0)cerr<<"bucket "<<f<<" left "<<stats.left<<" right "<<stats.right<<" pairs "<<stats.matched<<" unique "<<stats.distinct<<" elapsed "<<seconds()-begin<<endl;
    }
    for(U j=0;j<targets.size();j++)for(auto& x:out[j].records)
        cout<<"hit "<<j<<" "<<x.k<<" "<<x.left<<" "<<x.right<<" "<<x.g<<" "<<x.h<<"\n";
    cout.flush();
    cerr<<"width "<<width<<" families "<<targets.size()<<" left "<<stats.left
        <<" right "<<stats.right<<" matched "<<stats.matched<<" hits "<<stats.distinct
        <<" prepare "<<stats.prep<<" right_build "<<stats.rbuild<<" join "<<stats.join
        <<" elapsed "<<seconds()-begin<<endl;
}
}
#ifndef FAMILY_WAVE_MANY_LIBRARY
int main(int argc,char** argv)try{
    using namespace many;
    check(argc==6||argc==10||argc==12||argc==13,"model queries count buckets threads [first stride width mode [left right [screen]]]");
    threads=stoi(argv[5]);
    check(threads>=1&&threads<=32&&stoul(argv[3])>0&&stoul(argv[4])<=N,"dimensions");
    init(argv[1],argv[2],stoul(argv[3]));
    cerr<<"setup "<<seconds()<<endl;
    if(argc==6){
        for(auto& t:targets)audit(t.body,stoul(argv[4]));
        return 0;
    }
    U first=stoul(argv[6]),stride=stoul(argv[7]),width=stoul(argv[8]),n=stoul(argv[4]);
    if(argc==13){check(string(argv[12])=="screen","option");screened=true;}
    if(argc>=12){
        U l=stoul(argv[10]),r=stoul(argv[11]);
        check(l>=9&&l<=11&&r>=9&&r<=13&&l+r<=23,"budget");
        leftDepth=l-8;rightDepth=r-8;
    }
    check(n&&stride&&first+L(n-1)*stride<N&&stoi(argv[9])>=0&&stoi(argv[9])<=2,"range");
    build();cornersInit();cerr<<"ball_end "<<seconds()<<endl;
    if(width)run(first,n,stride,width,stoi(argv[9]));
    else for(U b:{1U,U(targets.size())}){
        cout<<"trial "<<b<<endl;
        run(first,n,stride,b,stoi(argv[9]));
    }
}catch(const exception& e){cerr<<e.what()<<endl;return 1;}
#endif
