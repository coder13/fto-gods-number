// Bounded preflight of arbitrary sampled openings followed by two checkerboard runs.
// Every hit is checked on the complete physical body and priced by exact subgroup BFS.
#define MATCH_LIBRARY
#include "slice_match.cpp"
#include <random>
#include <iomanip>

namespace two {
constexpr U Cc=11520,Tt=81,M=8;
const U faces[2][4]={{0,1,2,5},{3,4,6,7}};
string bytes(const State& x,U a,U n){return string(reinterpret_cast<const char*>(x.data()+a),n);}
struct Side {
    vector<State> core,trit;
    vector<array<U,M>> ca,ta;
    vector<B> dist,via;
    vector<U> parent;
    vector<U> gen;
    bool inFace[8]{};
    Side(U s){
        bool fixed[60]{};
        for(U j=24;j<36;j++)fixed[j]=true;
        for(U f:faces[s]){
            inFace[f]=true;
            for(U j=36+3*f;j<39+3*f;j++)fixed[j]=true;
            gen.push_back(f);gen.push_back(f+8);
        }
        State unit=moves[16];vector<State> cg,tg;
        for(U m:gen){
            State c=moves[m],t=moves[m];
            for(U j=0;j<60;j++)if(fixed[j])c[j]=j;else t[j]=j;
            check(mul(c,t)==moves[m]&&mul(t,c)==moves[m],"factor");cg.push_back(c);tg.push_back(t);
        }
        unordered_map<string,U> cm,tm;
        core.push_back(unit);trit.push_back(unit);
        cm.emplace(bytes(unit,0,24),0);tm.emplace(bytes(unit,24,12),0);
        for(U i=0;i<core.size();i++){
            array<U,M> row{};
            for(U j=0;j<M;j++){
                State x=mul(core[i],cg[j]);auto [it,fresh]=cm.emplace(bytes(x,0,24),core.size());
                if(fresh)core.push_back(x);else check(core[it->second]==x,"core projection");
                row[j]=it->second;
            }
            ca.push_back(row);
        }
        for(U i=0;i<trit.size();i++){
            array<U,M> row{};
            for(U j=0;j<M;j++){
                State x=mul(trit[i],tg[j]);auto [it,fresh]=tm.emplace(bytes(x,24,12),trit.size());
                if(fresh)trit.push_back(x);else check(trit[it->second]==x,"trit projection");
                row[j]=it->second;
            }
            ta.push_back(row);
        }
        check(core.size()==Cc&&trit.size()==Tt,"side orders");
        dist.assign(Cc*Tt,255);via.resize(Cc*Tt);parent.resize(Cc*Tt);
        vector<U> q{0};q.reserve(Cc*Tt);dist[0]=0;
        array<U,12> hist{};
        for(U i=0;i<q.size();i++){
            U z=q[i],c=z/Tt,t=z%Tt,d=dist[z];check(d<=11,"side depth");hist[d]++;
            for(U j=0;j<M;j++){
                U n=ca[c][j]*Tt+ta[t][j];
                if(dist[n]!=255)continue;
                dist[n]=d+1;parent[n]=z;via[n]=gen[j];q.push_back(n);
            }
        }
        check(q.size()==Cc*Tt&&hist==array<U,12>{1,8,48,288,1728,9896,51808,220111,480467,166276,2457,32},"side histogram");
    }
    string path(U c,U t)const{
        string w;U z=c*Tt+t;const string hex="0123456789abcdef";
        while(z){w+=hex[via[z]];z=parent[z];}
        reverse(w.begin(),w.end());return w;
    }
};
struct Pair {U l,r;};
struct Cert {U cost=999,frame=0,cl=0,tl=0,cr=0,tr=0;string opening;};
struct Order {
    Side& l;Side& r;State target;
    unordered_map<string,Pair> byEdge;
    vector<Cert> best;
    L edgeHits=0,leftHits=0,bothHits=0,paid=0;
    Order(Side& a,Side& b,const State& t):l(a),r(b),target(t),best(Cc){
        for(U i=0;i<Tt;i++)for(U j=0;j<Tt;j++){
            State p=mul(l.trit[i],r.trit[j]);
            State prior=mul(target,many::inverse(p));
            check(byEdge.emplace(bytes(prior,24,12),Pair{i,j}).second,"unique edge trit pair");
        }
    }
    void consider(const State& x,U frame,const string& w,Pair p,
                  const vector<Corner>& sorted,const unordered_map<L,U>& rank){
        edgeHits++;vector<U> lc,rc;
        // On the right-board centres only the left core and right trit act.
        // On the left-board centres only the left trit and right core act.
        for(U c=0;c<Cc;c++){
            bool ok=true;
            for(U f=0;f<8&&ok;f++)if(r.inFace[f])for(U j=36+3*f;j<39+3*f;j++)
                if(x[l.core[c][r.trit[p.r][j]]]!=target[j]){ok=false;break;}
            if(ok)lc.push_back(c);
        }
        if(lc.empty())return;
        leftHits++;
        for(U c=0;c<Cc;c++){
            bool ok=true;
            for(U f=0;f<8&&ok;f++)if(l.inFace[f])for(U j=36+3*f;j<39+3*f;j++)
                if(x[l.trit[p.l][r.core[c][j]]]!=target[j]){ok=false;break;}
            if(ok)rc.push_back(c);
        }
        if(rc.empty())return;
        bothHits++;
        for(U c:lc)for(U d:rc){
            U cost=w.size()+l.dist[c*Tt+p.l]+r.dist[d*Tt+p.r];
            if(cost>23)continue;
            State y=mul(mul(mul(mul(x,l.core[c]),l.trit[p.l]),r.core[d]),r.trit[p.r]);
            check(equal(y.begin()+24,y.end(),target.begin()+24),"complete physical body");
            U ix=rank.at(cornerCode(y));
            check(equal(sorted[ix].begin(),sorted[ix].end(),y.begin()),"corner lookup");
            paid++;
            if(cost<best[ix].cost)best[ix]={cost,frame,c,p.l,d,p.r,w};
        }
    }
};
}
#ifndef TWO_LIBRARY
int main(int argc,char**argv)try{
    using namespace two;
    check(argc==5,"model body.hex trials-per-length output-prefix");
    threads=2;many::init(argv[1],"/dev/null",0);
    ifstream bf(argv[2]);string h;bf>>h;check(h.size()==72,"body hex");
    State target=solved;
    for(U i=0;i<36;i++)target[24+i]=stoul(h.substr(2*i,2),nullptr,16);
    U trials=stoul(argv[3]);check(trials>0&&trials<=100000000,"trial bound");
    Side a(0),b(1);Order ab(a,b,target),ba(b,a,target);Order* orders[]={&ab,&ba};
    vector<Corner> sorted(corners,corners+C);sort(sorted.begin(),sorted.end());
    unordered_map<L,U> rank;for(U i=0;i<C;i++)check(rank.emplace(cornerCode(sorted[i]),i).second,"corner rank");
    bool allowed[16][16];
    for(U i=0;i<16;i++)for(U j=0;j<16;j++)
        allowed[i][j]=i%8!=j%8&&(i%8<j%8||mul(moves[i],moves[j])!=mul(moves[j],moves[i]));
    vector<U> next[16];for(U i=0;i<16;i++)for(U j=0;j<16;j++)if(allowed[i][j])next[i].push_back(j);
    mt19937_64 rng(0x46544f3230323731ULL);
    const string hex="0123456789abcdef";
    // One shared trial stream per opening length, tested in both orders.
    for(U len:{8U,10U,12U,14U}){
        array<vector<Cert>,2> saveBest={vector<Cert>(Cc),vector<Cert>(Cc)};
        for(auto o:orders){o->best.assign(Cc,Cert{});o->edgeHits=o->leftHits=o->bothHits=o->paid=0;}
        for(U trial=0;trial<trials;trial++){
            U frame=rng()%12,m=rng()%16;
            array<U,16> word{};word[0]=m;
            array<B,12> edge,after;
            for(U j=0;j<12;j++)edge[j]=solved[rot[frame][24+j]];
            for(U k=0;k<len;k++){
                if(k){auto& choices=next[m];m=choices[rng()%choices.size()];word[k]=m;}
                for(U j=0;j<12;j++)after[j]=edge[moves[m][24+j]-24];
                edge=after;
            }
            for(auto o:orders){
                auto found=o->byEdge.find(string(reinterpret_cast<char*>(edge.data()),12));
                if(found==o->byEdge.end())continue;
                State x=mul(solved,rot[frame]);string w;
                for(U k=0;k<len;k++){x=mul(x,moves[word[k]]);w+=hex[word[k]];}
                o->consider(x,frame,w,found->second,sorted,rank);
            }
        }
        for(U s=0;s<2;s++){
            auto& o=*orders[s];string stem=string(argv[4])+"-p"+to_string(len)+"-o"+to_string(s);
            ofstream out(stem+".tsv");U n=0;
            for(U ix=0;ix<Cc;ix++)if(o.best[ix].cost<=23){
                auto v=o.best[ix];string l=o.l.path(v.cl,v.tl),r=o.r.path(v.cr,v.tr);
                check(v.opening.size()+l.size()+r.size()==v.cost,"charged witness");
                out<<ix<<"\t"<<v.cost<<"\t"<<v.frame<<"\t"<<v.opening<<"\t"
                   <<(l.empty()?"-":l)<<"\t"<<(r.empty()?"-":r)<<"\n";n++;
            }
            cerr<<"{\"length\":"<<len<<",\"order\":"<<s<<",\"trials\":"<<trials
                <<",\"edge_hits\":"<<o.edgeHits<<",\"left_center_hits\":"<<o.leftHits
                <<",\"both_center_hits\":"<<o.bothHits<<",\"paid_representations\":"<<o.paid
                <<",\"distinct_corners\":"<<n<<",\"elapsed_s\":"<<seconds()<<"}\n";
        }
        check(seconds()<900,"preflight time limit");
    }
}catch(const exception& e){cerr<<e.what()<<"\n";return 1;}

#endif // TWO_LIBRARY
