// Share both solved tables and inverse edge incidences across A partitions.
#define FAMILY_WAVE_GATE_LIBRARY
#include "family_wave_gate.cpp"
namespace gate {
using Perm=Row<4>;
B nameAt[K][2][24][24];
vector<U> paletteRows;
void names(const vector<Panel>& banks){
    vector<Perm> perms;
    Perm p{0,1,2,3};do{perms.push_back(p);}while(next_permutation(p.begin(),p.end()));
    for(U i=0;i<R;i++){
        Perm seen{},seq{};int n=0;
        for(B x:rows[i])if(!seen[x]++)seq[n++]=x;
        require(seq==perms[label[i]]);
    }
    bool ready[K][2]{};
    for(auto& bank:banks)for(size_t j=0;j<bank.query.size();j++){
        auto& p=bank.bank.left[j];auto g=p.g;auto d=p.d;
        if(ready[g][d])continue;
        ready[g][d]=true;
        for(int l=0;l<24;l++)for(int r=0;r<24;r++){
            Perm a;
            for(int i=0;i<4;i++){
                B c=ic[g][alphabet[d][perms[r][i]]];require(c>=36&&c<44&&side[c-36]==0);
                a[perms[l][i]]=digit[c-36];
            }
            auto it=find(perms.begin(),perms.end(),a);require(it!=perms.end());
            nameAt[g][d][l][r]=it-perms.begin();
        }
    }
}
U forward(const Twelve& t,const Prefix& p){
#if defined(__aarch64__) && !defined(FREE_SCALAR)
    Row<16> tmp{};
    copy_n(t.begin(),12,tmp.begin());
    auto x=vqtbl1q_u8(vld1q_u8(tmp.data()),vld1q_u8(p.fixedSite.data()));
    auto w=vreinterpretq_u8_u32(vdupq_n_u32(0x40100401));
    auto y=vpaddlq_u16(vpaddlq_u8(vmulq_u8(x,w)));
    return rank12(vgetq_lane_u32(y,0)|(vgetq_lane_u32(y,1)<<8)|(vgetq_lane_u32(y,2)<<16));
#else
    U r=0;for(int j=11;j>=0;j--)r=4*r+t[p.fixedSite[j]];
    return rank12(r);
#endif
}
// All 369600^2 families, counting products with multiplicity per corner.
void volumes(const vector<Panel>& banks,const string& out){
    vector<L> total(C);
    double t=seconds();
    for(auto& b:banks){
        vector<array<U,C>> counts(K);
        for(auto& q:b.query)counts[q.g][q.iw]++;
        for(int g=0;g<K;g++){
            auto& freq=counts[g];
            if(*max_element(freq.begin(),freq.end())==0)continue;
            array<U,C> v;
            for(int j=0;j<C;j++)v[j]=b.mass[unsym[g][j]];
            for(int w=0;w<C;w++)if(freq[w]){
                auto& perm=pull[w];L h=freq[w];
                for(int k=0;k<C;k++)total[k]+=h*v[perm[k]];
            }
        }
    }
    ofstream f(out+".volume");
    L n=0;
    for(auto& b:banks)n+=b.query.size()*L(b.index[0].data.size());
    require(n==accumulate(total.begin(),total.end(),L(0)));
    for(L h:total)f<<h<<"\n";
    require(f.flush().good());
    cerr<<"products "<<n<<" volume_s "<<seconds()-t<<endl;
}
struct Thin {
    vector<array<S,8>> wanted;
    void init(const Panel& b,const vector<int>& k){
        wanted.resize(b.query.size());
        for(U j=0;j<b.query.size();j++)for(U i=0;i<k.size();i++)
            wanted[j][i]=b.need(b.query[j],k[i]);
    }
};
struct Record {L pairs[8]{},hit[8]{},remaining[8]{};};
void screen(const vector<Panel>& banks,const vector<int>& probes,const string& out,int jobs){
    double start=seconds();U n=probes.size();
    vector<Thin> filters(banks.size());
    for(U i=0;i<banks.size();i++)filters[i].init(banks[i],probes);
    double pre=seconds();cerr<<"prepare_s "<<pre-start<<endl;
    vector<Record> records(paletteRows.size());
    atomic<U> cursor{0};vector<thread> pool;
    for(int t=0;t<jobs;t++)pool.emplace_back([&]{
        vector<Mask> hit(n,Mask(FamilyCount/64));
        for(;;){
            U j=cursor.fetch_add(1);
            if(j>=records.size())return;
            auto& r=records[j];auto& palette=rows[paletteRows[j]];
            for(auto& h:hit)fill(h.begin(),h.end(),0);
            for(U bank=0;bank<banks.size();bank++){
                auto& b=banks[bank];auto& filter=filters[bank];
                for(size_t q=0;q<b.query.size();q++){
                    auto& p=b.bank.left[q];auto& idx=b.index[p.d];
                    U row=forward(palette,p);
                    U base=shape[row]*Strips;
                    const auto& w=filter.wanted[q];
                    for(U i=0;i<n;i++){
                        U slot=base+w[i]/Chunk;
                        for(U a=idx.base[slot];a<idx.base[slot+1];a++){
                            auto e=idx.data[a];if(e.k!=w[i])continue;
                            r.pairs[i]++;
                            U name=nameAt[p.g][p.d][label[row]][e.id];
                            U id=name*R+Transform(p).apply({rows[e.other],0,0});
                            hit[i][id>>6]|=1ULL<<(id&63);
                        }
                    }
                }
            }
            Mask open(FamilyCount/64,~L(0));
            ofstream raw;
            if(!j)raw.open(out+".bits",ios::binary);
            for(U i=0;i<n;i++){
                if(!j)raw.write((const char*)hit[i].data(),FamilyCount/8);
                for(U k=0;k<open.size();k++)open[k]&=hit[i][k];
                r.hit[i]=countBits(hit[i]);r.remaining[i]=countBits(open);
            }
            if(!j)require(raw.flush().good());
        }
    });
    for(auto& t:pool)t.join();
    ofstream f(out+".panels");
    L remain=0,hits=0;
    for(U j=0;j<records.size();j++){
        auto& r=records[j];f<<paletteRows[j];
        for(U i=0;i<n;i++){
            f<<"\t"<<r.pairs[i]<<"\t"<<r.hit[i]<<"\t"<<r.remaining[i];
            hits+=r.hit[i];
        }
        f<<"\n";remain+=r.remaining[n-1];
    }
    require(f.flush().good());
    cerr<<"panels "<<records.size()<<" families "<<records.size()*L(FamilyCount)<<" probes "<<n
        <<" hits "<<hits<<" remaining "<<remain<<" filter_s "<<seconds()-pre<<" elapsed "<<seconds()<<endl;
}
}
int main(int argc,char** argv)try{
    require(argc==9);
    int jobs=stoi(argv[6]);require(jobs>0&&jobs<=4);
    setup(argv[1],argv[2]);init();gate::tables();
    ifstream list(argv[3]),req(argv[4]);string s;
    vector<bool> used(gate::Shapes);
    while(list>>s){
        Site v[K];variants(s,v);
        for(int c=36;c<44;c++)require(count(v[0].begin()+36,v[0].end(),c)==3);
        if(gate::paletteRows.empty())variants(s,target);
        require(equal(v[0].begin()+24,v[0].begin()+36,target[0].begin()+24));
        U rank=palette(v[0],0);palette(v[0],1);
        require(!used[gate::shape[rank]]);used[gate::shape[rank]]=true;
        gate::paletteRows.push_back(rank);
    }
    require(!gate::paletteRows.empty()&&list.eof());
    int k;vector<int> probes;
    while(req>>k){require(k>=0&&k<C);probes.push_back(k);}
    require(req.eof()&&probes.size()&&probes.size()<=8);
    vector<gate::Panel> banks(2);
    for(int i=0;i<2;i++)banks[i].loadAll(argv[i+7],jobs);
    gate::names(banks);
    double prepared=seconds();cerr<<"prepared "<<prepared<<endl;
    gate::screen(banks,probes,argv[5],jobs);
    gate::volumes(banks,argv[5]);
    return 0;
}catch(const exception& e){cerr<<e.what()<<endl;return 1;}
