import Family14
import Family16
import Family38
import Family39
import Family40
import Family41
import Family45
import Family46
import Family49
import Family50
import Family52
import Family53
import Family63
import Family64
import Family65
import Family66
import Family86
import Family90
import Family93
import Family108
import Family110
import Family111
import Family116
import Family117
import Family120
import Family121
import Family123
import Family124
import Family132
import Family133
import Family138
import Family139
import Family158
import Family159
import Family162
import Family164
import Family177
import Family178
import Family180
import Family181
import Family184
import Family186
import Family188
import Family189
import Family198
import Family199
import Family202
import Family203
import Family213
import Family214
import Family215
import Family217
import Family221
import Family223
import Family227
import Family228
import Family229
import Family231
import Family233
import Family248
import Family250
import Family251
import Family271
import Family280
import Family281
import Family333
import Family342
import Family351
import Family370
import Family380
import Family388
import Family402
import Family403
import Family413
import Family423
import Family424
import Family425
import Family430
import Family431
import Family435
import Family436
import Family437
import Family438
import Family441
import Family443
import Family450
import Family453
import Family454
import Family455
import Family456
import Family469
import Family475
import Family476
import Family480
import Family489
import Family491
import Family493
import Family495
import Family496
import Family497
import Family498
import Family501
import Family503
import Family506
import Family508
import Family510
import Family511
import Family513
import Family514
import Family516
import Family549
import Family551
import Family567
import Family579
import Family605
import Family608
import Family611
import Family621
import Family623
import Family627
import Family630
import Family632
import Family636
import Family644
import Family648
import Family650
import Family656
import Family658
import Family659
import Family662

/-! The certified family union. The global covering obligation remains explicit. -/
namespace Fto.Construct23Pooled
set_option maxRecDepth 30000
set_option maxHeartbeats 500000000

