// X=A B, Y=X P. Test T Y^2 = solved move_0. Since move_0 has
// one edge 3-cycle, Y must reverse that cycle on those three edges.
#define main unused_square_main
#include "twist_alt_square.cpp"
#undef main
constexpr U mask=(1u<<22)-1;
struct Tail{uint8x16_t e;U k,path,next;};
vector<Tail> tails;
U heads[mask+1];
int lastMove;
U bucket(U k,int a,int b,int c){
    return ((k*1728+a*144+b*12+c)*2654435761u)>>10;
}
template<bool left>void joinExtra(const Row& x,int rem,U path){
    if(rem){
        for(int m=0;m<16;++m)if(path==1||ok[path&15][m])
            joinExtra<left>(mul(x,moveP[m]),rem-1,path*16+m);
        return;
    }
    if(!left){
        U k=key(x);
        auto& h=heads[bucket(k,x[P[25]],x[P[27]],x[P[35]])];
        tails.push_back({edge(x),k,path,h});
        h=tails.size();
        return;
    }
    auto a=inverse(x);
    auto pa=edge(mul(P,x));
    auto target=edge(mul(P,mul(moveP[0],inverse(P))));
    for(auto& root:roots){
        U k=0;
        for(int i=0;i<24;i+=4)k=k*24+a[root.x[i]];
        U h=heads[bucket(k,a[35],a[25],a[27])];
        while(h){
            auto& b=tails[h-1];
            h=b.next;
            if(b.k!=k)continue;
            ++tests;
            auto perm=vqtbl1q_u8(pa,b.e);
            auto square=vqtbl1q_u8(perm,perm);
            auto padded=vreinterpretq_u8_u32(vsetq_lane_u32(0xffffffff,vreinterpretq_u32_u8(square),3));
            if(vmaxvq_u8(veorq_u8(padded,target)))continue;
            ++joins;
            auto w=word(path)+word(b.path);
            string z=w;
            for(char c:w)z+=digits[renameMove[digits.find(c)]];
            z+=digits[lastMove];
            Row end=T;
            for(char c:z)end=mul(end,moveP[digits.find(c)]);
            if(end==mul(s,inverse(mul(P,P)))){cout<<z<<endl;exit(0);}
        }
    }
}
int main(){
    s=read();T=read();
    for(auto& r:moveP)r=read();
    for(auto& r:goals)r=read();
    for(auto& a:ok)for(int& b:a)cin>>b;
    tails.reserve(6000000);
    int n;cin>>n;
    for(int i=0;i<n;++i){
        P=read();
        for(int& m:renameMove)cin>>m;
        lastMove=renameMove[renameMove[8]];
        int count;cin>>count;
        roots.resize(count);for(auto& r:roots){r.x=read();cin>>r.frame;}
        fill(begin(heads),end(heads),0);
        tails.clear();
        tests=joins=0;
        joinExtra<false>(goals[0],6,1);
        joinExtra<true>(goals[0],5,1);
        cerr<<i<<" roots "<<count<<" tests "<<tests<<" joins "<<joins<<endl;
    }
}
