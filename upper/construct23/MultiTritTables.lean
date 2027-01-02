import MultiTritPriced

/-! Export the exact physical position and color maps used by
    `MultiTritSymmetry` for the separate native overlap audit. -/
open Fto

def framesForAudit : List Symmetry.Index := (List.finRange 12).flatMap fun r =>
  (List.finRange 48).map fun c => (r,c)

def auditPositions := framesForAudit.map fun g =>
  (List.finRange 12).map fun j => (Symmetry.pos g (Fin.ofNat 60 (24+j.val))).val

def auditColors := framesForAudit.map fun g => (List.range 60).map (Symmetry.col g)

#eval IO.FS.writeFile "/private/tmp/fto-multitrit-symtables.json"
  ("[" ++ toString auditPositions ++ "," ++ toString auditColors ++ "]")

def auditMovePositions := (List.finRange 16).map fun m =>
  (List.finRange 12).map fun j => (src m (Fin.ofNat 60 (24+j.val))).val

#eval IO.FS.writeFile "/private/tmp/fto-multitrit-moves.json" (toString auditMovePositions)
