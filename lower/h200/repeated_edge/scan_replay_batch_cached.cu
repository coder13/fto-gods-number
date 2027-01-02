// Batch scanner. Jobs sharing a token file are processed one chunk at a time.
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
    constexpr UInt chunk=1<<18, window=1<<20;vector<Word> tokens(window);
#ifdef __CUDACC__
    Dev<Input> gpu(1);Dev<Word> tok(window);Dev<Candidate> cand(1<<20);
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
                *base=*d;initialized=true;
#ifdef __CUDACC__
                ck(cudaMemcpy(gpu.p,base.get(),sizeof(Input),cudaMemcpyHostToDevice));h2d+=sizeof(Input);
#endif
            }
        }
        while(f){
            f.read((char*)tokens.data(),window*8);UInt total=f.gcount()/8;if(!total)break;
#ifdef __CUDACC__
            ck(cudaMemcpy(tok.p,tokens.data(),total*8,cudaMemcpyHostToDevice));h2d+=Word(total)*8;
#endif
            for(size_t j=0;j<group.second.size();j++){
                size_t index=group.second[j];*d=*prepared[j];
                Job& job=jobs[index];UInt bank=job.bank;
#ifdef __CUDACC__
                // post, expected, bodies and keys vary; the replay tables do not.
                size_t offset=offsetof(Input,post),end=offsetof(Input,replay);
                ck(cudaMemcpy((char*)gpu.p+offset,(char*)d.get()+offset,end-offset,cudaMemcpyHostToDevice));h2d+=end-offset;
#endif
                for(UInt off=0;off<total;off+=chunk){
                    UInt n=min(chunk,total-off);
#ifdef __CUDACC__
                ck(cudaMemset(nc.p,0,4));ck(cudaMemset(nh.p,0,4));ck(cudaMemset(fail.p,0,4));
                ck(cudaEventRecord(beginEvent));
                findRows<<<(n+255)/256,256>>>(gpu.p,tok.p+off,n,bank,cand.p,nc.p,fail.p);
                ck(cudaGetLastError());UInt rows,bad;
                ck(cudaMemcpy(&rows,nc.p,4,cudaMemcpyDeviceToHost));
                ck(cudaMemcpy(&bad,fail.p,4,cudaMemcpyDeviceToHost));need(!bad&&rows<=(1u<<20));
                Word blocks=(Word(rows)*11520+255)/256;
                if(rows){need(blocks<2147483647ULL);findCorners<<<UInt(blocks),256>>>(gpu.p,cand.p,rows,bank,out.p,chunk,nh.p,fail.p);ck(cudaGetLastError());}
                UInt count;ck(cudaMemcpy(&count,nh.p,4,cudaMemcpyDeviceToHost));
                ck(cudaMemcpy(&bad,fail.p,4,cudaMemcpyDeviceToHost));
                ck(cudaEventRecord(endEvent));ck(cudaEventSynchronize(endEvent));float ms;
                ck(cudaEventElapsedTime(&ms,beginEvent,endEvent));gpuMs+=ms;
                need(!bad&&count<=chunk);size_t old=job.hits.size();job.hits.resize(old+count);
                if(count)ck(cudaMemcpy(job.hits.data()+old,out.p,count*sizeof(HitRow),cudaMemcpyDeviceToHost));
                d2h+=16+Word(count)*sizeof(HitRow);
#else
                for(UInt i=0;i<n;i++){
                    Slot s;bool ok;Word code=tokenCode(*d,tokens[off+i],bank,s,ok);need(ok);
                    int row=locate(*d,bank,code);if(row<0)continue;
                    Byte values[24];
                    for(int j=0;j<24;j++)values[j]=valueAt(d->replay,s,d->post[bank][36+j],ok);
                    for(int r=row;r<4096&&d->keys[bank][r].code==code;r++)
                        for(UInt c=0;c<11520;c++)if(cachedMatch(*d,values,bank,d->keys[bank][r].row,c))
                            job.hits.push_back({tokens[off+i],d->keys[bank][r].row,c});
                    need(ok);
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
