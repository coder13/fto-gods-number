// Included inside sample23 after left() and record(). Every exact centre
// intersection determines a unique corner translation. Save at most one
// witness per orbit of the common body stabilizer, across all eight lifts.
S backCorner[G][C],representative[8][C];
B home[8][8];
atomic<bool> claimed[C]{};
atomic<U> collected{0};

void initCollect(){
    check(variants.size()==8 && targets.size()==1,"need one lifted body");
    ifstream in("collect",ios::binary);
    read(in,representative);
    check(in.peek()==EOF,"trailing orbit data");
    for(auto& row:representative)for(S i:row)check(i<C,"bad representative");
    for(U g=0;g<G;g++)for(S i=0;i<C;i++)backCorner[g][symCorner[g][i]]=i;
    for(auto& row:home)fill(begin(row),end(row),255);
    for(U j=0;j<24;j++){
        B& v=home[solved[j]][solved[(j/4)*4+(j+1)%4]];
        check(v==255,"ambiguous corner");v=j;
    }
}

struct Collector {
    struct Hit{U index,f;S ct;L x;array<Link,3> path;};
    unordered_multimap<L,Hit> pending;
    void offer(U index,const Task& t,L key,S k,L x,const array<Link,3>& path){
        const Corner& a=corners[key>>48];
        const Corner& b=corners[backCorner[t.g][k]];
        Corner v{};
        for(U i=0;i<24;i+=4)for(U j=0;j<4;j++){
            B slot=home[a[i+j]][a[i+(j+1)%4]];
            check(slot<24,"unknown corner");v[slot]=b[i+j];
        }
        S ct=as_const(cornerId).at(cornerCode(v));
        check(corners[ct]==v,"pose inversion");
        if(claimed[representative[index][ct]].exchange(true))return;
        pending.emplace(key,Hit{index,t.f,ct,x,path});
    }
    void flush(const Layer& front,Task task,const vector<Layer>& history,ofstream& out){
        if(pending.empty())return;
        // Recover every selected left lineage with just one pass per bucket.
        left(front,task,0,[&](L v,L u,auto lineage){
            auto range=pending.equal_range(v);
            if(range.first==range.second)return false;
            lock_guard<mutex> guard(protect);
            for(auto it=range.first;it!=range.second;++it){
                const Hit& h=it->second;
                out<<h.ct<<" "<<h.index<<"\n";
                record(out,history,task.e,u,lineage);
                record(out,history,h.f,h.x,h.path);
                check(out.good(),"route save");
                ++collected;
            }
            pending.erase(range.first,range.second);
            return pending.empty();
        });
        check(pending.empty(),"missing matching paths");
    }
};
