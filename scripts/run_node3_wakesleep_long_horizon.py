"""Milestone Node 3 Deep Cross-Disciplinary Study:
12-Day Long-Horizon Biological Wake-Sleep SWR 1.58-Bit Ternary Consolidation vs
Static Frozen Backbone vs Eternal-Wake Naive Continual Plasticity (No Sleep / No Orthogonal Gate).
"""
from __future__ import annotations

import argparse
import copy
import json
import math
import subprocess
import sys
import time
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import torch
import torch.nn.functional as F

REPO_ROOT = Path(__file__).resolve().parent.parent
WORKSPACE_ROOT = REPO_ROOT.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))
if str(WORKSPACE_ROOT / "das-autoevolve-agi") not in sys.path:
    sys.path.insert(0, str(WORKSPACE_ROOT / "das-autoevolve-agi"))

from das_vital.hdc_associative_cortex import KanervaAssociativeCortex
from das_vital.wake_sleep_consolidation import WakeSleepTernaryConsolidator


def run_ablation_study(n_days: int = 32, warmup_steps: int = 420, sleep_steps: int = 90) -> dict:
    t0 = time.perf_counter()
    hdc = KanervaAssociativeCortex(max_episodes=4096)
    state_dir = REPO_ROOT / "runtime_state" / "node3_ablation"
    if state_dir.exists():
        for f in state_dir.iterdir():
            if f.is_file():
                f.unlink()
    state_dir.mkdir(parents=True, exist_ok=True)

    # Initialize & warm up a shared initial Symplectic 1.58-Bit Ternary backbone
    vital = WakeSleepTernaryConsolidator(
        WORKSPACE_ROOT,
        state_dir,
        hdc,
        seq_len=128,
        batch_size=16,
        homeostatic_fast_budget=10.0,
    )
    boot = vital.bootstrap_foundation_if_needed(warmup_steps=warmup_steps)
    base_init_state = copy.deepcopy(vital.model.state_dict())

    # Clone identical starting model for Regime B (Eternal-Wake Naive Continual Plasticity, no Sleep SWR)
    naive_model = copy.deepcopy(vital.model)
    naive_model.spec.orthogonal_anchor_projection = False
    naive_opt = torch.optim.AdamW(naive_model.parameters(), lr=2.2e-3, weight_decay=0.0)

    # Static frozen baseline anchor PPL
    static_anchor_ppl = vital.evaluate_split_ppl(vital.valid_tokens, start_offset=0, n_batches=12, use_ttt=False)

    days_trace = []
    stride = vital.batch_size * (vital.seq_len + 1)

    for day in range(1, n_days + 1):
        novel_offset = (18_000_000 + day * 1_103_515) % (len(vital.train_tokens) - 250_000)
        sup_x, sup_y = vital._sample_window(vital.train_tokens, novel_offset, n_batches=1)
        eval_x, eval_y = vital._sample_window(vital.train_tokens, novel_offset + stride, n_batches=1)

        # --- Regime A: Static Frozen Model on Novel Stream ---
        vital.model.load_state_dict(base_init_state)
        vital.model.eval()
        with torch.no_grad():
            _, s_loss = vital.model(eval_x, eval_y, use_ttt=False)
            static_novel_ppl = float(math.exp(min(float(s_loss.item()), 15.0)))

        # Restore evolving DAS-Vital model state from checkpoint
        ckpt = torch.load(state_dir / "vital_symplectic_backbone.pt", map_location=vital.device, weights_only=True)
        vital.model.load_state_dict(ckpt["model"])
        vital.recalibrate_anchor_subspace()

        # --- Regime C: Biological Wake (1D Lévy Orthogonal TTT) + Sleep (SWR Ternary Replay + Tononi SHY) ---
        ws = vital.run_wake_sleep_cycle(domain_offset_seed=day * 17, sleep_replay_steps=sleep_steps)

        # --- Regime B: Eternal-Wake Naive Continual Fine-Tuning (No Sleep SWR, No Homeostatic Down-scaling) ---
        naive_model.train()
        for _ in range(24):
            naive_opt.zero_grad(set_to_none=True)
            with torch.amp.autocast("cuda", dtype=torch.bfloat16, enabled=(vital.device == "cuda")):
                _, n_loss = naive_model(sup_x, sup_y, use_ttt=False)
            n_loss.backward()
            torch.nn.utils.clip_grad_norm_(naive_model.parameters(), 1.0)
            naive_opt.step()

        naive_model.eval()
        naive_anc_losses = []
        with torch.no_grad():
            for b in range(12):
                ax, ay = vital._sample_window(vital.valid_tokens, b * stride, n_batches=1)
                with torch.amp.autocast("cuda", dtype=torch.bfloat16, enabled=(vital.device == "cuda")):
                    _, al = naive_model(ax, ay, use_ttt=False)
                naive_anc_losses.append(float(al.item()))
            _, nl_eval = naive_model(eval_x, eval_y, use_ttt=False)
        naive_anchor_ppl = float(math.exp(min(sum(naive_anc_losses) / len(naive_anc_losses), 15.0)))
        naive_novel_ppl = float(math.exp(min(float(nl_eval.item()), 15.0)))
        naive_weight_drift = float(
            sum(
                (p.detach().float() - base_init_state[k].to(p.device).float()).norm().item()
                for k, p in naive_model.named_parameters()
                if k in base_init_state
            )
        )

        days_trace.append(
            {
                "day": day,
                "static_anchor_ppl": round(static_anchor_ppl, 2),
                "static_novel_ppl": round(static_novel_ppl, 2),
                "naive_eternal_wake_anchor_ppl": round(naive_anchor_ppl, 2),
                "naive_eternal_wake_novel_ppl": round(naive_novel_ppl, 2),
                "naive_cumulative_synaptic_drift": round(naive_weight_drift, 3),
                "vital_wake_anchor_ppl": ws["anchor_during_wake_ttt_ppl"],
                "vital_post_sleep_anchor_ppl": ws["anchor_post_sleep_ppl"],
                "vital_wt103_test_ppl": ws["wt103_heldout_test_ppl"],
                "vital_wake_ttt_novel_ppl": ws["novel_stream_wake_ttt_ppl"],
                "vital_post_sleep_ternary_novel_ppl": ws["novel_stream_post_sleep_ternary_ppl"],
                "vital_wake_fast_energy": ws["wake_fast_weight_energy"],
                "vital_post_sleep_fast_energy": ws["post_sleep_fast_weight_energy"],
            }
        )
        # Incremental per-day checkpoint so live progress is always inspectable!
        partial_path = REPO_ROOT / "runtime_state" / "node3_live_progress.json"
        partial_path.write_text(
            json.dumps({"completed_days": day, "total_days": n_days, "latest": days_trace[-1]}, indent=2),
            encoding="utf-8",
        )

    # Verify consolidated `.tensegrity` binary arena directly on Non-Von-Neumann Rust kernel!
    kernel_exe = WORKSPACE_ROOT / "das-tensegrity-os" / "rust_os_kernel" / "target" / "release" / "tensegrity-os-kernel.exe"
    arena_path = state_dir / "vital_consolidated.tensegrity"
    rust_verify = {"ok": False}
    if kernel_exe.exists() and arena_path.exists():
        p = subprocess.run(
            [str(kernel_exe), str(arena_path), "512"],
            capture_output=True,
            text=True,
            timeout=20,
            encoding="utf-8",
            errors="replace",
        )
        rust_verify = {
            "ok": p.returncode == 0,
            "arena_bytes": arena_path.stat().st_size,
            "stdout_tail": p.stdout.strip().splitlines()[-6:] if p.stdout else [],
        }

    fig_path = plot_node3_figure(days_trace, vital.homeostatic_fast_budget)
    return {
        "milestone": "NODE_3_WAKESLEEP_SWR_CONSOLIDATION",
        "bootstrap": boot,
        "n_days": n_days,
        "days_trace": days_trace,
        "non_von_neumann_rust_verify": rust_verify,
        "figure": "paper/figures/node3_wakesleep_swr_ablation.pdf",
        "elapsed_sec": round(time.perf_counter() - t0, 2),
    }


