// Exact centre-orbit rejection pilot. CPU only. The original matcher is included
// unchanged so that the reference and filtered runs use identical primitives.
#define main scanner_main
#include "scan_replay_cached.cu"
#undef main
struct Prepared { Byte value[36]; };
LOCAL Prepared prepareToken(const Replay& replay,Word token,bool& ok){
    Slot s=decodeToken(replay,token);ok=s.valid;Prepared p{};
    for(int j=0;j<36;j++)p.value[j]=valueAt(replay,s,24+j,ok);
    return p;
}
LOCAL Word preparedCode(const Input& d,const Prepared& p,UInt bank,bool& ok){
    Word code=0;
    for(int j=0;j<12;j++)ok &= p.value[j]==d.expected[bank][j];
    for(int j=0;j<12;j++)code=8*code+p.value[d.post[bank][targetSite(j)]-24]-36;
    return code;
}
LOCAL bool preparedMatch(const Input& d,const Prepared& p,UInt bank,UInt row,UInt core){
    for(int j=0;j<12;j++){
        int site=d.post[bank][d.core[core][otherSite(j)]];
        if(p.value[site-24]!=d.bodies[bank][row][otherSite(j)-24])return false;
    }
    return true;
}

#include <cstdint>
#include <iostream>
#include <set>
#include <unordered_map>
#include <queue>

