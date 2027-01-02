// Compare mixed receipts with the original conditional pipeline on sampled inputs.
#define FAMILY_STRIP_SCAN_LIBRARY
#include "family_wave_strip_scan.cpp"
using namespace scan6;
Site canonicalBlock(Site x){
    static const auto candidates=[]{
        array<vector<U>,24> out;
        for(U c=0;c<C;c++)out[core[c][0]].push_back(c);
        return out;
    }();
    U low=255;
    for(U j=0;j<24;j++)if(!candidates[j].empty())low=min(low,U(x[j]));
    Site best;best.fill(255);
    for(U j=0;j<24;j++)if(x[j]==low)
    for(U c:candidates[j]){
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
    map<Site,U> wanted;
    set<U> matched;
    const char* output=getenv("WAVE_OVERLAP_OUTPUT");
    ofstream evidence(output?output:"overlap.tsv");require(bool(evidence));
    ofstream keyEvidence;
    if(const char* path=getenv("WAVE_OVERLAP_KEYS")){keyEvidence.open(path);require(bool(keyEvidence));}
    ifstream rec(argv[5]);L t,u;U v,w;string h;
    while(rec>>t>>v>>u>>w>>h){
        U row=wanted.size();
        Site key=canonicalBlock(receiptStart(t,v));require(wanted.emplace(key,row).second);
        if(keyEvidence.is_open()){
            constexpr char hex[]="0123456789abcdef";
            for(auto j:key)keyEvidence<<hex[j>>4]<<hex[j&15];
            keyEvidence<<"\n";
        }
    }
    require(rec.eof()&&!wanted.empty());
    U total=0;
    for(int arg=6;arg<argc;arg++){
        Site edge;auto data=read(argv[arg],2,-1,edge,true,1);
        ifstream in(argv[arg],ios::binary);vector<L> tokens(data.size());
        require(bool(in.read((char*)tokens.data(),tokens.size()*8)));
        for(U j=0;j<tokens.size();j++){
            L tok=tokens[j];U n=tok>>60;string w;
            for(U k=0;k<n;k++)w.push_back(((tok>>(4*k))&15)^8);
            auto s=startToken(tok),ref=native.start(a,frame(tok,n),w);
            if(s!=ref)throw runtime_error("scalar start mismatch");
            if((entry(s,n+1)>>2)!=(data[j]>>2))throw runtime_error("packed entry mismatch");
        }
        for(auto& x:data)x=order(x);
        vector<U> permutation(data.size());iota(permutation.begin(),permutation.end(),0);
        sort(permutation.begin(),permutation.end(),[&](U x,U y){
            return tie(data[x],x)<tie(data[y],y);
        });
        vector<L> sortedData,sortedTokens;
        for(U i:permutation){sortedData.push_back(data[i]);sortedTokens.push_back(tokens[i]);}
        data.swap(sortedData);tokens.swap(sortedTokens);
        for(U begin=0,end;begin<data.size();begin=end){
        end=begin+1;while(end<data.size()&&(data[end]>>40)==(data[begin]>>40))end++;
        for(U lane=0;lane<8;lane++){
            U b=transform(data[begin]>>40,fold::brow[lane]);
            U high=transform(b,sym[lane].row[1]);
            vector<L> packed;packed.reserve(data.size());
            for(U j=begin;j<end;j++){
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
                    U idx=packed[first]&67108863;
                    Site s=applyMove(startToken(tokens[idx]),a.moves[fold::movesA[lane]]);
                    auto p=wanted.find(canonicalBlock(s));
                    if(p!=wanted.end()&&matched.insert(p->second).second){
                        evidence<<p->second<<" "<<arg-6<<" "<<lane<<"\n";total++;
                    }
                }
            }
        }
        }
    }
    cout<<"queried "<<wanted.size()<<" historical_overlap "<<total<<endl;
}catch(const exception& e){cerr<<e.what()<<endl;return 1;}
