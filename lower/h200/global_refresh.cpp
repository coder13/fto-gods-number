// Accumulate earlier coverage plus new complete ledgers, positive splices
// and shorter paths from cancellations in the middle of archived solutions.
#define FTO_RING_LIBRARY
#include "global_ring.cpp"

static string shorten(const string& s){
    if(s=="-")return s;
    vector<int> a;
    for(char c:s){
        check((c>='0'&&c<='9')||(c>='a'&&c<='f'),"bad move");
        int m=c>='a'?10+c-'a':c-'0';
        // In a reduced prefix a maximal commuting suffix contains at most
        // two faces. The opposite face may stay in place while we combine.
        int i=int(a.size())-1;
        while(i>=0&&a[i]%8!=m%8&&commutes[m][a[i]])--i;
        if(i<0||a[i]%8!=m%8)a.push_back(m);
        else if(a[i]==m)a[i]^=8;
        else a.erase(a.begin()+i);
    }
    string out;
    for(int m:a)out+="0123456789abcdef"[m];
    return out.empty()?"-":out;
}
static void emit(ostream& out,const Body& b,U i,const string& w){
    auto hex=[&](B x){out<<"0123456789abcdef"[x>>4]<<"0123456789abcdef"[x&15];};
    for(B x:corners[i])hex(x);
    for(B x:b)hex(x);
    out<<'\t'<<w<<'\n';
}
static void families(const string& file,int count,bool extra,ostream& out){
    ifstream in(file);
    string tag,text,w;
    L saved=0,shorter=0;
    for(int k=0;k<count;k++){
        check(bool(in>>tag>>text)&&tag=="FTO1","family input");
        Body b=readhex<36>(text);
        auto here=plan(b);
        Plan next[16];
        for(B m=0;m<16;m++)next[m]=plan(moved(b,m));
        for(U i=0;i<N;i++){
            check(bool(in>>w),"incomplete family");
            auto v=shorten(w);
            if(v!=w){
                shorter++;saved+=w.size()-(v=="-"?0:v.size());
                replay(b,i,v,here,next);
                emit(out,b,i,v);
            }
            if(extra){
                replay(b,i,w,here,next);
                emit(out,b,i,w);
            }
        }
        if(extra)for(auto& x:*here.dest)x&=~4u;
    }
    check(!(in>>tag),"trailing family");
    cout<<"shortened "<<file<<" "<<shorter<<" "<<saved<<endl;
}
static void addSingles(const string& file,ostream& out,bool all){
    ifstream in(file);
    check(bool(in),"absent bank");
    string t,w;
    L added=0,shorter=0;
    while(in>>t){
        if(t=="END")continue;
        check(bool(in>>w),"missing solution");
        auto x=readhex<60>(t);Body b;Corner c;
        copy_n(x.begin(),24,c.begin());copy_n(x.begin()+24,36,b.begin());
        U i=position.at(c);
        auto v=shorten(w);
        if(v!=w||all){
            added++;shorter+=v!=w;
            replay(b,i,v,plan(b),nullptr);emit(out,b,i,v);
        }
    }
    cout<<"individual "<<file<<" "<<added<<" "<<shorter<<endl;
}
static void refresh(bool rootsOnly){
    model();rev.reserve(18000000);
    full();closeAll();
    ifstream in("individual.tsv");
    singles(in);singles(in);string end;check(!(in>>end),"trailing bank");
    ofstream branch("branch.tsv"),extra("extra.tsv");
    families("complete.txt",1448,false,branch);
    families("new.txt",20,true,branch);
    addSingles("individual.tsv",extra,false);
    addSingles("splice.tsv",extra,true);
    branch.close();extra.close();check(bool(branch)&&bool(extra),"copy supplements");
    closeAll();
    report("within_21",16);
    ofstream roots("roots21.txt");
    for(auto& [b,r]:bank)if(all_of(r.flags.begin(),r.flags.end(),[](B v){return v&16;})){
        for(B x:b)roots<<"0123456789abcdef"[x>>4]<<"0123456789abcdef"[x&15];
        roots<<'\n';
    }
    roots.close();check(bool(roots),"root output");
    if(rootsOnly)return;
    propagate(16,3);report("within_22",2);
    propagate(2,1);report("forward");
}
#ifndef FTO_REFRESH_LIBRARY
int main(int argc,char** argv){
    check(argc==1||(argc==2&&string(argv[1])=="roots"),"optional roots");
    refresh(argc==2);
    if(argc==2)return 0;
    mergeInverse();
    cerr<<"replayed "<<replayed<<endl;
}
#endif
