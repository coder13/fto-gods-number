"""CPU experiment: lossless edge-orbit gate before centre hashing."""
from global_palette import source, change


def emit(bench=False):
    s=source(True,bench)
    s=change(s,'struct Tables {','''struct EdgeGate {
    uint8_t* bits;
    U stride;
    HD bool test(const Map& map,const Row& row,U radius,bool write) const {
        U orbit=map.edge[rankEdge(row.a)]>>10;
        B* p=bits+radius*stride+(orbit>>3);
        B mask=B(1u<<(orbit&7));
        if(write) *p|=mask;
        return (*p&mask)!=0;
    }
};
struct Tables {
    EdgeGate edgeGate{};''')
    # This experimental gate uses ordinary host writes. CUDA is not supported.
    s='#ifdef __CUDACC__\n#error CPU-only experiment\n#endif\n'+s
    s=change(s,'L h=key(*t.t,t.map,n.s);\n        for (U k=d+1; k<=radius; ++k) bloom(t.f[k],h,true);',
        '''L h=key(*t.t,t.map,n.s);
        for (U k=d+1; k<=radius; ++k) {
            if(t.edgeGate.bits)t.edgeGate.test(t.map,n.s,k,true);
            bloom(t.f[k],h,true);
        }''')
    s=change(s,'if (r && r<=radius && !bloom(t.f[r],key(*t.t,t.map,n.s),false)) return;',
        '''if (r && r<=radius) {
            if(t.edgeGate.bits && !t.edgeGate.test(t.map,n.s,r,false)) return;
            if(!bloom(t.f[r],key(*t.t,t.map,n.s),false)) return;
        }''')
    s=change(s,'        tables.t=allocate<Model>(1,&model);','''        check(fast,"edge gate requires indexed keys");
        U stride=(U(index.orbit.size())+7)/8;
        tables.edgeGate={new B[L(radius+1)*stride](),stride};
        tables.t=allocate<Model>(1,&model);''')
    s=change(s,'        for (auto n : {root,one}) {','''        for (auto n : {root,one}) {
            for(U r=1;r<=radius;++r) tables.edgeGate.test(map,n.s,r,true);''')
    return s
