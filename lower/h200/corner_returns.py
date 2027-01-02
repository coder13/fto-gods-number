"""Construct solved-body words by combining short body returns. Positive replay only."""
import argparse
from collections import Counter
from operator import itemgetter
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess
import gzip
from ledger import verify
from model import allow,frames,group_actions,identity,moves,play,require,solved,step,undo
from neighbor_certificate import rename_moves
from run import fmt,parse
from solved_body import representatives

HERE=Path(__file__).resolve().parent


def generate():
    with TemporaryDirectory() as temp:
        exe=Path(temp)/'returns'
        subprocess.run(['c++','-O3','-std=c++17',str(HERE/'corner_returns.cpp'),'-o',str(exe)],check=True)
        data=[solved,*moves,*(c for p,c in group_actions() if p==identity),allow]
        text='\n'.join(' '.join(map(str,row)) for row in data)+'\n'
        return subprocess.check_output([exe],text=True,input=text).splitlines()


def simplify(w):
    result=[]
    for m in w:
        i=len(result)-1
        while i>=0 and result[i]%8!=m%8 and not (allow[16*m+result[i]] and allow[16*result[i]+m]):
            i-=1
        if i>=0 and result[i]%8==m%8:
            a=result.pop(i)
            if a==m: result.insert(i,m^8)
        else:
            result.append(m)
    return result


def solve(macros,other=None):
    # A pure recolouring restores the body without changing any move.
    colors={step(c,solved)[24:]:bytes(c.index(i) for i in identity)+bytes(196)
            for p,c in group_actions() if p==identity}
    require(set(colors)=={f[24:] for f in frames},'body goals')
    renames=[rename_moves(g) for g,(p,c) in enumerate(group_actions()) if step(c,step(solved,p))==solved]
    bank={}
    def add(w):
        x=play(solved,undo(w))
        key=x[:24].translate(colors[x[24:]])
        if key not in bank or (len(w),w)<(len(bank[key]),bank[key]): bank[key]=w
    add([])
    for text in macros:
        word=parse(text)
        for t in renames:
            w=[t[m] for m in word]
            add(w)
            add(undo(w))
    print('short returns',len(bank),sorted(Counter(map(len,bank.values())).items()),flush=True)
    # Conjugate return words when a one-turn set-up still allows
    # restoration by one final turn. Retain only replayable returns.
    endturn={step(f,moves[m^8])[24:]:m for f in frames for m in range(16)}
    for w in list(bank.values()):
        if not w: continue
        perm=play(identity,w)
        for m in range(16):
            state=step(step(solved,moves[m]),perm)
            if state[24:] in endturn:
                v=simplify([m]+w+[endturn[state[24:]]])
                add(v)
                add(undo(v))
    print('after conjugation',len(bank),flush=True)
    tests=[]
    for w in bank.values():
        p=play(identity,w)
        tests.append((w,itemgetter(*p[:24]),colors[step(solved,p)[24:]]))
    answers={}
    misses=[]
    shortest={}
    for r,images in representatives():
        best=bank.get(r)
        if best is None:
            for w,p,c in tests:
                end=bytes(p(r)).translate(c)
                if end not in bank: continue
                candidate=simplify(w+bank[end])
                if r not in shortest or len(shortest[r])>len(candidate):shortest[r]=candidate
                if len(candidate)<=23 and (best is None or len(candidate)<len(best)): best=candidate
        if best is None:
            misses.append(r)
            if other and (other/r.hex()).is_file():best=parse((other/r.hex()).read_text())
        if best is not None:
            require(play(r+solved[24:],best) in frames,'bad combination')
            for y,t in images.items(): answers[y]=[t[m] for m in best]
    print('missing orbits before CPU',len(misses),'rows covered after CPU',len(answers),flush=True)
    # Try the inverse and one-turn conjugates of every short known
    # solution. The matching last turn is determined by its body.
    for w in sorted(list(answers.values()),key=len):
        if len(w)>23: continue
        perm=play(identity,w)
        for m in [-1]+(list(range(16)) if len(w)<=21 else []):
            state=step(solved if m==-1 else step(solved,moves[m]),perm)
            if m==-1:
                v=undo(w)
            elif state[24:] in endturn:
                h=endturn[state[24:]]
                state=step(state,moves[h])
                v=undo([m]+w+[h])
            else:
                continue
            key=state[:24].translate(colors[state[24:]])
            if key in answers: continue
            require(play(key+solved[24:],v) in frames,'inverse extension')
            for g,(p,c) in enumerate(group_actions()):
                if step(c,step(solved,p))==solved:
                    t=rename_moves(g)
                    answers[step(c,step(key,p[:24]))]=[t[j] for j in v]
    print('after extension',len(answers))
    for r in misses:
        if r not in answers and r in shortest:
            w=shortest[r]
            require(play(r+solved[24:],w) in frames,'bad incumbent')
            print('incumbent',r.hex(),len(w),fmt(w))
    for r in misses:
        if r in answers: continue
        words=[simplify(w+answers[key]) for w,p,c in tests
               if (key:=bytes(p(r)).translate(c)) in answers]
        if words:
            best=min(words,key=lambda w:(len(w),w))
            require(play(r+solved[24:],best) in frames,'invalid two-part solution')
            print('composed',r.hex(),len(best),fmt(best))
    return answers,misses


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('output',type=Path)
    p.add_argument('--extra',type=Path)
    p.add_argument('--macros',type=Path)
    a=p.parse_args()
    macros=a.macros.read_text().splitlines() if a.macros else generate()
    answers,misses=solve(macros,a.extra)
    if len(answers)!=11520:
        for r in misses:
            if r not in answers: print('unresolved',r.hex())
        return
    data=gzip.compress(('FTO1 '+solved[24:].hex()+'\n'+
        ''.join(fmt(answers[r])+'\n' for r in sorted(answers))).encode(),mtime=0)
    print(verify(-1,data))
    with a.output.open('xb') as f: f.write(data)


if __name__=='__main__': main()
