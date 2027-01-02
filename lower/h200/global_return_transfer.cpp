// Estimate residual work after carrying a parent ledger one turn.
// A missing entry can have an unrecorded solution of any length.
#define FTO_TRACE_ONLY
#include "global_inverse.cpp"
#include <set>
#include <ctime>
struct Input{Body b;vector<string> w;unsigned shortRows;};
static Input readRoot(istream& in){
    string tag,s;
    check(bool(in>>tag>>s)&&tag=="FTO1","root");
    Input a{readhex<36>(s),vector<string>(N),0};
    for(auto& w:a.w){
        check(bool(in>>w),"row");
        if(w=="-")w.clear();
        a.shortRows+=w.size()<=19;
        for(char& c:w){
            auto i=string("0123456789abcdef").find(c);
            check(i<16,"bad move");c=char(i);
        }
    }
    return a;
}
static string label(const Body& b){
    string s;
    for(auto v:b){s+="0123456789abcdef"[v>>4];s+="0123456789abcdef"[v&15];}
    return s;
}
static unsigned after(const string& w,int m){
    unsigned n=w.size();
    if(n&&w[0]%8==m%8)return n-(w[0]==m);
    if(n>1&&commutes[m][int(w[0])]&&w[1]%8==m%8)return n-(w[1]==m);
    return n+1;
}
static set<Body> known;
static void test(string name,const Input& parent){
    auto root=canon(parent.b).first;
    auto h=stabilizer(root);
    map<Body,Mask> children;
    set<Body> fresh;
    unsigned routes=0;
    for(int m=0;m<16;m++){
        auto [b,g]=canon(moved(parent.b,m));
        auto& a=children[b];
        for(U i=0;i<N;i++){
            unsigned cost=after(parent.w[i],m);
            a[act[g][turns[m][i]]]|=(cost<=20?3:cost==21?2:0);
        }
    }
    for(auto& [b,a]:children){
        auto hs=stabilizer(b);
        closeMask(a,hs);
        set<Body> ball{b};
        vector<Body> q{b};
        unsigned left=!known.count(b);
        size_t begin=0;
        for(int r=1;r<=3;r++){
            auto end=q.size();
            for(size_t j=begin;j<end;j++)for(int m=0;m<16;m++){
                auto k=canon(moved(q[j],m)).first;
                if(ball.insert(k).second){q.push_back(k);left+=!known.count(k);}
            }
            begin=end;
            if(r==1)continue;
            if(r==3){
                routes+=left;
                for(auto& x:ball)if(!known.count(x))fresh.insert(x);
            }
            B bit=r==3?1:2;
            unsigned gaps=0,missing=0;
            for(U i=0;i<N;i++)if(!(a[i]&bit)){
                missing++;
                gaps+=none_of(hs.begin(),hs.end(),[i](U g){return act[g][i]<i;});
            }
            cout<<name<<'\t'<<h.size()<<'\t'<<hs.size()<<'\t'<<23-r<<'\t'<<missing
                <<'\t'<<gaps<<'\t'<<ball.size()<<'\t'<<left<<'\t'<<label(root)<<'\t'<<label(b)<<'\n';
        }
    }
    cerr<<name<<" distinct new if all child gaps close "<<fresh.size()
        <<" overlap "<<routes-fresh.size()<<endl;
}
int main(){
    model();
    ifstream prior("completed.tsv"),in("complete.txt");
    string line;
    while(getline(prior,line))known.insert(readhex<36>(line.substr(0,72)));
    check(known.size()==2541,"snapshot");
    map<size_t,Input> best;
    for(int k=0;k<1448;k++){
        Input a=readRoot(in);
        auto h=stabilizer(canon(a.b).first).size();
        if(h==48||!a.shortRows)continue;
        if(!best.count(h)||best[h].shortRows<a.shortRows)best[h]=std::move(a);
    }
    cout<<"sample\tparent_h\tchild_h\tbudget\tmissing_rows\tchecks\tball\toutstanding\tparent\tchild\n";
    for(auto file:{"returns.txt","neighbor.txt","anchor.txt"}){
        ifstream f(file);test(file,readRoot(f));
    }
    for(auto& [h,a]:best)test("best"+to_string(h),a);
    cerr<<"cpu seconds "<<double(clock())/CLOCKS_PER_SEC<<endl;
}
