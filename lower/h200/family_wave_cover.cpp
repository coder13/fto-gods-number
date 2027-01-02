// Reconstruct endpoint sets from a product without replaying every pair.
// The optional raw comparator is deliberately independent of factor grouping.
#define FAMILY_WAVE_LIBRARY
#include "family_wave_check.cpp"
#include <chrono>
#include <numeric>
#include <unordered_map>
#include <vector>
using U=uint32_t;
using L=uint64_t;
using R=Row<60>;
using Clock=std::chrono::steady_clock;
static constexpr B END=16;
static std::string path(const std::string& raw){
    std::string w;
    if(raw=="-")return w;
    for(char c:raw){
        auto m=std::string("0123456789abcdef").find(c);
        require(m<16);w+=char(m);
    }
    return w;
}
static std::string undo(const std::string& w){
    std::string v;
    for(auto it=w.rbegin();it!=w.rend();it++)v+=char(*it^8);
    return v;
}
static std::string key(const R& x){return std::string((const char*)x.data(),60);}
static B first(const std::string& w){return w.empty()?END:B(w.front());}
static B last(const std::string& w){return w.empty()?END:B(w.back());}

struct Half {
    R perm,colours;
    U mask;
    B rotation=0;
};
struct Symbol {
    R row;
    U mask;
    B rotation;
};
using HalfList=std::vector<Half>;
// A site pair can share a symbol iff every observed colouring agrees
// there. The partition is refined to equality of entire column vectors.
static R classes(const HalfList& rows){
    R a{};
    int count=1;
    for(const auto& s:rows){
        if(count==60)break;
        // A colour is a native label in 0..59.
        B tags[3600]{};
        count=0;
        for(U i=0;i<60;i++){
            auto& v=tags[a[i]*60+s.colours[i]];
            if(!v)v=B(++count);
            a[i]=B(v-1);
        }
    }
    return a;
}
static std::vector<Symbol> uniqueRows(const HalfList& list,const R* cls){
    std::vector<Symbol> out;
    std::unordered_map<std::string,U> idx;
    for(auto& a:list){
        auto tag=key(cls?applyMove(*cls,a.perm):a.colours);
        if(cls)tag+=char(a.rotation);
        auto [it,fresh]=idx.try_emplace(tag,U(out.size()));
        if(fresh)out.push_back({cls?a.perm:a.colours,a.mask,a.rotation});
        else out[it->second].mask|=a.mask;
    }
    return out;
}
struct Set {
    R recolour[12],uncolour[12];
    R image(const R& x,const R& p,B rotation)const{
        R y=applyMove(x,p);
        if(rotation)for(auto& v:y)v=recolour[rotation][v];
        return y;
    }
    std::unordered_set<std::string> rows;
    std::string target;
    std::vector<std::pair<R,std::string>> answers;
    bool palette=false;
    std::string wanted;
    // Renaming is a query only. Store the original labelled endpoint.
    std::string pattern(std::string t)const{
        if(palette){
            B tag[8]{},next=1;
            for(U i=12;i<36;i++){
                U v=B(t[i])-36;
                require(v<8);
                if(!tag[v])tag[v]=next++;
                t[i]=char(tag[v]);
            }
            require(next==9);
        }
        return t;
    }
    L joins=0;
    void readTarget(const std::string& s){
        require(s.size()==72);
        for(int i=0;i<72;i+=2){
            auto v=path(s.substr(i,2));
            target+=char(16*v[0]+v[1]);
        }
        wanted=pattern(target);
    }
    bool accepts(const std::string& row)const{
        if(target.empty())return true;
        if(!palette)return row.compare(24,36,target)==0;
        return pattern(row.substr(24))==wanted;
    }
    void insert(const R& x,const std::string& w){
        auto s=key(x);
        if(!accepts(s) || !rows.insert(s).second || target.empty())return;
        answers.emplace_back(x,w);
    }
    void emit(const Model<60>& a,const Model<72>& b,const Projection& pi)const{
      for(const auto& [x,w]:answers){
        R goal=x;
        for(B m:w)goal=applyMove(goal,a.moves[m]);
        int f=0;
        while(f<12 && a.goals[f]!=goal)++f;
        require(f<12 && a.start(f,w)==x && pi.project(b.start(f,w))==x);
        const char* digits="0123456789abcdef";
        std::cout<<"witness ";
        for(B z:x)std::cout<<digits[z>>4]<<digits[z&15];
        std::cout<<" ";
        if(w.empty())std::cout<<"-";
        for(B m:w)std::cout<<digits[m];
        std::cout<<"\n";
      }
    }
    // Test one entire body before crossing any corner rows. For the
    // forward direction match frame.Q^-1 against target.P on sites 24..59.
    // For the reverse direction match solved.P against target.Q^-1.
    void focus(const HalfList& colours,const HalfList& moves,
               const std::vector<std::string>& cw,const std::vector<std::string>& mw,bool rev){
        std::unordered_multimap<std::string,U> idx;
        idx.reserve(colours.size());
        for(U j=0;j<colours.size();j++)
            idx.emplace(pattern(std::string((const char*)colours[j].colours.data()+24,36)),j);
        for(U i=0;i<moves.size();i++){
            auto& act=moves[i];
            std::string need(36,0);
            for(U k=24;k<60;k++){
                require(act.perm[k]>=24 && act.perm[k]<60);
                B v=B(target[k-24]);
                require(v<60);
                need[act.perm[k]-24]=char(act.rotation?uncolour[act.rotation][v]:v);
            }
            auto range=idx.equal_range(pattern(std::move(need)));
            for(auto it=range.first;it!=range.second;++it){
                U j=it->second;
                if(!(colours[j].mask&act.mask))continue;
                ++joins;
                insert(image(colours[j].colours,act.perm,act.rotation),rev?undo(cw[j]+mw[i]):mw[i]+cw[j]);
            }
        }
    }
    void product(const HalfList& colours,const HalfList& moves){
        auto cls=classes(colours);
        auto a=uniqueRows(colours,nullptr),b=uniqueRows(moves,&cls);
        for(const auto& y:b)for(const auto& x:a)if(x.mask&y.mask){
            ++joins;
            auto r=image(x.row,y.row,y.rotation);
            rows.emplace((const char*)r.data(),60);
        }
    }
};
struct Cover {
    Model<60> a;
    Model<72> b;
    Projection pi;
    B allow[256];
    R id{};
    U d,r,side;
    bool share=false;
    B rot[12]{};
    std::string base,opening;
    Set forward,inverse;
    L count=0,blocks=0,left=0,right=0;
    Cover(const char* file,U depth,U radius,U k):d(depth),r(radius),side(k){
        std::ifstream f(file,std::ios::binary);
        load(f,a);load(f,b);load(f,pi);load(f,allow);require(f.peek()==EOF);
        // Validate input ranges before doing any indexed composition.
        for(auto& m:a.moves)for(B v:m)require(v<60);
        for(auto& m:b.moves)for(B v:m)require(v<72);
        for(auto& g:b.goals)for(B v:g)require(v<8);
        for(auto i:pi.corner)require(i<72);
        for(auto i:pi.centre)require(i<72);
        for(auto& q:pi.edge)for(auto i:q)require(i<72);
        a.validate();b.validate();
        for(int j=0;j<12;j++){
            require(pi.project(b.goals[j])==a.goals[j]);
            for(B v:a.goals[j])require(v<60);
        }
        std::iota(id.begin(),id.end(),0);
        U seen=0;
        for(B j=0;j<12;++j){
            B v=a.goals[j][24];
            require(v>=24 && v<36);
            seen|=1u<<(v-24);rot[v-24]=j;
            auto& c=forward.recolour[j];
            auto& inv=forward.uncolour[j];
            c=inv=id;
            for(U i=0;i<60;i++){
                c[a.goals[0][i]]=a.goals[j][i];
                inv[a.goals[j][i]]=a.goals[0][i];
            }
            for(U i=0;i<60;i++){
                require(c[a.goals[0][i]]==a.goals[j][i] && inv[c[i]]==i);
            }
            // A relabelled suffix must still finish in a permitted frame.
            for(auto t:a.goals){
                for(auto& x:t)x=c[x];
                require(std::find(a.goals,a.goals+12,t)!=a.goals+12);
            }
        }
        require(seen==4095 && !rot[0]);
    }
    void normal(const std::string& w)const{
        for(U i=1;i<w.size();i++)require(allow[16*B(w[i-1])+B(w[i])]);
    }
    R perm(const std::string& w)const{
        R p=id;
        for(B m:w)p=applyMove(p,a.moves[m]);
        return p;
    }
    // Each half is used both as an action and as a colouring under its
    // inverse. In positive-only mode defer dual replay to the final answer.
    Half action(const std::string& w,int f,U mask)const{
        R p=perm(w),t;
        for(U i=0;i<60;++i)t[p[i]]=a.goals[f][i];
        if(forward.target.empty())
            require(t==a.start(f,w) && t==pi.project(b.start(f,w)));
        return {p,t,mask};
    }
    // Prefix P contributes the site permutation P^-1 for recovering
    // the start and the actual colouring solved.P for the inverse.
    Half prefix(const std::string& w)const{
        normal(w);
        U mask=0;
        for(U j=0;j<=16;j++)if(last(w)==END || j==END || allow[16*last(w)+j])mask|=1u<<j;
        return action(undo(w),0,mask);
    }
    Half suffix(int f,const std::string& w)const{
        normal(w);require(0<=f && f<12);
        return action(w,f,1u<<first(w));
    }
    void block(std::istream& in){
        U m,n;
        L expected;
        require(bool(in>>m>>n>>expected) && m && n && expected && expected<=L(m)*n);
        HalfList p,q;
        std::vector<std::string> pw,qw;
        L ends[17]{},starts[17]{};
        std::string raw;
        for(U i=0;i<m;i++){
            require(bool(in>>raw));
            std::string w=path(raw);
            require(w.size()==d-r);
            p.push_back(prefix(opening+w));++ends[last(opening+w)];
            if(share){
                // perm is P^-1. Recover the site read by P at edge 0.
                auto& a=p.back();
                U j=24;
                while(j<36 && a.perm[j]!=24)++j;
                require(j<36);
                auto v=std::string("0123456789ab").find(base[j-24]);
                require(v<12);
                a.rotation=rot[v];
            }
            if(!forward.target.empty())pw.push_back(opening+w);
        }
        for(U j=0;j<n;j++){
            int f;require(bool(in>>f>>raw));
            std::string w=path(raw);
            require(w.size()<=r);
            q.push_back(suffix(f,w));++starts[first(w)];
            if(!forward.target.empty())qw.push_back(w);
        }
        L mass=0;
        for(int i=0;i<=16;i++)for(int j=0;j<=16;j++)
            if(i==16 || j==16 || allow[i*16+j])mass+=ends[i]*starts[j];
        require(mass==expected);
        count+=mass;blocks++;left+=m;right+=n;
        if(!forward.target.empty()){
            forward.focus(q,p,qw,pw,false);
            inverse.focus(p,q,pw,qw,true);
        }else{
            forward.product(q,p);
            inverse.product(p,q);
        }
    }
    void shortHit(std::istream& in){
        std::string raw;int f;require(bool(in>>f>>raw));
        auto w=path(raw);require(w.size()<d-r);
        w=opening+w;
        forward.insert(suffix(f,w).colours,w);
        inverse.insert(prefix(w).colours,undo(w));++count;
    }
    void checkStarts()const{
        for(auto& s:forward.rows){
            R t;std::copy_n(s.begin(),60,t.begin());
            require(side==2 ? edge(t)==base : edge(t)+shape(t,side)==base.substr(0,24));
        }
    }
    // Compare full row values in both directions. Presence and size together
    // give equality. The reference stream may have a fixed opening attached.
    void compare(std::istream& in,bool prepend){
        std::string tag,k,raw;
        require(bool(in>>tag>>k) && tag=="begin" && (prepend || k==base));
        L seen=0,total=0;
        std::unordered_set<std::string> x,y;
        while(in>>tag && tag=="hit"){
            int f;require(bool(in>>f>>raw) && 0<=f && f<12);
            auto w=path(raw);
            require(w.size()<=d);
            ++total;
            if(prepend && !opening.empty() && !w.empty() && !allow[16*last(opening)+first(w)])continue;
            if(prepend)w=opening+w;
            normal(w);
            auto t=key(a.start(f,w)),u=key(a.start(0,undo(w)));
            if(forward.accepts(t)){require(forward.rows.count(t));x.insert(t);}
            if(inverse.accepts(u)){require(inverse.rows.count(u));y.insert(u);}
            ++seen;
        }
        L leaves,visits,hits=0;double seconds;
        require(tag=="done" && bool(in>>leaves>>visits>>hits>>seconds));
        require(total==hits && count==seen && x.size()==forward.rows.size() && y.size()==inverse.rows.size());
    }
};
int main(int argc,char** argv)try{
    require(argc>=2 && argc<=6);
    require(argc<6 || std::string(argv[5])=="palette");
    bool compare=argc>=3 && std::string(argv[2])!="-";
    bool attach=argc>=4 && std::string(argv[3])=="opening";
    require(argc<4 || attach || std::string(argv[3])=="direct");
    std::ifstream targets;
    if(argc>=5){targets.open(argv[4]);require(bool(targets));}
    std::string tag;
    U d,r,k;L back;double setup;
    require(bool(std::cin>>tag>>d>>r>>k>>back>>setup) && (tag=="factors-v1" || tag=="factors-v2") &&
            r<=6 && r<=d && d-r<=8 && k<=2);
    bool share=tag=="factors-v2";
    std::ifstream ref;
    if(compare){
        ref.open(argv[2]);
        L n;double sec;
        require(bool(ref>>tag>>n>>sec) && tag=="index" && n==back);
    }
    while(std::cin>>tag){
        auto start=Clock::now();
        Cover c(argv[1],d,r,k);
        c.share=share;
        std::string op;
        require(tag=="begin" && bool(std::cin>>c.base>>op) && c.base.size()==(k==2?12:36));
        c.opening=path(op);c.normal(c.opening);
        if(argc>=5){
            std::string p,q;
            c.forward.palette=c.inverse.palette=(argc==6);
            require(bool(targets>>p>>q));c.forward.readTarget(p);c.inverse.readTarget(q);
        }
        require(c.opening.size()+d<=23);
        while(std::cin>>tag && tag!="done"){
            if(tag=="block")c.block(std::cin);
            else {require(tag=="short");c.shortHit(std::cin);}
        }
        L leaves=0,visits=0,count=0,blocks=0,l=0,h=0;double seconds=0;
        require(tag=="done" && bool(std::cin>>leaves>>visits>>count>>blocks>>l>>h>>seconds));
        require(count==c.count && blocks==c.blocks && l==c.left && h==c.right);
        c.checkStarts();
        c.forward.emit(c.a,c.b,c.pi);
        c.inverse.emit(c.a,c.b,c.pi);
        auto elapsed=std::chrono::duration<double>(Clock::now()-start).count();
        if(compare)c.compare(ref,attach);
        std::cout<<c.base<<" "<<count<<" "<<c.forward.joins<<" "<<c.inverse.joins<<" "
                 <<c.forward.rows.size()<<" "<<c.inverse.rows.size()<<" "<<elapsed<<std::endl;
    }
    require(std::cin.eof() && (!compare || (!(ref>>tag) && ref.eof())) &&
            (argc<5 || (!(targets>>tag) && targets.eof())) && bool(std::cout));
    return 0;
}catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 1;}