def bases : List State := [
  Fto.Examples.Construct23Family14.base,
  Fto.Examples.Construct23Family16.base,
  Fto.Examples.Construct23Family38.base,
  Fto.Examples.Construct23Family39.base,
  Fto.Examples.Construct23Family40.base,
  Fto.Examples.Construct23Family41.base,
  Fto.Examples.Construct23Family45.base,
  Fto.Examples.Construct23Family46.base,
  Fto.Examples.Construct23Family49.base,
  Fto.Examples.Construct23Family50.base,
  Fto.Examples.Construct23Family52.base,
  Fto.Examples.Construct23Family53.base,
  Fto.Examples.Construct23Family63.base,
  Fto.Examples.Construct23Family64.base,
  Fto.Examples.Construct23Family65.base,
  Fto.Examples.Construct23Family66.base,
  Fto.Examples.Construct23Family86.base,
  Fto.Examples.Construct23Family90.base,
  Fto.Examples.Construct23Family93.base,
  Fto.Examples.Construct23Family108.base,
  Fto.Examples.Construct23Family110.base,
  Fto.Examples.Construct23Family111.base,
  Fto.Examples.Construct23Family116.base,
  Fto.Examples.Construct23Family117.base,
  Fto.Examples.Construct23Family120.base,
  Fto.Examples.Construct23Family121.base,
  Fto.Examples.Construct23Family123.base,
  Fto.Examples.Construct23Family124.base,
  Fto.Examples.Construct23Family132.base,
  Fto.Examples.Construct23Family133.base,
  Fto.Examples.Construct23Family138.base,
  Fto.Examples.Construct23Family139.base,
  Fto.Examples.Construct23Family158.base,
  Fto.Examples.Construct23Family159.base,
  Fto.Examples.Construct23Family162.base,
  Fto.Examples.Construct23Family164.base,
  Fto.Examples.Construct23Family177.base,
  Fto.Examples.Construct23Family178.base,
  Fto.Examples.Construct23Family180.base,
  Fto.Examples.Construct23Family181.base,
  Fto.Examples.Construct23Family184.base,
  Fto.Examples.Construct23Family186.base,
  Fto.Examples.Construct23Family188.base,
  Fto.Examples.Construct23Family189.base,
  Fto.Examples.Construct23Family198.base,
  Fto.Examples.Construct23Family199.base,
  Fto.Examples.Construct23Family202.base,
  Fto.Examples.Construct23Family203.base,
  Fto.Examples.Construct23Family213.base,
  Fto.Examples.Construct23Family214.base,
  Fto.Examples.Construct23Family215.base,
  Fto.Examples.Construct23Family217.base,
  Fto.Examples.Construct23Family221.base,
  Fto.Examples.Construct23Family223.base,
  Fto.Examples.Construct23Family227.base,
  Fto.Examples.Construct23Family228.base,
  Fto.Examples.Construct23Family229.base,
  Fto.Examples.Construct23Family231.base,
  Fto.Examples.Construct23Family233.base,
  Fto.Examples.Construct23Family248.base,
  Fto.Examples.Construct23Family250.base,
  Fto.Examples.Construct23Family251.base,
  Fto.Examples.Construct23Family271.base,
  Fto.Examples.Construct23Family280.base,
  Fto.Examples.Construct23Family281.base,
  Fto.Examples.Construct23Family333.base,
  Fto.Examples.Construct23Family342.base,
  Fto.Examples.Construct23Family351.base,
  Fto.Examples.Construct23Family370.base,
  Fto.Examples.Construct23Family380.base,
  Fto.Examples.Construct23Family388.base,
  Fto.Examples.Construct23Family402.base,
  Fto.Examples.Construct23Family403.base,
  Fto.Examples.Construct23Family413.base,
  Fto.Examples.Construct23Family423.base,
  Fto.Examples.Construct23Family424.base,
  Fto.Examples.Construct23Family425.base,
  Fto.Examples.Construct23Family430.base,
  Fto.Examples.Construct23Family431.base,
  Fto.Examples.Construct23Family435.base,
  Fto.Examples.Construct23Family436.base,
  Fto.Examples.Construct23Family437.base,
  Fto.Examples.Construct23Family438.base,
  Fto.Examples.Construct23Family441.base,
  Fto.Examples.Construct23Family443.base,
  Fto.Examples.Construct23Family450.base,
  Fto.Examples.Construct23Family453.base,
  Fto.Examples.Construct23Family454.base,
  Fto.Examples.Construct23Family455.base,
  Fto.Examples.Construct23Family456.base,
  Fto.Examples.Construct23Family469.base,
  Fto.Examples.Construct23Family475.base,
  Fto.Examples.Construct23Family476.base,
  Fto.Examples.Construct23Family480.base,
  Fto.Examples.Construct23Family489.base,
  Fto.Examples.Construct23Family491.base,
  Fto.Examples.Construct23Family493.base,
  Fto.Examples.Construct23Family495.base,
  Fto.Examples.Construct23Family496.base,
  Fto.Examples.Construct23Family497.base,
  Fto.Examples.Construct23Family498.base,
  Fto.Examples.Construct23Family501.base,
  Fto.Examples.Construct23Family503.base,
  Fto.Examples.Construct23Family506.base,
  Fto.Examples.Construct23Family508.base,
  Fto.Examples.Construct23Family510.base,
  Fto.Examples.Construct23Family511.base,
  Fto.Examples.Construct23Family513.base,
  Fto.Examples.Construct23Family514.base,
  Fto.Examples.Construct23Family516.base,
  Fto.Examples.Construct23Family549.base,
  Fto.Examples.Construct23Family551.base,
  Fto.Examples.Construct23Family567.base,
  Fto.Examples.Construct23Family579.base,
  Fto.Examples.Construct23Family605.base,
  Fto.Examples.Construct23Family608.base,
  Fto.Examples.Construct23Family611.base,
  Fto.Examples.Construct23Family621.base,
  Fto.Examples.Construct23Family623.base,
  Fto.Examples.Construct23Family627.base,
  Fto.Examples.Construct23Family630.base,
  Fto.Examples.Construct23Family632.base,
  Fto.Examples.Construct23Family636.base,
  Fto.Examples.Construct23Family644.base,
  Fto.Examples.Construct23Family648.base,
  Fto.Examples.Construct23Family650.base,
  Fto.Examples.Construct23Family656.base,
  Fto.Examples.Construct23Family658.base,
  Fto.Examples.Construct23Family659.base,
  Fto.Examples.Construct23Family662.base]

def Covered (s : State) : Prop :=
  ∃ b ∈ bases, ∃ t, Orbit.From (· = b) t ∧ Fibre.sameBase s t

