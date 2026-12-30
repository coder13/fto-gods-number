"""Select a compatible alternate 13-turn solution for each return-path primary."""
from collections import Counter
from pathlib import Path
from struct import iter_unpack
from audit_tails import coordinate, turns
from key_pages import SRC, WIDTH, unpack, pad, packed, A
from orbit13 import inverse, prod
from return_keys import OUT, RECORD
from tail_pages import changed, HEADER, END
from triple_keys import codes

PREAMBLE=HEADER.replace('tail_pages.py','return_pairs.py')


def emit(name,entries):
    with changed(SRC/'Keys'/('W'+name+'.lean')):
        print('import Fto.ReturnPair\nimport Fto.Keys.V'+name)
        print(PREAMBLE)
        print(f'def W{name} : Triple := ⟨⟨V{name},0,[],0⟩,')
        print('  '+packed(t[0] for t in entries)+', [')
        print(',\n'.join('  '+packed(c) for c in zip(*(t[1] for t in entries)))+'],')
        print(',\n'.join('  '+packed(t[j] for t in entries) for j in range(2,7))+'⟩')
        print(f'theorem W{name}OK : W{name}.direct = true := by decide +kernel')
        print(END)


def main():
    table=codes()
    identity=bytes(range(12))
    tweaks={p:m for m in reversed(A) for p in [bytes(turns[m](identity))]}
    # A 12-turn second word can absorb a first A turn. Move its
    # inverse to the start of the solution to preserve the endpoint.
    options=[{} for _ in range(12)]
    for top in (13,12):
        data=(OUT/f'tails-{top}-1-11.bin').read_bytes()
        for k,b,a,w,f,mask in iter_unpack('<B12sQQBI',data):
            options[k].setdefault(b,[]).append((a,w,f))
    names=[]
    def select(a,w,f,extra):
        p=coordinate(a)[0]
        for v,y,g in extra:
            r=prod(inverse(coordinate(v)[0]),p)
            if r in table:
                return unpack(v),unpack(y),g,table[r],len(unpack(y))
            if y>>48==1:
                for u,m in tweaks.items():
                    t=prod(inverse(u),r)
                    if t in table:
                        return unpack(v)+bytes([m]),bytes([m^8])+unpack(y),g,table[t],'shift'
        return unpack(a),unpack(w),f,(0,0,0,0),'miss'
    all_counts=Counter()
    for k in range(1,12):
        entries=[]
        counts=Counter()
        for b,a,w,f in RECORD.iter_unpack((OUT/f'key{k}-12.bin').read_bytes()):
            if w>>48!=1:
                continue
            shift,word,g,bits,kind=select(a,w,f,options[k].pop(b,[]))
            counts[kind]+=1
            cols=bytes(A.index(x)+16*y for x,y in zip(pad(shift,13),pad(word,13)))
            assert len(cols)==13
            entries.append((g,cols,int(kind!='miss'),*bits))
        assert not options[k]
        all_counts.update(counts)
        print('ring',k,'keys',len(entries),'marked',len(entries)-counts['miss'],flush=True)
        for j in range(0,len(entries),WIDTH):
            name=f'{k:02}_{j//WIDTH}'
            emit(name,entries[j:j+WIDTH])
            names.append('W'+name)
    total=sum(all_counts.values())
    assert total==453289
    good=total-all_counts['miss']
    print('direct12',all_counts[12],'shifted12',all_counts['shift'],'direct13',all_counts[13])
    print('keys',total,'marked',good,'unmarked',total-good,'outstanding',32*(total-good))
    with changed(SRC/'ReturnPairList.lean'):
        for name in names:
            print('import Fto.Keys.'+name)
        print('import Fto.ReturnTwelveList')
        print(PREAMBLE)
        print('namespace ReturnTwelve')
        print('def pairs : List Triple := ['+', '.join(names)+']')
        print('theorem linked : pairs.map Triple.main = pages := by rfl')
        print('theorem valid : pairs.all Triple.direct = true := by')
        print('  simp only [pairs,List.all_cons,List.all_nil,Bool.and_self,')
        print('    '+', '.join(n+'OK' for n in names)+']')
        print('end ReturnTwelve')
        print(END)


if __name__=='__main__':
    main()
