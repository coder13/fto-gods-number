"""Regenerate the case-33 body witnesses, independent ledger and Lean input."""
import gzip
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from emit_lean_family import generate_body
from ledger import verify
from model import solved,require
from order_six import ROOT
from six_collect import arrange,example,lifted,model,orbits,reconstruct

def verify_body():
    bank=ROOT/'six-body33'
    t=example()
    with TemporaryDirectory() as name:
        tmp=Path(name)
        edges,cs=model(tmp)
        variants=lifted({0:t})
        reps=orbits(t,cs)
        inverse=arrange(tmp,t,cs,variants,reps)
        path=tmp/'matches'
        path.write_bytes(gzip.decompress((bank/'matches.gz').read_bytes()))
        words=reconstruct(tmp,path,t,cs,edges,variants,reps,inverse)
        require(words==(bank/'words.tsv').read_text(),'changed midpoint words')
        new=tmp/'ledger.txt.gz'
        subprocess.run([sys.executable,'-B',Path(__file__).with_name('six_close.py'),
                        *(bank/(x+'.tsv') for x in ('words','fixed','cpu','deeper')),
                        '--ledger',new],check=True)
        data=(bank/'ledger.txt.gz').read_bytes()
        require(gzip.decompress(data)==gzip.decompress(new.read_bytes()),'ledger mismatch')
        record=verify(-1,data)
        require(bytes.fromhex(record[2])==t[24:],'wrong body')
        stem='Neighbor'+record[1][:16]
        generate_body(stem,data,tmp,solved[:24]+t[24:],description='neighbour ledger '+record[1])
        for file in tmp.glob(stem+'*.lean'):
            frozen=ROOT.parents[2]/'lean/Fto/Examples'/file.name
            require(file.read_bytes()==frozen.read_bytes(),'changed Lean input '+file.name)
        compact=subprocess.check_output([sys.executable,'-B',Path(__file__).with_name('emit_orbit_batch.py'),
                                         bank/'ledger.txt.gz'])
        require(compact==(ROOT.parents[2]/'lean/Fto/Examples/BodyOrbit.lean').read_bytes(),
                'changed compact Lean input')
        print('verified complete body',stem)

if __name__=='__main__':verify_body()
