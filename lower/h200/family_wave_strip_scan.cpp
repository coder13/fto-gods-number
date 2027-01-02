// Map every appended A turn to turn 0 by conjugation. A single
// compiled list of sufficient equality tests now serves all eight.
#define FAMILY_LAND_LIBRARY
#include "family_wave_fold_land.cpp"
namespace scan6 {
using namespace land;
constexpr U mask20=(1<<20)-1;
struct Sym{
    Map from,to;
    MapA row[2];
    U g;
    void init(U m){
        for(g=0;g<K;g++){
            from=renameMoves(pos[g]);
            if(from[m]!=0)continue;
            for(U j=0;j<16;j++)to[from[j]]=j;
            for(U k:faces)require(find(faces.begin(),faces.end(),from[k]%8)!=faces.end());
            auto ip=inv(pos[g]);
            for(U s=0;s<2;s++){
                auto v=s?bx:multi::ix;
                for(U j=0;j<12;j++){
                    U k=find(v,v+12,ip[v[j]])-v;require(k<12);row[s].site[j]=k;
                }
            }
            return;
        }
        require(false);
    }
    U canonical(U suffix)const{
        U code=0;
        for(int k=4;k>=0;k--){
            U m=from[(suffix>>(4*k))&15];
            U last=code&15;
            if(k<4&&(last&7)>(m&7)&&
                applyMove(a.moves[last],a.moves[m])==applyMove(a.moves[m],a.moves[last]))
                code=(code&~15u)*16+(m<<4)+last;
            else code=16*code+m;
        }
        return code;
    }
    string restore(string w)const{
        for(auto& x:w)x=to[x];
        return w;
    }
};
Sym sym[8];
struct Rule{U j,k;};
struct Run{U start,count;};
vector<Rule> rules;
vector<Run> spans(1<<20);
vector<array<U,8>> table(1<<20);
bool ok[16][16];
void readBook(const string& path){
    for(U i=0;i<8;i++)sym[i].init(fold::movesA[i]);
    for(U i=0;i<16;i++)for(U j=0;j<16;j++)ok[i][j]=(i%8!=j%8)&&
        (i%8<j%8||applyMove(a.moves[i],a.moves[j])!=applyMove(a.moves[j],a.moves[i]));
    ifstream in(path);U key,rows=0,n,area;
    while(in>>key){
        require(bool(in>>area>>n)&&key>mask20&&key<2u<<20&&n>0&&area>0);
        auto& s=spans[key&mask20];require(!s.count);
        s.start=rules.size();s.count=n;rows++;
        for(U i=0;i<n;i++){
            U num,j,k=0;
            require(bool(in>>num>>j)&&num>=1&&num<=2);
            if(num==2)require(bool(in>>k));
            require(j<choices.size()&&k<choices.size());
            rules.push_back({j,k});
        }
    }
    require(in.eof()&&rows==136878&&rules.size()==651237);
    U valid[8]{};
    for(U w=0;w<=mask20;w++){
        bool normal=true;
        for(U i=0;i<4;i++)normal&=ok[(w>>(4*i+4))&15][(w>>(4*i))&15];
        if(!normal)continue;
        for(U i=0;i<8;i++)if(fold::plans[i][3][w&255][2]==fold::NINE){
            U c=sym[i].canonical(w);
            U original=(1<<24)|(w<<4)|fold::movesA[i];
            require(perm(original)==perm(number(hexPath(sym[i].restore(decode(((1<<20)|c)<<4))))));
            table[w][i]=(1<<20)|c;valid[i]++;
        }
    }
    for(U n:valid)require(n==336960);
    cout<<"mapped "<<8*valid[0]<<" tests "<<rules.size()<<" prepared "<<now()<<endl;
}
struct Source{L value,token;U row;};
struct Answer{L token;U lane,j,k;};
struct Count{
    L checked=0,hit=0,joined=0,repaired=0,digest=0;
    vector<Answer> answers;
};
struct Scan{
    array<fold::Stats,8> base{};
    array<Count,8> stats{};
    fold::Query query;
    vector<L> packed;
    vector<fold::Entry> group;
    bool control;
    Rule test(U code,L post){
        if(control){
            U j0=0;
            Small rest{};
            for(U j=headOf[code];j;j=choices[j].next){
                auto& r=choices[j];if(!r.pass(post))continue;
                if(r.skip>1||!exceptions[r.h].n)return {j,0};
                if(!j0){j0=j;rest=exceptions[r.h];}
                else rest.intersect(exceptions[r.h]);
                if(!rest.n)return {j0,j};
            }
            return {};
        }
        auto s=spans[code&mask20];
        for(U i=s.start;i<s.start+s.count;i++){
            auto r=rules[i];
            if(choices[r.j].pass(post)&&(!r.k||choices[r.k].pass(post)))return r;
        }
        return {};
    }
    void scan(const Source* rows,U n){
        require(n<(1<<26));
        for(U i=0;i<8;i++){
            auto& stat=stats[i];
            U b=transform(rows[0].value>>40,fold::brow[i]);
            U high=transform(b,sym[i].row[1]);
            packed.clear();
            for(U j=0;j<n;j++){
                Record p{rows[j].value};auto& a=fold::forward[i][p.c()];
                packed.push_back((L(transform(p.u(),a))<<40)|(L(a.c)<<26)|j);
            }
            sort(packed.begin(),packed.end());
            for(U j=0;j<n;){
                U u=packed[j]>>40,first=j;
                group.clear();
                do{
                    U c=(packed[j]>>26)&16383,flags=0;
                    do{
                        L t=rows[packed[j++]&67108863].token;
                        flags|=fold::plans[i][max(10u,U(t>>60))-10][t&255][2];
                    }while(j<n&&(packed[j]>>26)==((L(u)<<14)|c));
                    group.push_back({c,flags<<10});
                }while(j<n&&packed[j]>>40==u);
                auto& stats0=base[i];stats0.blocks++;
                U gaps=query.misses(i,group.data(),group.size(),2,stats0);
                stats0.gaps+=gaps;
#ifdef WAVE_PANEL_ORACLE
                stats0.hash^=fold::mix((L(b)<<40)|(L(u)<<16)|gaps);
#endif
                if(!gaps)continue;
                for(U k=first;k<j;k++){
                    auto& a=rows[packed[k]&67108863];if(!a.row)continue;
                    U code=table[a.row][i];if(!code)continue;
                    stat.checked++;
                    if(!control&&!spans[code&mask20].count)continue;
                    U c=(packed[k]>>26)&16383;
                    L post=L(high)<<24|transform(permute(u,c,0),sym[i].row[0]);
                    auto hit=test(code,post);
                    if(!hit.j)continue;
                    stat.hit++;stat.joined+=hit.k!=0;stat.repaired+=gaps;
                    stat.digest^=fold::mix((L(b)<<24)|u);
                    if(!control)stat.answers.push_back({a.token,i,hit.j,hit.k});
                    break;
                }
            }
        }
    }
};
void emit(ostream& out,Answer x){
    auto& s=sym[x.lane];
    out<<x.lane<<" "<<x.token;
    auto initial=pathTo(x.token);
    auto p=initial+char(fold::movesA[x.lane]);
    U g=frame(x.token,13);
    auto checkPath=[&](string v){
        reverse(v.begin(),v.end());for(auto& m:v)m^=8;
        auto z=native.start(a,g,v);require(z==projection.project(stickers.start(b,g,v)));return z;
    };
    auto z=checkPath(p);
    for(U j:{x.j,x.k})if(j){
        auto& r=choices[j];require(r.length==6);
        auto q=initial.substr(0,8)+s.restore(decode(r.shorter));
        auto h=s.restore(original(r.h).substr(1));
        require(q.size()<14&&checkPath(q+h)==z);
        out<<" "<<hexPath(q)<<" "<<(h.empty()?"-":hexPath(h));
    }
    out<<"\n";
}
void search(const string& file,const string& output){
    double t=now();Site edge;
    auto data=read(file,2,-1,edge,true,1);
    double replay=now();
    vector<U> rank(1<<24),offsets(369601);U k=0;
    for(auto& x:data){
        x=order(x);U b=x>>40;
        if(!rank[b])rank[b]=++k;
        offsets[rank[b]]++;
    }
    partial_sum(offsets.begin(),offsets.end(),offsets.begin());
    vector<Source> entries(data.size());
    ifstream in(file,ios::binary);vector<L> input(65536);L normal=0;
    for(U j=0;j<data.size();j+=input.size()){
        U n=min<U>(input.size(),data.size()-j);
        require(bool(in.read((char*)input.data(),n*8)));
        for(U l=0;l<n;l++){
            L tok=input[l],x=data[j+l];bool valid=(tok>>60)==13;
            for(U f=0;f<12&&valid;f++)valid=ok[(tok>>(4*f+4))&15][(tok>>(4*f))&15];
            normal+=valid;
            entries[offsets[rank[x>>40]-1]++]={x,tok,valid?U(tok&mask20):0};
        }
    }
    cout<<"normal "<<normal<<" replay "<<replay-t<<" group "<<now()-replay<<endl;
    for(U pass=0;pass<2;pass++){
        double begin=now();
        Scan scan[2];atomic<U> cursor{0};thread th[2];
        bool ctrl=(output.back()=='0')==bool(pass);
#ifdef WAVE_PANEL_ORACLE
        if(ctrl)continue;
#endif
        for(U worker=0;worker<2;worker++)th[worker]=thread([&,worker]{
            scan[worker].control=ctrl;
            for(;;){
                U j=cursor.fetch_add(32);if(j>=k)break;
                for(U r=j;r<min(j+32,k);r++){
                    U start=r?offsets[r-1]:0;
                    scan[worker].scan(entries.data()+start,offsets[r]-start);
                }
            }
        });
        for(auto& w:th)w.join();
        double elapsed=now()-begin;
        ofstream out;if(!ctrl)out.open(output);
        for(U i=0;i<8;i++){
            auto& x=scan[0].stats[i];auto& y=scan[1].stats[i];
            auto& s=scan[0].base[i];s.merge(scan[1].base[i]);
#ifdef WAVE_PANEL_ORACLE
            cout<<"base "<<s.hash<<endl;
#endif
            cout<<"lane "<<i<<" control "<<ctrl<<" blocks "<<s.blocks<<" old "<<s.direct+s.extra<<" gaps "<<s.gaps
                <<" checked "<<x.checked+y.checked<<" new "<<x.hit+y.hit<<" joint "<<x.joined+y.joined
                <<" repaired "<<x.repaired+y.repaired<<" digest "<<(x.digest^y.digest)<<endl;
            if(!ctrl){
                auto& v=x.answers;v.insert(v.end(),y.answers.begin(),y.answers.end());
                sort(v.begin(),v.end(),[](auto a,auto b){return a.token<b.token;});
                for(auto hit:v)emit(out,hit);
            }
        }
        if(!ctrl){out.close();require(bool(out));}
        cout<<"control "<<ctrl<<" scan "<<elapsed<<" emit "<<now()-begin-elapsed<<endl;
    }
}
}
#ifndef FAMILY_STRIP_SCAN_LIBRARY
int main(int argc,char** argv)try{
    using namespace scan6;
    require(argc==8);setup(argv[1],argv[2]);init();prepare();initSide();initTr();slice::compile();fold::setupFold();
    compileBook(argv[3],string(argv[4])+".universal");readBook(argv[4]);
    for(U i=0;i<2;i++)search(argv[6+i],string(argv[5])+to_string(i));
}catch(const exception& e){cerr<<e.what()<<endl;return 1;}
#endif
