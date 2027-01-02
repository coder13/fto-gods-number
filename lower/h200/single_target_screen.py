"""Look up exact targets under all symmetries and replay CPU answers."""
from single_target import *
import csv
from inverse_six_test import conjugate

def cases(src,root):
    root.mkdir(exist_ok=True)
    records={}
    for row in src.read_text().splitlines():
        name=row.split('\t')[0]
        require(re.fullmatch(r'[A-Za-z0-9_-]+',name) and name not in records,'label')
        path=root/(name+'.tsv')
        if path.exists():require(path.read_text()==row+'\n','label collision')
        else:path.write_text(row+'\n')
        i,x,w,s=read_case(path)
        require(len(w)>=24,'input already has a short path')
        records[i]=(path,x,w)
    return records

def screen(records,banks,triples,logs):
    def parse(s):return [convert.move(m) for m in s.split()]
    images={}
    result={}
    for i,(path,x,w) in records.items():
        for p,c in group_actions():
            state=step(c,step(x,p))
            images.setdefault(state,{})[i]=p
    def add(x,w):
        if len(w)>23:return
        for i,p in images.get(x,{}).items():
            if i not in result or len(w)<result[i]['turns']:
                result[i]=check_solution(records[i][0],rename_back(p,w),23)
    for f in banks:
        for row in f.read_text().splitlines():
            s,w=row.split('\t');add(bytes.fromhex(s),[int(m,16) for m in w])
    for f in triples:
        with f.open()as fh:
            for row in csv.DictReader(fh):
                x=play(solved,parse(row['scramble']))
                if x in images:add(x,parse(row['solution']))
    for log in logs:
        lines=log.read_text().splitlines()
        for j in range(0,len(lines)-1,2):
            require(lines[j].startswith('# '),'CPU log format')
            x=play(solved,parse(lines[j][2:]))
            require(x in images,'CPU source')
            if lines[j+1].strip():add(x,parse(lines[j+1]))
    return result

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('cases',type=Path)
    ap.add_argument('out',type=Path)
    for flag in ('bank','triples','log'):ap.add_argument('--'+flag,type=Path,action='append',default=[])
    ap.add_argument('--orientation',type=int,default=0)
    args=ap.parse_args();args.out.mkdir(parents=True,exist_ok=False)
    records=cases(args.cases,args.out/'cases')
    result=screen(records,args.bank,args.triples,args.log)
    names={convert.move(n):n for n in stickers32.moves()}
    maps=[conjugate(p) for p,c in group_actions() if step(c,step(solved,p))==solved]
    with (args.out/'pending.in').open('w')as f,(args.out/'pending.tsv').open('w')as g,(args.out/'answers.tsv').open('w')as t:
        for i,(path,x,u) in records.items():
            if i in result:
                print(i,x.hex(),result[i]['solution'],sep='\t',file=t)
            else:
                ren=maps[args.orientation%len(maps)]
                print(' '.join(names[ren[m]]for m in u),file=f)
                g.write(path.read_text())
    print(len(records),'targets',len(result),'solved',len(records)-len(result),'unresolved')
if __name__=='__main__':main()
