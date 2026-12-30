"""Generate a sorted union certificate over four or five streams."""
from pathlib import Path

from key_pages import SRC, WIDTH, packed
from merge_keys import feed
from return_keys import OUT, RECORD
from tail_pages import changed, HEADER, END

TARGET=SRC/'Interleaved'
PREAMBLE=HEADER.replace('tail_pages.py','return_merge.py')
SOURCES=['KeyBatch.pages','Sparse.pages','ReturnShort.pages','ReturnTwelve.pages']


def prepare(extra=None):
    count=5 if extra else 4
    runs=[]
    base=[0]*count
    for k in range(1,12):
        rows=[]
        for i,root in enumerate((Path('.'),OUT)):
            data=(root/f'key{k}-12.bin').read_bytes()
            rows.extend((b,2*i+int(w>>48==1)) for b,a,w,f in RECORD.iter_unpack(data))
        if extra:
            rows.extend((b,4) for b in extra[k])
        rows.sort()
        assert all(x[0]!=y[0] for x,y in zip(rows,rows[1:]))
        sizes=[(sum(v==h for _,v in rows)+WIDTH-1)//WIDTH for h in range(count)]
        runs.append((k,rows,base,sizes))
        base=[i+j for i,j in zip(base,sizes)]
    offsets=[sum(base[:i]) for i in range(count)]
    print('input page counts',base)
    return runs,offsets


def main(extra=None):
    count=5 if extra else 4
    stem,ns,prefix=('Thirteen','Thirteen','T') if extra else ('Return','ReturnUnion','J')
    sources=SOURCES+(['Thirteen.pages'] if extra else [])
    TARGET.mkdir(exist_ok=True)
    runs,start=prepare(extra)
    names=[]
    total=0
    with changed(SRC/(stem+'Sources.lean')):
        print('import Fto.ManyMerge\nimport Fto.ReturnShortList\nimport Fto.ReturnTwelveList')
        if extra:
            print('import Fto.ThirteenList')
        print(PREAMBLE)
        print('namespace '+ns)
        print('def sources : Feed.Source := ⟨'+' ++ '.join(sources)+',by decide +kernel⟩')
        print('end '+ns)
        print(END)
    for k,rows,base,sizes in runs:
        orig=[0]*count
        for i in range(0,len(rows),WIDTH):
            name=f'{prefix}{k:02}_{i//WIDTH}'
            names.append(name)
            group=rows[i:i+WIDTH]
            with changed(TARGET/(name+'.lean')):
                print('import Fto.'+stem+'Sources')
                print(PREAMBLE)
                print('namespace '+ns)
                print(f'def {name} : ManyMerge sources := ⟨{len(group)},{k},[')
                refs=[]
                for h in range(count):
                    indices=[j for j,(_,v) in enumerate(group) if v==h]
                    if not indices:
                        continue
                    p,q,skip,lo,hi=feed(indices,orig[h],sizes[h])
                    pos=start[h]+base[h]
                    orig[h]+=len(indices)
                    flags=packed(int(v==h) for _,v in group)
                    refs.append(f'  (⟨{pos+p},{pos+q},{skip},{lo},{hi}⟩,{flags})')
                print(',\n'.join(refs)+'],')
                print(f'  {packed(group[0][0])},{packed(group[-1][0])}⟩')
                print(f'theorem {name}OK : {name}.ok = true := by decide +kernel')
                print('end '+ns)
                print(END)
        total+=sum(orig)
    with changed(SRC/(stem+'Merge.lean')):
        for name in names:
            print('import Fto.Interleaved.'+name)
        print(PREAMBLE)
        print('namespace '+ns)
        if extra:
            print('set_option maxRecDepth 32768')
            print('set_option shiftLeft.threshold 2000000')
        proof='mergedChecked' if extra else 'checked'
        print('def merged : List (ManyMerge sources) := ['+', '.join(names)+']')
        print(f'theorem {proof} : merged.all ManyMerge.ok = true := by')
        print('  simp only [merged,List.all_cons,List.all_nil,Bool.and_self,')
        print('    '+', '.join(n+'OK' for n in names)+']')
        print('theorem sorted : merged.Pairwise (fun m u => m.separate u = true) := by decide +kernel')
        print('theorem size : (merged.map ManyMerge.n).sum = (sources.val.map Page.count).sum := by decide +kernel')
        print('theorem nodup : (sources.val.flatMap Page.entries).Nodup :=')
        print(f'  ManyMerge.noDuplicates {proof} sorted size')
        print('end '+ns)
        print(END)
    print('sorted pages',len(names),'keys',total)


if __name__=='__main__':
    main()
