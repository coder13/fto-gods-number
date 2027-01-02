// Share one comparison across every equal action on the centre sites.
// Restore all frame choices, and hence their distinct corners, on a match.
#define FAMILY_WAVE_MANY_LIBRARY
#include "family_wave_many.cpp"
namespace meet {
using namespace many;
constexpr U shift=12,bins=1u<<shift,addr=16+shift;
constexpr L low=(L(1)<<addr)-1,shortKey=(L(1)<<48)-1;
// Permute 48 bits before cutting the index into high and low parts.
// Each xor shift and multiplication by an odd number is invertible.
inline L permute(L x){
    x=((x^(x>>19))*0xbb133111ebd1ULL)&shortKey;
    x=((x^(x>>23))*0xa0761d6478bdULL)&shortKey;
    return x^(x>>21);
}
struct Owner{U body;S g,h;};
struct Source{Work action;vector<Owner> users;};
using Signature=tuple<U,Sites,Sites>;
vector<Source> sources(U f){
    map<Signature,U> index;
    vector<Source> out;
    for(U i=0;i<targets.size();i++)for(auto& a:back(f,targets[i].body)){
        auto plan=Part{a.e,0,{}}.plan(a.lab,a.site);
        auto [it,added]=index.emplace(Signature{a.e,plan.left,plan.src},out.size());
        if(added)out.push_back({a,{}});
        out[it->second].users.push_back({i,a.g,a.h});
    }
    return out;
}
struct Page{static constexpr U size=512;L data[size];};
struct Bin{
    vector<Page*> chunks;
    U used=Page::size;
    inline void put(L x){
        if(used==Page::size){
            chunks.push_back(new Page);used=0;
        }
        chunks.back()->data[used++]=x;
    }
    template<class F> void each(F fun)const{
        for(auto p:chunks){
            U n=p==chunks.back()?used:Page::size;
            for(U j=0;j<n;j++)fun(p->data[j]);
        }
    }
    U size()const{return chunks.empty()?0:(chunks.size()-1)*Page::size+used;}
    ~Bin(){for(auto p:chunks)delete p;}
};
struct Range{U start,owner;Part part;};
struct Side{
    vector<Bin> list=vector<Bin>(bins);
    vector<Range> runs;
    U count=0;
    void add(const Part& t,U owner,const Plan& plan){
        auto& items=ball[t.e];
        if(items.empty())return;
        runs.push_back({count,owner,t});
        check(count+items.size()<=low+1,"index capacity");
        for(auto& x:items){
            L v=permute(plan.fast(x.site));
            list[v>>(48-shift)].put((v<<addr)|count);
            ++count;
        }
    }
    pair<U,L> locate(L v)const{
        U i=v&low;
        auto h=upper_bound(runs.begin(),runs.end(),i,[](U k,const Range& r){return k<r.start;});
        check(h!=runs.begin(),"empty interval");
        auto& p=*prev(h);
        return {p.owner,p.part.token(ball[p.part.e].at(i-p.start))};
    }
};
struct Trial{
    vector<Source> jobs;
    Side l,r;
    L expanded=0,pairs=0,replays=0,distinct=0;
    vector<Output> out=vector<Output>(targets.size());
    void recover(L a,L b){
        auto [at,v]=l.locate(a);
        L w=r.locate(b).second;
        auto p=perm(v),y=mul(solved,perm(w));
        pairs++;
        for(auto j:jobs[at].users){
            auto z=mul(ia[j.h],mul(p,mul(ip[j.h],pos[j.g])));
            auto dest=mul(ic[j.g],y);
            State k=targets[j.body].body;
            for(int i=0;i<24;i++)k[z[i]]=dest[i];
            check(mul(k,z)==dest,"spurious midpoint");
            S corner=pack(k)>>48;
            replays++;
            if(!out[j.body].seen[corner]){
                out[j.body].seen[corner]=1;
                out[j.body].records.push_back({corner,v,w,j.g,j.h});
                distinct++;
            }
        }
    }
    void intersect(){
        // Every solved-side spelling goes into a chain. A colliding
        // fingerprint cannot remove a witness or add an unchecked one.
        vector<U> head,next;
        vector<L> entries;
        for(U i=0;i<bins;i++){
            auto& a=l.list[i];auto& b=r.list[i];
            if(!a.size()||!b.size())continue;
            U n=1;
            while(n<2*b.size())n*=2;
            head.assign(n,~U(0));next.clear();entries.clear();
            b.each([&](L x){
                U k=(x>>addr)&(n-1);
                next.push_back(head[k]);head[k]=entries.size();entries.push_back(x);
            });
            a.each([&](L x){
                U k=(x>>addr)&(n-1);
                for(U h=head[k];h!=~U(0);h=next[h])
                    if(!((x^entries[h])>>addr))recover(x,entries[h]);
            });
        }
    }
    void run(U f){
        double start=seconds();
        jobs=sources(f);
        double split=seconds();
        for(U i=0;i<jobs.size();i++){
            auto& a=jobs[i].action;
            pathsFor(a.e,leftDepth,[&](const Part& t){
                expanded+=L(ball[t.e].size())*jobs[i].users.size();
                l.add(t,i,t.plan(a.lab,a.site));
            });
        }
        double left=seconds();
        pathsFor(f,rightDepth,[&](const Part& t){r.add(t,0,t.plan(solved,moves[16]));});
        double right=seconds();
        intersect();
        double end=seconds();
        for(U j=0;j<targets.size();j++)for(auto& x:out[j].records)
            cout<<"hit "<<j<<" "<<x.k<<" "<<x.left<<" "<<x.right<<" "<<x.g<<" "<<x.h<<'\n';
        cout<<"group "<<f<<" "<<jobs.size()<<" "<<expanded<<" "<<l.count<<" "<<r.count
            <<" "<<pairs<<" "<<replays<<" "<<distinct<<endl;
        cerr<<"group "<<f<<" plans "<<jobs.size()<<" expanded "<<expanded<<" left "<<l.count
            <<" right "<<r.count<<" pairs "<<pairs<<" replays "<<replays<<" hits "<<distinct
            <<" schedule "<<split-start<<" left_s "<<left-split<<" right_s "<<right-left
            <<" match_s "<<end-right<<" seconds "<<end-start<<endl;
    }
};
}
int main(int argc,char**argv)try{
    using namespace meet;
    check(argc>=7,"model bodies n left right groups...");
    threads=1;
    init(argv[1],argv[2],stoul(argv[3]));
    U x=stoul(argv[4]),y=stoul(argv[5]);
    check(9<=x&&x<=11&&9<=y&&y<=13&&x+y<=23,"split");
    leftDepth=x-8;rightDepth=y-8;
    build();cerr<<"loaded "<<seconds()<<endl;
    for(int j=6;j<argc;j++){
        U f=stoul(argv[j]);
        check(f<N,"bucket");
        Trial t;t.run(f);
    }
    return 0;
}catch(const exception& e){cerr<<e.what()<<endl;return 1;}
