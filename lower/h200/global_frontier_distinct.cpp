// How many of the length <= 11 normal prefixes at a selected middle
// are distinct? Split at the sixth turn and compare full normalized
// positions. Use the first edge to choose a pure frame, never an
// additional spatial rotation of a fixed intermediate partition.
#define FRONTIER_ADAPTIVE_LIBRARY
#include "global_frontier_adaptive.cpp"
struct Distinct : Census {
    struct Half {State state;U next;B last;B length;};
    vector<U> head=vector<U>(range,nil);
    vector<Half> halves;
    bool allow[17][17]{};
    U frame[12];
    bool alternate=false;
    B split=6;
    vector<State> products;
    void start(){
        groups();fill_n(frame,12,nil);
        for(int a=0;a<12;a++)for(auto g:pure)if(col[g][24+a]==24){
            check(frame[a]==nil,"unique first edge");frame[a]=g;
        }
        for(auto g:frame)check(g!=nil,"missing first edge");
        for(int i=0;i<17;i++)for(int j=0;j<17;j++){
            bool commute=true;
            for(int k=0;k<60;k++)commute&=moves[i][moves[j][k]]==moves[j][moves[i][k]];
            allow[i][j]=i==16||j==16||(i%8!=j%8&&(i%8<j%8||!commute));
        }
        if(alternate)split=5;
        halves.reserve(alternate?500000:6400000);
        build(solved,query(solved).second,0,16);
        cerr<<"halves "<<halves.size()<<" "<<seconds()<<endl;
    }
    void build(const State& x,U q,B d,B last){
        U i=halves.size();
        halves.push_back({x,head[q],last,d});head[q]=i;
        if(d==split)return;
        for(B m=0;m<16;m++)if(allow[last][m]){
            State y;
            for(int j=0;j<60;j++)y[j]=x[moves[m][j]];
            build(y,sh[m][0]->apply(q),d+1,m);
        }
    }
    void backward(const State& pull,U q,B d,B first){
        for(U i=head[q];i!=nil;){
            const auto& h=halves[i];i=h.next;
            if((d&&h.length!=split)||!allow[h.last][first])continue;
            U g=frame[h.state[pull[alternate?35:24]]-24];
            State y;
            for(int j=0;j<60;j++)y[j]=col[g][h.state[pull[j]]];
            check(y[alternate?35:24]==24,"frame");
            products.push_back(y);
        }
        if(d==11-split)return;
        for(B m=0;m<16;m++)if(allow[m][first]){
            State t;
            for(int j=0;j<60;j++)t[j]=moves[m][pull[j]];
            backward(t,sh[m^8][0]->apply(q),d+1,m);
        }
    }
    void scan(){
        start();
        State id;iota(id.begin(),id.end(),0);
        U p,w,n,t,k=0;
        while(cin>>p>>w>>n>>t){
            check(p<range&&w&&w<=48,"middle record");
            k++;
            if(alternate&&k!=1&&k!=64&&k!=65&&k!=128&&k!=192&&k!=256)continue;
            products.clear();products.reserve(n);backward(id,p,0,16);
            check(products.size()==n,"independent normal path count");
            sort(products.begin(),products.end());
            products.erase(unique(products.begin(),products.end()),products.end());
            for(size_t j=0;j<products.size();j+=1024){
                State& s=products[j];
                for(int i=36;i<60;i++)for(int r=36;r<i;r++)
                    check((block(p,i)==block(p,r))==(s[i]==s[r]),"wrong partition");
            }
            cout<<p<<" "<<products.size()<<"\n";
            if(k%32==0){cout.flush();cerr<<"distinct "<<k<<" "<<seconds()<<endl;}
        }
        check(k==256&&cin.eof(),"selection length");
    }
};
int main(int argc,char** argv)try{
    check(argc==1||(argc==2&&string(argv[1])=="--check"),"expected --check");
    init();Distinct d;d.alternate=argc==2;d.scan();
}catch(const exception& e){cerr<<e.what()<<endl;return 1;}
