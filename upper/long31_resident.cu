// Keep several ordered BRF1 lists on the device for all early detours.
// Each input is v*C+c within its q group. Each answer is an index into
// that group's deterministic route list. Expand to the existing ordered
// Rust replay format on the host. No success is trusted without replay.
#define REPAIR_LIBRARY
#include "repair.cu"
#include <memory>

namespace {
static_assert(W(M) * C <= W(~0u));
struct Queue {
    U q;
    std::vector<U> packed;
    size_t offset;
};
struct Job {
    std::string path;
    U head[6]{};
    std::array<Queue,81> queues;
    explicit Job(const char *name, const Probe &cpu, size_t &total) : path(name) {
        In f(name);
        f.read(head, 6);
        check(head[0] == 0x31465242 && head[1] < 27 && head[2] < head[3] &&
              head[3] <= M && head[4] == 22);
        std::array<bool,Q> seen{};
        U count = 0;
        std::vector<Row> block(65536);
        for (auto &b : queues) {
            U q = b.q = f.word(), size = f.word();
            check(q < Q && !seen[q] && (cpu.t[PAT+58*q] >> 8) == head[1]);
            seen[q] = true;
            check(size <= head[5]-count);
            count += size;
            b.offset = total;
            total += size;
            b.packed.reserve(size);
            while (size) {
                U n = std::min(size, U(block.size()));
                f.read(block.data(), n);
                for (U i = 0; i < n; ++i) {
                    Row x = block[i];
                    check(x.c < C && x.b < (1u << 24));
                    U v = cpu.t[RANK+x.b];
                    check(v >= head[2] && v < head[3] && cpu.bMap[v] == x.b);
                    U key = v*C + x.c;
                    check(b.packed.empty() || b.packed.back() < key);
                    b.packed.push_back(key);
                }
                size -= n;
            }
        }
        check(count == head[5]);
        f.end();
    }
};

// All lanes of a group have the same row and therefore exit together.
// Each pass stops at the first hit in the original CPU/CUDA route order.
template <U L>
__global__ void tryRange(Tables t, const U *bMap, const Route *paths, U first, U end,
                         const U *rows, U n, U *answer) {
    U lane = threadIdx.x % L;
    size_t i = size_t(blockIdx.x)*(blockDim.x/L) + threadIdx.x/L;
    if (i >= n) return;
    constexpr U group = ~0u >> (32-L);
    U shift = (threadIdx.x & 31) / L * L;
    U previous = lane ? ~0u : answer[i];
    if (__shfl_sync(group << shift, previous, 0, L) != ~0u) return;
    U key = rows[i];
    Row x{bMap[key/C], key%C};
    for (U j = first; j < end; j += L) {
        U k = j + lane;
        bool ok = false;
        if (k < end) {
            Route r = paths[k];
            U d = (r.code >> 44) & 15;
            ok = finish(t,x,r,d,22-d);
        }
        U hits = __ballot_sync(group << shift, ok) & (group << shift);
        if (hits) {
            if (!lane) answer[i] = j + __ffs(hits)-1-shift;
            return;
        }
    }
}

void process(Job &job, const Probe &cpu, Tables t, const U *map, const U *rows,
             U *answers, Route *paths, U capacity, U hi) {
    auto begin = std::chrono::steady_clock::now();
    FILE *out = fopen((job.path+".end").c_str(), "wbx");
    FILE *plans = fopen((job.path+".bin").c_str(), "wbx");
    check(out && plans && fwrite(job.head, 4, 6, out)==6);
    U pending = 0;
    std::array<W,8> hist{};
    std::vector<Route> host;
    std::vector<U> picks;
    std::vector<W> codes;
    std::vector<Row> left;
    for (const auto &b : job.queues) {
        U n = b.packed.size();
        left.clear();
        if (n) {
            host.clear();
            U cut = 0;
            for (U d = 0; d <= hi; ++d) {
                auto add = [&](Route r) {
                    check(host.size() < capacity && !(r.code & (W(15)<<44)));
                    host.push_back(Route{r.code | W(d)<<44});
                };
                routes(cpu,b.q,16,d,0,0,add,false);
                if (d >= 6) routes(cpu,b.q,16,d,0,0,add,true);
                if (d <= 2) cut = host.size();
            }
            gpu(cudaMemcpy(paths, host.data(), 8*host.size(), cudaMemcpyHostToDevice));
            auto *ans = answers + b.offset;
            auto *src = rows + b.offset;
            tryRange<4><<<(W(n)+31)/32,128>>>(t,map,paths,0,cut,src,n,ans);
            gpu(cudaGetLastError());
            if (cut < host.size()) {
                tryRange<32><<<(W(n)+3)/4,128>>>(t,map,paths,cut,host.size(),src,n,ans);
                gpu(cudaGetLastError());
            }
            picks.resize(n);
            gpu(cudaMemcpy(picks.data(),ans,4ull*n,cudaMemcpyDeviceToHost));
            codes.resize(n);
            for (U i = 0; i < n; ++i) {
                U k = picks[i];
                if (k == ~0u) {
                    U key = b.packed[i];
                    left.push_back({cpu.bMap[key/C], key%C});
                    codes[i] = ~W(0);
                } else {
                    check(k < host.size());
                    codes[i] = host[k].code;
                    ++hist[(codes[i]>>44)&15];
                }
            }
            check(fwrite(codes.data(),8,n,plans)==n);
        }
        pending += left.size();
        U h[] = {b.q,U(left.size())};
        check(fwrite(h,4,2,out)==2);
        if (!left.empty()) check(fwrite(left.data(),8,left.size(),out)==left.size());
    }
    check(std::accumulate(hist.begin(),hist.end(),W(pending))==job.head[5]);
    check(!fseek(out,20,SEEK_SET) && fwrite(&pending,4,1,out)==1);
    check(!fclose(out) && !fclose(plans));
    std::cout << "shape " << job.head[1] << " input " << job.head[5]
              << " open " << pending << " depth";
    for (U i=0; i<=hi; ++i) std::cout << ' ' << hist[i];
    std::cout << " seconds " << std::chrono::duration<double>(
        std::chrono::steady_clock::now()-begin).count() << std::endl;
}
} // namespace

