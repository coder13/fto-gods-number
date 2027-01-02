"""Recompute the inventory bound for the restricted interleaved center join."""
import argparse
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from model import allow, require


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("output", type=Path)
    a = p.parse_args()
    require(not a.output.exists(), "fresh output")
    source = HERE.parent/"results/center-kernel-v1/trace-audited.json"
    raw = source.read_bytes()
    census = json.loads(raw)
    k = census["by_min_length"]
    require(not any(k[:10]) and k[10:13] == [5136,6736,93084] and
            census["independent_action_replays"] == sum(k), "kernel inventory")
    layers = [1]
    v = [1]*16
    for depth in range(1,7):
        if depth > 1:
            v = [sum(v[i] for i in range(16) if allow[16*i+j]) for j in range(16)]
        layers.append(sum(v))
    require(layers == [1,16,208,2688,34752,449280,5808384], "half inventory")
    n = sum(layers)
    short = n*n - layers[6]**2
    cap = n*n + 3 * (n*n * (k[10]+k[11]) + short*k[12])
    domain = 2759049216000 * 136604160000
    fraction = Fraction(12*cap,domain)
    require(cap == 3057410596101854517 and fraction < Fraction(1,10000), "arithmetic")
    report = dict(half_layers=layers, half_count=n, short_pairs=short,
        kernel_counts=k[10:13], fixed_frame_upper=cap, fixed_frame_domain=domain,
        twelve_frame_upper=12*cap, fraction_numerator=fraction.numerator,
        fraction_denominator=fraction.denominator, fraction=float(fraction),
        source_sha256=sha256(raw).hexdigest(),
        scope="Upper bound for two normalized halves of depth <=6 with one "
              "inventoried center action in any of three slots, at total cost <=23. "
              "Domain uses the project's computational legal-product census. "
              "No bound on unrestricted solutions.")
    a.output.write_text(json.dumps(report,indent=2)+"\n")
    print(json.dumps(report,indent=2))


if __name__ == "__main__":
    main()
