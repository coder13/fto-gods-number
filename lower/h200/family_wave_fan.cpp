// Shared 13+2 entry search. For each A continuation, group by the
// unchanged equality relation on B labels, then compare checkerboard tails.
#define FAMILY_SLICE_LIBRARY
#include "family_wave_slice.cpp"
namespace multi {
using namespace slice;
constexpr B ext[8][2]={{0,9},{0,2},{0,10},{0,5},{0,13},{8,9},{8,2},{1,2}};
using Wide=__uint128_t;
Wide masks[4][C];
vector<U> list[4];
struct MapA { Row<16> site{}; U c; };
MapA action[16][C],fromB[16];
constexpr U ix[12]={36,37,38,39,40,41,42,43,44,51,52,53};
constexpr U bx[12]={45,46,47,48,49,50,54,55,56,57,58,59};
U extract(L rec,const U* sites){
    U a=0;
    for(U i=0;i<12;i++)a|=((rec>>(16+2*(59-sites[i])))&3)<<(2*i);
    return a;
}
L order(L rec){return (L(extract(rec,bx))<<40)|(L(extract(rec,ix))<<16)|(rec&65535);}
U transform(U value,const MapA& p){
    U dest=0;
    for(U i=0;i<12;i++)dest|=((value>>(2*p.site[i]))&3)<<(2*i);
    return dest;
}
void setupMaps(){
    for(U k=1;k<=3;k++){
        for(U i=0;i<H;i++)if(cost[i]>11-k)masks[k][i/T]|=Wide(1)<<(i%T);
        for(U i=0;i<C;i++)if(masks[k][i])list[k].push_back(i);
    }
    for(int m=0;m<16;m++){
        int i0=m/8,i1=1-i0;
        auto end=applyMove(a.moves[ext[m%8][i0]],a.moves[ext[m%8][i1]]);
        for(int k=0;k<12;k++){
            auto pos=find(bx,bx+12,end[bx[k]])-bx;require(pos<12);
            fromB[m].site[pos]=k;
        }
        if(i0){
            auto rev=applyMove(a.moves[ext[m%8][0]],a.moves[ext[m%8][1]]);
            require(equal(end.begin()+24,end.begin()+36,rev.begin()+24));
        }
        vector<B> seen(C);
        for(U i=0;i<C;i++){
            Site raw=applyMove(core[i],end);
            U j=slice::index.at(head(raw));require(!seen[j]++);
            auto p=applyMove(raw,back[j]);auto& h=action[m][i];
            h.c=j;
            for(int k=0;k<12;k++){
                auto pos=find(ix,ix+12,p[ix[k]])-ix;
                require(pos<12&&p[bx[k]]==end[bx[k]]);
                h.site[k]=pos;
            }
        }
    }
}
struct Stats {
    L blocks=0,shorter=0,combined=0,starts=0,tested=0,multi=0;
    L first=0,second=0,both=0,shared=0,shared8=0;
    L cnt[4]{},done[4]{},single[4]{},checks=0,byTwo=0;
    void merge(const Stats& s){
        first+=s.first;second+=s.second;both+=s.both;shared+=s.shared;shared8+=s.shared8;
        blocks+=s.blocks;shorter+=s.shorter;combined+=s.combined;starts+=s.starts;
        tested+=s.tested;multi+=s.multi;checks+=s.checks;byTwo+=s.byTwo;
        for(int i=0;i<4;i++){cnt[i]+=s.cnt[i];done[i]+=s.done[i];single[i]+=s.single[i];}
    }
    void print(U m)const{
        cout<<"lane "<<m<<" starts "<<starts<<" blocks "<<blocks<<" short "<<shorter
            <<" multiple "<<multi<<" checked "<<tested<<" combined "<<combined
            <<" by_two "<<byTwo<<" masks "<<checks;
        for(int j=1;j<=3;j++)cout<<" first"<<j<<" "<<cnt[j]<<" closed"<<j<<" "<<done[j]<<" single"<<j<<" "<<single[j];
        cout<<" left "<<first<<" right "<<second<<" both "<<both<<" shared "<<shared<<" shared8 "<<shared8<<endl;
    }
};
// Misses remain in 81-bit slices. Return the first missing action, or H.
U firstGap(const vector<U>& v,Stats& s){
    U c0=v[0]>>2,r=v[0]&3;
    for(U c:list[r]){
        Wide live=masks[r][c];U abs=fast(c0,c);
        for(U j=1;j<v.size()&&live;j++){
            U y=v[j]>>2;
            live&=masks[v[j]&3][fast(invCore[y],abs)];
            s.checks++;
        }
        if(live){
            U t=L(live)?__builtin_ctzll(L(live)):64+__builtin_ctzll(L(live>>64));
            return c*T+t;
        }
    }
    return H;
}
// Rows with equal normalized A labels are the same checkerboard block.
// Distinguish the two orders until measuring the contribution of each.
U bestFirst(vector<U>& v){
    U k=0;
    for(U i=1;i<v.size();i++)if((v[i]&3)<(v[k]&3))k=i;
    swap(v[0],v[k]);return v[0]&3;
}
bool covered(vector<U>& v){
    if(v.empty())return false;
    if(!bestFirst(v))return true;
    if(v.size()==1)return false;
    Stats dummy;return firstGap(v,dummy)==H;
}
void scan(vector<L>& rows,Stats& s,vector<U>& group){
    sort(rows.begin(),rows.end());
    vector<U> halves[2];
    for(auto it=rows.begin();it!=rows.end();){
        auto end=it+1;
        while(end<rows.end()&&(*end>>17)==(*it>>17))end++;
        s.blocks++;s.starts+=end-it;
        if(it+1==end){
            if(((*it>>1)&3)==0){
                s.shorter++;
                if(*it&1)s.second++;else s.first++;
            }else s.single[(*it>>1)&3]++;
            it=end;continue;
        }
        s.multi++;group.clear();
        for(auto p=it;p<end;p++){
            if(p!=it&&(*p>>3)==(*(p-1)>>3))continue;
            group.push_back((*p>>1)&65535);
        }
        U best=bestFirst(group);
        bool ok=!best;
        if(ok)s.shorter++;
        else{
            s.tested++;s.cnt[best]++;
            if(firstGap(group,s)==H){
                ok=true;s.combined++;s.done[best]++;s.byTwo+=group.size()==2;
            }
        }
        if(ok){
            for(auto& h:halves)h.clear();
            for(auto p=it;p<end;p++)halves[*p&1].push_back((*p>>1)&65535);
            bool x=covered(halves[0]),y=covered(halves[1]);
            s.first+=x;s.second+=y;s.both+=x&&y;s.shared+=!x&&!y;
            s.shared8+=!x&&!y&&best==3;
        }
        it=end;
    }
}
struct Segment {U start,count;};
void search(vector<L>& input,int jobs){
    for(auto& v:input)v=order(v);
    sort(input.begin(),input.end());
    auto end=unique(input.begin(),input.end(),[](L x,L y){return x/4==y/4;});
    input.resize(end-input.begin());
    vector<Segment> segments{{0,0}};
    vector<U> lookup(1<<24);
    for(U i=0;i<input.size();i++){
        U k=input[i]>>40;
        if(!lookup[k]){
            lookup[k]=segments.size();segments.push_back({i,0});
        }
        ++segments.back().count;
    }
    vector<U> balanced;Row<12> labels{0,0,0,1,1,1,2,2,2,3,3,3};
    do{
        U x=0;for(U l:labels)x=x*4+l;
        balanced.push_back(x);
    }while(next_permutation(labels.begin(),labels.end()));
    require(balanced.size()==369600);
    cout<<"distinct "<<input.size()<<" classes "<<segments.size()-1<<" prepared "<<now()<<endl;
    vector<array<Stats,8>> result(jobs);vector<thread> pool;atomic<U> cursor{0};
    for(int j=0;j<jobs;j++)pool.emplace_back([&,j]{
        vector<L> local;vector<U> group;
        for(;;){
            U k=cursor.fetch_add(64);if(k>=balanced.size())break;
            for(U i=k;i<k+64&&i<balanced.size();i++){
                for(U m=0;m<8;m++){
                    local.clear();
                    for(U dir=0;dir<2;dir++){
                        U r=m+8*dir;
                        auto seg=segments[lookup[transform(balanced[i],fromB[r])]];
                        for(U l=seg.start;l<seg.start+seg.count;l++){
                            L v=input[l];auto& p=action[r][(v>>2)&16383];
                            local.push_back((L(transform((v>>16)&0xffffff,p))<<17)|(p.c<<3)|((v&3)<<1)|dir);
                        }
                    }
                    scan(local,result[j][m],group);
                }
            }
        }
    });
    for(auto& t:pool)t.join();
    for(U m=0;m<8;m++){
        Stats s;
        for(auto& row:result)s.merge(row[m]);
        require(s.starts==2*input.size());
        require(s.first+s.second-s.both+s.shared==s.shorter+s.combined);
        s.print(m);
    }
    cout<<"elapsed "<<now()<<endl;
}
}
#ifndef FAMILY_FAN_LIBRARY
int main(int argc,char** argv)try{
    using namespace slice;
    require(argc==5);
    int jobs=stoi(argv[4]);require(jobs>=1&&jobs<=4);
    setup(argv[1],argv[2]);init();prepare();multi::setupMaps();
    double prep=now();Site edge;
    auto data=read(argv[3],jobs,-1,edge,true,2);
    cout<<"init "<<prep<<" replay "<<now()-prep<<endl;
    multi::search(data,jobs);
    return 0;
}catch(const exception& e){cerr<<e.what()<<endl;return 1;}
#endif
