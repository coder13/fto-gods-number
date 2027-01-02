"""Count an upper bound for one short center action anywhere in a scramble."""
import argparse
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from model import require


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("output", type=Path)
    a = p.parse_args()
    require(not a.output.exists(), "fresh output")
    raw = (HERE.parent/"results/center-kernel-v1/trace-audited.json").read_bytes()
    c = json.loads(raw)
    k = c["by_min_length"]
    require(not any(k[:10]) and k[10:13] == [5136,6736,93084] and
            c["independent_action_replays"] == sum(k), "audited kernel census")
    n = [1] + [16*14**(i-1) for i in range(1,14)]
    def pairs(b):
        return sum(n[i]*n[j] for i in range(b+1) for j in range(b+1-i))
    counts = {str(b):pairs(b) for b in (11,12,13)}
    cap = sum(n) + 3*sum(k[d]*pairs(23-d) for d in (10,11,12))
    domain = 2759049216000*136604160000
    fraction = Fraction(12*cap, domain)
    require(cap == 274195737287563287845 and fraction < Fraction(1,100), "bound")
    out = dict(word_layers=n, pair_counts=counts, kernel_counts=k[10:13],
        plain_count=sum(n), fixed_frame_upper=cap, fixed_frame_domain=domain,
        twelve_frame_upper=12*cap, fraction=float(fraction),
        fraction_numerator=fraction.numerator, fraction_denominator=fraction.denominator,
        census_sha256=sha256(raw).hexdigest(),
        scope="One inventoried center action at an arbitrary position, with "
              "same-face-normalized segments on either side and total length <=23. "
              "Includes plain segments <=13. Counts outputs with multiplicity. "
              "Domain and kernel census are computational inputs. "
              "Does not bound unrestricted scrambles.")
    a.output.write_text(json.dumps(out, indent=2)+"\n")
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