theorem covered {s : State} (hs : legal s) (h : Covered s) : within s 23 := by
  obtain ⟨b, hm, t, ht, hb⟩ := h
  simp only [bases, List.mem_cons, List.not_mem_nil, or_false] at hm
  rcases hm with rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl
  · exact Fto.Examples.Construct23Family14.family hs ht hb
  · exact Fto.Examples.Construct23Family16.family hs ht hb
  · exact Fto.Examples.Construct23Family38.family hs ht hb
  · exact Fto.Examples.Construct23Family39.family hs ht hb
  · exact Fto.Examples.Construct23Family40.family hs ht hb
  · exact Fto.Examples.Construct23Family41.family hs ht hb
  · exact Fto.Examples.Construct23Family45.family hs ht hb
  · exact Fto.Examples.Construct23Family46.family hs ht hb
  · exact Fto.Examples.Construct23Family49.family hs ht hb
  · exact Fto.Examples.Construct23Family50.family hs ht hb
  · exact Fto.Examples.Construct23Family52.family hs ht hb
  · exact Fto.Examples.Construct23Family53.family hs ht hb
  · exact Fto.Examples.Construct23Family63.family hs ht hb
  · exact Fto.Examples.Construct23Family64.family hs ht hb
  · exact Fto.Examples.Construct23Family65.family hs ht hb
  · exact Fto.Examples.Construct23Family66.family hs ht hb
  · exact Fto.Examples.Construct23Family86.family hs ht hb
  · exact Fto.Examples.Construct23Family90.family hs ht hb
  · exact Fto.Examples.Construct23Family93.family hs ht hb
  · exact Fto.Examples.Construct23Family108.family hs ht hb
  · exact Fto.Examples.Construct23Family110.family hs ht hb
  · exact Fto.Examples.Construct23Family111.family hs ht hb
  · exact Fto.Examples.Construct23Family116.family hs ht hb
  · exact Fto.Examples.Construct23Family117.family hs ht hb
  · exact Fto.Examples.Construct23Family120.family hs ht hb
  · exact Fto.Examples.Construct23Family121.family hs ht hb
  · exact Fto.Examples.Construct23Family123.family hs ht hb
  · exact Fto.Examples.Construct23Family124.family hs ht hb
  · exact Fto.Examples.Construct23Family132.family hs ht hb
  · exact Fto.Examples.Construct23Family133.family hs ht hb
  · exact Fto.Examples.Construct23Family138.family hs ht hb
  · exact Fto.Examples.Construct23Family139.family hs ht hb
  · exact Fto.Examples.Construct23Family158.family hs ht hb
  · exact Fto.Examples.Construct23Family159.family hs ht hb
  · exact Fto.Examples.Construct23Family162.family hs ht hb
  · exact Fto.Examples.Construct23Family164.family hs ht hb
  · exact Fto.Examples.Construct23Family177.family hs ht hb
  · exact Fto.Examples.Construct23Family178.family hs ht hb
  · exact Fto.Examples.Construct23Family180.family hs ht hb
  · exact Fto.Examples.Construct23Family181.family hs ht hb
  · exact Fto.Examples.Construct23Family184.family hs ht hb
  · exact Fto.Examples.Construct23Family186.family hs ht hb
  · exact Fto.Examples.Construct23Family188.family hs ht hb
  · exact Fto.Examples.Construct23Family189.family hs ht hb
  · exact Fto.Examples.Construct23Family198.family hs ht hb
  · exact Fto.Examples.Construct23Family199.family hs ht hb
  · exact Fto.Examples.Construct23Family202.family hs ht hb
  · exact Fto.Examples.Construct23Family203.family hs ht hb
  · exact Fto.Examples.Construct23Family213.family hs ht hb
  · exact Fto.Examples.Construct23Family214.family hs ht hb
  · exact Fto.Examples.Construct23Family215.family hs ht hb
  · exact Fto.Examples.Construct23Family217.family hs ht hb
  · exact Fto.Examples.Construct23Family221.family hs ht hb
  · exact Fto.Examples.Construct23Family223.family hs ht hb
  · exact Fto.Examples.Construct23Family227.family hs ht hb
  · exact Fto.Examples.Construct23Family228.family hs ht hb
  · exact Fto.Examples.Construct23Family229.family hs ht hb
  · exact Fto.Examples.Construct23Family231.family hs ht hb
  · exact Fto.Examples.Construct23Family233.family hs ht hb
  · exact Fto.Examples.Construct23Family248.family hs ht hb
  · exact Fto.Examples.Construct23Family250.family hs ht hb
  · exact Fto.Examples.Construct23Family251.family hs ht hb
  · exact Fto.Examples.Construct23Family271.family hs ht hb
  · exact Fto.Examples.Construct23Family280.family hs ht hb
  · exact Fto.Examples.Construct23Family281.family hs ht hb
  · exact Fto.Examples.Construct23Family333.family hs ht hb
  · exact Fto.Examples.Construct23Family342.family hs ht hb
  · exact Fto.Examples.Construct23Family351.family hs ht hb
  · exact Fto.Examples.Construct23Family370.family hs ht hb
  · exact Fto.Examples.Construct23Family380.family hs ht hb
  · exact Fto.Examples.Construct23Family388.family hs ht hb
  · exact Fto.Examples.Construct23Family402.family hs ht hb
  · exact Fto.Examples.Construct23Family403.family hs ht hb
  · exact Fto.Examples.Construct23Family413.family hs ht hb
  · exact Fto.Examples.Construct23Family423.family hs ht hb
  · exact Fto.Examples.Construct23Family424.family hs ht hb
  · exact Fto.Examples.Construct23Family425.family hs ht hb
  · exact Fto.Examples.Construct23Family430.family hs ht hb
  · exact Fto.Examples.Construct23Family431.family hs ht hb
  · exact Fto.Examples.Construct23Family435.family hs ht hb
  · exact Fto.Examples.Construct23Family436.family hs ht hb
  · exact Fto.Examples.Construct23Family437.family hs ht hb
  · exact Fto.Examples.Construct23Family438.family hs ht hb
  · exact Fto.Examples.Construct23Family441.family hs ht hb
  · exact Fto.Examples.Construct23Family443.family hs ht hb
  · exact Fto.Examples.Construct23Family450.family hs ht hb
  · exact Fto.Examples.Construct23Family453.family hs ht hb
  · exact Fto.Examples.Construct23Family454.family hs ht hb
  · exact Fto.Examples.Construct23Family455.family hs ht hb
  · exact Fto.Examples.Construct23Family456.family hs ht hb
  · exact Fto.Examples.Construct23Family469.family hs ht hb
  · exact Fto.Examples.Construct23Family475.family hs ht hb
  · exact Fto.Examples.Construct23Family476.family hs ht hb
  · exact Fto.Examples.Construct23Family480.family hs ht hb
  · exact Fto.Examples.Construct23Family489.family hs ht hb
  · exact Fto.Examples.Construct23Family491.family hs ht hb
  · exact Fto.Examples.Construct23Family493.family hs ht hb
  · exact Fto.Examples.Construct23Family495.family hs ht hb
  · exact Fto.Examples.Construct23Family496.family hs ht hb
  · exact Fto.Examples.Construct23Family497.family hs ht hb
  · exact Fto.Examples.Construct23Family498.family hs ht hb
  · exact Fto.Examples.Construct23Family501.family hs ht hb
  · exact Fto.Examples.Construct23Family503.family hs ht hb
  · exact Fto.Examples.Construct23Family506.family hs ht hb
  · exact Fto.Examples.Construct23Family508.family hs ht hb
  · exact Fto.Examples.Construct23Family510.family hs ht hb
  · exact Fto.Examples.Construct23Family511.family hs ht hb
  · exact Fto.Examples.Construct23Family513.family hs ht hb
  · exact Fto.Examples.Construct23Family514.family hs ht hb
  · exact Fto.Examples.Construct23Family516.family hs ht hb
  · exact Fto.Examples.Construct23Family549.family hs ht hb
  · exact Fto.Examples.Construct23Family551.family hs ht hb
  · exact Fto.Examples.Construct23Family567.family hs ht hb
  · exact Fto.Examples.Construct23Family579.family hs ht hb
  · exact Fto.Examples.Construct23Family605.family hs ht hb
  · exact Fto.Examples.Construct23Family608.family hs ht hb
  · exact Fto.Examples.Construct23Family611.family hs ht hb
  · exact Fto.Examples.Construct23Family621.family hs ht hb
  · exact Fto.Examples.Construct23Family623.family hs ht hb
  · exact Fto.Examples.Construct23Family627.family hs ht hb
  · exact Fto.Examples.Construct23Family630.family hs ht hb
  · exact Fto.Examples.Construct23Family632.family hs ht hb
  · exact Fto.Examples.Construct23Family636.family hs ht hb
  · exact Fto.Examples.Construct23Family644.family hs ht hb
  · exact Fto.Examples.Construct23Family648.family hs ht hb
  · exact Fto.Examples.Construct23Family650.family hs ht hb
  · exact Fto.Examples.Construct23Family656.family hs ht hb
  · exact Fto.Examples.Construct23Family658.family hs ht hb
  · exact Fto.Examples.Construct23Family659.family hs ht hb
  · exact Fto.Examples.Construct23Family662.family hs ht hb

theorem upper_if_cover (h : ∀ s, legal s → Covered s) : upper 23 :=
  fun s hs => covered hs (h s hs)

#print axioms covered
#print axioms upper_if_cover
end Fto.Construct23Pooled
