// Give a single normal 14-turn entry several shorter alternatives in
// the same block. Intersect the exceptions in the original coordinates.
#define FAMILY_OFFSETS_LIBRARY
#include "family_wave_offsets.cpp"
#define FAMILY_FOLD_EXTERNAL_DUAL
#define FAMILY_FOLD_LIBRARY
#include "family_wave_fold.cpp"
namespace land {
using namespace wheel;
struct Choice{
    U h,next,shorter;
    B length,skip,n;
    Row<32> eq{};
    bool pass(L v)const{
        for(U k=0;k<n;k+=2)if(((v>>eq[k])^(v>>eq[k+1]))&3)return false;
        return true;
    }
};
vector<Choice> choices(1);
vector<U> headOf(1<<21);
struct Small{
    array<U,32> list{};
    U n=0;
    void intersect(const Small& b){
        U i=0,j=0,out=0;
        while(i<n&&j<b.n){
            if(list[i]==b.list[j]){list[out++]=list[i++];j++;}
            else if(list[i]<b.list[j])i++;else j++;
        }
        n=out;
    }
};
vector<Small> exceptions(H);
U number(const string& s){
    U w=1;
    if(s!="-")for(char c:s){
        U k=string("0123456789abcdef").find(c);require(k<16);w=16*w+k;
    }
    return w;
}
Site perm(U w){
    Site s=id;for(B m:decode(w))s=applyMove(s,a.moves[m]);return s;
}
void compileBook(const string& file,const string& universal){
    ofstream stream(universal);
    U single=0,free=0;
    vector<B> done(H);
    ifstream in(file);require(bool(in));
    string p,q;U h;
    while(in>>p){
        require(bool(in>>q>>h)&&h<H&&p.size()<=6&&p.back()=='0');
        U w=number(p),v=number(q);
        auto a0=perm(w),b0=perm(v);
        auto rel=applyMove(inv(a0),applyMove(b0,applyMove(core[h/T],offset[h%T])));
        require(equal(rel.begin(),rel.begin()+36,id.begin()));
        Choice r{};r.h=h;r.shorter=v;r.length=p.size();
        r.skip=p.size()-decode(v).size();require(r.skip>0&&r.skip<=6);
        for(U j=36;j<60;j++){
            U x=j;
            do{x=rel[x];}while(x>j);
            if(x==j)continue;
            require(r.n+2<=r.eq.size());
            auto coord=[](U site){
                auto k=find(multi::ix,multi::ix+12,site);
                if(k!=multi::ix+12)return U(2*(k-multi::ix));
                return U(24+2*(find(bx,bx+12,site)-bx));
            };
            r.eq[r.n++]=coord(j);r.eq[r.n++]=coord(x);
        }
        if(!done[h]){
            auto& a=exceptions[h];
            for(U z:far){
                U x=fast(invCore[h/T],z/T)*T+diff[z%T][h%T];
                if(cost[x]>9)a.list[a.n++]=x;
            }
            sort(a.list.begin(),a.list.begin()+a.n);done[h]=1;
        }
        if(r.skip>=2||!exceptions[h].n){
            single++;free+=!r.n;
            if(!r.n){
                auto shift=original(h).substr(1);
                stream<<p<<" "<<q<<" "<<(shift.empty()?"-":hexPath(shift))<<"\n";
            }
        }
        r.next=headOf[w>>4];headOf[w>>4]=choices.size();choices.push_back(r);
    }
    stream.close();require(bool(stream)&&in.eof()&&choices.size()==993340);
    cout<<"rules "<<choices.size()-1<<" sufficient "<<single<<" free "<<free<<" prepared "<<now()<<endl;
}
struct Item{L value,token;};
struct RecordStats{
    L checked=0,passing=0,short12=0,short13=0,together=0,unconditional=0,normal=0,remain=0,normalChecked=0;
    L complete=0,digest=0;
};
bool normal(L t){
    U last=0;
    for(U k=0;k<13;k++){
        U m=t&7;t>>=4;
        if(m==last||(m>last&&((m==7&&last==0)||(m==6&&last==1)||(m==3&&last==2)||(m==5&&last==4))))return false;
        last=m;
    }
    return true;
}
void verify(L token,U j){
    auto& r=choices[j];string p=pathTo(token)+char(0);
    string sub=p.substr(0,p.size()-r.length)+decode(r.shorter);
    string alt=sub+original(r.h).substr(1);
    require(sub.size()+r.skip==14);
    auto replay=[&](string s){
        reverse(s.begin(),s.end());for(auto& m:s)m^=8;
        U g=frame(token,13);
        auto p=native.start(a,g,s);
        require(projection.project(stickers.start(b,g,s))==p);return p;
    };
    require(replay(p)==replay(alt));
}
bool attempt(Item item,RecordStats& s,vector<U>& hits){
    L t=item.token;require((t>>60)==13);s.checked++;
    bool norm=normal(t);s.normalChecked+=norm;
    Small remaining{};hits.clear();
    Record p{order(item.value)};
    L post=(L(p.w())<<24)|permute(p.u(),p.c(),0);
    U k=256+(t&255);
    bool freeOnly=true;
    for(U n=3;n<=6;n++){
        for(U j=headOf[k];j;j=choices[j].next){
            auto& r=choices[j];
            if(!r.pass(post))continue;
            if(hits.empty())s.passing++;
            if(r.skip>1||!exceptions[r.h].n){
                hits.clear();freeOnly=true;remaining.n=0;
                if(r.skip>1)s.short12++;else s.short13++;
            }else if(hits.empty())remaining=exceptions[r.h];
            else remaining.intersect(exceptions[r.h]);
            hits.push_back(j);freeOnly&=!r.n;
            if(!remaining.n){
                s.together+=hits.size()>1;s.unconditional+=freeOnly;s.normal+=norm;
                for(U x:hits)verify(t,x);
                return true;
            }
        }
        if(n<6)k=(1u<<(4*n))+(t&((1u<<(4*n))-1));
    }
    return false;
}
void test(const string& path,const string& out){
    double begin=now();
    Site edge;auto data=read(path,2,0,edge,true);
    double loaded=now();
    ifstream f(path,ios::binary);ofstream dest(out);
    vector<Item> v(data.size());
    for(U j=0;j<v.size();j++){
        L token;load(f,token);v[j]={data[j],token};
    }
    sort(v.begin(),v.end(),[](auto x,auto y){return tie(x.value,x.token)<tie(y.value,y.token);});
    double sorted=now();
    RecordStats s;fold::Stats base;fold::Query query;
    vector<fold::Entry> rows;vector<U> hits;
    for(U i=0;i<v.size();){
        U end=i;
        rows.clear();
        do{
            U c=(v[end].value>>2)&16383,flags=0;
            do{
                auto t=v[end++].token;
                flags|=fold::plans[0][max(10u,U(t>>60))-10][t&255][2];
            }while(end<v.size()&&(v[end].value>>2)==((v[i].value>>16)<<14|c));
            rows.push_back({c,flags<<10});
        }while(end<v.size()&&(v[end].value>>16)==v[i].value>>16);
        base.blocks++;
        U gaps=query.misses(0,rows.data(),rows.size(),2,base);
        base.gaps+=gaps;
        if(gaps)for(U j=i;j<end;j++){
            L t=v[j].token;
            if((t>>60)!=13||fold::plans[0][3][t&255][2]!=fold::NINE)continue;
            if(attempt(v[j],s,hits)){
                s.complete++;s.remain+=gaps;
                s.digest^=fold::mix(v[j].value>>16);
                dest<<t;
                for(U index:hits){
                    auto& r=choices[index];
                    string q=pathTo(t).substr(0,14-r.length)+decode(r.shorter);
                    auto shift=original(r.h).substr(1);
                    dest<<" "<<hexPath(q)<<" "<<(shift.empty()?"-":hexPath(shift));
                }
                dest<<"\n";
                break;
            }
        }
        i=end;
    }
    dest.close();require(bool(dest));
    cout<<"blocks "<<base.blocks<<" old "<<base.direct+base.extra<<" gaps "<<base.gaps
        <<" checked "<<s.checked<<" passing "<<s.passing<<" normal_checked "<<s.normalChecked
        <<" via12 "<<s.short12<<" via13 "<<s.short13<<" joint "<<s.together<<" free "<<s.unconditional
        <<" normal "<<s.normal<<" new "<<s.complete<<" repaired "<<s.remain<<" digest "<<s.digest<<endl;
    cout<<"replay "<<loaded-begin<<" sort "<<sorted-loaded<<" probe "<<now()-sorted<<" elapsed "<<now()-begin<<endl;
}
}
int main(int argc,char** argv)try{
    using namespace land;require(argc==5||argc==7);
    setup(argv[1],argv[2]);init();prepare();initSide();initTr();slice::compile();fold::setupFold();
    compileBook(argv[3],string(argv[4])+".universal");
    if(argc==7)for(U i=0;i<2;i++)test(argv[i+5],string(argv[4])+to_string(i));
}catch(const exception& e){cerr<<e.what()<<endl;return 1;}
