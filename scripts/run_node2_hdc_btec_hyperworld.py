"""Milestone Node 2 Deep Cross-Disciplinary Study:
10,240-bit Kanerva HDC Compositional Capacity Scaling (K=1..32 Bundled Role-Fillers),
Multi-Order BTEC Zero-Float Boolean Gate Circuits vs Floating-Point MLP Phase-Drift Benchmark,
and Non-Abelian A5/S5/Quaternion HyperWorld Order-Sensitivity Audit.
"""
from __future__ import annotations

import json
import subprocess
import sys
import time
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F

REPO_ROOT = Path(__file__).resolve().parent.parent
WORKSPACE_ROOT = REPO_ROOT.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from das_vital.btec_circuit_evolver import BTECCircuitEvolutionLab
from das_vital.hdc_associative_cortex import KanervaAssociativeCortex, hdc_encode_sequence, hdc_normalized_similarity


def benchmark_hdc_capacity_scaling() -> list[dict]:
    """Measure exact unbinding retrieval accuracy & query latency as K bundled Role⊗Filler pairs scale 1..32."""
    cortex = KanervaAssociativeCortex(max_episodes=4096)
    distractors = [f"dist_val_{i}" for i in range(100)]
    results = []
    for k_slots in [1, 7, 15, 25, 35, 49, 65, 85, 111]:
        trials = 40
        correct = 0
        total = 0
        t0 = time.perf_counter()
        for tr in range(trials):
            roles = [f"r_{tr}_{s}" for s in range(k_slots)]
            fillers = [f"v_{tr}_{s}" for s in range(k_slots)]
            candidates = fillers + distractors
            composite = cortex.encode_record(dict(zip(roles, fillers)))
            for r_k, v_k in zip(roles, fillers):
                pred, _ = cortex.unbind_role_query(composite, r_k, candidates)
                if pred == v_k:
                    correct += 1
                total += 1
        dt_ms = (time.perf_counter() - t0) * 1000.0 / max(total, 1)
        results.append(
            {
                "k_bundled_pairs": k_slots,
                "candidate_pool_size": k_slots + len(distractors),
                "unbind_accuracy": round(correct / max(total, 1), 4),
                "mean_unbind_latency_ms": round(dt_ms, 4),
            }
        )
    return results


def train_float_mlp_baseline(train_x: np.ndarray, train_y: np.ndarray, test_x: np.ndarray, test_y: np.ndarray, steps: int = 800) -> dict:
    """Matched parameter-scale FP32 2-layer ReLU MLP baseline to test parity/carry generalization vs BTEC."""
    dev = "cuda" if torch.cuda.is_available() else "cpu"
    t0 = time.perf_counter()
    torch.manual_seed(137)
    mlp = nn.Sequential(
        nn.Linear(train_x.shape[1], 64),
        nn.ReLU(),
        nn.Linear(64, 64),
        nn.ReLU(),
        nn.Linear(64, 2),
    ).to(dev)
    opt = torch.optim.AdamW(mlp.parameters(), lr=3e-3, weight_decay=1e-4)
    tx = torch.tensor(train_x, dtype=torch.float32, device=dev)
    ty = torch.tensor(train_y, dtype=torch.long, device=dev)
    vx = torch.tensor(test_x, dtype=torch.float32, device=dev)
    for _ in range(steps):
        opt.zero_grad()
        loss = F.cross_entropy(mlp(tx), ty)
        loss.backward()
        opt.step()
    mlp.eval()
    with torch.no_grad():
        preds = mlp(vx).argmax(dim=-1).cpu().numpy()
    acc = float((preds == test_y).mean())
    return {"fp32_mlp_test_acc": round(acc, 4), "elapsed_sec": round(time.perf_counter() - t0, 3)}


def benchmark_btec_vs_float_mlp() -> list[dict]:
    """Compare zero-float `.btec` Boolean gate synthesis against FP32 ReLU MLP across 4 discrete algorithmic laws."""
    lab = BTECCircuitEvolutionLab(WORKSPACE_ROOT, REPO_ROOT / "results" / "btec_circuits")
    rng = np.random.default_rng(20261211)
    X = rng.integers(0, 2, size=(3072, 16), dtype=np.uint8)

    tasks = [
        ("order2_xor_16b", (X[:, 0] ^ X[:, 1]).astype(np.int64)),
        ("order3_parity_16b", (X[:, 0] ^ X[:, 1] ^ X[:, 2]).astype(np.int64)),
        ("order4_parity_16b", (X[:, 0] ^ X[:, 1] ^ X[:, 2] ^ X[:, 3]).astype(np.int64)),
        ("mux4_router_16b", np.where(X[:, 0] == 1, X[:, 1] ^ X[:, 2], X[:, 3] & X[:, 4]).astype(np.int64)),
        (
            "full_adder_carry2_16b",
            (((X[:, 0] & X[:, 1]) | ((X[:, 0] ^ X[:, 1]) & X[:, 2])) ^ (X[:, 3] & X[:, 4])).astype(np.int64),
        ),
    ]
    rows = []
    for tname, Y in tasks:
        fixed_btec = lab.synthesize_and_verify_task(
            task_name=f"{tname}_fixed",
            train_x=X[:2048],
            train_y=Y[:2048],
            test_x=X[2048:],
            test_y=Y[2048:],
            hidden_gates=[96, 96, 64],
            group=16,
            steps=950,
            learnable_wires=False,
        )
        routed_btec = lab.synthesize_and_verify_task(
            task_name=f"{tname}_routed",
            train_x=X[:2048],
            train_y=Y[:2048],
            test_x=X[2048:],
            test_y=Y[2048:],
            hidden_gates=[64, 64, 48],
            group=16,
            steps=1050,
            learnable_wires=True,
        )
        mlp_res = train_float_mlp_baseline(X[:2048], Y[:2048], X[2048:], Y[2048:], steps=1050)
        rows.append(
            {
                "task": tname,
                "fixed_wire_btec_acc": fixed_btec["zero_float_vm_test_acc"],
                "routed_wire_btec_acc": routed_btec["zero_float_vm_test_acc"],
                "btec_torch_vm_exact": routed_btec["torch_vs_btec_vm_bit_exact"],
                "routed_btec_size_bytes": routed_btec["btec_size_bytes"],
                "fp32_mlp_acc": mlp_res["fp32_mlp_test_acc"],
                "dnf_preview": routed_btec["decompiled_dnf_preview"],
            }
        )
    return rows


