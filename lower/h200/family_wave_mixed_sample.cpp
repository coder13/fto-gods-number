// Sample true entry scrambles, retaining their aligned full B actions.
#define FAMILY_FAN_LIBRARY
#define main unused_dual_main
#include "family_wave_dual.cpp"
#undef main
#include <set>
using namespace std;
using U=uint32_t;
using L=uint64_t;
// Check projection commutation for every move and every possible sticker
// value. This permits one check per generator rather than per entry.
void verifyMoveProjection(){
    for(U m=0;m<16;m++){
        for(U i=0;i<24;i++){
            U corner=a.moves[m][i],centre=a.moves[m][36+i];
            require(corner<24&&centre>=36&&centre<60);
            require(b.moves[m][projection.corner[i]]==projection.corner[corner]);
            require(b.moves[m][projection.centre[i]]==projection.centre[centre-36]);
        }
        for(U i=0;i<12;i++){
            U edge=a.moves[m][24+i];require(edge>=24&&edge<36);
            U x=b.moves[m][projection.edge[i][0]],y=b.moves[m][projection.edge[i][1]];
            U p=projection.edge[edge-24][0],q=projection.edge[edge-24][1];
            require((x==p&&y==q)||(x==q&&y==p));
            for(U c=0;c<8;c++)for(U d=0;d<8;d++)
                require(projection.label[c][d]==projection.label[x==p?c:d][x==p?d:c]);
        }
    }
}
// tipSite r, transported by GlobalCheckerBBridge.p. The native
// pullback is read on all three copies to guard the convention.
bool cornerSafe(const Site& h){
    constexpr U tips[3][12]={{0,13,20,4,9,22,6,15,16,2,11,18},
        {3,12,23,7,8,21,5,14,19,1,10,17},
        {36,37,38,39,40,41,51,52,53,42,43,44}};
    constexpr L flip=0x840b132a6579ULL;
    bool identity=true,flipped=true;
    for(U i=0;i<12;i++)for(U r=0;r<3;r++){
        U j=0;while(j<12&&tips[r][j]!=h[tips[r][i]])j++;
        require(j<12);
        if(r)require(h[tips[r][i]]==tips[r][find(begin(tips[0]),end(tips[0]),h[tips[0][i]])-begin(tips[0])]);
        identity&=j==i;flipped&=j==((flip>>(4*i))&15);
    }
    return !identity&&!flipped;
}
// On a B action, the first transported tip copy determines cWord.
// The full cornerSafe check remains in the independent audit.
bool cornerSafeFast(const Site& h){
    constexpr U tip[12]={0,13,20,4,9,22,6,15,16,2,11,18};
    constexpr L flip=0x840b132a6579ULL;
    bool identity=true,flipped=true;
    for(U i=0;i<12;i++){
        identity&=h[tip[i]]==tip[i];
        flipped&=h[tip[i]]==tip[(flip>>(4*i))&15];
    }
    return !identity&&!flipped;
}
#include "family_wave_mixed_trit.hpp"
struct EntrySample {Site state, align; U depth; bool interleaved; L token; U variant;};
#ifndef MIXED_SAMPLE_LIBRARY
int main(int argc,char** argv)try{
    using namespace slice;
    require(argc>=5);setup(argv[1],argv[2]);verifyMoveProjection();init();prepare();
    Site units[T];units[0]=id;
    for(U i=0;i<T;i++)for(U j=0;j<4;j++)if(i<unit[j]){
        Site p=applyMove(a.moves[faces[j]],back[arc[0][j]]);
        U t=i+unit[j];units[t]=applyMove(units[i],p);
        units[t+unit[j]]=applyMove(units[t],p);
    }
    MixedTritNormalizer normalizer(units);
    bool cornerOnly=getenv("WAVE_MIXED_CORNER_ONLY")!=nullptr;
    vector<Site> group(cornerOnly?0:H);
    map<Site,U> index;
    if(!cornerOnly)for(U c=0;c<C;c++)for(U t=0;t<T;t++){
        U k=c*T+t;group[k]=applyMove(core[c],units[t]);
        require(index.emplace(group[k],k).second);
    }
    set<U> forbidden[2];
    vector<U> far10;
    for(U x=0;!cornerOnly&&x<H;x++)if(cost[x]>10){
        far10.push_back(x);
        auto xi=inv(group[x]);
        for(U y=0;y<H;y++){
            if(cost[y]>10)forbidden[0].insert(index.at(applyMove(group[y],xi)));
            if(cost[y]>9)forbidden[1].insert(index.at(applyMove(group[y],xi)));
        }
    }
    map<Site,vector<EntrySample>> buckets;
    array<vector<U>,24> cornerCandidates;
    for(U c=0;c<C;c++)cornerCandidates[core[c][0]].push_back(c);
    vector<U> firstSites;
    for(U j=0;j<24;j++)if(!cornerCandidates[j].empty())firstSites.push_back(j);
    require(!firstSites.empty());
    vector<U> variants;
    if(const char* path=getenv("WAVE_MIXED_VARIANTS")){
        ifstream f(path); require(bool(f)); U v; set<U> seen;
        while(f>>v){require(v<128&&seen.insert(v).second);variants.push_back(v);}
        require(f.eof()&&!variants.empty());
    } else for(U v=0;v<128;v++)variants.push_back(v);
    U accepted=0;
    for(int arg=3;arg<argc;arg++){
        ifstream in(argv[arg],ios::binary);require(in.good());
        U samples=getenv("WAVE_MIXED_SAMPLES")?stoul(getenv("WAVE_MIXED_SAMPLES")):256;
        require(samples>=2&&samples<=4096);
        in.seekg(0,ios::end);L total=in.tellg()/8;require(total>=samples);
        L token;
        for(U i=0;i<samples;i++){
            in.seekg((i*(total-1)/(samples-1))*8);require(bool(in.read((char*)&token,8)));
            U n=token>>60;if(n>13)continue;
            U frame=(token&((1ULL<<60)-1))>>(4*n);require(frame<12);
            Site x=a.goals[frame];
            if(n<2)continue;
            auto physicalStart=b.goals[frame];
            for(int j=int(n)-1;j>=2;j--){
                U m=(token>>(4*j))&15;
                x=applyMove(x,a.moves[m]);
                physicalStart=applyMove(physicalStart,b.moves[m]);
            }
            require(x==projection.project(physicalStart));
            vector<U> allVariants;
            if(getenv("WAVE_MIXED_FULL_SHORT")&&n<=12)
                for(U v=0;v<128;v++)allVariants.push_back(v);
            const auto& active=allVariants.empty()?variants:allVariants;
            for(U variant:active){
            constexpr U af[4]={0,1,2,5};
            U second=af[variant%4]+8*((variant/4)%2);
            U first=variant<64?af[(variant/8)%4]+8*((variant/32)%2)
                                :faces[(variant/8)%4]+8*((variant/32)%2);
            Site start=applyMove(applyMove(x,a.moves[first]),a.moves[second]);
            if(!getenv("WAVE_MIXED_SYMBOLIC")||getenv("WAVE_MIXED_PHYSICAL_CHECK")){
                auto physicalEnd=applyMove(applyMove(physicalStart,b.moves[first]),b.moves[second]);
                require(start==projection.project(physicalEnd));
            }
            U depth=n;
            // Unique corner labels make the minimizing core unique.
            U smallest=*min_element(firstSites.begin(),firstSites.end(),
                [&](U j,U k){return start[j]<start[k];});
            U best=cornerCandidates[smallest][0];
            auto corner=[&](U c){
                Row<24> v;for(U j=0;j<24;j++)v[j]=start[core[c][j]];return v;
            };
            auto key=corner(best);
            for(U j:firstSites)if(start[j]==start[smallest])
                for(U c:cornerCandidates[j]){
                    auto k=corner(c);if(k<key||(k==key&&c<best)){key=k;best=c;}
                }
            U ties=0;
            for(U j:firstSites)if(start[j]==start[smallest])
                for(U c:cornerCandidates[j])ties+=corner(c)==key;
            require(ties==1);
            auto state=applyMove(start,core[best]);Site align=core[best],raw=state;
            if(getenv("WAVE_MIXED_FAST_CANON")){
                U t=normalizer.choose(raw);
                state=applyMove(raw,units[t]);align=applyMove(core[best],units[t]);
            }else for(U t=1;t<T;t++){
                auto z=applyMove(raw,units[t]);
                if(z<state){state=z;align=applyMove(core[best],units[t]);}
            }
            require(applyMove(start,align)==state);
            buckets[state].push_back({start,align,depth,variant>=64,token,U(variant)});accepted++;
            }
        }
    }
        const char* receiptPath=getenv("WAVE_MIXED_RECEIPTS");
        ofstream receipts(receiptPath?receiptPath:"mixed-receipts.tsv");require(bool(receipts));
        L pairs=0,safe=0,distinct=0,zero=0,oldBlocks=0,newBlocks=0,baseBlocks=0;
        L tripleTests=0,tripleBlocks=0;
        const char* keysPath=getenv("WAVE_MIXED_KEYS");
        ofstream keys;
        if(keysPath){keys.open(keysPath);require(bool(keys));}
        set<Site> requested;
        if(const char* path=getenv("WAVE_MIXED_WANT")){
            ifstream f(path);require(bool(f));string h;
            while(f>>h){require(h.size()==120);Site key;
                for(U j=0;j<60;j++)key[j]=stoi(h.substr(2*j,2),nullptr,16);
                requested.insert(key);
            }
            require(f.eof());
        }
        ofstream provenance;
        if(const char* path=getenv("WAVE_MIXED_PROVENANCE")){provenance.open(path);require(bool(provenance));}
        ofstream classes;
        if(const char* path=getenv("WAVE_MIXED_CLASS")){classes.open(path);require(bool(classes));}
        for(auto& [key,v]:buckets){
            map<Site,EntrySample> seen;
            for(auto& x:v){
                auto p=seen.find(x.state);
                if(p==seen.end()||x.depth<p->second.depth||
                   (x.depth==p->second.depth&&!x.interleaved&&p->second.interleaved))
                    seen.insert_or_assign(x.state,x);
            }
            v.clear();for(auto& [k,x]:seen)v.push_back(x);
            distinct+=v.size();
            bool old=false,full=false,base=false;
            L ti=0,tj=0;U vi=0,vj=0;Site witness{};
            for(auto& x:v){old|=x.depth<=12;base|=x.depth<=12&&!x.interleaved;}
            full=old;
            bool track=requested.count(key);
            set<vector<U>> options;
            auto need=[](const EntrySample& x){
                return x.depth<=12?vector<U>{}:vector<U>{x.variant};
            };
            if(track)for(auto& x:v)if(x.depth<=12)options.insert({});
            for(U i=0;i<v.size();i++)for(U j=0;j<i;j++){
                auto& x=v[i];auto& y=v[j];
                if(x.state==y.state)continue;
                if(x.depth>14||y.depth>14||x.depth+y.depth>27)continue;
                auto h=applyMove(x.align,inv(y.align));
                U d=cornerOnly?0:index.at(inv(h));
                // Alignment implies x*h=y, including all centre colours.
                require(applyMove(x.state,h)==y.state);
                bool z=equal(h.begin()+24,h.begin()+36,id.begin()+24);
                bool good;
                if(cornerOnly){
                    require(x.depth<=13&&y.depth<=13);
                    good=cornerSafeFast(h);
                } else if(x.depth<=13&&y.depth<=13)good=!forbidden[0].count(d);
                else if(x.depth<=13)good=!forbidden[1].count(d);
                else {
                    U reverse=index.at(h);
                    good=!forbidden[1].count(reverse);
                }
                if(track&&good){
                    auto opt=need(x),other=need(y);opt.insert(opt.end(),other.begin(),other.end());
                    sort(opt.begin(),opt.end());opt.erase(unique(opt.begin(),opt.end()),opt.end());
                    options.insert(opt);
                }
                pairs++;safe+=good;zero+=z;
                old|=z&&good;full|=good;
                if(good&&!z){ti=x.token;tj=y.token;vi=x.variant;vj=y.variant;witness=h;}
                base|=!x.interleaved&&!y.interleaved&&good;
            }
            if(full&&!old){
                require(ti&&tj);
                receipts<<ti<<" "<<vi<<" "<<tj<<" "<<vj<<" ";
                constexpr char hex[]="0123456789abcdef";
                for(auto j:witness)receipts<<hex[j>>4]<<hex[j&15];
                receipts<<"\n";
            }
            if(!full&&!cornerOnly){
                bool covered=false;
                for(U i=0;i<v.size()&&!covered;i++)for(U j=0;j<i&&!covered;j++)
                    for(U k=0;k<j&&!covered;k++){
                        if(v[i].depth>13||v[j].depth>13||v[k].depth>13)continue;
                        auto d1=inv(applyMove(v[i].align,inv(v[j].align)));
                        auto d2=inv(applyMove(v[i].align,inv(v[k].align)));
                        require(applyMove(v[i].state,inv(d1))==v[j].state);
                        require(applyMove(v[i].state,inv(d2))==v[k].state);
                        tripleTests++;covered=true;
                        for(U q:far10){
                            U p=index.at(applyMove(d1,group[q]));
                            U r=index.at(applyMove(d2,group[q]));
                            if(cost[p]>10&&cost[r]>10){covered=false;break;}
                        }
                    }
                tripleBlocks+=covered;
            }
            if(track&&full&&provenance.is_open()){
                constexpr char hex[]="0123456789abcdef";
                for(auto& opt:options){
                    for(auto j:key)provenance<<hex[j>>4]<<hex[j&15];
                    for(U v:opt)provenance<<" "<<v;
                    provenance<<"\n";
                }
            }
            if(classes.is_open()&&full){
                classes<<(old?"Z ":"M ");
                constexpr char hex[]="0123456789abcdef";
                for(auto j:key)classes<<hex[j>>4]<<hex[j&15];
                classes<<"\n";
            }
            if(keysPath&&full){
                constexpr char hex[]="0123456789abcdef";
                for(auto j:key)keys<<hex[j>>4]<<hex[j&15];
                keys<<"\n";
            }
            baseBlocks+=base;oldBlocks+=old;newBlocks+=full&&!old;
        }
        cout<<"accepted "<<accepted<<" blocks "<<buckets.size()
            <<" distinct "<<distinct<<" pairs "<<pairs<<" safe "<<safe<<" zero_edge_pairs "<<zero
            <<" zero_edge_complete "<<oldBlocks<<" additional_mixed "<<newBlocks
            <<" A_only_complete "<<baseBlocks<<" triple_tests "<<tripleTests
            <<" additional_triples "<<tripleBlocks<<endl;
        require(bool(receipts));
}catch(const exception& e){cerr<<e.what()<<endl;return 1;}
#endif
