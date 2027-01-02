// Input consecutive native 36-byte body records on stdin. Output one byte
// per record, the exact projected distance or 255 if outside the index.
#define GLOBAL_TEMPLATE_LIBRARY
#include "global_template.cpp"
struct Directory{
    vector<U> values,offsets;
    void load(ifstream& f){
        offsets.reserve(N+1);
        for(int i=0;i<int(N);i++){
            U n;read(f,n);
            check(n<=P*P && n+values.size()<UINT32_MAX,"bucket");
            auto start=values.size();offsets.push_back(start);
            values.resize(start+n);
            if(n){
                f.read((char*)(values.data()+start),4*n);
                check(bool(f)&&values.back()<P*P,"bad entry");
                for(size_t j=start+1;j<values.size();j++)check(values[j-1]<values[j],"not a set");
            }
        }
        offsets.push_back(values.size());
    }
    bool contains(U i,U v)const{
        return binary_search(values.begin()+offsets[i],values.begin()+offsets[i+1],v);
    }
};
int main(int argc,char** argv)try{
    check(argc==2,"indexed depth");int d=stoi(argv[1]);
    check(d>=1 && d<=9,"query depth");
    threads=1;
    ifstream f("model",ios::binary);
    read(f,solved);read(f,D);read(f,moves);read(f,corners);
    for(U g=0;g<G;g++){read(f,pos[g]);read(f,col[g]);}
    for(U i=0;i<N;i++){read(f,edges[i]);read(f,orderH[i]);}
    read(f,control);check(f.peek()==EOF,"model tail");
    prepare();buildGraph();
    vector<Directory> dir(d);
    ifstream in("templates",ios::binary);
    for(auto& x:dir)x.load(in);
    auto root=query(solved);
    auto begin=seconds();
    size_t n=0;
    State x=solved;
    while(cin.read((char*)x.data()+24,36)){
        Edge e;copy_n(x.begin()+24,12,e.begin());
        sort(e.begin(),e.end());
        for(int j=0;j<12;j++)check(e[j]==24+j,"edge input");
        auto q=query(x);
        int result=q==root?0:255;
        for(int i=1;i<=d;i++)if(dir[i-1].contains(q.first,q.second)){
            check(result==255,"multiple depths");result=i;
        }
        cout.put(char(result));++n;
    }
    check(cin.eof() && !cin.gcount() && bool(cout),"stream");
    cerr<<"lookup "<<n<<" setup "<<begin<<" search "<<seconds()-begin<<endl;
}catch(const exception& e){cerr<<e.what()<<endl;return 1;}
