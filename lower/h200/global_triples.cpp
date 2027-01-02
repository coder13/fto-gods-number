// For a fixed edge row, exactly which triples of slots can take a
// given centre colour within the budget? This is an existential table.
// Intersect the eight necessary tests without assuming a common solution.
#define GLOBAL_CONDITION_LIBRARY
#include "global_condition.cpp"
using Triple=array<B,3>;
using Table=array<B,440>;
vector<Triple> triples;
struct Transfer{array<B,220> pull;array<B,16> relabel;int offset;};
vector<array<Transfer,2>> transfers;
void prepare(){
    map<Triple,int> index;
    for(B a=0;a<12;a++)for(B b=a+1;b<12;b++)for(B c=b+1;c<12;c++){
        Triple t={a,b,c};index[t]=triples.size();triples.push_back(t);
    }
    ck(triples.size()==220,"triples");
    transfers.resize(tags.size());
    for(int j=0;j<16*576;j++)for(int s=0;s<2;s++){
        auto& t=tags[j];auto& z=transfers[j][s];
        int side=t[s*48]/48;
        z.offset=220*side;
        for(int i=0;i<48;i++){
            int v=t[s*48+i];
            ck(v/48==side && v%4==t[s*48+i%4]%4 && v/4==t[s*48+i/4*4]/4,"product action");
        }
        for(int i=0;i<220;i++){
            Triple a=triples[i];
            for(auto& x:a)x=(t[48*s+4*x]/4)%12;
            sort(a.begin(),a.end());z.pull[i]=index.at(a);
        }
        for(int mask=0;mask<16;mask++){
            B bits=0;
            for(int k=0;k<4;k++)if(mask&(1<<(t[s*48+k]%4)))bits|=1<<k;
            z.relabel[mask]=bits;
        }
    }
}
int main(int argc,char** argv)try{
    ck(argc==3,"edges directory");
    setup(argv[1]);prepare();
    vector<Table> in(N),out(N);
    vector<B> active(N),next(N);
    active[0]=1;
    for(int s=0;s<2;s++)for(int j=0;j<220;j++){
        auto a=triples[j];
        if(a[0]/3==a[2]/3){
            ck(root[site[s*12+a[0]]]==color[s*4+a[0]/3],"root");
            in[0][s*220+j]=1<<(a[0]/3);
        }
    }
    for(int d=1;d<=11;d++){
        U reached=0,saturated=0,entries=0;
        for(int i=0;i<N;i++){
            Table& row=out[i];row=in[i];
            if(active[i]!=2)for(int m=0;m<16;m++){
                auto u=arcs[i][m];
                if(!active[u.to])continue;
                if(active[u.to]==2){row.fill(15);break;}
                for(int s=0;s<2;s++){
                    auto& z=transfers[u.tag][s];
                    const B* src=in[u.to].data()+z.offset;
                    B* dst=row.data()+220*s;
                    for(int j=0;j<220;j++)dst[j]|=z.relabel[src[z.pull[j]]];
                }
            }
            int n=0;
            for(auto x:row)n+=__builtin_popcount(x);
            ck(!n||n>=8,"incomplete edge");
            next[i]=!n?0:(n==1760?2:1);
            if(n)reached+=mass[i];
            if(next[i]==2)saturated+=mass[i];
            entries+=U(n)*mass[i];
        }
        cout<<d<<" "<<reached<<" "<<saturated<<" "<<entries<<endl;
        if(d==3 || d>=7){
            ofstream f(string(argv[2])+"/t"+to_string(d),ios::binary);
            f.write((char*)out.data(),N*sizeof(Table));f.close();ck(bool(f),"write");
        }
        in.swap(out);active.swap(next);
        if(saturated==239500800)break;
    }
}catch(const exception& e){cerr<<e.what()<<endl;return 1;}
