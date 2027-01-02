// Produce the symmetric part of the double-centre subset by solving
// e(p(i)) = c^{-1}(e(i)) on cycles, rather than scanning all even edges.
#define GLOBAL_CHECKER_DOUBLE_LIBRARY
#include "global_checker_double.cpp"

namespace both {
map<L,U> symmetric;
void enumerate(U y,const Act& r){
    auto b=inv(r.c);
    if(edge(b)==edge(id)&&edge(r.p)==edge(id))return;
    auto assign=[&](auto&& self,E e,U used)->void{
        U i=0;
        while(i<12&&e[i])i++;
        if(i==12){
            if(odd(e))return;
            auto [k,w]=canonical(y,e);
            ck(w<48,"nontrivial stabilizer");
            auto result=symmetric.emplace(k,48/w);
            ck(result.first->second==48/w,"inconsistent order");
            return;
        }
        for(U j=24;j<36;j++)if(!(used&(1U<<(j-24)))){
            U a=i,t=j,mask=used;
            E row=e;
            while(!row[a]&&!(mask&(1U<<(t-24)))){
                row[a]=t;mask|=1U<<(t-24);
                a=r.p[24+a]-24;t=b[t];
            }
            if(a==i&&t==j)self(self,row,mask);
        }
    };
    assign(assign,E{},0);
}
void inventory(const char* path,const char* output,int minimum){
    setup();probes::prepare();prepare();actions();
    for(U y=0;y<order;y++)if(orb[y].min==y)
        for(auto& r:orb[y].maps)enumerate(y,r);
    ifstream stream(path,ios::binary);
    ck(bool(stream),"missing index");
    L previous=0,record,n=0,digest=0;
    set<L> found;
    while(stream.read((char*)&record,8)){
        L key=record>>2;
        ck((!n||key>previous)&&(record&3)&&key>>48<order,"corrupt index");
        if(symmetric.count(key))found.insert(key);
        previous=key;n++;digest=digest*1000003+record;
    }
    ck(stream.eof()&&stream.gcount()==0,"truncated index");
    cout<<"source "<<n<<" "<<digest<<endl;
    L total[49]{},book[49]{},covered[49]{},shared[49]{},left[49]{},written=0;
    ofstream out(output);
    for(auto [key,h]:symmetric){
        total[h]++;
        bool a=known.count(key),b=found.count(key);
        book[h]+=a;covered[h]+=b;shared[h]+=a&&b;
        if(!a&&!b){
            left[h]++;
            if(h<U(minimum))continue;
            U y=key>>48;P state=Y[y];
            for(int j=0;j<12;j++)state[j+24]=24+((key>>(44-4*j))&15);
            auto [v,w]=canonical(y,edge(state));ck(v==key&&h*w==48,"export");
            out<<h<<"\t";
            for(auto i:state)out<<"0123456789abcdef"[i>>4]<<"0123456789abcdef"[i&15];
            out<<"\n";written++;
        }
    }
    out.close();ck(bool(out),"candidate output");
    for(int i=2;i<=48;i++)if(total[i])cout<<"candidates "<<i<<" "<<total[i]<<" "<<book[i]<<" "
        <<covered[i]<<" "<<shared[i]<<" "<<left[i]<<endl;
    cout<<"written "<<minimum<<" "<<written<<endl;
}
}
int main(int argc,char**argv)try{
    ck(argc==4&&stoi(argv[3])>=2,"index.tsv.bin output.tsv minimum_stabilizer");
    both::inventory(argv[1],argv[2],stoi(argv[3]));
}catch(const exception& e){cerr<<e.what()<<endl;return 1;}
