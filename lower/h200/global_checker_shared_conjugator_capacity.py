"""Bound all g e c g^-1 and g c e g^-1 certificates with the pinned banks.

No centre or piece guard is imposed in the count. This is an upper bound
on distinct states, not an achieved union. Normalizing g preserves its full
action and does not increase its length. Both empty loops give solved once.
"""
from collections import Counter
import gzip, json
from hashlib import sha256
from pathlib import Path
from global_checker_parallel_piece_loops import read_bank
from model import allow, moves, step

FIBRE = 11520 * 239500800

def main():
    eb, cb, hashes = read_bank()
    e = Counter(len(w) for _, w in eb)
    c = Counter(len(w) for _, w in cb)
    assert e[0] == c[0] == 1 and min(k for k in e if k) == 8
    assert min(k for k in c if k) == 9
    # Validate the full-site relations behind the normal-form grammar.
    for i, p in enumerate(moves):
        for j, q in enumerate(moves):
            assert bool(allow[16*i+j]) == (i % 8 != j % 8 and
                (i % 8 < j % 8 or step(p,q) != step(q,p)))
    # A nonempty charged loop costs at least eight, so |g| <= 7.
    # The empty/empty case gives only solved, independent of g.
    v = [1] * 16
    rows = []
    for d in range(8):
        if d == 0:
            n = 1
        elif d == 1:
            n = 16
        else:
            v = [sum(v[i] for i in range(16) if allow[16*i+j])
                 for j in range(16)]
            n = sum(v)
        pairs = sum(x*y for a,x in e.items() for b,y in c.items()
                    if 0 < a+b and 2*d+a+b <= 23)
        rows.append(dict(depth=d, normal_words=n, bank_pairs=pairs,
                         products=n*pairs))
    one_order = 1 + sum(r['products'] for r in rows)
    both_orders = 2*one_order - 1
    assert one_order == 12210961573 and both_orders == 24421923145
    assert 100*both_orders < FIBRE
    population = FIBRE * 369600**2
    assert 10**12 * 12 * both_orders < population
    # A preliminary arbitrary alignment is also charged. Exclude the empty
    # bank pair: it reduces to an unrestricted scramble and is not vetoed.
    for d in range(8,16):
        v = [sum(v[i] for i in range(16) if allow[16*i+j])
             for j in range(16)]
        rows.append(dict(depth=d, normal_words=sum(v)))
    words = [r['normal_words'] for r in rows]
    aligned_one = sum(words[u]*words[g]*x*y
        for u in range(16) for g in range(8)
        for a,x in e.items() for b,y in c.items()
        if 0 < a+b and u+2*g+a+b <= 23)
    aligned_all_frames = 12*2*aligned_one
    assert aligned_one == 3304565709339479076
    assert 4000*aligned_all_frames < population
    bank_path = Path(__file__).resolve().parent/'results/global-checker-corner-lift-bank-v1.json.gz'
    raw = bank_path.read_bytes()
    assert sha256(raw).hexdigest() == '8510e1d90f360976b8a6c84762eccccc4958759f26fe4f27b259d1be0da01891'
    ext = Counter(map(len, json.loads(gzip.decompress(raw))['solutions'].values()))
    a22 = sum(words[u]*words[g]*x*y for u in range(16) for g in range(8)
              for a,x in e.items() for b,y in c.items() if 0<a+b and u+2*g+a+b<=22)
    z22 = sum(n*sum(words[:23-k]) for k,n in ext.items() if 0<k<=22)
    supply22 = 24*a22 + 12*z22
    guard_pairs = 369600**2 - (369600-73752)**2
    guard_population = FIBRE*guard_pairs
    assert supply22 == 6211003249296243672
    assert 10000*supply22 < guard_population
    assert 10000*17*supply22 < 3*population
    rows = rows[:8]
    print(json.dumps(dict(scope='Fixed solved centre colours, fixed goal frame; '
        'pinned edge/corner loop words, arbitrary shared conjugator, either order. '
        'No alignment or free symmetry expansion.', input_sha256=hashes,
        edge_costs=dict(sorted(e.items())), corner_costs=dict(sorted(c.items())),
        rows=rows, one_order_upper=one_order, both_orders_upper=both_orders,
        fibre=FIBRE, fraction_upper=both_orders/FIBRE,
        complement_lower=FIBRE-both_orders,
        legal_product_population=population, all_12_frames_upper=12*both_orders,
        all_frames_fraction_upper=12*both_orders/population,
        normal_word_counts_to_15=words, aligned_nonempty_one_order_upper=aligned_one,
        aligned_nonempty_all_frames_upper=aligned_all_frames,
        aligned_nonempty_fraction_upper=aligned_all_frames/population,
        corner_bank_sha256=sha256(raw).hexdigest(), guard_population=guard_population,
        supply22_all_frames_upper=supply22, supply22_guard_fraction_upper=supply22/guard_population,
        one_turn_lift_upper=17*supply22, one_turn_lift_fraction_upper=17*supply22/population), indent=2))

if __name__ == '__main__':
    main()
