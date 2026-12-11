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

    def test_qos_microkernel_422_qec_and_noise_immune_self_loop(self) -> None:
        qpu = QuantumCoProcessor(REPO_ROOT)
        qos = qpu.invoke_rust_qos_microkernel()
        self.assertGreaterEqual(qos["ooo_depth_compression_x"], 20.0)
        self.assertTrue(qos["simon_32bit_period_recovered_exact"])

        # Test [[4, 2, 2]] QEC syndrome filtering on all 8 valid codewords + 8 single-bit corrupted words
        valid_cw = [0b0000, 0b1111, 0b0011, 0b1100, 0b0101, 0b1010, 0b0110, 0b1001]
        corrupt_cw = [cw ^ (1 << (i % 4)) for i, cw in enumerate(valid_cw)]
        filt = qpu.filter_422_qec_syndrome_proposals(valid_cw + corrupt_cw)
        self.assertEqual(filt["accepted_valid_codewords"], 8)
        self.assertEqual(filt["rejected_error_syndromes"], 8)

        # Test Lean 4 Module 14 Theorem 10 noise-immune Popperian self-loop under 50% adversarial noise
        target = np.array([1, 0, 1, 1, 0, 1, 0, 0, 1, 1, 0, 1, 1, 0, 0, 1], dtype=np.uint8)
        init_vec = np.zeros(16, dtype=np.uint8)

        def propose(state: np.ndarray, cyc: int, q_seed: bytes) -> tuple[np.ndarray, bool]:
            cand = state.copy()
            if cyc % 2 == 1:
                # Adversarial / decoherence burst flipping 6 bits randomly
                for k in range(6):
                    cand[(q_seed[k] + k) % 16] ^= 1
                return cand, True
            idx = int(q_seed[0]) % 16
            for off in range(16):
                j = (idx + off) % 16
                if cand[j] != target[j]:
                    cand[j] ^= 1
                    break
            return cand, False

        def verify(state: np.ndarray) -> tuple[bool, int]:
            return True, int(np.sum(state == target))

        loop_rep = qpu.run_noise_immune_popperian_self_loop(
            initial_state=init_vec,
            initial_score=int(np.sum(init_vec == target)),
            propose_fn=propose,
            verify_score_fn=verify,
            n_cycles=32,
        )
        self.assertTrue(loop_rep["theorem10_invariant_verified"])
        self.assertEqual(loop_rep["monotonicity_regressions"], 0)
        self.assertEqual(loop_rep["final_verified_score"], 16)

    def test_omni_asm_local_156q_twin_and_self_organizing_router(self) -> None:
        qpu = QuantumCoProcessor(REPO_ROOT)
        asm_rep = qpu.invoke_omni_asm_silicon()
        self.assertTrue(asm_rep["ternary_theorem2_exact_256rows"])
        self.assertGreaterEqual(asm_rep["btec_avx256_speedup_vs_scalar_x"], 32.0)

        twin_prof = qpu.load_local_heron156_twin_profile()
        self.assertEqual(twin_prof["num_qubits"], 156)
        self.assertGreater(twin_prof["mean_per_cz_pauli_retention_lambda"], 0.80)

        lats = {
            "CPU_X86_ASM": 160,
            "GPU_NVIDIA_PTX": 6,
            "LOCAL_156Q_TWIN": 190,
            "CLOUD_156Q_QPU": 5_000_000,
        }
        r_fast = qpu.self_organize_omni_backend(lats, requires_volume_law_156q_bqp=False)
        self.assertEqual(r_fast["selected_backend"], "GPU_NVIDIA_PTX")
        self.assertTrue(r_fast["theorem10_min_latency_verified"])

        r_bqp = qpu.self_organize_omni_backend(lats, requires_volume_law_156q_bqp=True)
        self.assertEqual(r_bqp["selected_backend"], "CLOUD_156Q_QPU")

    def test_baremetal_x86_jit_and_algebraic_circuit_pruning(self) -> None:
        qpu = QuantumCoProcessor(REPO_ROOT)
        jit_rep = qpu.invoke_baremetal_machine_code_jit()
        self.assertTrue(jit_rep["wx_memory_protection"])
        self.assertGreaterEqual(jit_rep["hyperparallel_concurrent_lanes"], 256)
        c0 = jit_rep["circuits"][0]
        self.assertTrue(c0["bit_exact_equivalence_100pct"])
        self.assertGreater(c0["gate_compression_x"], 2.0)


if __name__ == "__main__":
    unittest.main()
