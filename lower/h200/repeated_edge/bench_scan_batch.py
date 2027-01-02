"""CPU oracle comparison for the batched scanner on the approved fixture."""
import argparse, hashlib, json, statistics, subprocess, tarfile, tempfile, time
from pathlib import Path

HERE=Path(__file__).resolve().parent

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('archive',type=Path)
    p.add_argument('report',type=Path)
    a=p.parse_args()
    assert not a.report.exists()
    with tempfile.TemporaryDirectory() as tmp:
        root=Path(tmp)
        with tarfile.open(a.archive,'r:xz') as t:
            for ds in ('248862','99549'):
                (root/ds).mkdir()
                for n in ('input.bin','tokens.bin','oracle.txt'):
                    member=t.getmember(ds+'/'+n)
                    assert member.isfile()
                    (root/ds/n).write_bytes(t.extractfile(member).read())
        for name in ('scan_replay','scan_replay_batch'):
            subprocess.run(['c++','-x','c++','-O3','-std=c++17',str(HERE/(name+'.cu')),
                            '-o',str(root/name)],check=True)
        jobs=[(root/d,b) for d in ('248862','99549') for b in (0,1)]
        manifest=root/'jobs.tsv'
        manifest.write_text(''.join(f'{d}/input.bin\t{b}\t{d}/tokens.bin\t{d}/batch{b}.txt\n' for d,b in jobs))
        times={'serial':[],'batch':[]}
        for repeat in range(3):
            for mode in (('batch','serial') if repeat%2==0 else ('serial','batch')):
                start=time.perf_counter()
                if mode=='batch':
                    subprocess.run([root/'scan_replay_batch',manifest],check=True)
                else:
                    for d,b in jobs:
                        subprocess.run([root/'scan_replay',d/'input.bin',str(b),d/'tokens.bin',
                                        d/f'single{b}.txt'],check=True)
                times[mode].append(time.perf_counter()-start)
            for d,b in jobs:
                assert (d/f'batch{b}.txt').read_bytes()==(d/f'single{b}.txt').read_bytes()
                if b==0:
                    assert (d/'batch0.txt').read_bytes()==(d/'oracle.txt').read_bytes()
        # A mismatched immutable core must be rejected before any output.
        bad=root/'bad.bin';raw=bytearray((jobs[0][0]/'input.bin').read_bytes())
        raw[28*60]^=1;bad.write_bytes(raw)
        bad_manifest=root/'bad.tsv'
        d=jobs[0][0]
        bad_manifest.write_text(f'{d}/input.bin\t0\t{d}/tokens.bin\t{root}/a\n'
                                f'{bad}\t0\t{d}/tokens.bin\t{root}/b\n')
        rejected=subprocess.run([root/'scan_replay_batch',bad_manifest],capture_output=True).returncode!=0
        assert rejected
        result=dict(cpu_only=True,jobs=4,source_files=2,repeats=3,seconds=times,
                    median_serial_over_batch=statistics.median(times['serial'])/statistics.median(times['batch']),
                    exact_output_comparisons=4,immutable_mismatch_rejected=rejected,
                    fixture_sha256=hashlib.file_digest(a.archive.open('rb'),'sha256').hexdigest(),
                    scope='CPU scanner only. CUDA path has not been compiled or timed in this test.')
        a.report.write_text(json.dumps(result,indent=2)+'\n')
        print(json.dumps(result,indent=2))
if __name__=='__main__':main()
