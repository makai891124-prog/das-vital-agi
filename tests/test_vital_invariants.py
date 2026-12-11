"""Unit & Formal-Invariant Cross-Verification Suite for `DAS-Vital-AGI`."""
from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from das_vital.btec_circuit_evolver import BTECCircuitEvolutionLab
from das_vital.hdc_associative_cortex import (
    HDC_BITS,
    KanervaAssociativeCortex,
    hdc_bind,
    hdc_hamming_distance,
    hdc_permute,
)
from das_vital.lean_conjecture_scientist import AutonomousLeanConjectureScientist
from das_vital.quantum_coprocessor import QuantumCoProcessor
from das_vital.resource_governor import ResourceHomeostasisGovernor
from das_vital.rolling_goal_scheduler import InfiniteRollingGoalScheduler


class TestDASVitalInvariants(unittest.TestCase):
    def test_kanerva_hdc_10240_laws(self) -> None:
        cortex = KanervaAssociativeCortex(max_episodes=128)
        audit = cortex.verify_algebraic_laws()
        self.assertEqual(audit["dimension_bits"], 10240)
        self.assertTrue(audit["exact_unbinding"])
        self.assertTrue(audit["exact_hamming_isometry"])
        self.assertTrue(audit["exact_perm_distributivity"])
        self.assertTrue(audit["all_passed"])

        # Explicit random check of Hamming isometry & unbinding
        k = cortex.symbol_hv("KEY_ALPHA")
        v = cortex.symbol_hv("VAL_BETA")
        w = cortex.symbol_hv("VAL_GAMMA")
        self.assertTrue(np.array_equal(hdc_bind(k, hdc_bind(k, v)), v))
        self.assertEqual(hdc_hamming_distance(v, w), hdc_hamming_distance(hdc_bind(k, v), hdc_bind(k, w)))
        self.assertTrue(
            np.array_equal(
                hdc_permute(hdc_bind(v, w), 131),
                hdc_bind(hdc_permute(v, 131), hdc_permute(w, 131)),
            )
        )

    def test_resource_governor_liveness_under_total_exhaustion(self) -> None:
        gov = ResourceHomeostasisGovernor()
        # Exhaust T0, T1, T2, T3, T4 simultaneously -> must still route cleanly to T5_CPU_SYMBOLIC!
        for tid in ("T0_IBM_QUANTUM_QPU", "T1_QWEN4_35B", "T2_SAGES_7B", "T3_LOCAL_CUDA", "T4_COLAB_CLOUD"):
            gov.trigger_exhaustion(tid, reason="Unit test synthetic exhaustion", cooldown_sec=60)
        r_qpu = gov.route_workload("QUANTUM_COMBINATORIAL_BURST")
        r_reason = gov.route_workload("FRONTIER_REASONING")
        r_train = gov.route_workload("PLASTIC_TRAINING", required_vram_mib=8000.0)
        self.assertEqual(r_qpu["selected_tier"], "T5_CPU_SYMBOLIC")
        self.assertEqual(r_reason["selected_tier"], "T5_CPU_SYMBOLIC")
        self.assertEqual(r_train["selected_tier"], "T5_CPU_SYMBOLIC")
        self.assertTrue(gov.snapshot()["liveness_invariant_holds"])

    def test_quantum_coprocessor_7tier_and_hdc_orthogonality(self) -> None:
        gov = ResourceHomeostasisGovernor()
        r_active = gov.route_workload("QUANTUM_COMBINATORIAL_BURST")
        self.assertEqual(r_active["selected_tier"], "T0_IBM_QUANTUM_QPU")
        qpu = QuantumCoProcessor(REPO_ROOT)
        audit = qpu.audit_quantum_hdc_orthogonality(n_vectors=64)
        self.assertEqual(audit["dimension_bits"], 10240)
        self.assertLess(audit["mean_abs_pairwise_similarity"], 0.025)

    def test_btec_zero_float_xor_synthesis(self) -> None:
        rng = np.random.default_rng(7)
        X = rng.integers(0, 2, size=(512, 8), dtype=np.uint8)
        Y = (X[:, 0] ^ X[:, 1]).astype(np.int64)
        with tempfile.TemporaryDirectory() as tmp:
            lab = BTECCircuitEvolutionLab(REPO_ROOT.parent, Path(tmp))
            res = lab.synthesize_and_verify_task(
                task_name="unit_xor2",
                train_x=X[:384],
                train_y=Y[:384],
                test_x=X[384:],
                test_y=Y[384:],
                hidden_gates=[32, 32],
                group=8,
                steps=400,
            )
            self.assertTrue(res["torch_vs_btec_vm_bit_exact"])
            self.assertGreaterEqual(res["zero_float_vm_test_acc"], 0.98)

    def test_popperian_falsifier_catches_trap_and_proves_truth(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            sci = AutonomousLeanConjectureScientist(REPO_ROOT.parent, Path(tmp))
            res = sci.run_discovery_batch(max_candidates=2)
            # First two items in bank are CONJ_HDC_01 (true) and CONJ_TRAP_01 (false trap!)
            self.assertEqual(res["total_proved"], 1)
            self.assertEqual(res["total_falsified"], 1)

    def test_infinite_rolling_scheduler_never_terminates(self) -> None:
        sched = InfiniteRollingGoalScheduler()
        for idx in range(1, 25):
            g = sched.select_and_schedule_next_goal()
            self.assertEqual(g.node_index, idx)
            nxt = sched.complete_goal_and_replenish(g, {"elapsed_sec": 8.0, "epistemic_surprise_bonus": 90})
            self.assertEqual(nxt.node_index, idx + 1)


if __name__ == "__main__":
    unittest.main()
