#!/bin/bash
set -eo pipefail
d=results/global-reverse3/dense15
q=$d/repair1
w=$(dirname "$0")
test ! -e "$w/proof"
python3 -B global_checker_panel_family.py $w/proof $d/added.tsv.gz $d/body3/direct3.tsv $d/repair7/added.tsv $q/p{1,2,3}/hits.tsv $q/refill.tsv $d/repair5/r{1,2,3}.tsv $d/repair4/r{1,2,3,4}.tsv $d/repair4/refill.tsv $d/repair8/r{1,2,3}.tsv $w/r*.tsv
python3 -B "$w/check.py"
lean -j1 "$w/proof/PanelEight.lean"
