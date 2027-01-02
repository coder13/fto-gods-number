// Experimental validated replay tables and exact centre-orbit filtering.
// The original scanner supplies the matching primitives and CUDA kernels.
#define main original_scan_main
#include "scan_replay_cached.cu"
#undef main
#include <map>
#include <sstream>

struct Job {
    string input, tokens, output;
    int bank;
    vector<HitRow> hits;
};

// Read the varying banks while reusing the deterministic replay tables.
// Reject a different immutable header rather than silently sharing it.
void setupShared(Input& d,const Input& base,const char* path){
    d=base;
    ifstream f(path,ios::binary);need(bool(f));
    readone(f,d.moves);readone(f,d.frames);readone(f,d.core);
    need(!memcmp(base.moves,d.moves,sizeof(d.moves))&&
         !memcmp(base.frames,d.frames,sizeof(d.frames))&&
         !memcmp(base.core,d.core,sizeof(d.core)));
    for(int j=0;j<2;j++){
        Byte face;P tr;array<Byte,12> edge;
        readone(f,face);readone(f,tr);readone(f,edge);readone(f,d.bodies[j]);
        need(face<16);copy(edge.begin(),edge.end(),d.expected[j]);d.post[j]=mul(d.moves[face],tr);
        for(UInt k=0;k<4096;k++)d.keys[j][k]={codebody(d.bodies[j][k]),k};
        sort(d.keys[j],d.keys[j]+4096,[](Key a,Key b){return a.code<b.code;});
    }
    need(f.peek()==EOF);
}

