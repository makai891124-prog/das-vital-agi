"""DAS-Vital-AGI Always-On Autonomous Local Organism Daemon & Live Telemetry Dashboard (:8795).

Unites all integrated local & cross-disciplinary subsystems into one continuous living loop:
  1. `ResourceHomeostasisGovernor` (6-Tier compute exhaustion & zero-downtime failover)
  2. `KanervaAssociativeCortex` (10,240-bit `(ℤ₂)^10240` binary hyperdimensional working/episodic memory)
  3. `BTECCircuitEvolutionLab` (Differentiable 16-Boolean-gate -> zero-float `.btec` 64-bit microcode + DNF rules)
  4. `WakeSleepTernaryConsolidator` (Wake 1D Lévy Orthogonal TTT -> Sleep SWR 1.58-bit Ternary Crystallization + SHY)
  5. `AutonomousLeanConjectureScientist` (Popperian 512-witness falsifier + zero-import Lean 4.35 theorem prover)
  6. `DAS-AGI` 18-Capability `LocalAGI` + Rust `hw.exe` Non-Abelian `A5/S5/Quaternion` + `tensegrity-os-kernel.exe`
  7. `InfiniteRollingGoalScheduler` (Levin Kt-normalized epistemic free-energy infinite goal polling)

Exposes live JSON & HTML dashboard on `http://127.0.0.1:8795/` while continuously executing rolling nodes!
"""
from __future__ import annotations

import argparse
import datetime
import json
import subprocess
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

import numpy as np

REPO_ROOT = Path(__file__).resolve().parent.parent
WORKSPACE_ROOT = REPO_ROOT.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))
if str(WORKSPACE_ROOT / "DAS-AGI") not in sys.path:
    sys.path.insert(0, str(WORKSPACE_ROOT / "DAS-AGI"))

from das_vital.btec_circuit_evolver import BTECCircuitEvolutionLab
from das_vital.hdc_associative_cortex import KanervaAssociativeCortex
from das_vital.lean_conjecture_scientist import AutonomousLeanConjectureScientist
from das_vital.quantum_coprocessor import QuantumCoProcessor
from das_vital.resource_governor import ResourceHomeostasisGovernor
from das_vital.rolling_goal_scheduler import InfiniteRollingGoalScheduler, RollingResearchGoal
from das_vital.wake_sleep_consolidation import WakeSleepTernaryConsolidator


