"""Build and cross-check the factorized join. Run from lower/h200."""
import argparse
import gzip
from hashlib import sha256
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from extend23 import check
from family_wave_join import CONTROL, key, projection
from model import allow, corner_tree, play, require, solved, tables, undo
from run import fmt, parse, ways


def controls():
    for s in CONTROL:
        v = parse(s)
        yield play(solved, v), [], play(solved, undo(v))


def openings():
    with gzip.open('results/runpod-a40/positive1179.txt.gz', 'rt') as f:
        body = bytes.fromhex(next(f).split()[1])
        seen = set()
        for c, line in zip(sorted(corner_tree()), f):
            v = parse(line.strip())
            if len(v) != 23 or line[:12] in seen or not all(
                    allow[16*i+j] for i, j in zip(v, v[1:])):
                continue
            x = c + body
            check(x, v)
            seen.add(line[:12])
            yield x, v[:12], play(solved, v)
            if len(seen) == 32:
                return
    raise ValueError('missing pilot solutions')


def build(w):
    w.mkdir(parents=True, exist_ok=True)
    for name in ['blocks', 'join', 'cover']:
        subprocess.run(['c++', '-std=c++17', '-O3', '-Wall', '-Wextra', '-Werror',
                        f'family_wave_{name}.cpp', '-o', w/name], check=True)
    (w/'model').write_bytes(tables())
    (w/'check').write_bytes(projection())


def inputs(s, cases):
    def tag(x):
        return key(x, s % 2)[:12 if s == 2 else 36]
    return (''.join(f'{tag(x)} {fmt(p)}\n' for x, p, _ in cases),
            ''.join(f'{tag(play(x, p))}\n' for x, p, _ in cases),
            ''.join(f'{x[24:].hex()} {y[24:].hex()}\n' for x, _, y in cases))


def summaries(path, cases, bases, focused, depth, palette=False):
    def same(state, target):
        if not palette:
            return state[24:] == target[24:]
        return key(state, 0) == key(target, 0)
    lines = iter(path.read_text().splitlines())
    sums = [0]*5
    elapsed = 0.
    digest = sha256()
    for (x, p, y), base in zip(cases, bases):
        answers = []
        for line in lines:
            row = line.split()
            if row[0] != 'witness':
                break
            require(focused and len(row) == 3, 'unexpected witness')
            state, solution = bytes.fromhex(row[1]), parse(row[2])
            check(state, solution, depth + len(p))
            require(same(state, x) or same(state, y), 'outside selected bodies')
            answers.append((state, solution))
        else:
            raise ValueError('missing footer')
        require(len(row) == 7 and row[0] == base, 'wrong base')
        nums = list(map(int, row[1:6]))
        if focused:
            require(len(answers) == sum(nums[3:]), 'missing answer')
            for target, group in [(x, answers[:nums[3]]), (y, answers[nums[3]:])]:
                states = {z for z, _ in group}
                require(len(states) == len(group) and all(same(z, target) for z in states),
                        'duplicate or misplaced answer')
                digest.update(len(group).to_bytes(8,'little'))
                for z in sorted(states):
                    digest.update(z)
            for z, u in answers[:nums[3]]:
                require(u[:len(p)] == p, 'wrong opening')
            for z, u in answers[nums[3]:]:
                require(undo(u)[:len(p)] == p, 'wrong reverse opening')
            if p:
                require(x in {z for z, _ in answers[:nums[3]]} and
                        y in {z for z, _ in answers[nums[3]:]}, 'lost planted solution')
        sums = [a+b for a,b in zip(sums, nums)]
        elapsed += float(row[6])
    require(next(lines, None) is None, 'unexpected results')
    result = dict(zip(['paths','forward_joins','reverse_joins','forward_states','reverse_states'], sums))
    result['seconds'] = round(elapsed, 7)
    if focused:
        result['endpoint_sha256'] = digest.hexdigest()
    return result


