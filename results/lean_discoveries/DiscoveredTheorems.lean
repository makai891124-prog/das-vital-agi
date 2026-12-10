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

end DASVitalDiscovered
#print axioms DASVitalDiscovered.vital_discovered_majority3_xor_equivariance