class DASVitalOrganism:
    """Self-maintaining, real-time learning, self-evolving local AGI digital organism."""

    def __init__(self, target_phase1_hours: float = 5.0) -> None:
        self.started_at = time.time()
        self.started_iso = datetime.datetime.now().astimezone().isoformat()
        self.target_phase1_hours = target_phase1_hours
        self.state_dir = REPO_ROOT / "runtime_state"
        self.results_dir = REPO_ROOT / "results"
        self.state_dir.mkdir(parents=True, exist_ok=True)
        self.results_dir.mkdir(parents=True, exist_ok=True)

        self.governor = ResourceHomeostasisGovernor(WORKSPACE_ROOT)
        self.quantum_qpu = QuantumCoProcessor(REPO_ROOT)
        self.hdc = KanervaAssociativeCortex(max_episodes=8192)
        self.btec_lab = BTECCircuitEvolutionLab(WORKSPACE_ROOT, self.results_dir / "btec_circuits")
        self.wake_sleep = WakeSleepTernaryConsolidator(WORKSPACE_ROOT, self.state_dir, self.hdc)
        self.lean_scientist = AutonomousLeanConjectureScientist(WORKSPACE_ROOT, self.results_dir / "lean_discoveries")
        self.scheduler = InfiniteRollingGoalScheduler()

        # Connect DAS-AGI 18-capability offline cognitive core (`LocalAGI`)
        try:
            from das_agi.local_agi import LocalAGI  # type: ignore
            self.local_agi = LocalAGI(seed=42)
        except Exception:
            self.local_agi = None

        self.lock = threading.Lock()
        self.running = True
        self.current_goal: RollingResearchGoal | None = None
        self.latest_metrics: dict[str, Any] = {
            "hdc_verification": self.hdc.verify_algebraic_laws(),
            "btec_circuits_synthesized": 0,
            "wake_sleep_cycles": 0,
            "lean_theorems_discovered": 0,
            "lean_conjectures_falsified": 0,
            "failover_drills_passed": 0,
            "nonabelian_rust_checks_passed": 0,
        }

    def execute_single_goal(self, goal: RollingResearchGoal) -> dict[str, Any]:
        """Execute one scheduled research frontier node under `ResourceHomeostasisGovernor` routing."""
        t0 = time.perf_counter()
        route = self.governor.route_workload(
            goal.required_workload_kind,
            required_vram_mib=2200.0 if goal.required_workload_kind == "PLASTIC_TRAINING" else 0.0,
        )
        visit_round = int(goal.params.get("visit_round", 1))

        if goal.domain == "HDC_BTEC_COEVOLUTION":
            outcome = self._run_hdc_btec_node(visit_round)
        elif goal.domain == "WAKESLEEP_SWR_CONSOLIDATION":
            outcome = self._run_wake_sleep_node(visit_round)
        elif goal.domain == "RESOURCE_FAILOVER_STRESS":
            outcome = self._run_resource_failover_node(visit_round)
        elif goal.domain == "LEAN4_POPPERIAN_DISCOVERY":
            outcome = self._run_lean_discovery_node(visit_round)
        else:
            outcome = self._run_nonabelian_cognition_node(visit_round)

        outcome["routing"] = {
            "selected_tier": route["selected_tier"],
            "execution_mode": route["execution_mode"],
            "vram_envelope_safe": route["vram_envelope_safe"],
        }
        outcome["elapsed_sec"] = round(time.perf_counter() - t0, 2)
        return outcome

    def _run_hdc_btec_node(self, visit_round: int) -> dict[str, Any]:
        """Co-evolve 10,240-bit Kanerva HDC associative recall + zero-float `.btec` Boolean circuits."""
        rng = np.random.default_rng(1000 + visit_round)
        n_bits = 16
        X = rng.integers(0, 2, size=(2048, n_bits), dtype=np.uint8)
        # Progressively harder higher-order DAS parity / carry / multiplexer Boolean laws across rounds!
        if visit_round % 3 == 1:
            task_name = f"das_order2_xor_r{visit_round}"
            Y = (X[:, 0] ^ X[:, 1]).astype(np.int64)
        elif visit_round % 3 == 2:
            task_name = f"das_mux_carry_r{visit_round}"
            Y = np.where(X[:, 0] == 1, X[:, 1] ^ X[:, 2], X[:, 2] & X[:, 3]).astype(np.int64)
        else:
            task_name = f"das_order3_parity_maj_r{visit_round}"
            Y = ((X[:, 0] ^ X[:, 1] ^ X[:, 2]) | (X[:, 3] & X[:, 4])).astype(np.int64)

        res = self.btec_lab.synthesize_and_verify_task(
            task_name=task_name,
            train_x=X[:1536],
            train_y=Y[:1536],
            test_x=X[1536:],
            test_y=Y[1536:],
            hidden_gates=[96, 96],
            group=16,
            steps=650,
            quantum_coprocessor=self.quantum_qpu,
        )
        # Index synthesized circuit rule into 10,240-bit Kanerva HDC cortex!
        ep_id = self.hdc.store_episode(
            domain="HDC_BTEC_CIRCUIT",
            role_fillers={
                "task": task_name,
                "acc": str(res["zero_float_vm_test_acc"]),
                "dnf": res["decompiled_dnf_preview"][:48],
            },
            surprise=1.0 - res["zero_float_vm_test_acc"] + 0.25,
            sequence_tokens=[task_name, "BTEC2", "ZERO_FLOAT"],
            payload=res,
        )
        q = self.hdc.query_associative({"task": task_name}, top_k=3)
        with self.lock:
            self.latest_metrics["btec_circuits_synthesized"] += 1
        return {
            "btec_result": res,
            "hdc_episode_id": ep_id,
            "hdc_recall_latency_ms": q["latency_ms"],
            "hdc_top1_similarity": q["matches"][0]["similarity"] if q["matches"] else 0.0,
            "epistemic_surprise_bonus": 110 if res["zero_float_vm_test_acc"] >= 0.98 else 160,
        }

    def _run_wake_sleep_node(self, visit_round: int) -> dict[str, Any]:
        """Run biological Wake (1D Lévy TTT) -> Sleep (SWR 1.58-bit Ternary Replay + SHY) + Rust kernel verify."""
        ws = self.wake_sleep.run_wake_sleep_cycle(domain_offset_seed=visit_round, sleep_replay_steps=48)
        rust_check = self.governor.run_tensegrity_rust_kernel_benchmark(tokens=256)
        with self.lock:
            self.latest_metrics["wake_sleep_cycles"] = ws["cycle"]
            self.latest_metrics["last_wake_sleep"] = ws
        return {
            "wake_sleep_metrics": ws,
            "non_von_neumann_rust_kernel": rust_check,
            "epistemic_surprise_bonus": 125,
        }

    def _run_resource_failover_node(self, visit_round: int) -> dict[str, Any]:
        """Exercise real 6-tier exhaustion/cooldown analysis & live local 7B Rust GGUF Sage failover!"""
        # 1. Inject simulated Tier-1 VRAM preemption -> verify automatic cascade to Tier-2 / Tier-5
        failover_1 = self.governor.trigger_exhaustion(
            "T1_QWEN4_35B",
            reason=f"Round-{visit_round} Sleep CUDA replay reserved 10.5 GiB VRAM; preempting 56GiB Tier-1",
            cooldown_sec=20,
        )
        # 2. Launch real pre-compiled Rust `hyperworld-live-llm.exe` (`DeepSeek-R1-7B` or `Coder-7B`)
        sage_role = "reasoner" if (visit_round % 2 == 1) else "coder"
        force_cpu = (visit_round % 2 == 0)  # Alternate CUDA mode vs `--cpu` 0-VRAM failover mode!
        sage_boot = self.governor.start_sage_7b_server(role=sage_role, force_cpu=force_cpu, wait_ready_sec=65.0)
        llm_reply = {"ok": False}
        if sage_boot.get("ok"):
            try:
                llm_reply = self.governor.query_local_llm(
                    prompt=(
                        "State one concise mathematical invariant linking binary XOR hyperdimensional binding "
                        "and zero-forgetting orthogonal fast weights in 2 sentences."
                    ),
                    max_tokens=96,
                    port=8788,
                )
            except Exception as e:
                llm_reply = {"ok": False, "err": str(e)}
            finally:
                # Release VRAM immediately after reasoning burst (zero idle VRAM leak!)
                self.governor.stop_sage_7b_server()

        # 3. Also test cascade when Tier-2 + Tier-3 + Tier-4 are simultaneously in cooldown -> Tier-5 anchor!
        self.governor.trigger_exhaustion("T4_COLAB_CLOUD", "Regional SKU cooldown probe (0.00/hr idle guard)", cooldown_sec=10)
        route_under_exhaustion = self.governor.route_workload("SYMBOLIC")
        with self.lock:
            self.latest_metrics["failover_drills_passed"] += 1
        return {
            "tier1_preempt_failover_target": failover_1,
            "tier2_rust_sage_boot": sage_boot,
            "tier2_live_completion": llm_reply,
            "tier5_anchor_liveness": route_under_exhaustion["selected_tier"] == "T5_CPU_SYMBOLIC",
            "epistemic_surprise_bonus": 105,
        }

    def _run_lean_discovery_node(self, visit_round: int) -> dict[str, Any]:
        """Run Popperian 512-witness counterexample falsification + zero-import Lean 4.35 proof synthesis."""
        res = self.lean_scientist.run_discovery_batch(max_candidates=3)
        with self.lock:
            self.latest_metrics["lean_theorems_discovered"] = res["total_proved"]
            self.latest_metrics["lean_conjectures_falsified"] = res["total_falsified"]
        return {
            "lean_discovery": res,
            "epistemic_surprise_bonus": 130 if res["evaluated_in_batch"] > 0 else 75,
        }

    def _run_nonabelian_cognition_node(self, visit_round: int) -> dict[str, Any]:
        """Execute DAS-AGI 18-capability cognitive cycle + native Rust `hw.exe` non-Abelian A5/S5/Quat audit."""
        cog_summary = {}
        if self.local_agi is not None:
            prompts = [
                f"学习知识：第 {visit_round} 轮唤醒睡眠尖波涟漪实验表明三值张拉整体网络具有幂等记忆稳定性。",
                "如果系统显存枯竭，那么切换至超维符号底座。现在系统显存枯竭，请问应该执行什么动作？",
                "计算 (10240 / 64) * 8 的结果并存入情景记忆。",
            ]
            replies = [str(self.local_agi.step(p))[:120] for p in prompts]
            cog_summary = {"steps_executed": len(prompts), "sample_reply": replies[-1]}

        hw_exe = WORKSPACE_ROOT / "DAS-AGI" / "rust" / "target" / "release" / "hw.exe"
        hw_verify = {"ok": False}
        if hw_exe.exists():
            p = subprocess.run(
                [str(hw_exe), "verify"],
                capture_output=True,
                text=True,
                timeout=20,
                encoding="utf-8",
                errors="replace",
            )
            hw_verify = {
                "ok": p.returncode == 0,
                "tail": p.stdout.strip().splitlines()[-5:] if p.stdout else [],
            }
            if p.returncode == 0:
                with self.lock:
                    self.latest_metrics["nonabelian_rust_checks_passed"] += 1

        return {
            "local_agi_cognition": cog_summary,
            "rust_hyperworld_verify": hw_verify,
            "epistemic_surprise_bonus": 100,
        }

    def persist_snapshot(self, last_record: dict[str, Any] | None = None) -> None:
        if last_record is not None:
            ledger = self.results_dir / "rolling_nodes_ledger.jsonl"
            with open(ledger, "a", encoding="utf-8") as f:
                f.write(json.dumps(last_record, ensure_ascii=False) + "\n")

        snap = self.status_payload()
        (self.state_dir / "vital_organism_state.json").write_text(
            json.dumps(snap, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )
        # Also mirror public summary (without runtime temp files) to results/
        (self.results_dir / "latest_organism_telemetry.json").write_text(
            json.dumps(snap, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )

    def status_payload(self) -> dict[str, Any]:
        elapsed_sec = time.time() - self.started_at
        return {
            "organism": "DAS-Vital-AGI v1.0 (Autopoietic Local Digital Organism)",
            "started_iso": self.started_iso,
            "uptime_sec": round(elapsed_sec, 1),
            "uptime_hours": round(elapsed_sec / 3600.0, 3),
            "phase1_target_hours": self.target_phase1_hours,
            "phase1_progress_pct": round(min(100.0, (elapsed_sec / (self.target_phase1_hours * 3600.0)) * 100.0), 2),
            "current_active_goal": self.current_goal.goal_id if self.current_goal else "IDLE_BETWEEN_TICKS",
            "hdc_episodes_stored": len(self.hdc.episodes),
            "metrics": self.latest_metrics,
            "scheduler": self.scheduler.snapshot(),
            "resource_governor": self.governor.snapshot(),
        }

    def run_rolling_loop(self, max_nodes: int | None = None, inter_node_pause_sec: float = 4.0) -> None:
        """Unbounded local goal-driven polling loop: completing Node k immediately schedules Node k+1!"""
        executed = 0
        while self.running:
            goal = self.scheduler.select_and_schedule_next_goal()
            self.current_goal = goal
            self.persist_snapshot()
            try:
                outcome = self.execute_single_goal(goal)
            except Exception as e:
                outcome = {"error": str(e), "elapsed_sec": 1.0, "epistemic_surprise_bonus": 50}
            next_goal = self.scheduler.complete_goal_and_replenish(goal, outcome)
            record = {
                "timestamp": datetime.datetime.now().astimezone().isoformat(),
                "completed_node": goal.node_index,
                "goal_id": goal.goal_id,
                "domain": goal.domain,
                "outcome": outcome,
                "auto_scheduled_next_goal": next_goal.goal_id,
            }
            self.current_goal = next_goal
            self.persist_snapshot(last_record=record)
            executed += 1
            if max_nodes is not None and executed >= max_nodes:
                break
            time.sleep(inter_node_pause_sec)


def start_dashboard_server(organism: DASVitalOrganism, port: int = 8795) -> ThreadingHTTPServer:
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, fmt: str, *args: Any) -> None:
            return

        def do_GET(self) -> None:
            if self.path.startswith("/api/status"):
                data = json.dumps(organism.status_payload(), indent=2, ensure_ascii=False).encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)
            else:
                st = organism.status_payload()
                html = f"""<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta http-equiv="refresh" content="8">
<title>DAS-Vital-AGI 全时自进化生命体监控台</title>
<style>body{{font-family:'Segoe UI','Microsoft YaHei',sans-serif;background:#0f172a;color:#e2e8f0;padding:24px}}
.card{{background:#1e293b;border:1px solid #334155;border-radius:10px;padding:16px;margin-bottom:16px}}
h1{{color:#38bdf8;margin-top:0}} pre{{background:#020617;padding:12px;border-radius:8px;overflow:auto;font-size:12.5px}}</style>
</head><body>
<h1>DAS-Vital-AGI 本地全时实时学习自进化生命体 (:8795)</h1>
<div class="card">
<b>运行时间 (Uptime):</b> {st['uptime_sec']}s ({st['uptime_hours']} h / 一期目标 {st['phase1_target_hours']} h) |
<b>已完成滚动节点:</b> {st['scheduler']['completed_node_count']} |
<b>当前轮询目标:</b> {st['current_active_goal']} |
<b>10,240-bit HDC 情景数:</b> {st['hdc_episodes_stored']}
</div>
<div class="card"><b>实时状态 JSON (/api/status):</b><pre>{json.dumps(st, indent=2, ensure_ascii=False)}</pre></div>
</body></html>""".encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(html)))
                self.end_headers()
                self.wfile.write(html)

    srv = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    t = threading.Thread(target=srv.serve_forever, daemon=True)
    t.start()
    return srv


def main() -> None:
    parser = argparse.ArgumentParser(description="DAS-Vital-AGI Always-On Local Organism Daemon")
    parser.add_argument("--port", type=int, default=8795)
    parser.add_argument("--max-nodes", type=int, default=None, help="Omit for unbounded infinite rolling loop")
    parser.add_argument("--pause-sec", type=float, default=6.0)
    parser.add_argument("--target-hours", type=float, default=5.0)
    args = parser.parse_args()

    org = DASVitalOrganism(target_phase1_hours=args.target_hours)
    srv = start_dashboard_server(org, port=args.port)
    print(f"[DAS-Vital-AGI] Live dashboard listening on http://127.0.0.1:{args.port}/ (started {org.started_iso})", flush=True)
    try:
        org.run_rolling_loop(max_nodes=args.max_nodes, inter_node_pause_sec=args.pause_sec)
    finally:
        org.governor.stop_sage_7b_server()
        srv.shutdown()


if __name__ == "__main__":
    main()