#include "center_orbit_index.hpp"
struct Result { vector<HitRow> hits; Word candidates=0, passed=0, coreTests=0; };
Result run(const Input& d,const vector<Word>& tokens,unsigned bank,
           const OrbitIndex* index,const BankOrbit* table,bool direct=false){
    Result out;
    for(Word token:tokens){
        bool ok;Prepared p=prepareToken(d.replay,token,ok);need(ok);
        Word code=preparedCode(d,p,bank,ok);need(ok);
        int r=locate(d,bank,code);if(r<0)continue;
        unsigned code2=index?table->code(d,p,bank):OrbitIndex::size;
        uint16_t label=index&&code2<OrbitIndex::size?index->labels[code2]:0;
        for(;r<4096&&d.keys[bank][r].code==code;r++){
            unsigned row=d.keys[bank][r].row;out.candidates++;
            if(index&&label!=table->row[row])continue;
            out.passed++;
            if(direct){
                // rep*a = input, rep*b = target. All matching actions
                // are inverse(a) * stabilizer(rep) * b.
                unsigned a=index->transport[code2], b=table->transporter[row];
                for(unsigned s:index->stabilizers[label]){
                    unsigned g=index->compose(index->compose(index->inverse[a],s),b);
                    out.coreTests++;
                    need(preparedMatch(d,p,bank,row,g));
                    out.hits.push_back({token,row,g});
                }
            }else{
                out.coreTests+=11520;
                for(unsigned g=0;g<11520;g++)
                    if(preparedMatch(d,p,bank,row,g))out.hits.push_back({token,row,g});
            }
        }
    }
    sort(out.hits.begin(),out.hits.end());return out;
}
void validateAll(const char* manifest){
    ifstream files(manifest);need(bool(files));string path;
    auto base=make_unique<Input>();unique_ptr<OrbitIndex> index;unsigned banks=0,controls=0;
    while(getline(files,path)){
        if(path.empty())continue;
        auto d=make_unique<Input>();setup(*d,path.c_str());
        if(!index){*base=*d;index=make_unique<OrbitIndex>(*base);}
        need(!memcmp(d->core,base->core,sizeof(d->core)));
        for(unsigned bank=0;bank<2;bank++){
            BankOrbit table(*d,bank,*index);banks++;
            for(unsigned row:{0u,2057u,4095u}){
                unsigned g=(row*137+19)%11520;Prepared p{};
                for(int j=0;j<12;j++)
                    p.value[d->post[bank][d->core[g][otherSite(j)]]-24]=d->bodies[bank][row][otherSite(j)-24];
                unsigned code=table.code(*d,p,bank);need(code<OrbitIndex::size);
                unsigned label=index->labels[code];need(label==table.row[row]);
                set<unsigned> expected,actual;
                for(unsigned x=0;x<11520;x++)if(preparedMatch(*d,p,bank,row,x))expected.insert(x);
                for(unsigned x:index->stabilizers[label])
                    actual.insert(index->compose(index->compose(index->inverse[index->transport[code]],x),table.transporter[row]));
                need(expected==actual);controls++;
            }
        }
    }
    need(banks>0);
    cout<<"banks "<<banks<<" positive_controls "<<controls
        <<" patterns "<<index->patterns<<" orbits "<<index->orbits<<endl;
}
int main(int argc,char** argv)try{
    if(argc==2){validateAll(argv[1]);return 0;}
    need(argc==4);auto d=make_unique<Input>();setup(*d,argv[1]);
    unsigned bank=stoi(argv[2]);need(bank<2);
    ifstream f(argv[3],ios::binary|ios::ate);need(bool(f));auto bytes=f.tellg();
    need(bytes>0&&bytes%8==0);vector<Word> tokens(size_t(bytes)/8);f.seekg(0);
    need(bool(f.read((char*)tokens.data(),bytes)));
    using Clock=chrono::steady_clock;auto now=[](){return Clock::now();};
    auto sec=[](auto a,auto b){return chrono::duration<double>(b-a).count();};
    auto start=now();OrbitIndex index(*d);BankOrbit table(*d,bank,index);auto ready=now();
    // Construct a positive control for each of 32 different rows/core actions.
    // This tests the filter directly even when a short token prefix has no hits.
    unsigned controls=0;
    for(unsigned r=0;r<4096;r+=128){
        unsigned g=(r*137+19)%11520;Prepared p{};
        for(int j=0;j<12;j++){
            int site=d->post[bank][d->core[g][otherSite(j)]];
            p.value[site-24]=d->bodies[bank][r][otherSite(j)-24];
        }
        need(preparedMatch(*d,p,bank,r,g));
        need(table.label(*d,p,bank,index)==table.row[r]);controls++;
    }
    vector<double> baseline,filtered,direct;Result ref,got,joined;
    for(int i=0;i<3;i++){
        auto a=now();
        if(i%2==0){ref=run(*d,tokens,bank,nullptr,nullptr);auto b=now();
            got=run(*d,tokens,bank,&index,&table);auto c=now();
            baseline.push_back(sec(a,b));filtered.push_back(sec(b,c));
        }else{got=run(*d,tokens,bank,&index,&table);auto b=now();
            ref=run(*d,tokens,bank,nullptr,nullptr);auto c=now();
            filtered.push_back(sec(a,b));baseline.push_back(sec(b,c));}
        need(ref.hits==got.hits);
        auto t=now();joined=run(*d,tokens,bank,&index,&table,true);auto u=now();
        direct.push_back(sec(t,u));need(ref.hits==joined.hits);
    }
    cout<<"{\"tokens\":"<<tokens.size()<<",\"bank\":"<<bank
        <<",\"index_seconds\":"<<sec(start,ready)<<",\"patterns\":"<<index.patterns
        <<",\"orbits\":"<<index.orbits<<",\"controls\":"<<controls
        <<",\"candidate_rows\":"<<ref.candidates<<",\"passed_rows\":"<<got.passed
        <<",\"baseline_core_tests\":"<<ref.coreTests<<",\"filtered_core_tests\":"<<got.coreTests
        <<",\"identical_hits\":"<<ref.hits.size()<<",\"baseline_seconds\":[";
    for(int i=0;i<3;i++)cout<<(i?",":"")<<baseline[i];
    cout<<"],\"filtered_seconds\":[";
    for(int i=0;i<3;i++)cout<<(i?",":"")<<filtered[i];
    cout<<"],\"direct_seconds\":[";
    for(int i=0;i<3;i++)cout<<(i?",":"")<<direct[i];
    cout<<"],\"direct_core_tests\":"<<joined.coreTests<<"}\n";
}catch(const exception& e){cerr<<e.what()<<"\n";return 1;}