// A source token is reconstructed once for all jobs in its source group.
// The immutable replay table is shared across the group.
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
// The host verifies each forward/reverse table once. Their composition is
// identity on all 60 sites, so repeated inverse walks cannot fail.
LOCAL UInt fastValueAt(const Replay& r,const Slot& s,UInt j){
    UInt x=j;
    #pragma unroll
    for(int k=0;k<5;k++)x=r.fwd[s.key[k]][x];
    return r.goals[s.frame][x];
}
LOCAL Prepared prepareFast(const Replay& r,Word token,bool& ok){
    Slot s=decodeToken(r,token);ok=s.valid;Prepared p{};
    for(int j=0;j<36;j++)p.value[j]=fastValueAt(r,s,24+j);
    return p;
}
void validateReplay(const Replay& r){
    for(int k=0;k<4369;k++)for(int j=0;j<60;j++){
        unsigned x=r.fwd[k][j];need(x<60&&r.rev[k][x]==j);
    }
    for(int f=0;f<12;f++)for(int j=0;j<60;j++)need(r.goals[f][j]<60);
}
// Check the edge and the first centre key before reconstructing the remaining
// centres. A rejected token is marked with an impossible edge value.
LOCAL Prepared prepareSelective(const Input& d,Word token,UInt bank,bool& ok){
    Slot s=decodeToken(d.replay,token);ok=s.valid;Prepared p{};
    for(int j=0;j<12;j++)ok &= fastValueAt(d.replay,s,24+j)==d.expected[bank][j];
    Word code=0;
    for(int j=0;j<12;j++)code=8*code+fastValueAt(d.replay,s,d.post[bank][targetSite(j)])-36;
    if(!ok||locate(d,bank,code)<0){p.value[0]=255;return p;}
    for(int j=0;j<36;j++)p.value[j]=fastValueAt(d.replay,s,24+j);
    return p;
}
LOCAL bool preparedMatch(const Input& d,const Prepared& p,UInt bank,UInt row,UInt core){
    for(int j=0;j<12;j++){
        int site=d.post[bank][d.core[core][otherSite(j)]];
        if(p.value[site-24]!=d.bodies[bank][row][otherSite(j)-24])return false;
    }
    return true;
}
#include "center_orbit_index.hpp"
#include <cstdlib>
struct OrbitBankDevice { int palette[256]; uint16_t row[4096]; };
#ifdef __CUDACC__
struct PooledCandidate { UInt index,row; };
__global__ void prepareTokens(const Input* d,const Word* tokens,UInt n,Prepared* out,UInt* fail){
    UInt i=blockIdx.x*blockDim.x+threadIdx.x;if(i>=n)return;
    bool ok;out[i]=prepareFast(d->replay,tokens[i],ok);
    if(!ok)atomicExch(fail,1u);
}
__global__ void prepareTokensSelective(const Input* d,const Word* tokens,UInt n,
        UInt bank,Prepared* out,UInt* fail){
    UInt i=blockIdx.x*blockDim.x+threadIdx.x;if(i>=n)return;
    bool ok;out[i]=prepareSelective(*d,tokens[i],bank,ok);
    if(!ok)atomicExch(fail,1u);
}
__global__ void findPreparedRows(const Input* d,const Prepared* values,UInt offset,UInt n,
        UInt bank,const uint16_t* labels,const OrbitBankDevice* orbit,
        PooledCandidate* candidates,UInt* count,UInt* fail){
    UInt i=blockIdx.x*blockDim.x+threadIdx.x;if(i>=n)return;
    if(values[offset+i].value[0]==255)return;
    bool ok=true;Word code=preparedCode(*d,values[offset+i],bank,ok);
    if(!ok){atomicExch(fail,1u);return;}
    int row=locate(*d,bank,code);
    if(row<0)return;
    unsigned centre=0;
    for(int j=0;j<12;j++){
        int c=orbit->palette[values[offset+i].value[d->post[bank][otherSite(j)]-24]];
        if(c<0)return;
        centre=(centre<<2)|c;
    }
    uint16_t label=labels[centre];
    if(!label)return;
    for(int r=row;r<4096&&d->keys[bank][r].code==code;r++){
        if(orbit->row[d->keys[bank][r].row]!=label)continue;
        UInt k=atomicAdd(count,1u);
        if(k<(1u<<20))candidates[k]={offset+i,d->keys[bank][r].row};
        else atomicExch(fail,1u);
    }
}
__global__ void findPreparedCorners(const Input* d,const Prepared* values,const Word* tokens,
        const PooledCandidate* candidates,UInt n,UInt bank,HitRow* out,UInt cap,
        UInt* count,UInt* fail){
    UInt k=blockIdx.x/45,core=(blockIdx.x%45)*256+threadIdx.x;
    if(k>=n)return;
    __shared__ Prepared p;
    auto c=candidates[k];
    if(threadIdx.x<36)p.value[threadIdx.x]=values[c.index].value[threadIdx.x];
    __syncthreads();
    if(preparedMatch(*d,p,bank,c.row,core)){
        UInt j=atomicAdd(count,1u);
        if(j<cap)out[j]={tokens[c.index],c.row,core};else atomicExch(fail,1u);
    }
}
#endif

