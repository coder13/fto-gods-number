// Join two short corner/edge projections, then repair centers with a short kernel action.
#define main unused_kernel_main
#include "../global_checker_center_kernel.cpp"
#undef main
#include <cstring>
struct Target {
    uint64_t edge, a, b;
    array<uint16_t,11520> left;
};
struct Kernel {uint64_t a,b;Witness w;};
void readbytes(istream& f,void* p,size_t n) {
    f.read((char*)p,n);if(!f)throw runtime_error("input");
}
void printword(uint32_t w,int n) {
    const char* hex="0123456789abcdef";
    for(int i=0;i<n;i++)cout<<hex[(w>>(4*i))&15];
}
int main(int argc,char**argv) {
    if(argc!=3)return 2;
    readin(cm);readin(ep);readin(ap);readin(bp);readin(allowed);readin(startc);
    readin(colourA);readin(colourB);
    auto start=chrono::steady_clock::now();
    ifstream kf(argv[1],ios::binary|ios::ate);
    if(!kf||kf.tellg()%26)throw runtime_error("kernel file");
    size_t nk=size_t(kf.tellg())/26;kf.seekg(0);
    vector<Kernel> kernels(nk);
    for(auto& k:kernels) {
        readbytes(kf,&k.a,8);readbytes(kf,&k.b,8);
        readbytes(kf,&k.w.u,4);readbytes(kf,&k.w.v,4);
        readbytes(kf,&k.w.du,1);readbytes(kf,&k.w.dv,1);
    }
    ifstream tf(argv[2],ios::binary);
    uint32_t nt;readbytes(tf,&nt,4);
    if(nt>128)throw runtime_error("target cap");
    vector<Target> targets(nt);
    for(auto& t:targets) {
        readbytes(tf,&t.edge,8);readbytes(tf,&t.a,8);readbytes(tf,&t.b,8);
        readbytes(tf,t.left.data(),sizeof(t.left));
    }
    halves.reserve(6400000);walk(startc,id,id,id,0,0,M);
    sort(halves.begin(),halves.end(),[](const Half& a,const Half& b){
        return a.projection<b.projection;
    });
    auto ready=chrono::steady_clock::now();
    cout<<"{\"halves\":"<<halves.size()<<",\"kernels\":"<<nk<<",\"cases\":[";
    for(size_t ti=0;ti<targets.size();ti++) {
        auto t=targets[ti];uint64_t matches=0,checks=0;int best=24;
        Witness bu{},bv{},bk{};bool found=false;int bestSlot=2;
        for(const auto& v:halves) {
            int c=t.left[v.projection>>48];
            uint64_t e=compose(t.edge,v.projection&0xffffffffffffULL);
            uint64_t key=(uint64_t(c)<<48)|e;
            auto it=lower_bound(halves.begin(),halves.end(),key,
                [](const Half& h,uint64_t k){return h.projection<k;});
            for(;it!=halves.end()&&it->projection==key;++it) {
                const auto& u=*it;++matches;
                int d=u.depth+v.depth;if(d>=best)continue;
                uint64_t a=compose(colourA,compose(u.a,inv(v.a)));
                uint64_t b=compose(colourB,compose(u.b,inv(v.b)));
                if(a==t.a&&b==t.b) {
                    best=d;bestSlot=2;bu={u.word,0,u.depth,0};bv={v.word,0,v.depth,0};bk={};
                    found=true;continue;
                }
                for(const auto& k:kernels) {
                    int kd=k.w.du+k.w.dv;if(d+kd>=best||d+kd>23)continue;
                    ++checks;
                    uint64_t ua=compose(colourA,u.a),ub=compose(colourB,u.b);
                    bool end=compose(a,k.a)==t.a&&compose(b,k.b)==t.b;
                    bool middle=!end && compose(ua,compose(k.a,inv(v.a)))==t.a &&
                                           compose(ub,compose(k.b,inv(v.b)))==t.b;
                    bool front=!end&&!middle && compose(compose(colourA,k.a),compose(u.a,inv(v.a)))==t.a &&
                                                   compose(compose(colourB,k.b),compose(u.b,inv(v.b)))==t.b;
                    if(end||middle||front) {
                        best=d+kd;bestSlot=end?2:middle?1:0;
                        bu={u.word,0,u.depth,0};bv={v.word,0,v.depth,0};
                        bk=k.w;found=true;
                    }
                }
            }
        }
        if(ti)cout<<",";
        cout<<"{\"matches\":"<<matches<<",\"kernel_checks\":"<<checks
            <<",\"length\":"<<(found?best:-1)<<",\"slot\":"<<bestSlot<<",\"parts\":[\"";
        printword(bu.u,bu.du);cout<<"\",\"";printword(bv.u,bv.du);
        cout<<"\",\"";printword(bk.u,bk.du);cout<<"\",\"";printword(bk.v,bk.dv);
        cout<<"\"]}";
    }
    cout<<"],\"prepare_seconds\":"
        <<chrono::duration<double>(ready-start).count()
        <<",\"seconds\":"<<chrono::duration<double>(chrono::steady_clock::now()-start).count()
        <<"}\n";
}
