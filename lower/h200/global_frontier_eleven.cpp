// Stream the complete radius-11 census. Only shell10 is needed on disk
// in addition to the earlier exact layers. No radius-11 paths are saved.
#include "global_frontier.hpp"
using namespace frontier;
struct Count{
    L entries=0,codes=0,bytes=0,rows=0,cols=0,product=0;
    template<U R> void add(const Seen& seen){
        entries+=seen.touched.size();
        codes+=seen.codes.size();
        bytes+=Layout<R>::bytes(seen.codes.size());
        array<B,P> x{},y{};
        for(U v:seen.touched)x[v/P]=y[v%P]=1;
        L a=accumulate(x.begin(),x.end(),U(0)),b=accumulate(y.begin(),y.end(),U(0));
        rows+=a;cols+=b;product+=a*b;
    }
    void write()const{
        cout<<"{\"templates\":"<<entries<<",\"codes\":"<<codes<<",\"bytes\":"<<bytes
            <<",\"rows\":"<<rows<<",\"columns\":"<<cols<<",\"row_column_pairs\":"<<product<<"}";
    }
};
int main()try{
    init();Input in;Ten ten;Seen seen;
    Count tenCount,elevenCount;
    Totals layer;L probes=0;
    constexpr L limit=14*expected[10];
    static_assert((limit+3347233315ULL)*48*576*C<UINT64_MAX);
    for(U e=0;e<N;e++){
        base(in,ten,e,seen);
        tenCount.add<9>(seen);
        for(auto a:incoming[e])probes+=ten.offsets[a.from+1]-ten.offsets[a.from];
        expand(in,ten,e,seen,[&](U v){layer.add(e,v);});
        check(layer.keys<=limit,"shell bound");
        elevenCount.add<5>(seen);
        if(e%8192==0)cerr<<e<<" "<<layer.keys<<" "<<elevenCount.codes<<" "<<seconds()<<endl;
    }
    check(tenCount.entries==3347233315ULL && probes==16*expected[10] &&
          elevenCount.entries==tenCount.entries+layer.keys,"census cross-check");
    cout<<"{\"probes\":"<<probes<<",\"shell_templates\":"<<layer.keys
        <<",\"shell_families\":"<<layer.bodies<<",\"shell_positions\":"<<layer.positions
        <<",\"radius10\":";tenCount.write();
    cout<<",\"radius11\":";elevenCount.write();
    cout<<",\"seconds\":"<<seconds()<<"}"<<endl;
}catch(const exception& e){cerr<<e.what()<<endl;return 1;}
