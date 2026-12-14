import Lean

namespace PairRecoveryExact

def changes (x y : Bool) : Nat := if x ≠ y then 1 else 0
def agrees (x y : Bool) : Nat := if x = y then 1 else 0

/-- A crossing edge needs a crossing along its three-edge replacement. -/
theorem lift_cut (u r l v : Bool) :
    changes u v ≤ changes u r + changes r l + changes l v := by
  cases u <;> cases r <;> cases l <;> cases v <;> decide

/-- A same-sign edge needs a same-sign edge along an odd replacement path. -/
theorem lift_frustration (u r l v : Bool) :
    agrees u v ≤ agrees u r + agrees r l + agrees l v := by
  cases u <;> cases r <;> cases l <;> cases v <;> decide

/-- Moving the ends of a removed internal matching edge to a common color
cannot decrease the number of crossings contributed. -/
theorem replace_internal (l r b : Bool) :
    changes l r ≤ changes l b + changes b r := by
  cases l <;> cases r <;> cases b <;> decide

/-- If all pair sums on an odd cycle of length three are zero, all labels vanish. -/
theorem triangle_zero (x y z : Int)
    (hxy : x+y=0) (hyz : y+z=0) (hzx : z+x=0) :
    x=0 ∧ y=0 ∧ z=0 := by omega

/-- Layer insertion increases n by a period and m by exactly the density increment. -/
theorem insertion_edge_count (a m : Nat)
    (ha : a ≤ m) (hk : a ≤ a*(a+1)) :
    m - a + (a*(a+1)-a) + 2*a = m + a*(a+1) := by omega

#print axioms lift_cut
#print axioms lift_frustration
#print axioms replace_internal
#print axioms triangle_zero
#print axioms insertion_edge_count
end PairRecoveryExact
