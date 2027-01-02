// A factorized search for one fixed edge row and an optional centre partition.
// Construction never walks the Cartesian products of matching paths.
#define FAMILY_WAVE_LIBRARY
#include "family_wave_join.cpp"
#include <unordered_map>

static std::string digits(L p,U n){
    if(!n)return "-";
    std::string s;
    for(U i=0;i<n;i++,p>>=4)s+=hex[p&15];
    return s;
}
struct Group {
    std::vector<L> pre;
    std::vector<U> post;
    L endings[17]{},starts[17]{};
};
struct Builder:Join {
    using Join::Join;
    bool share=false;
    std::unordered_map<L,Group> groups;
    L fronts=0,backs=0,blocks=0;
    static U digit(char c){
        auto i=std::string(hex).find(c);
        check(i<16,"not a turn");return U(i);
    }
    void grow(const E& x,const E& c,U n,L p,U last){
        if(n==cut){
            ++leaves;
            L code=key(x,c);
            // In v2 store the suffix frame at canonical first edge 0.
            // Prefixes recover the omitted frame by a colour permutation.
            L id=(code<<4)|(share?0:x[0]);
            auto it=groups.find(id);
            if(it==groups.end()){
                U j=head[bucket(code)];
                while(j && back[j-1].key!=code)j=back[j-1].link;
                if(!j)return;
                it=groups.try_emplace(id).first;
                Group& g=it->second;
                for(;j;j=back[j-1].link)if(back[j-1].key==code){
                    U q=back[j-1].path;
                    g.post.push_back(q);
                    ++g.starts[((q>>24)&7)?q&15:16];
                }
            }
            it->second.pre.push_back(p);
            ++it->second.endings[last];
            return;
        }
        U f=frame[0][x[0]];
        if(goal[f]==x && (edgesOnly || pattern(c)==pattern(solved))){
            std::cout<<"short "<<f<<" "<<digits(p,n)<<"\n";
            ++hits;
        }
        for(U m=0;m<16;m++)if(last==16 || allow[16*last+m])
            grow(step(x,move[m]),edgesOnly?c:step(c,centres[m]),n+1,p|(L(m)<<(4*n)),m);
    }
    void query(const std::string& raw,std::string prefix){
        check(raw.size()==(edgesOnly?12:36),"query key");
        E x,c=solved;
        U seen=0,parity=0,freq[4]{};
        for(U i=0;i<12;i++){
            U v=digit(raw[i]);check(v<12,"edge label");
            x[i]=B(v);seen|=1u<<v;
            for(U j=0;j<i;j++)parity^=x[j]>x[i];
            if(edgesOnly)continue;
            v=digit(raw[i+12]);check(v<4,"centre");
            c[i]=B(v);++freq[v];
        }
        if(!edgesOnly)for(U k:freq)check(k==3,"centre count");
        check(seen==4095 && !parity,"invalid edge permutation");
        if(prefix=="-")prefix.clear();
        check(prefix.size()+depth<=23,"depth");
        U last=16;
        for(char z:prefix){
            U m=digit(z);
            check(last==16 || allow[16*last+m],"non-normal opening");
            last=m;x=step(x,move[m]);c=step(c,centres[m]);
        }
        groups.clear();fronts=backs=blocks=hits=visits=leaves=0;
        std::cout<<"begin "<<raw<<" "<<(prefix.empty()?"-":prefix)<<'\n';
        auto start=Clock::now();
        grow(x,c,0,0,last);
        std::vector<L> keys;
        for(auto& p:groups)keys.push_back(p.first);
        std::sort(keys.begin(),keys.end());
        for(L id:keys){
            const Group& g=groups.at(id);
            L n=0;
            for(U i=0;i<=16;i++)if(g.endings[i])
                for(U j=0;j<=16;j++)if(i==16 || j==16 || allow[i*16+j])
                    n+=g.endings[i]*g.starts[j];
            visits+=g.pre.size()*g.post.size();
            if(!n)continue;
            hits+=n;++blocks;
            fronts+=g.pre.size();backs+=g.post.size();
            std::cout<<"block "<<g.pre.size()<<" "<<g.post.size()<<" "<<n<<"\n";
            for(L p:g.pre)std::cout<<digits(p,cut)<<'\n';
            for(U q:g.post)
                std::cout<<U(frame[q>>27][id&15])<<" "<<digits(q,(q>>24)&7)<<"\n";
        }
        std::cout<<"done "<<leaves<<" "<<visits<<" "<<hits<<" "<<blocks<<" "
                 <<fronts<<" "<<backs<<" "<<since(start)<<std::endl;
        check(bool(std::cout),"write");
    }
};
#ifndef FAMILY_WAVE_BLOCK_LIBRARY
int main(int argc,char** argv) try {
    check(argc==5 || (argc==6 && std::string(argv[5])=="share"),"model depth suffix side [share]");
    U d=number(argv[2],14),r=number(argv[3],6),side=number(argv[4],2);
    check(r<=d && d-r<=8,"split");
    auto start=Clock::now();
    Builder b(argv[1],d,r,side%2);
    b.share=argc==6;
    b.edgesOnly=side==2;
    b.back.reserve(6295329);
    b.build(b.goal[0],b.solved,0,0);
    std::cout<<(b.share?"factors-v2 ":"factors-v1 ")<<d<<" "<<r<<" "<<side<<" "<<b.back.size()<<" "<<since(start)<<'\n';
    std::string query,p;
    while(std::cin>>query){
        check(bool(std::cin>>p),"missing opening");
        b.query(query,p);
    }
    check(std::cin.eof(),"input failure");
    return 0;
}catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 1;}
#endif
