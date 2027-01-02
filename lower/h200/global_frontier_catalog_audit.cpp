// Independent bucket totals from the existing edge-first BFS. Its
// representatives quotient all 576 symmetries, so restore the mass of
// a position in one particular centre pattern before comparing.
#define FRONTIER_ADAPTIVE_LIBRARY
#include "global_frontier_adaptive.cpp"
struct Audit : Census {
    vector<U> current;
    U pairOf(L v){
        U q=0;
        for(int side=0;side<2;side++){
            Pattern p;
            for(U k=0;k<12;k++)p[k]=(v>>(2*(59-slots[side][k])))&3;
            q=q*P+rankPattern(p);
        }
        return q;
    }
    void add(U e,L v){
        U i=owner[pairOf(v)]>>6;
        U stab=1;
        for(auto g:ties[e])
            if(symCorner[g][v>>48]==(v>>48)&&centre[16][g](v)==(v&MASK))stab++;
        check(48%(weight[i]*stab)==0,"orbit factor");
        current[i]+=48/(weight[i]*stab);
    }
    void run(){
        groups();orbits(query(solved).second);buildMoves();
        current.assign(rep.size(),0);
        Layer prev(N),front(N);
        front[edgeOf(solved)].push_back(pack(solved));
        for(int d=0;d<=9;d++){
            L orbits=0,mass=0;
            for(U e=0;e<N;e++)for(auto v:front[e]){add(e,v);orbits++;}
            for(U i=0;i<rep.size();i++)mass+=L(weight[i])*current[i];
            cout<<d<<" "<<orbits<<" "<<mass<<endl;
            cerr<<d<<" "<<seconds()<<endl;
            if(d==8){
                ifstream f("catalog8",ios::binary);
                f.seekg(8*rep.size());
                U a,b;read(f,a);
                for(U n:current){read(f,b);check(b-a==n,"eight count");a=b;}
            }
            if(d==9){
                ifstream f("catalog-rank",ios::binary);
                for(U i=0;i<rep.size();i++){
                    U row[8];read(f,row);
                    check(row[0]==rep[i]&&row[1]==weight[i]&&row[6]==current[i],"nine count");
                }
                check(f.peek()==EOF,"extra ranks");break;
            }
            Layer next(N);advance(front,prev,&next);
            prev.swap(front);front.swap(next);
        }
        cerr<<"both checks passed "<<rep.size()<<endl;
    }
};
int main()try{init();Audit a;a.run();}catch(const exception& e){cerr<<e.what()<<endl;return 1;}
