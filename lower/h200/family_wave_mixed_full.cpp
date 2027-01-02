// EXPERIMENTAL INVALID ADAPTER. Failed the positive overlap control.
// Use family_wave_mixed_overlap.cpp for measured overlap.
// Compare mixed receipts with the original conditional pipeline on sampled inputs.
#define FAMILY_STRIP_SCAN_LIBRARY
#include "family_wave_strip_scan.cpp"
using namespace scan6;
using EdgeRow=array<B,12>;
Site canonicalBlock(Site x){
    static const auto candidates=[]{
        array<vector<U>,24> out;
        for(U c=0;c<C;c++)out[core[c][0]].push_back(c);
        return out;
    }();
    U low=255;
    for(U j=0;j<24;j++)if(!candidates[j].empty())low=min(low,U(x[j]));
    Site best;best.fill(255);
    for(U j=0;j<24;j++)if(x[j]==low)for(U c:candidates[j]){
        auto y=applyMove(x,core[c]);
        if(lexicographical_compare(best.begin(),best.begin()+24,y.begin(),y.begin()+24))continue;
        for(U t=0;t<T;t++)best=min(best,applyMove(y,offset[t]));
    }
    return best;
}
Site startToken(L token){
    U n=token>>60,r=frame(token,n);Site x=a.goals[r];
    for(int j=int(n)-1;j>=0;j--)x=applyMove(x,a.moves[(token>>(4*j))&15]);
    return x;
}
Site receiptStart(L token,U variant){
    U n=token>>60,r=frame(token,n);Site x=a.goals[r];
    for(int j=int(n)-1;j>=2;j--)x=applyMove(x,a.moves[(token>>(4*j))&15]);
    constexpr U af[4]={0,1,2,5};
    U first=variant<64?af[(variant/8)%4]+8*((variant/32)%2)
                       :faces[(variant/8)%4]+8*((variant/32)%2);
    U second=af[variant%4]+8*((variant/4)%2);
    return applyMove(applyMove(x,a.moves[first]),a.moves[second]);
}
int main(int argc,char** argv)try{
    require(argc>=7);setup(argv[1],argv[2]);init();prepare();initSide();initTr();
    slice::compile();fold::setupFold();compileBook(argv[3],string(argv[4])+".overlap-universal");
    readBook(argv[4]);
    map<EdgeRow,map<L,U>> wanted;
    set<U> matched;
    const char* output=getenv("WAVE_OVERLAP_OUTPUT");
    ofstream evidence(output?output:"overlap.tsv");require(bool(evidence));
    ifstream rec(argv[5]);L t,u;U v,w;string h;
    U rows=0;
    auto edgeOfState=[](const Site& s){
        EdgeRow e;copy_n(s.begin()+24,12,e.begin());return e;
    };
    set<EdgeRow> relevant;
    for(int arg=6;arg<argc;arg++){
        ifstream f(argv[arg],ios::binary);L tok;require(bool(f.read((char*)&tok,8)));
        auto s=startToken(tok);
        for(U lane=0;lane<8;lane++)relevant.insert(edgeOfState(applyMove(s,a.moves[fold::movesA[lane]])));
    }
    while(rec>>t>>v>>u>>w>>h){
        Site s=canonicalBlock(receiptStart(t,v));
        for(U tr=0;tr<T;tr++){
            auto p=applyMove(s,inv(offset[tr]));
            auto e=edgeOfState(p);if(!relevant.count(e))continue;
            for(U c=0;c<C;c++){
                auto q=applyMove(p,inv(core[c]));
                L key=order(entry(q,12))>>16;
                auto [it,fresh]=wanted[e].emplace(key,rows);
                require(fresh||it->second==rows);
            }
        }
        rows++;
    }
    require(rec.eof()&&rows>0);
    U keys=0;for(auto& p:wanted)keys+=p.second.size();
    cerr<<"relevant edges "<<relevant.size()<<" indexed keys "<<keys<<endl;
    U total=0;
    for(int arg=6;arg<argc;arg++){
        Site edge;auto data=read(argv[arg],2,-1,edge,true,1);
        ifstream in(argv[arg],ios::binary);vector<L> tokens(data.size());
        require(bool(in.read((char*)tokens.data(),tokens.size()*8)));
        for(U j=0;j<min<U>(tokens.size(),8);j++)
            require((entry(startToken(tokens[j]),(tokens[j]>>60)+1)>>2)==(data[j]>>2));
        for(auto& x:data)x=order(x);
        for(U lane=0;lane<8;lane++){
            Site raw=applyMove(startToken(tokens[0]),a.moves[fold::movesA[lane]]);
            auto wi=wanted.find(edgeOfState(raw));
            if(wi==wanted.end())continue;
            U b=transform(data[0]>>40,fold::brow[lane]);
            U high=transform(b,sym[lane].row[1]);
            Record firstRecord{data[0]};
            U expected=transform(firstRecord.u(),fold::forward[lane][firstRecord.c()]);
            require((order(entry(raw,14))>>16)==((L(b)<<24)|expected));
            vector<L> packed;packed.reserve(data.size());
            for(U j=0;j<data.size();j++){
                Record p{data[j]};auto& f=fold::forward[lane][p.c()];
                packed.push_back((L(transform(p.u(),f))<<40)|(L(f.c)<<26)|j);
            }
            sort(packed.begin(),packed.end());Scan scan;scan.control=false;
            fold::Stats stats;
            for(U j=0;j<packed.size();){
                U u=packed[j]>>40,first=j;scan.group.clear();
                do{
                    U c=(packed[j]>>26)&16383,flags=0;
                    do{
                        L tok=tokens[packed[j++]&67108863];
                        flags|=fold::plans[lane][max(10u,U(tok>>60))-10][tok&255][2];
                    }while(j<packed.size()&&(packed[j]>>26)==((L(u)<<14)|c));
                    scan.group.push_back({c,flags<<10});
                }while(j<packed.size()&&packed[j]>>40==u);
                auto match=wi->second.find((L(b)<<24)|u);
                if(match==wi->second.end()||matched.count(match->second))continue;
                U gaps=scan.query.misses(lane,scan.group.data(),scan.group.size(),2,stats);
                bool complete=!gaps;
                for(U k=first;k<j&&!complete;k++){
                    U idx=packed[k]&67108863;L tok=tokens[idx];
                    if(tok>>60!=13)continue;
                    bool normal=true;
                    for(U f=0;f<12&&normal;f++)normal=ok[(tok>>(4*f+4))&15][(tok>>(4*f))&15];
                    if(!normal)continue;
                    U code=scan6::table[tok&mask20][lane];if(!code)continue;
                    U c=(packed[k]>>26)&16383;
                    L post=L(high)<<24|transform(permute(u,c,0),sym[lane].row[0]);
                    complete=scan.test(code,post).j!=0;
                }
                if(complete){
                    if(matched.insert(match->second).second){
                        evidence<<match->second<<" "<<arg-6<<" "<<lane<<"\n";total++;
                    }
                }
            }
        }
    }
    cout<<"queried "<<rows<<" historical_overlap "<<total<<endl;
}catch(const exception& e){cerr<<e.what()<<endl;return 1;}
