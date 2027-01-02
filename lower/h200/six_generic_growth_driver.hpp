int main(){
    threads=1;
    ifstream f("model",ios::binary);
    read(f,solved);read(f,D);read(f,moves);read(f,corners);
    for(int g=0;g<G;g++){read(f,pos[g]);read(f,col[g]);}
    for(U i=0;i<N;i++){read(f,edges[i]);read(f,orderH[i]);}
    read(f,control);read(f,rot);read(f,A);read(f,base);read(f,orient);
    buildMoves();buildGraph();setup();
    for(U i=0;i<2;i++)for(U v=0;v<48;v++){
        S g=orient[v];body[i][v]=mul(col[g],mul(base[i],pos[g]));
    }
    for(U g=0;g<G;g++){ic[g]=inv(col[g]);ip[g]=inv(pos[g]);}
    prepare();
    Front shell(N);
    build.resize(N);probeN.resize(N);
    labeled::expand(8,[&](U j,const vector<Lift>& v){shell[j]=v;build[j]=v.size();});
    prunedCounts(build,probeN);
    for(U band:{1,2,4}){
        Provisional state[2];
        L gain=0;double timing=0;U jobs=0;
        for(U i=0;i<N&&jobs<4;i++){
            if(orderH[i]!=1||probeN[i]<band*1300000||probeN[i]>band*1600000)continue;
            dest[i]=invertJob(i);
            L n=0;for(auto j:dest[i])n+=build[j.e];
            if(n<5000000||n>6600000)continue;
            U before=state[0].total+state[1].total;
            double start=seconds();
            Compact<true> r;r.fillIndex(shell,i);
            double split=seconds();
            r.searchAll(shell,i,state);
            double duration=seconds()-start;
            U fresh=state[0].total+state[1].total-before;
            cout<<" job "<<i<<" loads "<<n<<" right "<<probeN[i]<<" build_s "<<split-start<<" total_s "<<duration<<" fresh "<<fresh<<endl;
            gain+=fresh;timing+=duration;
            if(!jobs&&band==1){
                check(i==66,"reference job");
                ifstream ref("reference",ios::binary);
                for(auto& s:state){
                    vector<L> mask(s.mask.size());
                    ref.read((char*)mask.data(),mask.size()*8);
                    check(ref&&s.mask==mask,"slot mask mismatch");
                }
                cout<<"both control masks identical"<<endl;
            }
            jobs++;
        }
        check(jobs==4,"band");
        cout<<"band "<<band<<" new "<<gain<<" seconds "<<timing<<" per_s "<<gain/timing
            <<" qualified "<<state[0].matchesSeen+state[1].matchesSeen<<endl;
    }
    rusage usage{};check(!getrusage(RUSAGE_SELF,&usage),"usage");
    cout<<"peak "<<usage.ru_maxrss<<endl;
}
