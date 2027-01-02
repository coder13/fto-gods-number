"""Record per-target solve/replay time, lengths and remaining full states."""
import argparse
from collections import Counter
import re
from pathlib import Path

def main(folder,log):
    targets=dict(l.split() for l in (folder/'targets.tsv').open())
    words=dict(l.split() for l in (folder/'direct-3s.tsv').open())
    times={}
    for line in log.read_text().splitlines():
        m=re.fullmatch(r'([0-9a-f]{64}) (True|False) ([0-9.]+)',line)
        if m:
            a,ok,t=m.groups()
            assert a not in times and (a in words)==(ok=='True')
            times[a]=float(t)
    assert set(times)==set(targets)
    screen='id\tstatus\tlength\tseconds\n'
    missing=''
    for a in sorted(targets):
        w=words.get(a)
        screen+=f'{a}\t{"solved" if w else "unknown"}\t{len(w) if w else "-"}\t{times[a]:.3f}\n'
        if not w: missing+=f'{a}\t{targets[a]}\n'
    (folder/'screen.tsv').write_text(screen)
    (folder/'unsolved.tsv').write_text(missing)
    print('targets',len(targets),'solved',len(words),'unknown',len(targets)-len(words),
          'lengths',dict(sorted(Counter(map(len,words.values())).items())),
          'sum timed seconds',round(sum(times.values()),3))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('folder',type=Path);p.add_argument('log',type=Path)
    a=p.parse_args();main(a.folder,a.log)
