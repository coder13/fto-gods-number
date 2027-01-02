"""Complete kernel receipt linkage for the frozen 205 indexed targets."""
from pathlib import Path
import hashlib, json, os, re, subprocess, time
from emit_lift78 import emit
ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT/"upper/construct23"
OUT = BASE/"indexed-kernel205"

def sha(b): return hashlib.sha256(b).hexdigest()

def main():
    targets = {r["index"]:r for r in json.loads((BASE/"join205-verified/join205.json").read_text())}
    manifests = [
        ("lift78-audit","lean"), ("lift102-audit","lean"), ("lift118-audit","lean"),
        ("lift125-audit","Batcha6ce3f5573dd"),
        ("join205-verified","Batch0911b0b0b159")]
    links = {}
    def link(folder, checks):
        for entry in checks:
            path = folder/entry["file"]
            raw = path.read_bytes()
            assert sha(raw) == entry["sha256"], path
            text = raw.decode()
            assert "sorry" not in text
            states = dict((int(i),int(h,16).to_bytes(60,"little").hex()) for i,h in
                          re.findall(r"def s(\d+) : State := readSite 0x([0-9a-f]+)",text))
            proofs = set(map(int,re.findall(r"theorem receipt(\d+) : within s\d+ 23",text)))
            assert states.keys() == proofs, path
            for i in proofs & targets.keys():
                assert states[i] == targets[i]["state"], (path,i)
                links[i] = dict(file=str(path.relative_to(ROOT)),sha256=sha(raw))
    for name, sub in manifests:
        d = BASE/name
        link(d/sub,json.loads((d/"lean-audit.json").read_text()))
    missing = sorted(targets.keys()-links.keys())
    OUT.mkdir(exist_ok=True)
    checks_path = OUT/"lean-audit.json"
    dest = OUT/"lean"
    dest.mkdir(exist_ok=True)
    checks = []
    env = dict(os.environ,PATH="/private/tmp/fto-lean-4.37.1/bin:"+os.environ["PATH"])
    for k in range(0,len(missing),6):
        p = dest/f"Part{k//6}.lean"
        p.write_text(emit([targets[i] for i in missing[k:k+6]],k//6).replace("Lift78","Indexed205"))
        t = time.monotonic()
        r = subprocess.run(["lake","env","lean","-j1",str(p)],cwd=ROOT/"lean",env=env,
                           text=True,capture_output=True)
        assert r.returncode == 0 and "sorryAx" not in r.stdout+r.stderr, (p,r.stdout,r.stderr)
        checks.append(dict(file=p.name,sha256=sha(p.read_bytes()),
                           seconds=round(time.monotonic()-t,3),output=r.stdout.strip()))
    checks_path.write_text(json.dumps(checks,indent=2)+"\n")
    link(dest,checks)
    assert links.keys() == targets.keys()
    report = dict(targets=len(targets),new_receipts=len(missing),new_indices=missing,
                  links={str(i):links[i] for i in sorted(links)},
                  scope="All 205 join205 full states have direct Lean within-23 receipts. No claim for other indexed targets.")
    (OUT/"audit.json").write_text(json.dumps(report,indent=2)+"\n")
    print("Linked",len(links),"kernel receipts; newly checked",len(missing))

if __name__ == "__main__":
    main()