int main(int argc,char**argv)try{
    need(argc==2); // TSV: input.bin, bank, tokens.bin, output.txt
    ifstream manifest(argv[1]);need(bool(manifest));
    vector<Job> jobs;map<string,vector<size_t>> groups;string line;
    while(getline(manifest,line)){
        if(line.empty())continue;
        istringstream s(line);Job j;string bank,extra;
        need(bool(getline(s,j.input,'\t'))&&bool(getline(s,bank,'\t'))&&
             bool(getline(s,j.tokens,'\t'))&&bool(getline(s,j.output,'\t')));
        need(!getline(s,extra,'\t'));j.bank=stoi(bank);need(j.bank==0||j.bank==1);
        groups[j.tokens].push_back(jobs.size());jobs.push_back(std::move(j));
    }
    need(!jobs.empty());
    auto d=make_unique<Input>();auto base=make_unique<Input>();bool initialized=false;
    unique_ptr<OrbitIndex> orbitIndex;
    constexpr UInt chunk=1<<18, window=1<<20;vector<Word> tokens(window);
#ifndef __CUDACC__
    vector<Prepared> values(window);
#endif
#ifdef __CUDACC__
    Dev<uint16_t> orbitLabels(OrbitIndex::size);Dev<OrbitBankDevice> orbitBank(1);
    Dev<Input> gpu(1);Dev<Word> tok(window);Dev<PooledCandidate> cand(1<<20);Dev<Prepared> values(window);
    Dev<HitRow> out(chunk);Dev<UInt> nc(1),nh(1),fail(1);
    cudaEvent_t beginEvent,endEvent;ck(cudaEventCreate(&beginEvent));ck(cudaEventCreate(&endEvent));
    double gpuMs=0;Word h2d=0,d2h=0;
#endif
    for(auto& group:groups){
        ifstream f(group.first,ios::binary|ios::ate);need(bool(f));auto size=f.tellg();
        need(size>0&&size%8==0);f.seekg(0);
        // Keep at most 32 prepared inputs per source group.
        need(group.second.size()<=32);
        vector<unique_ptr<Input>> prepared;
        // Validate immutable tables before sharing a device context.
        for(size_t index:group.second){
            auto entry=make_unique<Input>();
            if(initialized)setupShared(*entry,*base,jobs[index].input.c_str());
            else setup(*entry,jobs[index].input.c_str());
            *d=*entry;prepared.push_back(std::move(entry));
            if(!initialized){
                for(UInt c=0;c<11520;c++)for(int j=36;j<60;j++)need(d->core[c][j]>=36&&d->core[c][j]<60);
                for(int b=0;b<2;b++)for(int j=36;j<60;j++)need(d->post[b][j]>=24);
                validateReplay(d->replay);
                *base=*d;initialized=true;
                orbitIndex=make_unique<OrbitIndex>(*base);
#ifdef __CUDACC__
                ck(cudaMemcpy(gpu.p,base.get(),sizeof(Input),cudaMemcpyHostToDevice));h2d+=sizeof(Input);
                ck(cudaMemcpy(orbitLabels.p,orbitIndex->labels.data(),OrbitIndex::size*sizeof(uint16_t),cudaMemcpyHostToDevice));
                h2d+=OrbitIndex::size*sizeof(uint16_t);
#endif
            }
        }
        vector<unique_ptr<BankOrbit>> orbitTables;
        for(size_t index:group.second)
            orbitTables.push_back(make_unique<BankOrbit>(*prepared[orbitTables.size()],jobs[index].bank,*orbitIndex));
        bool selective=group.second.size()==1 && getenv("FTO_ORBIT_SELECTIVE")!=nullptr;
        UInt selectiveBank=jobs[group.second[0]].bank;
#ifdef __CUDACC__
        if(selective){
            // The selective prepass reads the one job's key and post tables.
            const Input& entry=*prepared[0];
            size_t offset=offsetof(Input,post),end=offsetof(Input,replay);
            ck(cudaMemcpy((char*)gpu.p+offset,(const char*)&entry+offset,end-offset,cudaMemcpyHostToDevice));
            h2d+=end-offset;
        }
#endif
        while(f){
            f.read((char*)tokens.data(),window*8);UInt total=f.gcount()/8;if(!total)break;
#ifdef __CUDACC__
            ck(cudaMemcpy(tok.p,tokens.data(),total*8,cudaMemcpyHostToDevice));h2d+=Word(total)*8;
            ck(cudaMemset(fail.p,0,4));
            if(selective)prepareTokensSelective<<<(total+255)/256,256>>>(gpu.p,tok.p,total,selectiveBank,values.p,fail.p);
            else prepareTokens<<<(total+255)/256,256>>>(gpu.p,tok.p,total,values.p,fail.p);
            ck(cudaGetLastError());UInt prepBad;ck(cudaMemcpy(&prepBad,fail.p,4,cudaMemcpyDeviceToHost));need(!prepBad);
#else
            for(UInt i=0;i<total;i++){
                bool ok;
                if(selective)values[i]=prepareSelective(*prepared[0],tokens[i],selectiveBank,ok);
                else values[i]=prepareFast(base->replay,tokens[i],ok);
                need(ok);
            }
#endif
            for(size_t j=0;j<group.second.size();j++){
                size_t index=group.second[j];*d=*prepared[j];
                Job& job=jobs[index];UInt bank=job.bank;
#ifdef __CUDACC__
                // post, expected, bodies and keys vary; the replay tables do not.
                OrbitBankDevice ob;
                copy(orbitTables[j]->palette,orbitTables[j]->palette+256,ob.palette);
                copy(orbitTables[j]->row,orbitTables[j]->row+4096,ob.row);
                ck(cudaMemcpy(orbitBank.p,&ob,sizeof(ob),cudaMemcpyHostToDevice));h2d+=sizeof(ob);
                size_t offset=offsetof(Input,post),end=offsetof(Input,replay);
                ck(cudaMemcpy((char*)gpu.p+offset,(char*)d.get()+offset,end-offset,cudaMemcpyHostToDevice));h2d+=end-offset;
#endif
                for(UInt off=0;off<total;off+=chunk){
                    UInt n=min(chunk,total-off);
#ifdef __CUDACC__
                ck(cudaMemset(nc.p,0,4));ck(cudaMemset(nh.p,0,4));ck(cudaMemset(fail.p,0,4));
                ck(cudaEventRecord(beginEvent));
                findPreparedRows<<<(n+255)/256,256>>>(gpu.p,values.p,off,n,bank,orbitLabels.p,orbitBank.p,cand.p,nc.p,fail.p);
                ck(cudaGetLastError());UInt rows,bad;
                ck(cudaMemcpy(&rows,nc.p,4,cudaMemcpyDeviceToHost));
                ck(cudaMemcpy(&bad,fail.p,4,cudaMemcpyDeviceToHost));need(!bad&&rows<=(1u<<20));
                Word blocks=(Word(rows)*11520+255)/256;
                if(rows){need(blocks<2147483647ULL);findPreparedCorners<<<UInt(blocks),256>>>(gpu.p,values.p,tok.p,cand.p,rows,bank,out.p,chunk,nh.p,fail.p);ck(cudaGetLastError());}
                UInt count;ck(cudaMemcpy(&count,nh.p,4,cudaMemcpyDeviceToHost));
                ck(cudaMemcpy(&bad,fail.p,4,cudaMemcpyDeviceToHost));
                ck(cudaEventRecord(endEvent));ck(cudaEventSynchronize(endEvent));float ms;
                ck(cudaEventElapsedTime(&ms,beginEvent,endEvent));gpuMs+=ms;
                need(!bad&&count<=chunk);size_t old=job.hits.size();job.hits.resize(old+count);
                if(count)ck(cudaMemcpy(job.hits.data()+old,out.p,count*sizeof(HitRow),cudaMemcpyDeviceToHost));
                d2h+=16+Word(count)*sizeof(HitRow);
#else
                for(UInt i=0;i<n;i++){
                    if(values[off+i].value[0]==255)continue;
                    bool ok=true;Word code=preparedCode(*d,values[off+i],bank,ok);need(ok);
                    int row=locate(*d,bank,code);if(row<0)continue;
                    uint16_t label=orbitTables[j]->label(*d,values[off+i],bank,*orbitIndex);
                    if(!label)continue;
                    for(int r=row;r<4096&&d->keys[bank][r].code==code;r++)
                        if(orbitTables[j]->row[d->keys[bank][r].row]==label)
                        for(UInt c=0;c<11520;c++)if(preparedMatch(*d,values[off+i],bank,d->keys[bank][r].row,c))
                            job.hits.push_back({tokens[off+i],d->keys[bank][r].row,c});
                }
#endif
                }
            }
        }
    }
    for(auto& j:jobs){
        sort(j.hits.begin(),j.hits.end());ofstream out(j.output);need(bool(out));
        for(auto h:j.hits)out<<j.bank<<" "<<h[0]<<" "<<h[1]<<" "<<h[2]<<"\n";
        need(bool(out));
    }
#ifdef __CUDACC__
    fprintf(stderr,"device_scan_ms %.3f h2d_bytes %llu d2h_bytes %llu\n",gpuMs,h2d,d2h);
    ck(cudaEventDestroy(beginEvent));ck(cudaEventDestroy(endEvent));
#endif
}catch(const exception& e){fprintf(stderr,"%s\n",e.what());return 1;}
