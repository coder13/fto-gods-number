// Included immediately after sorting lifts by (row,site) in the
// disposable factor generator. Capture which tied scramble libc++ kept,
// then select the same one under libstdc++ on Linux.
{
#ifdef WAVE_CAPTURE_TIES
    static std::ofstream tieFile("ties.bin",std::ios::binary);
#else
    static std::ifstream tieFile("ties.bin",std::ios::binary);
#endif
    for(size_t l=0,r;l<tmp.size();l=r){
        r=l+1;while(r<tmp.size()&&equalKey(tmp[l],tmp[r]))++r;
        if(r==l+1)continue;
        check(r-l<256,"tie width");
#ifdef WAVE_CAPTURE_TIES
        unsigned rankInGroup=0;
        for(auto k=l+1;k<r;k++)rankInGroup+=tmp[k].word<tmp[l].word;
        tieFile.put(char(rankInGroup));
        check(tieFile.good(),"tie write");
#else
        auto rankInGroup=tieFile.get();
        check(rankInGroup>=0&&size_t(rankInGroup)<r-l,"tie read");
        std::sort(tmp.begin()+l,tmp.begin()+r,[](auto& x,auto& y){return x.word<y.word;});
        std::swap(tmp[l],tmp[l+rankInGroup]);
#endif
    }
}
