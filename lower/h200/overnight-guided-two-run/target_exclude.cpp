// Independent corner-driven join for one packed-ledger hole.
// Reuses the physical model, side BFS and deterministic edge bridge only.
#define BATCH_LIBRARY
#include "batch_edge.cpp"
namespace exclusion {
using namespace guide;
struct Join {
    Side& l;Side& r;Order order;const State& target;U side;
    array<vector<pair<U,U>>,Tt> posts;
    unordered_map<string,U> rightCorners,rightStates;
    vector<array<B,24>> invCorners;U targetCorner;
    L edgeHits=0,leftHits=0,cornerHits=0,paid=0;
    Join(Side& a,Side& b,const State& y,U s):l(a),r(b),order(a,b,y),target(y),side(s){
        vector<State> ic,it;
        for(auto& v:l.core)ic.push_back(many::inverse(v));
        for(auto& v:r.trit)it.push_back(many::inverse(v));
        for(U t=0;t<Tt;t++){
            auto& row=posts[t];row.reserve(Cc);
            for(U c=0;c<Cc;c++){
                State x=mul(mul(target,it[t]),ic[c]);
                row.emplace_back(palette(x,1-side),c);
            }
            sort(row.begin(),row.end());
        }
        for(U d=0;d<Cc;d++){
            check(rightCorners.emplace(bytes(r.core[d],0,24),d).second,"right corner uniqueness");
            State z=mul(solved,r.core[d]);
            check(rightStates.emplace(bytes(z,0,24),d).second,"right state uniqueness");
            array<B,24> inv{};for(U k=0;k<24;k++)inv[r.core[d][k]]=k;
            invCorners.push_back(inv);
        }
        targetCorner=rightStates.at(bytes(target,0,24));
    }
    bool test(const State& x,U frame,const string& word){
        auto it=order.byEdge.find(bytes(x,24,12));
        if(it==order.byEdge.end())return false;
        edgeHits++;Pair p=it->second;
        const auto& row=posts[p.r];U code=palette(x,1-side);
        auto lo=lower_bound(row.begin(),row.end(),make_pair(code,U(0)));
        auto hi=upper_bound(row.begin(),row.end(),make_pair(code,UINT_MAX));
        for(auto j=lo;j!=hi;++j){
            leftHits++;U c=j->second;
            State xc=mul(x,l.core[c]);
            auto a0=rightStates.find(bytes(xc,0,24));check(a0!=rightStates.end(),"corner state");
            string need(24,'\0');
            for(U k=0;k<24;k++)need[k]=char(invCorners[a0->second][r.core[targetCorner][k]]);
            auto d0=rightCorners.find(need);if(d0==rightCorners.end())continue;
            cornerHits++;U d=d0->second;
            U cost=word.size()+l.dist[c*Tt+p.l]+r.dist[d*Tt+p.r];
            if(cost>23)continue;
            State y=mul(mul(mul(xc,l.trit[p.l]),r.core[d]),r.trit[p.r]);
            if(y!=target)continue;
            paid++;string a=l.path(c,p.l),b=r.path(d,p.r);
            cerr<<"FOUND frame "<<frame<<" cost "<<cost<<" prefix "<<word<<" runs "<<a<<" "<<b<<"\n";
            return true;
        }
        return false;
    }
};
struct Search {
    Bridge& bridge;Join& a;Join& b;vector<U> next[17];string w;
    const string hex="0123456789abcdef";
    U frame=0;L nodes=0,eligible=0;
    Search(Bridge& z,Join& aa,Join& bb):bridge(z),a(aa),b(bb){
        for(U i=0;i<16;i++)for(U j=0;j<16;j++)
            if(i%8!=j%8&&(i%8<j%8||mul(moves[i],moves[j])!=mul(moves[j],moves[i])))next[i].push_back(j);
        for(U i=0;i<16;i++)next[16].push_back(i);
    }
    bool visit(const Edge12& e,U last){
        nodes++;string tail=bridge.path(e);
        if(tail!="#"){
            eligible++;State x=mul(solved,rot[frame]);string word=w+tail;
            for(char z:word)x=mul(x,moves[hex.find(z)]);
            if(a.test(x,frame,word)||b.test(x,frame,word))return true;
        }
        if(w.size()==8)return false;
        for(U m:next[last]){
            w+=hex[m];bool found=visit(edgeMove(e,m),m);w.pop_back();
            if(found)return true;
        }
        return false;
    }
};
}
int main(int argc,char**argv)try{
    using namespace exclusion;
    check(argc==3||argc==5,"model state.hex [frame-lo frame-hi]");
    threads=2;many::init(argv[1],"/dev/null",0);
    ifstream in(argv[2]);string h;in>>h;check(h.size()==120,"state");
    State target;for(U i=0;i<60;i++)target[i]=stoul(h.substr(2*i,2),nullptr,16);
    Side a(0),b(1);Join ab(a,b,target,0),ba(b,a,target,1);
    Bridge bridge(ab.order,ba.order);Search search(bridge,ab,ba);
    U lo=argc==5?stoul(argv[3]):0,hi=argc==5?stoul(argv[4]):12;
    check(lo<hi&&hi<=12,"frames");
    for(search.frame=lo;search.frame<hi;search.frame++){
        if(search.visit(edgeOfState(mul(solved,rot[search.frame])),16))return 2;
        cerr<<"{\"event\":\"frame\",\"frame\":"<<search.frame<<",\"elapsed_s\":"<<seconds()<<"}\n";
    }
    cerr<<"{\"event\":\"stop\",\"found\":false,\"nodes\":"<<search.nodes
        <<",\"eligible\":"<<search.eligible<<",\"edge_hits\":"<<ab.edgeHits+ba.edgeHits
        <<",\"left_candidates\":"<<ab.leftHits+ba.leftHits
        <<",\"corner_candidates\":"<<ab.cornerHits+ba.cornerHits<<",\"elapsed_s\":"<<seconds()<<"}\n";
}catch(const exception& e){cerr<<e.what()<<"\n";return 1;}
