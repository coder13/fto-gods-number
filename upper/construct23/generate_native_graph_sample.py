"""Generate the Lean replay data from the audited sample JSON on stdout.

Usage: python3 -B generate_native_graph_sample.py native-graph-sample.json
"""
import json
import sys

z = json.load(open(sys.argv[1]))
rs, src = z['records'], z['sources']
assert len(src) == 6 and len(rs) == 96
by = {(r['source'], r['slot']): r for r in rs}
assert len(by) == 96

def natlist(xs):
    return '#[' + ','.join(map(str, xs)) + ']'

def edge(s):
    assert len(s) == 12 and len(set(s)) == 12
    return natlist(int(c, 16) for c in s)

rows = [by[i, 0]['edge'] for i in src]
s = '''import Fto.Symmetry

/-! Small archived graph replay. The sample is not a census certificate. -/
namespace Fto.Construct23.NativeGraphSample
open Fto

def site (j : Fin 12) : Site := Fin.ofNat 60 (24+j.val)
private theorem site_val (j : Fin 12) : (site j).val = 24+j.val := by
  change (24+j.val)%60 = _
  omega

'''
s += 'private def sourceRows : Array (Array Nat) := #[' + ','.join(map(edge, rows)) + ']\n'
s += 'private def destinations : Array (Array Nat) := #[' + ','.join(edge(by[i,a]['destination']) for i in src for a in range(16)) + ']\n'
s += 'private def symmetries : Array (Nat × Nat) := #[' + ','.join('(%d,%d)' % tuple(by[i,a]['symmetry']) for i in src for a in range(16)) + ']\n'
s += 'private def moves : Array Nat := ' + natlist(by[src[0],a]['move'] for a in range(16)) + '\n'
s += '''private def offset (i : Fin 6) (a : Fin 16) := 16*i.val+a.val
def move (a : Fin 16) : Move := Fin.ofNat 16 (moves[a.val]!)
def sym (i : Fin 6) (a : Fin 16) : Symmetry.Index :=
  let p := symmetries[offset i a]!
  (Fin.ofNat 12 p.1, Fin.ofNat 48 p.2)
def source (i : Fin 6) (j : Fin 12) := 24 + sourceRows[i.val]![j.val]!
def dest (i : Fin 6) (a : Fin 16) (j : Fin 12) :=
  24 + destinations[offset i a]![j.val]!
private def pull (i : Fin 6) (a : Fin 16) (j : Fin 12) : Fin 12 :=
  Fin.ofNat 12 ((src (move a) (Symmetry.pos (sym i a) (site j))).val - 24)

set_option maxHeartbeats 8000000 in
private theorem tables : ∀ i a j,
    (src (move a) (Symmetry.pos (sym i a) (site j))).val = 24 + (pull i a j).val ∧
    Symmetry.col (sym i a) (source i (pull i a j)) = dest i a j := by
  decide +kernel

/-- Each archived arc has the claimed physical edge endpoint after applying
    its recorded move and common symmetry. No assumptions on other sites. -/
theorem replay (i : Fin 6) (a : Fin 16) (s : State)
    (h : ∀ j, s (site j) = source i j) (j : Fin 12) :
    Symmetry.act (sym i a) (step s (move a)) (site j) = dest i a j := by
  have hp : src (move a) (Symmetry.pos (sym i a) (site j)) = site (pull i a j) := by
    apply Fin.ext
    rw [site_val]
    exact (tables i a j).1
  change Symmetry.col (sym i a) (s (src (move a) (Symmetry.pos (sym i a) (site j)))) = _
  rw [hp, h]
  exact (tables i a j).2

#print axioms replay
end Fto.Construct23.NativeGraphSample
'''
print(s, end='')
