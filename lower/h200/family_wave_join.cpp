// One normal-path join for *all* partitions of one centre class.
// A hit determines a single complete start via inverse replay from its frame.
#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>
using U=uint32_t;
using L=uint64_t;
using B=uint8_t;
using E=std::array<B,12>;
using Clock=std::chrono::steady_clock;
static double since(Clock::time_point t){return std::chrono::duration<double>(Clock::now()-t).count();}
static void check(bool test,const char* msg){if(!test)throw std::runtime_error(msg);}
static U number(const std::string& s,U hi){
    size_t end; L v=std::stoull(s,&end);
    check(v<=hi && end==s.size(),"argument");return U(v);
}
static const char* hex="0123456789abcdef";
struct Join {
    static constexpr U count=1u<<24;
    struct Entry {L key;U link,path;};
    std::vector<U> head;
    std::vector<Entry> back;
    B allow[256]{},frame[12][12]{};
    E move[16],goal[12],norm[12],centres[16],solved{};
    U depth,radius,cut;
    bool edgesOnly=false;
    L leaves=0,hits=0,visits=0;
    explicit Join(const char* model,U d,U r,U side):head(count),depth(d),radius(r),cut(d-r){
        std::ifstream f(model,std::ios::binary);
        f.read(reinterpret_cast<char*>(allow),256);
        const B sites[2][12]={{0,1,2,3,4,5,6,7,8,15,16,17},{9,10,11,12,13,14,18,19,20,21,22,23}};
        auto row=[&](E& p,E* perm){
            f.read(reinterpret_cast<char*>(p.data()),12);
            B tail[24];f.read(reinterpret_cast<char*>(tail),24);
            check(bool(f),"short model");
            U seen=0;
            for(U i=0;i<12;i++){
                B v=tail[sites[side][i]];
                if(perm){
                    U j=0;
                    while(j<12 && sites[side][j]+12!=v)j++;
                    check(j<12,"mixed centre classes");
                    (*perm)[i]=B(j);seen|=1u<<j;
                }else{
                    check(12<=v && v<20 && v==tail[sites[side][i/3*3]],"frame centres");
                    seen|=1u<<v;
                }
            }
            check(perm ? seen==4095 : __builtin_popcount(seen)==4,"centre row");
            E q=p;std::sort(q.begin(),q.end());
            U parity=0;
            for(U i=0;i<12;i++){
                check(q[i]==i,"permutation");
                for(U j=0;j<i;j++)parity^=p[j]>p[i];
            }
            check(!parity && bool(f),"model row");
        };
        for(U i=0;i<16;i++)row(move[i],&centres[i]);
        for(auto& p:goal)row(p,nullptr);
        for(U i=0;i<12;i++)solved[i]=B(i/3);
        for(U i=0;i<12;i++)check(goal[0][i]==i,"identity");
        for(U j=0;j<12;j++){
            U seen=0;
            for(U k=0;k<12;k++){
                frame[j][goal[k][j]]=B(k);
                seen|=1u<<goal[k][j];
            }
            check(seen==4095,"frame action not regular");
            norm[j]=goal[frame[j][0]];
        }
        for(auto& p:goal)for(auto& q:goal){
            auto& t=goal[frame[0][p[q[0]]]];
            for(U j=0;j<12;j++)check(t[j]==p[q[j]],"frame closure");
        }
        for(U i=0;i<16;i++)for(U j=0;j<12;j++)
            check(move[i^8][move[i][j]]==j && centres[i^8][centres[i][j]]==j,"inverse");
    }
    static E step(const E& x,const E& p){
        E y;
        for(U j=0;j<12;j++)y[j]=x[p[j]];
        return y;
    }
    static U pattern(const E& c){
        B label[4]={4,4,4,4},next=0;
        U p=0;
        for(B v:c){
            if(label[v]==4)label[v]=next++;
            p=(p<<2)|label[v];
        }
        return p;
    }
    L key(const E& x,const E& c)const{
        const E& a=norm[x[0]];
        U rank=0,seen=1;
        for(U i=1;i<10;i++){
            U v=a[x[i]],bit=1u<<v;
            rank=rank*(12-i)+v-__builtin_popcount(seen&(bit-1));
            seen|=bit;
        }
        return edgesOnly?L(rank):(L(rank)<<24)|pattern(c);
    }
    static U bucket(L key){
        return U((key*0x9e3779b97f4a7c15ULL)>>40);
    }
    // Prepend moves, walking in reverse from frame zero. Keep every
    // colliding suffix with its first site, length and six move nibbles.
    void build(const E& x,const E& c,U n,U path){
        L code=key(x,c);
        U k=bucket(code);
        back.push_back({code,head[k],(U(x[0])<<27)|(n<<24)|path});
        head[k]=U(back.size());
        if(n==radius)return;
        for(U m=0;m<16;m++)if(!n || allow[16*m+(path&15)])
            build(step(x,move[m^8]),edgesOnly?c:step(c,centres[m^8]),n+1,(path<<4)|m);
    }
    void emit(U f,L path,U n){
        ++hits;
        std::cout<<"hit "<<f<<' ';
        if(!n)std::cout<<'-';
        for(U i=0;i<n;i++,path>>=4)std::cout<<hex[path&15];
        std::cout<<'\n';
    }
    void walk(const E& x,const E& c,U n,L p,U last){
        if(n==cut){
            ++leaves;
            L code=key(x,c);
            for(U j=head[bucket(code)];j;j=back[j-1].link){
                if(back[j-1].key!=code)continue;
                ++visits;
                U q=back[j-1].path,len=(q>>24)&7;
                if(n && len && !allow[16*last+(q&15)])continue;
                emit(frame[q>>27][x[0]],p|(L(q&0xffffff)<<(4*n)),n+len);
            }
            return;
        }
        U f=frame[0][x[0]];
        if(goal[f]==x && (edgesOnly || pattern(c)==pattern(solved)))emit(f,p,n);
        for(U m=0;m<16;m++)if(!n || allow[16*last+m])
            walk(step(x,move[m]),edgesOnly?c:step(c,centres[m]),n+1,p|(L(m)<<(4*n)),m);
    }
};
#ifndef FAMILY_WAVE_LIBRARY
int main(int argc,char** argv) try {
    check(argc==5,"model depth suffix side");
    U d=number(argv[2],14),r=number(argv[3],6);
    check(r<=d && d-r<=8,"split");
    auto start=Clock::now();
    U side=number(argv[4],2);
    Join join(argv[1],d,r,side%2);
    join.edgesOnly=side==2;
    join.back.reserve(6295329);
    join.build(join.goal[0],join.solved,0,0);
    std::cout<<"index "<<join.back.size()<<" "<<since(start)<<std::endl;
    std::string raw;
    while(std::cin>>raw){
        check(raw.size()==(join.edgesOnly?12:36),"edge, centres and control length");
        U seen=0,parity=0;
        E x;
        for(U i=0;i<12;i++){
            auto n=std::string("0123456789ab").find(raw[i]);
            check(n<12,"edge label");x[i]=B(n);seen|=1u<<n;
            for(U j=0;j<i;j++)parity^=x[j]>x[i];
        }
        check(seen==4095 && !parity,"edge row");
        join.leaves=join.hits=join.visits=0;
        std::cout<<"begin "<<raw<<'\n';
        start=Clock::now();
        E c=join.solved;U freq[4]{};
        for(U i=0;i<12 && !join.edgesOnly;i++){
            c[i]=B(raw[i+12]-'0');check(c[i]<4,"centre");freq[c[i]]++;
        }
        if(!join.edgesOnly)for(auto v:freq)check(v==3,"bad multiplicity");
        join.walk(x,c,0,0,0);
        std::cout<<"done "<<join.leaves<<" "<<join.visits<<" "<<join.hits<<" "<<since(start)<<std::endl;
        check(bool(std::cout),"write");
    }
    check(std::cin.eof(),"stdin");
    return 0;
} catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 1;}
#endif
