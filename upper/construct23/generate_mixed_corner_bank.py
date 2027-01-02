"""Generate the kernel certificate for all labelled-body-fixed bank words ≤15.

The input is pinned. Generated values are untrusted hints until checked.
"""
import gzip
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "lower/h200"))
from model import identity, play, solved


def main():
    source = ROOT / "lower/h200/center-fibers-audit/corner-certificate.json.gz"
    assert hashlib.sha256(source.read_bytes()).hexdigest() == (
        "3d775ec2b4a78e76f87546c68b512149c12b4ae8838c904c803907c31c9d6912"
    )
    with gzip.open(source, "rt") as f:
        rows = json.load(f)["solutions"]
    entries = []
    for text in rows.values():
        word = [int(c, 16) for c in text]
        if len(word) > 15:
            continue
        p = play(identity, word)
        if p[24:] != identity[24:]:
            continue
        corner = play(solved, word)[:24]
        assert all(c < 8 for c in corner)
        sig = 0
        for c in corner:
            sig = 8 * sig + c
        entries.append((sig, word))
    entries.sort()
    assert len({sig for sig, _ in entries}) == len(entries)
    chunks = [entries[i:i+32] for i in range(0, len(entries), 32)]
    source = """import MixedCornerWordsCore
namespace Fto.Construct23.MixedCornerWords
open Fto
"""
    for i, chunk in enumerate(chunks):
        source += f"def group{i} : List Entry := [\n"
        source += ",\n".join(
            "([%s], %s)" % (",".join(map(str, w)), sig) for sig, w in chunk
        ) + "\n]\n"
    source += "def groups : List (List Entry) := [" + ",".join(
        f"group{i}" for i in range(len(chunks))
    ) + "]\ndef entries : List Entry := groups.flatten\n"
    source += "end Fto.Construct23.MixedCornerWords\n"
    (HERE / "MixedCornerWordsData.lean").write_text(source)

    for batch in range((len(chunks)+7)//8):
        ids = list(range(batch*8, min((batch+1)*8, len(chunks))))
        source = """import MixedCornerWordsData
namespace Fto.Construct23.MixedCornerWords
set_option maxRecDepth 100000
set_option maxHeartbeats 0
"""
        for i in ids:
            source += f"theorem check{i} : (group{i}.all fun e => decide (valid e)) = true := by decide +kernel\n"
        source += "end Fto.Construct23.MixedCornerWords\n"
        (HERE / f"MixedCornerChecks{batch}.lean").write_text(source)


if __name__ == "__main__":
    main()
