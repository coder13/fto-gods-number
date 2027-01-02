// Read the free-edge centre-return bank (frame byte, little-endian
// packed scramble with length in the high nibble). Reconstruct its
// distribution of distinct corner counts per named body at each cutoff.
#include "global_frontier.hpp"
using namespace frontier;
struct Row{L key;U size,weight,depth;};
// After reduction by pure relabelling there are 48 colour classes.
// Keep the edge free and record loads separately for each class.
struct Classes {
    using Split = vector<pair<U,U>>;
    map<U,Split> cache;
    vector<U> pure,spatial;
    map<U,vector<array<L,3>>> hist;
    Classes(){
        for(U g=0;g<G;g++){
            bool id=true,fix=true;
            for(U i=0;i<60;i++){
                id&=pos[g][i]==i;
                fix&=col[g][solved[pos[g][i]]]==solved[i];
            }
            if(id)pure.push_back(g);
            if(fix)spatial.push_back(g);
        }
        check(pure.size()==12&&spatial.size()==48,"class symmetry");
    }
    static U image(U p,U g){
        U q=0;
        for(U i=36;i<60;i+=3){
            U t=(pos[g][i]-36)/3;
            check(t<8&&t==(pos[g][i+1]-36u)/3&&t==(pos[g][i+2]-36u)/3,"home triples");
            q=8*q+col[g][36+((p>>(3*(7-t)))&7)]-36;
        }
        return q;
    }
    const Split& split(U p){
        auto [it,fresh]=cache.try_emplace(p);
        if(fresh){
            map<U,U> counts;
            for(U g:spatial){
                U x=image(p,g),best=x;
                for(U h:pure)best=min(best,image(x,h));
                counts[best]++;
            }
            for(auto [c,m]:counts){
                it->second.emplace_back(c,m);
                hist.try_emplace(c,C+1);
            }
        }
        return it->second;
    }
    void add(const Row& row,const U (&n)[3]){
        U stabilizer=48/row.weight;
        for(auto [c,m]:split(row.key&0xffffff)){
            // Among 48 spatial images each reduced body occurs once
            // per stabilizer element. Check divisibility per body.
            check(m%stabilizer==0,"nonintegral class weight");
            auto& v=hist.at(c);
            for(U k=0;k<3;k++)if(n[k])v[n[k]][k]+=m/stabilizer;
        }
    }
    void write(){
        check(hist.size()==48,"colour count");
        for(auto& [c,v]:hist)for(U n=1;n<=C;n++){
            if(v[n]==array<L,3>{})continue;
            for(int j=7;j>=0;j--)cout<<((c>>(3*j))&7);
            cout<<" "<<n;
            for(auto m:v[n])cout<<" "<<m;
            cout<<"\n";
        }
    }
};
void centreShells(){
    // No symmetry quotient here. Stop pushing the frontier once it
    // becomes cheaper to test the last unseen pairs from the other side.
    vector<B> dist(range,255);
    U key=query(solved).second;
    dist[key]=0;
    vector<U> current{key},next;
    cout<<"0 1\n";
    U left=range-1;
    for(U d=1;left;d++){
        check(d<=10,"unreached centre pair");
        next.clear();
        if(current.size()<left){
            for(U v:current)for(int m=0;m<16;m++){
                U z=sh[m][0]->apply(v);
                if(dist[z]==255){dist[z]=d;next.push_back(z);}
            }
        }else{
            for(U v=0;v<range;v++)if(dist[v]==255)for(int m=0;m<16;m++){
                if(dist[sh[m][0]->apply(v)]!=d-1)continue;
                dist[v]=d;next.push_back(v);break;
            }
        }
        cout<<d<<" "<<next.size()<<endl;
        left-=next.size();current.swap(next);
    }
}
int main(int argc,char** argv)try{
    init();
    if(argc==2 && string(argv[1])=="--shells"){centreShells();return 0;}
    bool colours=argc==2&&string(argv[1])=="--colours";
    check(argc==1||colours,"expected no arguments, --colours or --shells");
    Classes classes;
    ifstream nf("names",ios::binary),f("words",ios::binary);
    State root,turns[16],frames[12];read(nf,root);read(nf,turns);read(nf,frames);
    B normal[256];read(nf,normal);
    check(root==solved&&equal(turns,turns+16,moves)&&nf.peek()==EOF,"model agreement");
    for(auto& r:frames){
        bool valid=false;
        for(U g=0;g<G;g++){
            bool ok=true;
            for(int i=0;i<60;i++)ok&=col[g][solved[pos[g][i]]]==r[i];
            valid|=ok;
        }
        check(valid,"bank frame");
    }
    vector<Row> all;all.reserve(6600000);
    State prev{};
    for(int frame;(frame=f.get())!=EOF;){
        check(frame>=0&&frame<12,"bank frame id");
        L packed;read(f,packed);U d=packed>>60;
        packed&=(L(1)<<60)-1;
        State x=frames[frame];
        for(U j=0;j<d;j++){
            State y=x;auto& m=moves[packed&15];packed>>=4;
            for(U i=0;i<60;i++)x[i]=y[m[i]];
        }
        check(!packed&&prev<x,"scramble bits or ordering");prev=x;
        L palette=0;
        for(U i=36;i<60;i+=3){
            check(x[i]==x[i+1]&&x[i]==x[i+2],"regrouped centres");
            palette=(palette<<3)|(x[i]-36);
        }
        Edge row;copy_n(x.begin()+24,12,row.begin());
        U e=edgeId.at(edgeCode(row));
        check(row==edges[e],"canonical edge");
        U body=1,full=1;
        for(U g:ties[e]){
            int delta=0;
            for(int j=36;j<60&&!delta;j++)delta=int(col[g][x[pos[g][j]]])-x[j];
            check(delta>=0,"noncanonical centres");
            if(delta)continue;
            body++;
            for(int j=0;j<24&&!delta;j++)delta=int(col[g][x[pos[g][j]]])-x[j];
            check(delta>=0,"noncanonical corners");
            if(!delta)full++;
        }
        check(body%full==0&&48%body==0,"orbit");
        all.push_back({(L(e)<<24)|palette,body/full,48/body,d});
    }
    check(f.eof()&&all.size()==6566532,"bank length");
    sort(all.begin(),all.end(),[](Row a,Row b){return a.key<b.key;});
    // Within one oriented edge row, sort the 576 palette counts.
    // The edge stabilizer distributes each body orbit over h_edge/h_body
    // equally sized named slots per edge orientation.
    map<pair<U,U>,L> hist[3];
    vector<U> profile[3];
    auto flush=[&](U e){
        for(int k=0;k<3;k++){
            auto& v=profile[k];check(v.size()<=576,"palette count");
            sort(v.rbegin(),v.rend());
            for(U i=0;i<v.size();i++)hist[k][{i+1,v[i]}]+=48/orderH[e];
            v.clear();
        }
    };
    for(size_t i=0,j;i<all.size();i=j){
        U n[3]={};
        for(j=i;j<all.size()&&all[j].key==all[i].key;j++){
            check(all[j].weight==all[i].weight,"body weight");
            for(U k=0;k<3;k++)if(all[j].depth<=13+k)n[k]+=all[j].size;
        }
        U e=all[i].key>>24;
        U rows=all[i].weight*orderH[e];
        check(rows%48==0,"name weight");
        for(U k=0;k<3;k++)if(n[k]){
            check(n[k]<=C,"corner count");
            profile[k].insert(profile[k].end(),rows/48,n[k]);
        }
        if(colours)classes.add(all[i],n);
        if(j==all.size()||(all[j].key>>24)!=e)flush(e);
    }
    if(colours)classes.write();
    for(U k=0;k<3;k++){
        L total=0;
        for(auto [key,mass]:hist[k]){
            total+=mass*key.second;
            if(!colours)cout<<k+13<<" "<<key.first<<" "<<key.second<<" "<<mass<<"\n";
        }
        cerr<<k+13<<" "<<total<<" "<<seconds()<<endl;
    }
}catch(const exception& e){cerr<<e.what()<<endl;return 1;}
