// Included inside namespace reach. Each word records the 32 poses of
// one corner-piece arrangement. Compile the action from all 11,520 rows.
using Bits=uint32_t;
constexpr int groups=N/32;
using Plane=array<Bits,groups>;
struct Shuffle {
    Bits lookup[4][256];
    explicit Shuffle(const array<B,32>& dst){
        for(unsigned k=0;k<4;k++){
            lookup[k][0]=0;
            for(unsigned i=1;i<256;i++)
                lookup[k][i]=lookup[k][i&(i-1)]|(Bits(1)<<dst[8*k+__builtin_ctz(i)]);
        }
    }
    Bits operator()(Bits a)const{
        return lookup[0][a&255]|lookup[1][(a>>8)&255]|lookup[2][(a>>16)&255]|lookup[3][a>>24];
    }
};
struct WordOp {U row,shuffle;};
using Program=array<WordOp,groups>;
struct Packed {
    Indices code{},index{};
    vector<Shuffle> shuffles;
    map<array<B,32>,U> unique;
    map<unsigned,Program> programs;
    struct Link {int to;const Program* op;};
    vector<vector<Link>> incoming;
    array<vector<Bits>,miss> events;
    vector<Plane> seen,prev,next;
    L scanned=0,translated=0,shortcuts=0,visits=0;
    void setup(){
        // A corner piece is recognized by its four colours, ignoring pose.
        map<array<B,6>,U> ids;
        Plane size{};
        for(U i=0;i<N;i++){
            array<B,6> layout{};
            for(unsigned j=0;j<24;j++){
                B c=corners[i][j];check(c<8,"corner colour");
                layout[j/4]|=1u<<c;
            }
            auto it=ids.try_emplace(layout,U(ids.size())).first;
            U r=it->second;
            check(r<groups&&size[r]<32,"layout size");
            code[i]=U(32*r+size[r]++);index[code[i]]=i;
        }
        for(Bits n:size)check(n==32,"incomplete layout");
        incoming.resize(nodes.size());
        for(int k=0;k<int(nodes.size());k++)for(B m=0;m<16;m++){
            auto [t,g]=nodes[k].edge[m];
            if(t<0)continue;
            auto [it,fresh]=programs.try_emplace(16*g+m);
            // Scatter from a solved neighbour to the requesting family.
            if(fresh)compile(it->second,m,g);
            incoming[t].push_back({k,&it->second});
        }
    }
    void compile(Program& prog,B m,U g){
        Plane touched{};
        for(U r=0;r<groups;r++){
            array<B,32> dst{};
            U to=groups;
            for(unsigned j=0;j<32;j++){
                U v=code[turns[m^8][inv[g][index[r*32+j]]]];
                if(!j)to=v/32;
                check(v/32==to,"split arrangement");
                dst[j]=v%32;
                Bits b=Bits(1)<<dst[j];
                check(!(touched[to]&b),"nonbijective");touched[to]|=b;
            }
            check(shuffles.size()<65535,"too many shuffles");
            auto [id,fresh]=unique.try_emplace(dst,U(shuffles.size()));
            if(fresh)shuffles.emplace_back(dst);
            prog[r]={to,id->second};
        }
        for(Bits v:touched)check(v==~Bits(0),"pose missing");
    }
    void loadSeeds(){
        check(nodes.size()<1u<<18,"event index");
        seen.resize(nodes.size());prev.resize(nodes.size());next.resize(nodes.size());
        for(Bits i=0;i<nodes.size();i++)for(U j=0;j<N;j++){
            B d=nodes[i].cost[j];
            if(d<miss)events[d].push_back((i<<14)|code[j]);
        }
    }
    // Only a newly admitted corner can contribute anything in the next
    // round. Freeze prev until all destinations are updated.
    void run(bool distances){
        vector<unsigned> full(nodes.size());
        for(B d=0;d<miss;d++){
            for(Bits v:events[d]){
                Bits b=Bits(1)<<(v%32);
                U r=(v&16383)/32;
                Bits i=v>>14;
                prev[i][r]|=b;
            }
            for(Bits i=0;i<nodes.size();i++){
                if(full[i]==groups)continue;
                U active[groups];unsigned n=0;
                for(U j=0;j<groups;j++){
                    Bits& f=prev[i][j];
                    f&=~seen[i][j];
                    if(f){
                        if(distances)for(Bits x=f;x;x&=x-1)
                            nodes[i].cost[index[32*j+__builtin_ctz(x)]]=d;
                        seen[i][j]|=f;
                        full[i]+=seen[i][j]==~Bits(0);
                        active[n++]=j;
                    }
                }
                if(!n || d==miss-1)continue;
                for(const Link& l:incoming[i]){
                    if(full[l.to]==groups)continue;
                    auto& target=next[l.to];
                    if(full[i]==groups){
                        // Every pose has a witness by d. One turn suffices
                        // for this whole neighbouring family, regardless of
                        // which earlier layers supplied the other poses.
                        target.fill(~Bits(0));++shortcuts;continue;
                    }
                    ++visits;
                    for(unsigned k=0;k<n;k++){
                        U j=active[k];
                        auto [to,s]=(*l.op)[j];++scanned;
                        if(seen[l.to][to]==~Bits(0) || target[to]==~Bits(0))continue;
                        Bits f=prev[i][j];++translated;
                        target[to]|=f==~Bits(0)?f:shuffles[s](f);
                    }
                }
            }
            if(d==miss-1)break;
            prev.swap(next);
            fill(next.begin(),next.end(),Plane{});
        }
    }
    void checkAll()const{
        for(Bits i=0;i<nodes.size();i++)for(U j=0;j<N;j++){
            bool found=seen[i][code[j]/32]>>(code[j]%32)&1;
            check(found==(nodes[i].cost[j]<miss),"different coverage");
        }
    }
};
static void packed(bool compare){
    Packed p;p.setup();
    cerr<<"actions "<<p.programs.size()<<" shuffles "<<p.shuffles.size()<<" seconds "<<elapsed()<<endl;
    p.loadSeeds();
    cerr<<"pack "<<elapsed()<<endl;
    p.run(!compare);
    cerr<<"packed "<<p.visits<<" "<<p.scanned<<" "<<p.translated<<" "<<p.shortcuts<<" seconds "<<elapsed()<<endl;
    if(compare){
        solve();p.checkAll();cerr<<"equal "<<nodes.size()*N<<" seconds "<<elapsed()<<endl;
    }else p.checkAll();
}
