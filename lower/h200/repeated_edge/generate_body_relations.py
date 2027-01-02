"""Generate the Lean kernel certificate for six-turn physical body relations."""
import argparse,subprocess,tempfile
from pathlib import Path
from corner_kernel_report import identity,moves,allow

def word(n,w):
    return '['+','.join(f'(Fin.ofNat 16 {w>>(4*j)&15})' for j in reversed(range(n)))+']'

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('output',type=Path);a=p.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        d=Path(tmp);model=d/'model';model.write_bytes(identity+b''.join(moves)+allow)
        exe=d/'scan'
        subprocess.run(['c++','-O3','-std=c++17',str(Path(__file__).with_name('corner_kernel_scan.cpp')),'-o',exe],check=True)
        subprocess.run([exe,model,'6',d/'pairs'],check=True)
        pairs=[tuple(map(int,l.split())) for l in (d/'pairs').read_text().splitlines()]
    text='import Fto.Lower.BodyRewrite\nnamespace Fto.Lower.BodyRelations\nopen Fto BodyRewrite\nset_option maxRecDepth 100000\nset_option maxHeartbeats 200000000\ndef pairs : List (List Move × List Move) := [\n'+',\n'.join('  ('+word(a,b)+','+word(c,d)+')' for a,b,c,d in pairs)+'\n]\ntheorem checked : ∀ p ∈ pairs, ∀ i : Site, 24 ≤ i.val → trace p.1 i = trace p.2 i := by\n  decide +kernel\nend Fto.Lower.BodyRelations\n#print axioms Fto.Lower.BodyRelations.checked\n'
    a.output.write_text(text)
if __name__=='__main__':main()
