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


def cryst (tau : Nat) (w : Int) : Int :=
  let t : Int := (tau : Int) + 1
  if t ≤ w then 1 else if w ≤ -t then -1 else 0

theorem vital_discovered_ternary_odd_symmetry (tau : Nat) (w : Int) :
    cryst tau (-w) = - (cryst tau w) := by
  unfold cryst
  dsimp only
  split
  · split
    · omega
    · split
      · rfl
      · omega
  · split
    · split
      · rfl
      · omega
    · split
      · omega
      · split
        · omega
        · rfl


theorem vital_discovered_sleep_contraction_bound (e g b : Nat) :
    min ((e + g) / 2) b ≤ max e g := by
  have h1 : (e + g) / 2 ≤ max e g := by
    have : e ≤ max e g := Nat.le_max_left e g
    have : g ≤ max e g := Nat.le_max_right e g
    omega
  exact Nat.le_trans (Nat.min_le_left _ _) h1


theorem vital_discovered_int_polarization_identity (a b : Int) :
    (a + b) * (a + b) - (a - b) * (a - b) = 4 * (a * b) := by
  have h1 : (a + b) * (a + b) = a * a + a * b + b * a + b * b := by
    rw [Int.add_mul, Int.mul_add, Int.mul_add, ← Int.add_assoc]
  have h2 : (a - b) * (a - b) = a * a - a * b - b * a + b * b := by
    rw [Int.sub_mul, Int.mul_sub, Int.mul_sub]
    omega
  have hcomm : b * a = a * b := Int.mul_comm b a
  omega


theorem vital_discovered_maj3_self_dual (a b c : Bool) :
    !(maj3 (!a) (!b) (!c)) = maj3 a b c := by
  cases a <;> cases b <;> cases c <;> rfl


theorem vital_discovered_brahmagupta_two_square (a b : Nat) :
    (a + b) * (a + b) = a * a + 2 * (a * b) + b * b := by
  rw [Nat.add_mul, Nat.mul_add, Nat.mul_add]
  have hcomm : b * a = a * b := Nat.mul_comm b a
  omega


theorem vital_discovered_dyadic_halving_carry_defect (a b : Nat) :
    a / 2 + b / 2 ≤ (a + b) / 2 ∧ (a + b) / 2 ≤ a / 2 + b / 2 + 1 := by
  omega


def bMux (s a b : Bool) : Bool := (s && a) || ((!s) && b)

theorem vital_discovered_mux_idempotent (s x : Bool) :
    bMux s x x = x := by
  cases s <;> cases x <;> rfl


theorem vital_discovered_lattice_pool_conservation (a b : Nat) :
    max a b + min a b = a + b := by
  omega

end DASVitalDiscovered
#print axioms DASVitalDiscovered.vital_discovered_lattice_pool_conservation
