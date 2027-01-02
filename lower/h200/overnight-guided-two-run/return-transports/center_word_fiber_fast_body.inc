    // Normalize one row at a time. The side-0 normalization for a move is
    // fixed throughout that row, which keeps its lookup tables in cache.
    struct Norm {
        U a,u,ui;
        array<U,G> swapped;
    };
    vector<array<Norm,32>> norm(reps.size());
    vector<vector<U>> bt(32,vector<U>(N));
    vector<U> bc(N);
    for(U b=0;b<N;b++){
        bc[b]=canon[swap01[b]];
        for(U m=0;m<32;m++)bt[m][b]=mb[b][m];
    }
    for(U ai=0;ai<reps.size();ai++)for(U m=0;m<32;m++){
        auto& t=norm[ai][m];t.a=ra[ai][m];t.u=canon[t.a];t.ui=repidx[t.u];
        for(U g=0;g<G;g++)t.swapped[g]=p1[g][swap10[t.a]];
    }
    vector<vector<U>>().swap(p0);
    vector<array<U,32>>().swap(ma);vector<array<U,32>>().swap(mb);
    auto neighbor=[&](const Norm&t,U bn)->U{
        U v=bc[bn],best=UINT32_MAX,oi=UINT32_MAX;
        if(t.u<=v){
            const auto& gs=maps[t.a];oi=t.ui;best=p1[gs[0]][bn];
            for(size_t i=1;i<gs.size();i++)best=min(best,p1[gs[i]][bn]);
        }
        if(v<=t.u){
            const auto& gs=maps[swap01[bn]];oi=repidx[v];
            best=min(best,t.swapped[gs[0]]);
            for(size_t i=1;i<gs.size();i++)best=min(best,t.swapped[gs[i]]);
        }
        return dense(oi*N+best);
    };
    // Compare the optimized normalization to the original on deterministic
    // samples before using it for either distances or counts.
    for(U ai=0;ai<reps.size();ai+=13)for(U m=0;m<32;m++)for(U j=0;j<8;j++){
        U b=(U(123457)*ai+U(7919)*m+U(37937)*j)%N;
        if(neighbor(norm[ai][m],bt[m][b])!=dense(grid(ra[ai][m],bt[m][b])))
            throw runtime_error("fast normalization");
    }
    struct Cell{U b,id;};
    vector<Cell>active;active.reserve(N);
    auto collect=[&](U ai,const vector<B>&dist,U level,bool exact){
        active.clear();
        size_t start=size_t(ai)*(N/64);
        for(size_t w=start;w<start+N/64;w++){
            L bits=valid[w];U di=prefix[w];
            while(bits){
                U bit=__builtin_ctzll(bits),b=U((w-start)*64+bit);
                if(exact?dist[di]==level:dist[di]<=level)active.push_back({b,di});
                di++;bits&=bits-1;
            }
        }
    };
    auto visit=[&](U ai,U count,auto&& fn){
        for(U m=0;m<count;m++){
            const auto& t=norm[ai][m];const auto& bnext=bt[m];
            for(auto cell:active)fn(m,cell,neighbor(t,bnext[cell.b]));
        }
    };
    vector<B>dist(orbit_count,255);dist[goal]=0;
    U visited=1,radius=0;
    while(visited<orbit_count){
        U before=visited;
        for(U ai=0;ai<reps.size();ai++){
            collect(ai,dist,radius,true);
            if(active.empty())continue;
            visit(ai,16,[&](U,Cell,U j){
                if(dist[j]==255){dist[j]=radius+1;visited++;}
            });
        }
        if(visited==before)throw runtime_error("disconnected");
        radius++;
        cerr<<"{\"stage\":\"bfs_layer\",\"depth\":"<<radius<<",\"visited\":"<<visited
            <<",\"seconds\":"<<elapsed()<<"}\n";
    }
    if(radius!=12)throw runtime_error("center radius");
    cerr<<"{\"stage\":\"bfs\",\"radius\":"<<radius<<",\"seconds\":"<<elapsed()<<"}\n";
    array<Packed,4> hist={Packed(orbit_count),Packed(orbit_count),
                           Packed(orbit_count),Packed(orbit_count)};
    hist[0].set(goal,1);
    vector<L> cumulative(queries.size(),0);
    const int dcoef[5]={1,2,-3,-4,4};
    auto update_queries=[&](U slot){
        for(size_t i=0;i<queries.size();i++)cumulative[i]+=hist[slot].get(queries[i]);
    };
    update_queries(0);
    vector<int64_t>acc(N);
    for(U n=1;n<=DEPTH;n++){
        auto &h1=hist[(n+3)%4],&h2=hist[(n+2)%4],&h3=hist[(n+1)%4],
             &h4=hist[n%4];
        L maximum=0;U checked=0;
        for(U ai=0;ai<reps.size();ai++){
            collect(ai,dist,n,false);
            if(active.empty())continue;
            for(auto cell:active){
                U di=cell.id;
                acc[cell.b]=-2*int64_t(h1.get(di))-13*int64_t(h2.get(di))
                          -12*int64_t(h3.get(di))+12*int64_t(h4.get(di));
                if(n<=4&&di==goal)acc[cell.b]+=dcoef[n];
            }
            visit(ai,32,[&](U m,Cell cell,U j){
                if(m<16)acc[cell.b]+=int64_t(h1.get(j))+int64_t(h2.get(j));
                else acc[cell.b]-=int64_t(h2.get(j));
            });
            for(auto cell:active){
                int64_t v=acc[cell.b];
                if(v<0||L(v)>MASK48)throw runtime_error("count range");
                h4.set(cell.id,L(v));maximum=max(maximum,L(v));checked++;
            }
        }
        update_queries(n%4);
        cerr<<"{\"stage\":\"layer\",\"depth\":"<<n<<",\"active\":"<<checked
            <<",\"max_entry\":"<<maximum<<",\"seconds\":"<<elapsed()<<"}\n";
    }