def verify_nonabelian_hyperworld() -> dict:
    """Run native Rust `hw.exe verify` + Python `das_agi.order_audit` comparing Quaternion vs commutative XOR."""
    hw_exe = WORKSPACE_ROOT / "DAS-AGI" / "rust" / "target" / "release" / "hw.exe"
    out = {"rust_hw_verify_ok": False, "rust_lines": [], "order_audit": {}}
    if hw_exe.exists():
        p = subprocess.run([str(hw_exe), "verify"], capture_output=True, text=True, timeout=30, encoding="utf-8", errors="replace")
        out["rust_hw_verify_ok"] = p.returncode == 0
        out["rust_lines"] = p.stdout.strip().splitlines()[-10:]
    p2 = subprocess.run(
        [sys.executable, "-m", "das_agi.order_audit"],
        cwd=str(WORKSPACE_ROOT / "DAS-AGI"),
        capture_output=True,
        text=True,
        timeout=20,
        encoding="utf-8",
        errors="replace",
    )
    if p2.returncode == 0 and p2.stdout.strip():
        try:
            out["order_audit"] = json.loads(p2.stdout.strip())
        except Exception:
            out["order_audit_raw"] = p2.stdout.strip()[:300]
    return out


def plot_node2_figures(hdc_rows: list[dict], btec_rows: list[dict]) -> str:
    fig_dir = REPO_ROOT / "paper" / "figures"
    fig_dir.mkdir(parents=True, exist_ok=True)
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.2, 4.0))

    ks = [r["k_bundled_pairs"] for r in hdc_rows]
    accs = [r["unbind_accuracy"] * 100.0 for r in hdc_rows]
    ax1.plot(ks, accs, marker="o", lw=2.0, color="#1b9e77", label="10,240-bit Kanerva HDC Unbinding (%)")
    ax1.axvline(7, color="#d95f02", ls="--", lw=1.2, label="Miller Working Memory (7±2)")
    ax1.set_xlabel("Bundled (Role ⊕ Filler) Pairs K in Single 10,240-Bit Vector")
    ax1.set_ylabel("Exact Unbinding Accuracy (%) vs 100 Distractors")
    ax1.set_ylim(40, 103)
    ax1.set_title("(a) 10,240-Bit Binary HDC Superposition Capacity")
    ax1.grid(True, linestyle="--", alpha=0.35)
    ax1.legend(loc="lower left", fontsize=8.5)

    tasks = [r["task"].replace("_16b", "") for r in btec_rows]
    x = np.arange(len(tasks))
    w = 0.26
    f_acc = [r["fixed_wire_btec_acc"] * 100.0 for r in btec_rows]
    r_acc = [r["routed_wire_btec_acc"] * 100.0 for r in btec_rows]
    m_acc = [r["fp32_mlp_acc"] * 100.0 for r in btec_rows]
    ax2.bar(x - w, f_acc, w, label="Petersen Fixed-Wire BTEC (0-FP)", color="#984ea3", edgecolor="#222")
    ax2.bar(x, r_acc, w, label="DAS Wire-Routed BTEC (0-FP,Smaller!)", color="#1b9e77", edgecolor="#222")
    ax2.bar(x + w, m_acc, w, label="Dense FP32 ReLU MLP", color="#377eb8", edgecolor="#222")
    ax2.set_xticks(x)
    ax2.set_xticklabels(tasks, fontsize=7.5, rotation=10)
    ax2.set_ylim(45, 108)
    ax2.set_ylabel("Held-Out Test Accuracy (%)")
    ax2.set_title("(b) Curing Fixed-Wire BTEC Underfitting via Wire Routing")
    ax2.grid(axis="y", linestyle="--", alpha=0.35)
    ax2.legend(loc="lower right", fontsize=7.8)

    fig.tight_layout()
    out_pdf = fig_dir / "node2_hdc_and_btec_coevolution.pdf"
    fig.savefig(out_pdf, bbox_inches="tight")
    plt.close(fig)
    return str(out_pdf)


def main() -> None:
    t0 = time.perf_counter()
    hdc_rows = benchmark_hdc_capacity_scaling()
    btec_rows = benchmark_btec_vs_float_mlp()
    hw_audit = verify_nonabelian_hyperworld()
    fig_path = plot_node2_figures(hdc_rows, btec_rows)

    report = {
        "milestone": "NODE_2_HDC_BTEC_HYPERWORLD",
        "elapsed_sec": round(time.perf_counter() - t0, 2),
        "hdc_10240_capacity_scaling": hdc_rows,
        "btec_vs_fp32_mlp": btec_rows,
        "nonabelian_hyperworld_audit": hw_audit,
        "figure": fig_path,
    }
    out_json = REPO_ROOT / "results" / "node2_hdc_btec_report.json"
    out_json.parent.mkdir(parents=True, exist_ok=True)
    out_json.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps({"ok": True, "elapsed_sec": report["elapsed_sec"], "btec_vs_fp32_mlp": btec_rows}, indent=2))


if __name__ == "__main__":
    main()
