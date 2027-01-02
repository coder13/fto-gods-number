// CPU reference for source-grouped scanning. The legacy scanner is the oracle.
#define main legacy_scanner_entry
#include "scan_replay.cu"
#undef main
#include <map>
#include <sstream>
#include <string>
using namespace std;

struct Job {
    int pair, bank;
    shared_ptr<Input> input;
    string output;
    vector<HitRow> hits;
};
struct Source {
    string path;
    vector<Job> jobs;
};
struct Values {
    const Replay& replay;
    Slot slot;
    Byte value[60];
    bool ok=true;
    Values(const Replay& r,Word token):replay(r),slot(decodeToken(r,token)){
        fill(begin(value),end(value),Byte(255));ok=slot.valid;
    }
    inline UInt at(int site){
        if(value[site]==255){
            // Each chunk permutation is checked once at setup. Its inverse
            // composition is then valid for every site of every token.
            UInt x=site;
            for(int k=0;k<5;k++)x=replay.fwd[slot.key[k]][x];
            value[site]=replay.goals[slot.frame][x];
        }
        return value[site];
    }
};
int main(int argc,char** argv)try{
    need(argc==2);
    ifstream manifest(argv[1]);need(bool(manifest));
    map<string,shared_ptr<Input>> inputs;
    map<int,Source> sources;
    int id,pair,bank;string tokens,input,output;
    while(manifest>>id>>tokens>>pair>>bank>>input>>output){
        need(bank==0||bank==1);
        auto& d=inputs[input];
        if(!d){d=make_shared<Input>();setup(*d,input.c_str());}
        auto& src=sources[id];
        if(src.path.empty())src.path=tokens;
        need(src.path==tokens);
        src.jobs.push_back(Job{pair,bank,d,output,{}});
    }
    need(manifest.eof()&&!sources.empty());
    const Input& reference=*inputs.begin()->second;
    for(auto& [path,d]:inputs){
        need(equal(begin(reference.moves),end(reference.moves),begin(d->moves)));
        need(equal(begin(reference.frames),end(reference.frames),begin(d->frames)));
        need(equal(begin(reference.core),end(reference.core),begin(d->core)));
    }
    for(int k=0;k<4369;k++)for(int j=0;j<60;j++){
        int x=reference.replay.fwd[k][j];
        need(x<60&&reference.replay.rev[k][x]==j);
    }
    Word tokensRead=0,jobTokens=0,cornerTests=0;
    auto started=chrono::steady_clock::now();
    for(auto& [id,src]:sources){
        need(!src.jobs.empty());
        const Input& first=*src.jobs.front().input;
        int firstBank=src.jobs.front().bank;
        for(auto& job:src.jobs)
            need(equal(first.expected[firstBank],first.expected[firstBank]+12,job.input->expected[job.bank]));
        ifstream f(src.path,ios::binary|ios::ate);need(bool(f));
        auto size=f.tellg();need(size>0&&size%8==0);f.seekg(0);
        Word token;
        while(f.read((char*)&token,8)){
            Values v(first.replay,token);
            for(int i=0;i<12;i++)need(v.at(24+i)==first.expected[firstBank][i]);
            for(auto& job:src.jobs){
                const Input& d=*job.input;int b=job.bank;
                Word code=0;
                for(int i=0;i<12;i++)code=8*code+v.at(d.post[b][targetSite(i)])-36;
                need(v.ok);
                int row=locate(d,b,code);
                if(row<0)continue;
                for(int r=row;r<4096&&d.keys[b][r].code==code;r++){
                    UInt k=d.keys[b][r].row;
                    for(UInt core=0;core<11520;core++){
                        bool good=true;
                        for(int z=0;z<12;z++){
                            int site=d.post[b][d.core[core][otherSite(z)]];
                            if(v.at(site)!=d.bodies[b][k][otherSite(z)-24]){good=false;break;}
                        }
                        if(good)job.hits.push_back({token,k,core});
                    }
                    cornerTests+=11520;
                }
            }
            need(v.ok);tokensRead++;jobTokens+=src.jobs.size();
        }
        need(f.eof());
        for(auto& job:src.jobs){
            sort(job.hits.begin(),job.hits.end());
            ofstream out(job.output);need(bool(out));
            for(auto h:job.hits)out<<job.bank<<" "<<h[0]<<" "<<h[1]<<" "<<h[2]<<"\n";
            need(bool(out));
        }
    }
    fprintf(stderr,"sources %zu tokens %llu job_tokens %llu corner_tests %llu scan_s %.6f\n",
        sources.size(),(unsigned long long)tokensRead,(unsigned long long)jobTokens,
        (unsigned long long)cornerTests,chrono::duration<double>(chrono::steady_clock::now()-started).count());
}catch(const exception& e){fprintf(stderr,"%s\n",e.what());return 1;}
