// For D = g R g^-1 store one transporter per class member and all
// centralizers of its representative. Every g is t_D z t_R^-1.
#include <unordered_map>
struct CornerHash {
    size_t operator()(const C& x) const {
        size_t h=0;
        for(int i=0;i<24;i+=4)h=h*31+x[i];
        return h;
    }
};
struct Conjugators {
    unordered_map<C,int,CornerHash> id;
    vector<int> cls;
    vector<C> to,back;
    vector<vector<C>> center;
    void build(const vector<P>& core){
        cls.assign(core.size(),-1);to.resize(core.size());back.resize(core.size());
        for(auto &c:core)id.emplace(corners(c),int(id.size()));
        assert(id.size()==core.size());
        for(int i=0;i<int(core.size());i++)if(cls[i]<0){
            int tag=center.size(),mass=0;center.emplace_back();
            C a=corners(core[i]);
            for(auto &v:core){
                C g=corners(v),h=inv(g);
                int j=id.at(mul(mul(g,a),h));
                if(j==i)center.back().push_back(g);
                if(cls[j]<0){cls[j]=tag;to[j]=g;back[j]=h;mass++;}
                assert(cls[j]==tag);
            }
            assert(mass*center.back().size()==core.size());
        }
    }
};
