// Join two raw schedules in a common frame. Include only actions that can
// afford at least the cheapest opposite half. A matched half retains the
// source, since the other half must come from that very same source.
#include <set>
#include <sys/resource.h>
// A balanced palette has four labels with three copies each. The first
// six labels determine the exact histogram required of the last six.
struct PaletteRank {
    int base[4096]={},local[4096]={},kind[4096]={};
    PaletteRank(){
        int count[256]={};
        for(int x=0;x<4096;x++){
            int c[4]={};
            for(int i=0;i<6;i++)c[(x>>(2*i))&3]++;
            if(*max_element(c,c+4)>3){kind[x]=-1;continue;}
            int k=c[0]+4*c[1]+16*c[2]+64*c[3];
            kind[x]=k;local[x]=count[k]++;
        }
        int sum=0;
        for(int x=0;x<4096;x++)if(kind[x]>=0){
            base[x]=sum;sum+=count[255-kind[x]];
        }
        assert(sum==369600);
        // Independent lexicographic enumeration of every balanced string.
        array<int,12> labels={0,0,0,1,1,1,2,2,2,3,3,3};
        int expected=0;
        do{
            uint32_t code=0;
            for(int d:labels)code=4*code+d;
            assert((*this)(code)==expected);
            expected++;
        }while(next_permutation(labels.begin(),labels.end()));
        assert(expected==sum);
    }
    int operator()(uint32_t key)const{
        int x=key>>12,y=key&4095;
        assert(kind[x]+kind[y]==255);
        return base[x]+local[y];
    }
};
struct Half {int source,core,price;};
struct Match {uint16_t l,r; U d,e;};
template<class D>
void intersection(const vector<P>& src,const vector<P>& A,const vector<P>& B,
 const vector<P>& tr,const vector<array<int,81>>& t0,const vector<array<int,81>>& t1,
 const vector<vector<int>*>& back,const vector<int>& aindex,const D& dist,Pal a,Pal b,
 int t,int f,int u,int v,P h,P color,bool single,const vector<array<int,2>>& cols,const unordered_map<C,int,CornerHash>& visible){
    auto start=chrono::steady_clock::now();
    bool swap=find(b.begin(),b.end(),h[a[0]])!=b.end();

    // Minima are only relaxations. Every common state is repriced
    // separately in every column before any credit is given.
    vector<set<P>> bycol(cols.size());
    vector<array<U,2>> acprice(11520);
    for(int j=0;j<11520;j++)for(int s=0;s<2;s++){
        U best=cols.empty()?dist[aindex[j]][s?v:f]:12;
        for(auto col:cols)best=min(best,dist[aindex[j]][col[s]]);
        acprice[j][s]=best;
    }
    vector<P> bases[2];
    vector<vector<U>> bp[2];
    int cheapest[2][423][2];
    for(int s=0;s<2;s++){
        int row=s?u:t;
        for(int i=0;i<423;i++){
            int p=t0[i][row],q=t1[i][row];
            P x;
            for(int k=0;k<60;k++)x[k]=src[i][tr[p][k]];
            bases[s].push_back(x);
            bp[s].emplace_back(11520);
            auto &z=cheapest[s][i];z[0]=z[1]=12;
            for(int j=0;j<11520;j++){
                U d=single?dist[j][p]:min(dist[j][p],dist[(*back[i])[j]][q]);
                bp[s][i][j]=d;
                z[0]=min<int>(z[0],d);z[1]=min<int>(z[1],acprice[j][s]);
            }
        }
    }
    // Matching one palette fixes one core on each side. With a free
    // corner action each choice on the left admits at most one on the
    // right, and conversely. Use the smaller remaining ball cardinality.
    int volume[2][423][2][11]={};
    for(int s=0;s<2;s++)for(int i=0;i<423;i++){
        for(int j=0;j<11520;j++){
            int d=bp[s][i][j],e=acprice[j][s];
            if(d<=10)volume[s][i][0][10-d]++;
            if(e<=10)volume[s][i][1][10-e]++;
        }
        for(auto &v:volume[s][i])for(int d=9;d>=0;--d)v[d]+=v[d+1];
    }
    long long cap[2]={};
    set<P> hits;
    long long joins[2]={},checks=0,exact=0;
    auto full=[&](int s,Half first,Half second){
        if(!s&&swap)std::swap(first,second);
        assert(first.source==second.source);
        P x;
        for(int m=0;m<60;m++){
            int k=s?m:h[m];
            U z=bases[s][first.source][B[first.core][A[second.core][k]]];
            x[m]=s?z:color[z];
        }
        return x;
    };
    bool compact=getenv("FTO_GRID_COMPACT")!=nullptr && cols.empty();
    bool force=compact || (getenv("FTO_GRID_FORCE")!=nullptr && cols.empty());
    static const PaletteRank rankPalette;
    constexpr int tips[]={23,19,15,11,7};
    array<array<int,24>,24> digit;
    vector<int> lookup;
    vector<C> base[2];
    vector<vector<uint16_t>> order[2][2];
    C H[]={corners(h),corners(B[0])};
    if(force){
        for(int m:tips){
            int n=0;digit[m].fill(-1);
            for(auto &p:B)if(digit[m][p[m]]<0)digit[m][p[m]]=n++;
            assert(n==12);
        }
        lookup.assign(12*12*12*12*12,-1);
        for(int j=0;j<11520;j++){
            int key=0;
            for(int m:tips)key=12*key+digit[m][B[j][m]];
            assert(lookup[key]==-1);lookup[key]=j;
        }
        for(int s=0;s<2;s++)for(int i=0;i<423;i++){
            C x=corners(bases[s][i]);
            if(!s)for(int m=0;m<24;m++)x[m]=color[bases[s][i][h[m]]];
            base[s].push_back(mul(corners(B[visible.at(x)]),inv(H[s])));
            for(int ac=0;ac<2;ac++){
                if(ac&&i)continue;
                order[s][ac].emplace_back(11520);
                auto &dest=order[s][ac].back();
                int cursor[12]={};
                for(int d=1;d<=11;d++)cursor[d]=volume[s][i][ac][11-d];
                for(int j=0;j<11520;j++)dest[cursor[ac?acprice[j][s]:bp[s][i][j]]++]=j;
            }
        }
    }
    // Each complete intersection costs <=20 across the two schedules.
    // Own it on side 0 when that side costs <=10, else on side 1
    // (which must cost <=9). Only store matches on the owning side.
    long long stored=0,capacity=0;
    for(int owner=0;owner<2;owner++){
        vector<vector<Match>> matches(423*423);
        vector<array<U,2>> limits(423*423);
        for(int phase=0;phase<(force?1:2);phase++){
            int side=owner^phase;
            struct Record {uint32_t key;uint16_t source,core;U price;};
            vector<Record> data[2],cheap[2];
            vector<int> head[2];
            if(compact)for(auto &v:head)v.assign(369600,-1);
            for(int pass=0;pass<(compact?4:2);pass++){
                int s=pass%2;
                bool ac=side^(!s&&swap);
                const auto &bank=ac?A:B;
                const auto &sites=side?b:a;
                array<U,60> decode;decode.fill(255);int count=0;
                for(int m:sites)if(m%3==0)decode[36+(m-36)/3]=count++;
                assert(count==4);
                for(int i=0;i<423;i++){
                    auto &x=bases[s][i];
                    int limit=10-cheapest[s][i][!ac];
                    if(!phase){
                        int partner=12;
                        for(int k=0;k<423;k++)partner=min(partner,cheapest[1-s][k][side^(s&&swap)]);
                        limit=min(limit,10-owner-partner);
                    }
                    int threshold=(10-owner)/2;
                    int lo=0,hi=11520;
                    if(compact){
                        if(limit<0)continue;
                        int cut=volume[s][i][ac][10-min(threshold,limit)];
                        lo=pass<2?0:cut;
                        hi=pass<2?cut:volume[s][i][ac][10-limit];
                    }
                    for(int pos=lo;pos<hi;pos++){
                        int j=compact?order[s][ac][ac?0:i][pos]:pos;
                        int d=ac?acprice[j][s]:bp[s][i][j];
                        if(d>limit)continue;
                        uint32_t key=0;
                        for(int m:sites){
                            U z=x[bank[j][s?m:h[m]]];
                            U val=s?z:color[z];
                            // Each palette has four face
                            // labels, but their low two bits need not be distinct.
                            assert(decode[val]<4);
                            key=key*4+decode[val];
                        }
                        Record rec{key,uint16_t(i),uint16_t(j),U(d)};
                        if(!compact){data[s].push_back(rec);continue;}
                        int k=rankPalette(key);
                        // Two expensive halves cannot own a match. Emit a
                        // cheap-cheap pair only on the second insertion.
                        if(pass)for(int z=head[1-s][k];z>=0;){
                            Record other=cheap[1-s][z];
                            z=int(other.key)-1;
                            if(other.price+d>10-owner)continue;
                            rec.key=other.key=uint32_t(data[0].size());
                            data[s].push_back(rec);data[1-s].push_back(other);
                        }
                        if(pass<2){
                            rec.key=head[s][k]+1;head[s][k]=cheap[s].size();
                            cheap[s].push_back(rec);
                        }
                    }
                }
                if(compact)continue;
                vector<Record> tmp(data[s].size());
                for(int shift:{0,12}){
                    int pos[4096]={};
                    for(auto &r:data[s])pos[(r.key>>shift)&4095]++;
                    int sum=0;
                    for(int &n:pos){int prev=n;n=sum;sum+=prev;}
                    for(auto &r:data[s])tmp[pos[(r.key>>shift)&4095]++]=r;
                    data[s].swap(tmp);
                }
            }
            size_t startRow=0;
            for(auto l:data[0]){
                while(startRow<data[1].size()&&data[1][startRow].key<l.key)startRow++;
                for(size_t n=startRow;n<data[1].size()&&data[1][n].key==l.key;n++){
                    auto r=data[1][n];
                    if(!phase&&l.price+r.price<=10-owner)cap[side]+=min(volume[0][l.source][!(side^swap)][l.price],
                                             volume[1][r.source][!side][r.price]);
                    if(!phase&&l.price+r.price>10-owner)continue;
                    if(phase&&owner&&l.price+r.price<=10)continue;
                    if(force){
                        // In common corner coordinates compare L0 U0 R0 = L1 U1 R1.
                        // Enumerate the smaller unknown ball and force its mate.
                        int srcid[]={l.source,r.source},known[]={l.core,r.core};
                        int budget[]={10-l.price,10-r.price};
                        bool ac[]={!(side^swap),!side};
                        C L[2],R[2];int size[2];
                        for(int s=0;s<2;s++){
                            C k=corners(B[known[s]]);
                            L[s]=ac[s]?mul(base[s][srcid[s]],k):base[s][srcid[s]];
                            R[s]=ac[s]?H[s]:mul(k,H[s]);
                            size[s]=volume[s][srcid[s]][ac[s]][10-budget[s]];
                        }
                        int s=size[0]>size[1],o=1-s;
                        auto left=mul(inv(L[o]),L[s]),right=mul(R[s],inv(R[o]));
                        auto &seq=order[s][ac[s]][ac[s]?0:srcid[s]];
                        for(int z=0;z<size[s];z++){
                            checks++;
                            int unk[2];unk[s]=seq[z];
                            auto &c=B[unk[s]];
                            int key=0;
                            for(int m:tips){
                                int val=digit[m][left[c[right[m]]]];
                                if(val<0){key=-1;break;}
                                key=12*key+val;
                            }
                            if(key<0||lookup[key]<0)continue;
                            unk[o]=lookup[key];
                            int d=ac[o]?acprice[unk[o]][o]:bp[o][srcid[o]][unk[o]];
                            if(d>budget[o])continue;
                            int e=ac[s]?acprice[unk[s]][s]:bp[s][srcid[s]][unk[s]];
                            if(owner&&d+e<=10)continue;
                            Half x{l.source,l.core,l.price},y{r.source,r.core,r.price};
                            Half w{l.source,unk[0],0},v2{r.source,unk[1],0};
                            if(owner){std::swap(x,w);std::swap(y,v2);}
                            auto first=full(0,x,w);
                            if(first==full(1,y,v2)){exact++;hits.insert(first);}
                        }
                        continue;
                    }
                    int idx=l.source*423+r.source;
                    auto &list=matches[idx];
                    auto &lim=limits[idx];
                    if(!phase){
                        stored++;
                        list.push_back({l.core,r.core,l.price,r.price});
                        lim[0]=max<int>(lim[0],10-l.price);
                        lim[1]=max<int>(lim[1],10-r.price);
                        continue;
                    }
                    if(l.price>lim[0]||r.price>lim[1])continue;
                    joins[side]++;
                    for(auto &p:list){
                        if(p.d+l.price>10||p.e+r.price>10)continue;
                        checks++;
                        Half x{l.source,p.l,p.d},y{r.source,p.r,p.e};
                        Half w{l.source,l.core,l.price},z{r.source,r.core,r.price};
                        if(owner){std::swap(x,w);std::swap(y,z);}
                        // Test a few high-discrimination corner stickers first.
                        // A survivor still has to pass all 60 physical sites.
                        bool pass=true;
                        for(int m:{0,4,8,12,16,20}){
                            int k=swap?B[w.core][A[x.core][h[m]]]:B[x.core][A[w.core][h[m]]];
                            if(color[bases[0][x.source][k]]!=bases[1][y.source][B[y.core][A[z.core][m]]]){
                                pass=false;break;
                            }
                        }
                        if(!pass)continue;
                        auto left=full(0,x,w),right=full(1,y,z);
                        if(left==right){
                            exact++;hits.insert(left);
                            if(swap)std::swap(x,w);
                            for(size_t k=0;k<cols.size();k++){
                                if(x.price+dist[aindex[w.core]][cols[k][0]]<=10 &&
                                   y.price+dist[aindex[z.core]][cols[k][1]]<=10)
                                    bycol[k].insert(left);
                            }
                        }
                    }
                }
            }
        }
        long long bytes=0;
        for(auto &v:matches)bytes+=v.capacity()*sizeof(Match);
        capacity=max(capacity,bytes);
    }
    rusage usage{};getrusage(RUSAGE_SELF,&usage);
    assert(cap[0]+cap[1]>=exact);
    if(force)assert(checks==cap[0]+cap[1]);
    cerr<<"owner caps "<<cap[0]<<" "<<cap[1]<<" stored "<<stored<<" match capacity bytes "<<capacity<<" process maxrss "<<usage.ru_maxrss<<" ";
    if(!cols.empty()){
        for(auto &states:bycol)cout<<states.size()<<"\n";
    }else{
    cout<<hits.size();
    if(getenv("FTO_GRID_EXPORT"))for(auto &state:hits){
        cout<<" ";
        for(U x:state)cout<<"0123456789abcdef"[x/16]<<"0123456789abcdef"[x%16];
    }
    cout<<"\n";
    }
    cerr<<"join "<<t<<" "<<f<<" "<<u<<" "<<v<<" swapped "<<swap<<" halves "<<joins[0]<<" "<<joins[1]<<" checks "<<checks<<" exact "<<exact<<" distinct "<<hits.size()<<" seconds "<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<endl;
}