int main(int argc, char **argv) {
    if (argc < 4) {
        std::cerr << "long31_resident words.bin maxDepth[0..7] list.brf [list.brf ...]\n";
        return 2;
    }
    U hi = std::stoul(argv[2]);
    check(hi <= 7);
    Probe cpu(argv[1],true);
    std::vector<U> sub;
    for (auto &row : cpu.sub) sub.insert(sub.end(),row,row+81);
    Product product(cpu);
    auto sym = cpu.sym;
    for (auto &x : sym) x = product.code[x];
    auto refs = cpu.anchors;
    for (auto &x : refs) {
        U c = (x & 0xfffff)%C;
        x = x - c + product.code[c];
    }
    Tables t{load(cpu.t),load(cpu.offset),load(refs),load(sub),load(sym),
             load(product.diff),load(product.action),load(product.dist)};
    auto *map = load(cpu.bMap);
    if (hi >= 6) extra::loadLong(cpu.t);
    constexpr U capacity = 1u<<22;
    auto *paths = alloc<Route>(capacity);
    size_t total = 0;
    std::vector<std::unique_ptr<Job>> jobs;
    for (int i = 3; i < argc; ++i)
        jobs.emplace_back(std::make_unique<Job>(argv[i],cpu,total));
    size_t free, size;
    gpu(cudaMemGetInfo(&free,&size));
    std::cout << "resident jobs " << jobs.size() << " input " << total
              << " queue_bytes " << 8*total << " free_before_queues " << free
              << " device_bytes " << size << std::endl;
    if (free < (1ull<<30) || total > (free-(1ull<<30))/8) {
        std::cerr << "allow 1 GiB spare after tables and queues, use fewer input files\n";
        return 3;
    }
    U *rows = alloc<U>(std::max<size_t>(total,1));
    U *answers = alloc<U>(std::max<size_t>(total,1));
    gpu(cudaMemset(answers,255,4*total));
    for (auto &j : jobs)
        for (const auto &b : j->queues)
            if (!b.packed.empty())
                gpu(cudaMemcpy(rows+b.offset,b.packed.data(),4*b.packed.size(),
                               cudaMemcpyHostToDevice));
    for (auto &j : jobs) process(*j,cpu,t,map,rows,answers,paths,capacity,hi);
    gpu(cudaFree(rows));
    gpu(cudaFree(answers));
    gpu(cudaFree(paths));
    gpu(cudaDeviceSynchronize());
}
