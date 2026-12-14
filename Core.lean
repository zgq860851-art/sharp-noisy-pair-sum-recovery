import Lean

namespace PairResearch

/-- Lower-bound arithmetic after centering L and M at their proposed values:
q = |L| - (a+1)r; d = M - a(a+1)r. -/
theorem centered_density (a q d : Int)
    (ha : 2 ≤ a)
    (hlow : a*q - 1 ≤ d)
    (hdegree : -q - 1 ≤ 2*d) : 0 ≤ d := by
  by_cases hn : 0 ≤ d
  · exact hn
  · have hq : 1 ≤ q := by omega
    have hm := Int.mul_le_mul_of_nonneg_left hq (show 0 ≤ a by omega)
    rw [Int.mul_one] at hm
    omega

/-- If adjacent degrees are too small then the two words obtained by a swap cannot be separated. -/
theorem low_independent (a du dv : Int)
    (hu : du ≤ a) (hv : dv ≤ a) : du + dv - 2 < 2*a - 1 := by omega

/-- At the optimum, the number of low-degree vertices can differ by at most one. -/
theorem extremal_partition (a q : Int) (ha : 2 ≤ a)
    (hlow : a*q - 1 ≤ 0) (hdegree : -q - 1 ≤ 0) : q = -1 ∨ q = 0 := by
  have hq : q ≤ 0 := by
    by_cases hn : q ≤ 0
    · exact hn
    · have hpos : 1 ≤ q := by omega
      have hm := Int.mul_le_mul_of_nonneg_left hpos (show 0 ≤ a by omega)
      rw [Int.mul_one] at hm
      omega
  omega

/-- In a balanced difference the two switched colorings cannot agree with a
nonzero constant except at one vertex, provided the shores differ by at least 3.
Here imbalance is the signed sum induced by the constant; correction is the
single altered contribution. -/
theorem imbalance_obstruction (imbalance correction : Int)
    (h : 3 ≤ imbalance ∨ imbalance ≤ -3)
    (hlo : -2 ≤ correction) (hhi : correction ≤ 2) :
    imbalance + correction ≠ 0 := by omega

/-- Three colors with no nontrivial color-class cut must have a color of size at least n-1. -/
theorem dominant_color (n x y z : Nat) (hn : 4 ≤ n)
    (hsum : x+y+z=n) (hx : x ≤ 1 ∨ n ≤ x+1)
    (hy : y ≤ 1 ∨ n ≤ y+1) (hz : z ≤ 1 ∨ n ≤ z+1) :
    n ≤ x+1 ∨ n ≤ y+1 ∨ n ≤ z+1 := by omega

/-- The extra edge needed when two split layers are internally extremal. -/
theorem two_layer_threshold (a p q e : Int)
    (hp : a-1 ≤ p) (hq : a-1 ≤ q) (he : 0 ≤ e)
    (h : p = a-1 ∧ q = a-1 → 1 ≤ e) :
    2*a-1 ≤ p+q+e := by omega

/-- Moving a matching edge to the neighboring layers of identical background
color cannot decrease the old cut contribution. -/
theorem rewire_cut (left right bg : Bool) :
    (if left ≠ right then 1 else 0 : Nat) ≤
      (if left ≠ bg then 1 else 0) + (if bg ≠ right then 1 else 0) := by
  cases left <;> cases right <;> cases bg <;> decide

/-- For a one-vertex exception w at a large shore, balance yields w = -(r-1)c.
The normalized exception equation is impossible when r-1 exceeds the alphabet. -/
theorem alphabet_obstruction (r B c w : Int)
    (hr : B+1 < r) (hB : 0 ≤ B) (hc : c ≠ 0)
    (hlo : -B ≤ w) (hhi : w ≤ B) (hw : w = -(r-1)*c) : False := by
  have hr0 : 0 ≤ r-1 := by omega
  by_cases hpos : 1 ≤ c
  · have hprod := Int.mul_le_mul_of_nonneg_left hpos hr0
    rw [Int.mul_one] at hprod
    rw [Int.neg_mul] at hw
    omega
  · have hneg : 1 ≤ -c := by omega
    have hprod := Int.mul_le_mul_of_nonneg_left hneg hr0
    rw [Int.mul_one, Int.mul_neg] at hprod
    rw [Int.neg_mul] at hw
    omega

/-- The explicit low-shore exception is inside the alphabet exactly at or
below the phase transition (r≥1, B≥1). -/
theorem alphabet_witness_range (r B : Int) (hr : 1 ≤ r) (hB : 1 ≤ B) :
    (-B ≤ 1-r ∧ 1-r ≤ B) ↔ r ≤ B+1 := by omega

/-- At equality the high-degree excess needed to accommodate a deficient
vertex exceeds the degree excess budget. -/
theorem no_deficient_vertex (a q X : Int) (ha : 3 ≤ a)
    (hq : q ≤ 0) (hx : X = 1+q) (hdeg : a-1 ≤ X) : False := by omega

#print axioms centered_density
#print axioms low_independent
#print axioms extremal_partition
#print axioms imbalance_obstruction
#print axioms dominant_color
#print axioms two_layer_threshold
#print axioms rewire_cut
#print axioms alphabet_obstruction
#print axioms alphabet_witness_range
#print axioms no_deficient_vertex
end PairResearch
