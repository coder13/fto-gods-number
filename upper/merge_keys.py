"""Certify a sorted union by giving displacements from two sorted input streams."""
from pathlib import Path
from struct import iter_unpack
from key_pages import SRC, WIDTH, packed
from tail_pages import changed, HEADER, END

OUT=SRC/'Merged'


def feed(xs,origin,pages):
    if origin>=pages*WIDTH:
        assert not xs
        origin=0
    p,start=divmod(origin,WIDTH)
    q=min(p+1,pages-1)
    delta=[i-j for j,i in enumerate(xs)] or [0]
    assert max(delta)<16384 and min(delta)>=0
    lo=packed(d%256 for d in delta)
    hi=packed(d//256 for d in delta)
    return p,q,start,lo,hi


def main():
    OUT.mkdir(exist_ok=True)
    base=[0,0]
    names=[]
    total=0
    header=HEADER.replace('tail_pages.py','merge_keys.py')
    for k in range(1,12):
        raw=Path(f'key{k}-12.bin').read_bytes()
        entries=[(b,int(w>>48==1)) for b,_,w,_ in iter_unpack('<12sQQB',raw)]
        assert entries==sorted(entries)
        pages=[(sum(v==kind for _,v in entries)+WIDTH-1)//WIDTH for kind in range(2)]
        origin=[0,0]
        for a in range(0,len(entries),WIDTH):
            group=entries[a:a+WIDTH]
            name=f'M{k:02}_{a//WIDTH}'
            names.append(name)
            with changed(OUT/(name+'.lean')):
                print('import Fto.Merge')
                print(header)
                print(f'def {name} : Merge := ⟨{len(group)},')
                for kind in range(2):
                    indices=[i for i,(_,v) in enumerate(group) if v==kind]
                    p,q,skip,lo,hi=feed(indices,origin[kind],pages[kind])
                    origin[kind]+=len(indices)
                    print(f'  ⟨{p+base[kind]},{q+base[kind]},{skip},{lo},{hi}⟩,')
                print('  '+packed(v for _,v in group)+',')
                print(f'  {packed(group[0][0])},{packed(group[-1][0])}⟩')
                print(f'theorem {name}OK : {name}.ok = true := by decide +kernel')
                print(END)
        base=[a+b for a,b in zip(base,pages)]
        total+=sum(origin)
    assert total==1183784 and base==[58,58]
    with changed(SRC/'MergeList.lean'):
        for name in names:
            print('import Fto.Merged.'+name)
        print(header)
        print('namespace Union')
        print('def pages : List Merge := ['+', '.join(names)+']')
        print('theorem checked : pages.all Merge.ok = true := by')
        print('  simp only [pages,List.all_cons,List.all_nil,Bool.and_self,')
        print('    '+', '.join(n+'OK' for n in names)+']')
        print('theorem count : (pages.map Merge.n).sum = 1183784 := by decide +kernel')
        print('theorem sorted : pages.Pairwise (fun m u => m.separate u = true) := by decide +kernel')
        print('end Union')
        print(END)
    print('input pages',base,'merged pages',len(names),'keys',total)


if __name__=='__main__':
    main()
