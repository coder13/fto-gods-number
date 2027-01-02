// Enumerate the edge-only quotient graph. Distance is to the solved frame orbit.
int main(int argc,char** argv) try {
    check(argc==2,"model");
    Model t{};
    std::ifstream f(argv[1],std::ios::binary);
    check(f.read((char*)&t,sizeof t)&&f.peek()==EOF,"model input");
    Index ix;
    ix.build(t);
    const U count=U(ix.orbit.size());
    auto orbit=[&](const B* x){return ix.edge[rankEdge(x)]>>10;};
    auto decode=[](U rank){
        std::array<B,12> x{},avail{};
        U digits[10];
        for(int i=9;i>=0;i--){digits[i]=rank%(12-i);rank/=12-i;}
        check(!rank,"rank bounds");
        std::iota(avail.begin(),avail.end(),0);
        U len=12;
        for(U i=0;i<10;i++){
            U d=digits[i];check(d<len,"digit");
            x[i]=avail[d];
            for(U j=d+1;j<len;j++)avail[j-1]=avail[j];
            --len;
        }
        x[10]=avail[0];x[11]=avail[1];
        U parity=0;
        for(U i=0;i<12;i++)for(U j=0;j<i;j++)parity^=x[j]>x[i];
        if(parity)std::swap(x[10],x[11]);
        return x;
    };
    auto move=[&](const std::array<B,12>& x,U m){
        std::array<B,12> y{};
        for(U j=0;j<12;j++){
            U p=t.move[m].a[j];check(p<12,"edge move");y[j]=x[p];
        }
        return y;
    };
    U start=orbit(t.frame[0].a);
    for(U j=0;j<12;j++)check(orbit(t.frame[j].a)==start,"frame orbit");
    check(G/ix.orbit[start].count==12,"solved orbit size");
    std::vector<int> dist(count,-1);
    std::vector<U> queue{start};
    dist[start]=0;
    std::vector<L> weighted,classes;
    for(size_t pos=0;pos<queue.size();pos++){
        U id=queue[pos],d=U(dist[id]);
        if(weighted.size()<=d){weighted.resize(d+1);classes.resize(d+1);}
        weighted[d]+=G/ix.orbit[id].count;
        classes[d]++;
        auto x=decode(ix.orbit[id].rep);
        check(rankEdge(x.data())==ix.orbit[id].rep && orbit(x.data())==id,"decode");
        for(U m=0;m<16;m++){
            auto y=move(x,m);
            auto z=move(y,m^8);
            check(z==x,"inverse move");
            U v=orbit(y.data());
            if(dist[v]<0){dist[v]=int(d+1);queue.push_back(v);}
            else check(dist[v]<=int(d+1),"BFS distance");
        }
    }
    L total=std::accumulate(weighted.begin(),weighted.end(),L(0));
    check(queue.size()==count && total==EDGES,"incomplete edge census");
    std::cout<<"{\"classes\":"<<count<<",\"weighted_total\":"<<total
             <<",\"diameter\":"<<weighted.size()-1<<",\"weighted\":[";
    for(size_t i=0;i<weighted.size();i++)std::cout<<(i?",":"")<<weighted[i];
    std::cout<<"],\"classes_by_distance\":[";
    for(size_t i=0;i<classes.size();i++)std::cout<<(i?",":"")<<classes[i];
    std::cout<<"],\"excluded\":{";
    for(U r=8;r<=11;r++){
        L n=0;for(size_t j=r+1;j<weighted.size();j++)n+=weighted[j];
        std::cout<<(r==8?"":",")<<"\""<<r<<"\":"<<n;
    }
    std::cout<<"}}\n";
    return 0;
} catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 1;}
