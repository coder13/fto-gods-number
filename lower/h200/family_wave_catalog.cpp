// A common catalogue of edge-site actions. Each active pair of catalogue
// indices determines both lists of paths. Do not deduplicate their colours.
#define FAMILY_WAVE_BLOCK_LIBRARY
#include "family_wave_blocks.cpp"

struct Front {
    E sites;
    std::vector<U> paths;
    U ends[17]{};
};
struct Tail {
    std::vector<U> paths;
    U accepted[17]{};
};
struct Pair {U prefix, suffix;};
struct Catalog:Join {
    using Join::Join;
    std::vector<Front> fronts;
    std::unordered_map<L,U> bySite;
    std::unordered_map<L,U> byShort;
    std::vector<std::vector<U>> shorter;
    std::vector<Tail> tails;
    std::vector<U> byEdge;
    static L packed(const E& a){
        L code=0;
        for(B x:a)code=(code<<4)|x;
        return code;
    }
    void prepare(const E& p,U n,U path,U last){
        if(n==cut){
            ++leaves;
            auto [it,fresh]=bySite.try_emplace(packed(p),U(fronts.size()));
            if(fresh)fronts.push_back(Front{p,{},{}});
            auto& row=fronts[it->second];
            row.paths.push_back(path);
            row.ends[last]++;
            return;
        }
        // e.P = goal iff e = goal.P^-1. Include all frame choices with
        // one normalized key and recover the frame from the first edge.
        E inv{};
        for(U i=0;i<12;++i)inv[p[i]]=i;
        auto [it,fresh]=byShort.try_emplace(key(inv,solved),U(shorter.size()));
        if(fresh)shorter.emplace_back();
        shorter[it->second].push_back((n<<28)|(U(p[0])<<24)|path);
        for(U m=0;m<16;++m)if(last==16 || allow[16*last+m])
            prepare(step(p,move[m]),n+1,path|(m<<(4*n)),m);
    }
    // Memoize the list and the 17 compatible boundary counts on demand.
    U suffix(U code){
        U ix=byEdge[code];
        if(ix)return ix;
        U j=head[bucket(code)];
        while(j && back[j-1].key!=code)j=back[j-1].link;
        if(!j)return byEdge[code]=UINT32_MAX;
        tails.emplace_back();
        auto& t=tails.back();
        U starts[17]{};
        for(;j;j=back[j-1].link)if(back[j-1].key==code){
            U q=back[j-1].path;
            t.paths.push_back(q);
            ++starts[((q>>24)&7)?q&15:16];
        }
        for(U a=0;a<17;++a)for(U b=0;b<17;++b)
            if(a==16 || b==16 || allow[16*a+b])t.accepted[a]+=starts[b];
        return byEdge[code]=U(tails.size());
    }
    void batch(const std::vector<std::string>& queries,bool expand){
        std::vector<E> edge;
        for(const auto& s:queries){
            check(s.size()==12,"edge length");
            E e;
            U seen=0,parity=0;
            for(U j=0;j<12;++j){
                U v=Builder::digit(s[j]);check(v<12,"edge label");
                e[j]=B(v);seen|=1u<<v;
                for(U i=0;i<j;++i)parity^=e[i]>e[j];
            }
            check(seen==4095 && !parity,"edge permutation");
            edge.push_back(e);
        }
        auto start=Clock::now();
        std::vector<std::vector<Pair>> products(edge.size());
        for(U i=0;i<fronts.size();++i){
            const auto& p=fronts[i];
            for(U k=0;k<edge.size();++k){
                auto x=step(edge[k],p.sites);
                U t=suffix(U(key(x,solved)));
                if(t!=UINT32_MAX)products[k].push_back({i,t-1});
            }
        }
        L descriptors=0,matched=0;
        for(U k=0;k<edge.size();++k){
            auto then=Clock::now();
            if(expand)std::cout<<"begin "<<queries[k]<<" -\n";
            L count=0,blocks=0,l=0,r=0,visits=0;
            auto it=byShort.find(key(edge[k],solved));
            if(it!=byShort.end()){
                const auto& list=shorter[it->second];
                count+=list.size();
                if(expand)for(U q:list)
                    std::cout<<"short "<<U(frame[0][edge[k][(q>>24)&15]])<<" "
                             <<digits(q,q>>28)<<"\n";
            }
            for(auto pair:products[k]){
                auto& a=fronts[pair.prefix];
                auto& b=tails[pair.suffix];
                visits+=L(a.paths.size())*b.paths.size();
                L n=0;
                for(U j=0;j<=16;++j)n+=L(a.ends[j])*b.accepted[j];
                if(!n)continue;
                ++blocks;l+=a.paths.size();r+=b.paths.size();count+=n;
                if(!expand)continue;
                std::cout<<"block "<<a.paths.size()<<" "<<b.paths.size()<<" "<<n<<"\n";
                for(U p:a.paths)std::cout<<digits(p,cut)<<"\n";
                U first=edge[k][a.sites[0]];
                for(U q:b.paths)
                    std::cout<<U(frame[q>>27][first])<<" "<<digits(q,(q>>24)&7)<<"\n";
            }
            descriptors+=products[k].size();matched+=count;
            if(expand)std::cout<<"done "<<leaves<<" "<<visits<<" "<<count<<" "<<blocks<<" "
                               <<l<<" "<<r<<" "<<since(then)<<"\n";
            else std::cout<<"row "<<queries[k]<<" "<<visits<<" "<<count<<" "<<blocks<<" "
                          <<l<<" "<<r<<"\n";
        }
        std::cerr<<"batch "<<queries.size()<<" "<<descriptors<<" "<<matched<<" "
                 <<tails.size()<<" "<<since(start)<<std::endl;
    }
};
int main(int argc,char** argv)try{
    check(argc==6,"model d r width count|expand");
    U d=number(argv[2],12),r=number(argv[3],6),width=number(argv[4],256);
    check(width && d>=r && d-r<=6,"settings");
    bool expand=std::string(argv[5])=="expand";
    check(expand || std::string(argv[5])=="count","mode");
    auto start=Clock::now();
    Catalog c(argv[1],d,r,0);
    c.edgesOnly=true;
    c.back.reserve(6295329);
    c.build(c.goal[0],c.solved,0,0);
    c.byEdge.resize(19958400);
    c.prepare(c.goal[0],0,0,16);
    auto setup=since(start);
    std::cerr<<"setup "<<c.leaves<<" "<<c.fronts.size()<<" "<<c.back.size()<<" "<<setup<<std::endl;
    if(expand)std::cout<<"factors-v1 "<<d<<" "<<r<<" 2 "<<c.back.size()<<" "<<setup<<"\n";
    std::vector<std::string> lanes;
    std::string s;
    while(std::cin>>s){
        lanes.push_back(s);
        if(lanes.size()==width){c.batch(lanes,expand);lanes.clear();}
    }
    if(!lanes.empty())c.batch(lanes,expand);
    check(std::cin.eof() && bool(std::cout),"I/O");
    return 0;
}catch(const std::exception& e){std::cerr<<e.what()<<"\n";return 1;}