def plot_node3_figure(trace: list[dict], budget: float) -> str:
    fig_dir = REPO_ROOT / "paper" / "figures"
    fig_dir.mkdir(parents=True, exist_ok=True)
    days = [r["day"] for r in trace]

    fig, axes = plt.subplots(1, 3, figsize=(13.4, 3.9))

    # Panel A: Protected Anchor PPL (Catastrophic Forgetting vs Wake-Sleep Consolidation!)
    axes[0].plot(days, [r["static_anchor_ppl"] for r in trace], ls="--", lw=1.5, color="#666666", label="Static Frozen Baseline")
    axes[0].plot(days, [r["naive_eternal_wake_anchor_ppl"] for r in trace], marker="x", lw=2.0, color="#e41a1c", label="Eternal-Wake Naive FT (Catastrophic Drift)")
    axes[0].plot(days, [r["vital_post_sleep_anchor_ppl"] for r in trace], marker="o", lw=2.2, color="#1b9e77", label="DAS-Vital Wake-Sleep SWR (1.58-Bit Ternary)")
    axes[0].set_xlabel("Continual Wake-Sleep Day / Sector")
    axes[0].set_ylabel("Protected Anchor Validation PPL (Lower = Better)")
    axes[0].set_title("(a) Lifelong Anchor Retention & Continual Improvement")
    axes[0].grid(True, linestyle="--", alpha=0.35)
    axes[0].legend(fontsize=7.6)

    # Panel B:Held-Out WT103 Test PPL Progress across Sleep Crystallization Cycles
    axes[1].plot(days, [r["vital_wt103_test_ppl"] for r in trace], marker="s", lw=2.1, color="#377eb8", label="WT103 Held-Out Test PPL (Post-Sleep)")
    axes[1].plot(days, [r["vital_wake_ttt_novel_ppl"] for r in trace], marker="^", lw=1.6, ls=":", color="#ff7f00", label="Novel Sector Online Wake 1D-Levy TTT PPL")
    axes[1].set_xlabel("Continual Wake-Sleep Day / Sector")
    axes[1].set_ylabel("Perplexity (PPL, Lower = Better)")
    axes[1].set_title("(b) 1.58-Bit Ternary Crystallization & Wake Plasticity")
    axes[1].grid(True, linestyle="--", alpha=0.35)
    axes[1].legend(fontsize=7.8)

    # Panel C: Tononi Synaptic Homeostasis (Fast-Weight Energy vs Naive Drift)
    axes[2].plot(days, [r["vital_wake_fast_energy"] for r in trace], marker="^", lw=1.7, color="#d95f02", label="End-of-Wake Fast-Weight Energy")
    axes[2].plot(days, [r["vital_post_sleep_fast_energy"] for r in trace], marker="o", lw=2.0, color="#1b9e77", label="Post-Sleep Down-Scaled Energy (SHY)")
    axes[2].axhline(budget, color="#b2182b", ls="--", lw=1.2, label=f"Homeostatic Viability Cap ({budget})")
    axes[2].set_xlabel("Continual Wake-Sleep Day / Sector")
    axes[2].set_ylabel("Fast-Weight Synaptic Norm Energy")
    axes[2].set_title("(c) Tononi Synaptic Homeostasis Non-Saturation")
    axes[2].grid(True, linestyle="--", alpha=0.35)
    axes[2].legend(fontsize=7.6)

    fig.tight_layout()
    out_pdf = fig_dir / "node3_wakesleep_swr_ablation.pdf"
    fig.savefig(out_pdf, bbox_inches="tight")
    plt.close(fig)
    return str(out_pdf)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--days", type=int, default=32)
    ap.add_argument("--warmup", type=int, default=420)
    ap.add_argument("--sleep-steps", type=int, default=90)
    args = ap.parse_args()
    rep = run_ablation_study(n_days=args.days, warmup_steps=args.warmup, sleep_steps=args.sleep_steps)
    out_json = REPO_ROOT / "results" / "node3_wakesleep_report.json"
    out_json.parent.mkdir(parents=True, exist_ok=True)
    out_json.write_text(json.dumps(rep, indent=2, ensure_ascii=False), encoding="utf-8")
    print(
        json.dumps(
            {
                "ok": True,
                "elapsed_sec": rep["elapsed_sec"],
                "day1_test_ppl": rep["days_trace"][0]["vital_wt103_test_ppl"],
                "dayN_test_ppl": rep["days_trace"][-1]["vital_wt103_test_ppl"],
                "naive_final_anchor_ppl": rep["days_trace"][-1]["naive_eternal_wake_anchor_ppl"],
                "vital_final_anchor_ppl": rep["days_trace"][-1]["vital_post_sleep_anchor_ppl"],
                "rust_kernel_ok": rep["non_von_neumann_rust_verify"]["ok"],
            },
            indent=2,
        )
    )
