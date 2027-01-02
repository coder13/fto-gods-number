"""Replace a fourth setup turn by a shorter solution of the first neighbour."""
import gzip
from pathlib import Path
import argparse
from global_gaps import ROOT as R, selected, answers
from global_return_proof import expand
from extend23 import check, from_solution, rename
from model import moves, solved, step, play, undo, require, corner_tree, group_actions
from neighbor_seeds import canonical, COMMUTES, transform_body
from run import parse, fmt


def reduce_at(m,w):
    # A turn followed by a turn of the opposite face may commute.
    for j in range(min(len(w),2)):
        if w[j]%8==m%8:
            return w[:j]+([] if m==w[j] else [m])+w[j+1:]
        if not COMMUTES[w[j]][m]:
            break
    return [m^8]+w


def prepare(folder):
    paths,_ = expand((R/'global-return-seeds.tsv').read_bytes())
    cs = sorted(corner_tree())
    actions = group_actions()
    sym = [(p,c) for p,c in actions if step(c,step(solved,p))==solved]
    adjacent = {canonical(step(solved,m)[24:])[0] for m in moves}
    b, = adjacent
    _,g = canonical(step(solved,moves[0])[24:])
    p,c = actions[g]
    best = {}
    def offer(x,v):
        if len(v)>20:
            return
        y = step(c,step(step(x,moves[0]),p))
        require(y[24:]==b,'neighbor')
        v = rename(p,v)
        if y not in best or (len(v),v)<(len(best[y]),best[y]):
            best[y] = v
    for row,w in zip(cs,paths,strict=True):
        if len(w)<20:
            offer(row+solved[24:],[8]+w)
    hard = {row for row,w in zip(cs,paths,strict=True) if len(w)==20}
    require(len(hard)==64 and len(best)==11456,'seam size')
    def images(x,w):
        check(x,w,21)
        for a,d in sym:
            y = step(d,step(x,a))
            require(y[:24] in hard and y[24:]==solved[24:],'wrong image')
            offer(y,reduce_at(0,rename(a,w)))
    def both(x,w):
        images(x,w)
        v = from_solution(x,w)
        y = play(solved,undo(v))
        if y[:24] in hard and y[24:]==solved[24:]:
            images(y,v)
    for row,w in zip(cs,paths,strict=True):
        if row in hard:
            both(row+solved[24:],w)
    print('remaining after new solutions and inverses',11520-len(best))
    with gzip.open(R/'solved-body.txt.gz','rt') as f:
        require(f.readline().strip()=='FTO1 '+solved[24:].hex(),'old ledger')
        for row,line in zip(cs,f,strict=True):
            w = parse(line.strip())
            if row in hard and len(w)<=21:
                both(row+solved[24:],w)
    h = [i for i in range(576) if transform_body(b,i)==b]
    missing = {row+b for row in cs}-best.keys()
    reps = [i for i,row in enumerate(cs) if row+b in missing and
            all(row+b<=step(actions[j][1],step(row+b,actions[j][0])) for j in h)]
    requests = folder/'seam.tsv'
    requests.write_text('\t'.join(map(str,[b.hex(),len(h),len(missing),*reps]))+'\n')
    selected(requests,len(reps))
    for x,w in best.items():
        check(x,w,20)
    (folder/'bank.tsv').write_text(''.join(f'{x.hex()}\t{fmt(w)}\n' for x,w in sorted(best.items())))
    print('verified within 20',len(best),'missing rows',len(missing),'representatives',len(reps))
    hits = answers([R/'global-return-nine.tsv'])
    require(hits.keys()==set(selected(requests,len(reps))[b]) and len(hits)==9,'nine')
    for x,w in hits.items():
        for j in h:
            a,d = actions[j]
            y = step(d,step(x,a))
            v = rename(a,w)
            check(y,v,20)
            require(y in missing,'unexpected neighbor')
            best[y] = v
    require(len(best)==11520,'incomplete neighbor')
    (folder/'neighbor.txt').write_text('FTO1 '+b.hex()+'\n'+
        ''.join(fmt(best[row+b])+'\n' for row in cs))


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder',type=Path)
    prepare(parser.parse_args().folder)
