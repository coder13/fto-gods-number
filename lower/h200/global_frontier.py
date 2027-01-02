"""Build or audit the two-turn block rejection experiment.

From lower/h200 after global_template.py has built templates, levels and model:
python3 -B global_frontier.py ../../data/global/templates > report.json
Use --audit to recompute arithmetic from existing machine outputs.
"""
from pathlib import Path
import argparse
from hashlib import sha256
import json
import subprocess
from global_gaps import answers
from model import play, require
from run import ways

HERE = Path(__file__).resolve().parent
EDGES, SIDE, SYMMETRIC = 416888, 15400, 2054
UNIVERSE = 31408133379194880000000
MAX_VOLUME = 48 * 576 * 11520
TEMPLATES = 98611144325792
SECONDS = 720 * 3600


def controls(folder):
    bank = answers([HERE / 'results/global-splice-answers.tsv'])
    require(len(bank) == 4283, 'control count')
    raw = b''.join(play(x, w[:-11])[24:] for x, w in bank.items())
    (folder / 'controls').write_bytes(raw)


def build(folder):
    for task, output in [('ten', 'ten.log'), ('check', 'check.json'), ('eleven', 'eleven.json')]:
        exe = folder / ('frontier_' + task)
        subprocess.run(['c++', '-std=c++17', '-O3', '-march=native', '-pthread',
                        HERE / ('global_frontier_' + task + '.cpp'), '-o', exe], check=True)
        with (folder / output).open('wb') as f, (folder / 'controls').open('rb') as inputs:
            subprocess.run([exe], cwd=folder, stdin=inputs, stdout=f, check=True)


def capacity(count, rem, drop=6):
    # Round the variable portion of each bucket to 64 bits. Include one
    # extra 64-bit guard and one bitstream offset per bucket.
    groups = 1 + ((SIDE**2-1) >> (drop + rem + 6))
    base = EDGES * (8 + 4*(groups+1) + 8*(groups+1))
    lo = base + 8*((count*(rem+1)+63)//64)
    return lo, lo + 8*(EDGES-1)


def rate(n):
    return n * MAX_VOLUME / UNIVERSE


def audit(folder):
    previous = json.loads((HERE / 'results/global-template.json').read_text())
    d9, d10 = previous['layers'][-2:]
    tag, new, bodies, volume, elapsed = (folder / 'ten.log').read_text().split()
    require(tag == 'layer10' and int(new) == d10['new_templates'] and
            int(bodies) + d9['families'] == d10['families'] and
            int(volume) + d9['positions'] == d10['positions'], 'ten replay')
    n = json.loads((folder / 'eleven.json').read_text())
    a, b = n['radius10'], n['radius11']
    require(a['templates'] == d10['templates'] and n['probes'] == 16*int(new) and
            0 < n['shell_templates'] <= 14*int(new) and
            a['templates'] + n['shell_templates'] == b['templates'], 'shell accounting')
    require(n['shell_templates'] <= n['shell_families'] <= 576*n['shell_templates'] and
            n['shell_positions'] <= 48*11520*n['shell_families'] and
            n['shell_positions'] % (576*11520) == 0, 'weighted shell')
    b.update(families=d10['families'] + n['shell_families'],
             positions=d10['positions'] + n['shell_positions'])
    a.update(families=d10['families'], positions=d10['positions'])
    for layer, r in [(a, 9), (b, 5)]:
        count = layer['templates']
        require(count <= layer['row_column_pairs'] <= min(layer['rows'],layer['columns'])*SIDE
                and count <= 64*layer['codes'] <= 64*count, 'compression bounds')
        lo, hi = capacity(layer['codes'], r)
        require(lo <= layer['bytes'] <= hi, 'encoded bytes')
        layer['exact_fraction'] = layer['positions'] / UNIVERSE
        layer['coarse_fraction_cap'] = rate(64*layer['codes'])
        # In free edge rows these products count the independent test
        # exactly. At ties charge zero for the lower bound and a full
        # orbit for each candidate in the upper bound.
        product = layer['row_column_pairs']
        layer['independent_side_fraction_bounds'] = [
            rate(max(0, product - SYMMETRIC*SIDE**2)), min(1, rate(product))]
    exact9 = (folder / 'templates').stat().st_size
    require(exact9 == previous['index_bytes'], 'nine length')
    n['three_tables_bytes'] = exact9 + a['bytes'] + b['bytes']
    n['two_tables_bytes'] = exact9 + a['bytes']
    n['three_tables_worst_drop7'] = (exact9 + capacity(a['templates'], 9)[1] +
                                      capacity(a['templates']+14*int(new), 4, 7)[1])
    # The first lookup tests every 12-turn prefix. For each potential
    # later lookup, ignore all but the last gate it must have passed.
    # No independence assumption about successive moves is used.
    u, v, w = [ways(-1, k) for k in (12, 13, 14)]
    bound = u + (64*(v*b['codes'] + w*a['codes'])*MAX_VOLUME + UNIVERSE-1)//UNIVERSE
    thin = v + (64*w*a['codes']*MAX_VOLUME + UNIVERSE-1)//UNIVERSE
    n['uniform_prefix_model'] = dict(prefixes12=u, prefixes13=v, prefixes14=w,
        mean_tests_upper=bound, probe_ratio_floor=w/bound, thin_mean_tests_upper=thin,
        prefix12_per_second_all_templates=(TEMPLATES*u+SECONDS-1)//SECONDS,
        mean_tests_per_second_budget_per_start=bound/SECONDS,
        mean_potential_d9_matches=w*d9['positions']/UNIVERSE)
    trial = json.loads((folder / 'check.json').read_text())
    for key, total in [('archived', 4283), ('uniform_clustered', 512*128)]:
        s = trial[key]
        require(s['roots'] == s['tested11'] == total and s['direct_probes'] == total*225
                and s['tested10'] % 16 == 0 and s['thin_tested10'] == total*16
                and s['tested9'] <= s['thin_tested9'] <= total*225
                and 13*s['pass10'] <= s['tested9'] - s['tested10']//16 <= 15*s['pass10']
                and s['positive_roots'] <= s['tested10']//16 <= total and
                s['positive_roots'] <= s['extensions'] <= s['tested9'], 'trial')
        if key == 'archived':
            require(s['positive_roots'] == total, 'lost witness')
        s['direct_over_filtered_probes'] = total*225 / (total+s['tested10']+s['tested9'])
    n['layer10_seconds'] = float(elapsed)
    n['trial'] = trial
    n['template_count'] = TEMPLATES
    n['position_count'] = UNIVERSE
    n['controls_sha256'] = sha256((folder/'controls').read_bytes()).hexdigest()
    return n


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('folder', type=Path)
    p.add_argument('--audit', action='store_true')
    args = p.parse_args()
    folder = args.folder.resolve()
    if not args.audit:
        controls(folder)
        build(folder)
    print(json.dumps(audit(folder), indent=2))
