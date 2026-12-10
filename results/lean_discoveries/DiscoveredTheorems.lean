/-! Autonomous Theorems Discovered & Proved by DAS-Vital-AGI (Zero External Imports) -/
namespace DASVitalDiscovered


theorem vital_discovered_hdc_triple_cancellation (a b c : Bool) :
    xor (xor a b) (xor b c) = xor a c := by
  cases a <;> cases b <;> cases c <;> rfl


def maj3 (a b c : Bool) : Bool :=
  (a && b) || (a && c) || (b && c)

theorem vital_discovered_majority3_xor_equivariance (a b c k : Bool) :
    maj3 (xor a k) (xor b k) (xor c k) = xor (maj3 a b c) k := by
  cases a <;> cases b <;> cases c <;> cases k <;> rfl


theorem vital_discovered_sleep_contraction_bound (e g b : Nat) :
    min ((e + g) / 2) b ≤ max e g := by
  have h1 : (e + g) / 2 ≤ max e g := by
    have : e ≤ max e g := Nat.le_max_left e g
    have : g ≤ max e g := Nat.le_max_right e g
    omega
  exact Nat.le_trans (Nat.min_le_left _ _) h1


theorem vital_discovered_maj3_self_dual (a b c : Bool) :
    !(maj3 (!a) (!b) (!c)) = maj3 a b c := by
  cases a <;> cases b <;> cases c <;> rfl

end DASVitalDiscovered
#print axioms DASVitalDiscovered.vital_discovered_maj3_self_dual
