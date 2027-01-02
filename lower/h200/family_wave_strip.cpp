// For each normal six-turn ending, count all colour pairs permitting a
// complete shifted finish. Reuse the same table across real continuations.
#define FAMILY_LAND_LIBRARY
#include "family_wave_fold_land.cpp"
#include <bitset>
namespace strip6 {
using namespace land;
constexpr U P=15400;
using Set=bitset<P>;
Set same[12][12];
vector<U> palette;
void initSets(){
    Row<12> z{};U used[4]{};
    auto rec=[&](auto&& self,U j,U n)->void{
        if(j==12){
            U v=0;
            for(U i=0;i<12;i++){
                v|=U(z[i])<<(2*i);
                for(U k=0;k<12;k++)if(z[i]==z[k])same[i][k].set(palette.size());
            }
            palette.push_back(v);return;
        }
        for(U k=0;k<min(4u,n+1);k++)if(used[k]<3){
            used[k]++;z[j]=k;self(self,j+1,max(n,k+1));used[k]--;
        }
    };
    rec(rec,0,0);require(palette.size()==P);
}
struct Box {
    Set x,y;
    bool contains(const Box& q)const{
        return (x&q.x)==q.x&&(y&q.y)==q.y;
    }
};
struct Witness{vector<U> ids;};
struct Cover{Box box;Witness w;};
Box accepts(const Choice& r){
    Box b;b.x.set();b.y.set();
    for(U i=0;i<r.n;i+=2){
        U x=r.eq[i]/2,y=r.eq[i+1]/2;
        require(x/12==y/12);
        (x<12?b.x:b.y)&=same[x%12][y%12];
    }
    return b;
}
struct Builder {
    vector<Cover> found;
    struct Piece{Box b;U j;};
    vector<Piece> partial;
    L visits=0,empty=0,singleArea=0;
    void add(const Box& b,const Witness& w){
        for(auto& c:found)if(c.box.contains(b))return;
        for(U i=0;i<found.size();){
            if(b.contains(found[i].box)){
                if(i+1!=found.size())swap(found[i],found.back());
                found.pop_back();
            }else i++;
        }
        found.push_back({b,w});
    }
    void combine(U k,const Box& b,Witness& w,const Small& gaps){
        visits++;
        for(auto& c:found)if(c.box.contains(b))return;
        for(;k<partial.size();k++){
            auto& next=partial[k];
            auto left=gaps;
            left.intersect(exceptions[choices[next.j].h]);
            if(left.n==gaps.n)continue;
            Box m;
            m.x=b.x&next.b.x;if(m.x.none())continue;
            m.y=b.y&next.b.y;if(m.y.none())continue;
            w.ids.push_back(next.j);
            if(left.n)combine(k+1,m,w,left);
            else add(m,w);
            w.ids.pop_back();
        }
    }
    void build(U code){
        found.clear();partial.clear();
        for(U j=headOf[code];j;j=choices[j].next){
            auto& r=choices[j];auto b=accepts(r);
            if(b.x.none()||b.y.none()){empty++;continue;}
            if(r.skip>=2||!exceptions[r.h].n){
                add(b,{{j}});
                if(!r.n){singleArea=P*P;return;}
            }else partial.push_back({b,j});
        }
        // A larger joint rectangle can displace a single-rule rectangle.
        singleArea=area(0,Set{}.set(),Set{},false);
        for(U k=0;k+1<partial.size();k++){
            auto& p=partial[k];Witness w{{p.j}};
            combine(k+1,p.b,w,exceptions[choices[p.j].h]);
        }
    }
    L area(U start,const Set& x,const Set& y,bool transpose)const{
        for(U j=start;j<found.size();j++){
            auto& b=found[j].box;
            const Set& a0=transpose?b.y:b.x;
            const Set& b0=transpose?b.x:b.y;
            Set extra=b0&~y;if(extra.none())continue;
            Set part=x&a0;if(part.none())continue;
            L answer=area(j+1,part,y|extra,transpose);
            return answer+(part==x?0:area(j+1,x^part,y,transpose));
        }
        return x.count()*y.count();
    }
};
void census(const string& output){
    initSets();Builder b;ofstream out(output),universal(output+".all");require(bool(out)&&bool(universal));
    L active=0,single=0,total=0,boxes=0,combinations=0,whole=0,half=0,longest=0,peak=0,positive=0;
    Set all;all.set();
    for(U code=1<<20;code<1<<21;code++)if(headOf[code]){
        active++;b.build(code);
        if(b.found.empty())continue;
        L n=b.area(0,all,Set{},false);
        require(n>0&&n==b.area(0,all,Set{},true));total+=n;
        whole+=n==P*P;half+=2*n>=P*P;positive++;
        if(n==P*P){
            require(b.found.size()==1);
            universal<<hexPath(decode(code<<4));
            for(U j:b.found[0].w.ids){
                auto& c=choices[j];require(c.n==0);
                auto q=hexPath(decode(c.shorter)),h=hexPath(original(c.h).substr(1));
                universal<<" "<<(q.empty()?"-":q)<<" "<<(h.empty()?"-":h);
            }
            universal<<"\n";
        }
        boxes+=b.found.size();peak=max<L>(peak,b.found.size());
        out<<code<<" "<<n<<" "<<b.found.size();
        for(auto& c:b.found){
            longest=max<L>(longest,c.w.ids.size());combinations+=c.w.ids.size()>1;
            out<<" "<<c.w.ids.size();
            for(auto j:c.w.ids)out<<" "<<j;
        }
        out<<"\n";
        require(n>=b.singleArea);single+=b.singleArea;
    }
    out.close();universal.close();require(bool(out)&&bool(universal));
    cout<<"active "<<active<<" positive "<<positive<<" whole "<<whole<<" half "<<half
        <<" boxes "<<boxes<<" joint "<<combinations<<" longest "<<longest<<" peak "<<peak
        <<" branches "<<b.visits<<" empty "<<b.empty<<" single "<<single*576
        <<" total "<<total*576<<" elapsed "<<now()<<endl;
}
}
#ifndef FAMILY_STRIP_LIBRARY
int main(int argc,char** argv)try{
    using namespace strip6;
    require(argc==5);setup(argv[1],argv[2]);init();prepare();initTr();
    compileBook(argv[3],string(argv[4])+".universal");census(argv[4]);
}catch(const exception& e){cerr<<e.what()<<endl;return 1;}
#endif