def measure(w, out, s, cases, d=11, r=6, focus=True, share=False):
    request, ref, targets = inputs(s, cases)
    attached = any(p for _, p, _ in cases)
    mode = 'opening' if attached else 'direct'
    out.mkdir(parents=True, exist_ok=True)
    factors, raw = out/f'factors{s}', out/f'raw{s}'
    full, filtered, palette = out/f'full{s}', out/f'filtered{s}', out/f'palette{s}'
    for binary, stream, data in [('blocks', factors, request), ('join', raw, ref)]:
        with stream.open('x') as f:
            args = [w/binary, w/'model', str(d), str(r), str(s)]
            if share and binary == 'blocks':
                args.append('share')
            subprocess.run(args, input=data, stdout=f, text=True, check=True)
    (out/'targets').write_text(targets)
    for dest in ([full, filtered, palette] if focus else [full]):
        args = [w/'cover', w/'check', raw, mode]
        if dest != full:
            args.append(out/'targets')
        if dest == palette:
            args.append('palette')
        with factors.open() as f, dest.open('x') as result:
            subprocess.run(args, stdin=f, stdout=result, check=True)
    n = sum(ways(-1, k) for k in range(r+1))
    bases = [line.split()[0] for line in request.splitlines()]
    stats = dict(depth=d, suffix=r, side=s, queries=len(cases), suffix_rows=n)
    for stream, name, wanted in [(factors, 'factored', request), (raw, 'raw', ref)]:
        with stream.open('rb') as f:
            header = next(f).decode().split()
            version = 'factors-v2' if share else 'factors-v1'
            prefix = ['index'] if stream == raw else [version, str(d),str(r),str(s)]
            require(header[:-1] == prefix + [str(n)], 'suffix index')
            scope = []
            footers = []
            for line in f:
                if line.startswith(b'begin '):
                    scope.append(line[6:].decode())
                elif line.startswith(b'done '):
                    footers.append(line.decode().split()[1:])
        require(''.join(scope) == wanted and len(footers) == len(cases), 'wrong queries')
        for (_, p, _), row in zip(cases, footers):
            require(int(row[0]) == ways(p[-1] if p and stream == factors else -1, d-r),
                    'prefix count')
        stats[name] = dict(setup_seconds=float(header[-1]), bytes=stream.stat().st_size,
                           paths=sum(int(q[2]) for q in footers),
                           seconds=round(sum(float(q[-1]) for q in footers),7))
        if stream == factors:
            for j, label in enumerate(['blocks','left','right'], 3):
                stats[name][label] = sum(int(row[j]) for row in footers)
    stats['full'] = summaries(full, cases, bases, False, d)
    require(stats['full']['paths'] == stats['factored']['paths'], 'full count')
    if focus:
        stats['filtered'] = summaries(filtered, cases, bases, True, d)
        stats['palette'] = summaries(palette, cases, bases, True, d, palette=True)
        require(stats['filtered']['paths'] == stats['full']['paths'] ==
                stats['palette']['paths'], 'filtered count')
        for field in ['forward_states', 'reverse_states']:
            require(stats['filtered'][field] <= stats['palette'][field] <= stats['full'][field],
                    'inconsistent endpoint counts')
    return stats


def regress(w, out, share):
    # Empty halves, short solutions, both frame and seam conventions.
    cases = [(solved, [], solved), (play(solved, [0,1]), [], play(solved, [9,8]))]
    for s in [0,1,2]:
        for r in range(5):
            q = out/f'test-{s}-{r}'
            stats = measure(w, q, s, cases, 4, r, share=share)
            require(stats['filtered']['forward_states'] >= 2, 'lost controls')
    data = (q/'factors2').read_text()
    for corrupt in [data.rsplit('done ',1)[0],data.replace('block ', 'block 0 ',1),
                    data.replace('begin ', 'begin z',1), data + 'extra\n']:
        p = subprocess.run([w/'cover', w/'check', q/'raw2'], input=corrupt, text=True,
                           capture_output=True)
        require(p.returncode == 1, 'failed corruption check')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--all', action='store_true', help='include all 16 depth-11 controls')
    parser.add_argument('--share', action='store_true', help='share across first-edge frames')
    args = parser.parse_args()
    with TemporaryDirectory() as folder:
        w = Path(folder)
        build(w)
        regress(w, w, args.share)
        result = {'openings': measure(w, w/'pilot', 0, list(openings()), share=args.share)}
        if args.all:
            for s in [2,0,1]:
                result[f'side{s}'] = measure(w, w/f'side{s}', s, list(controls()), focus=s==2,
                                              share=args.share)
        print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == '__main__':
    main()
