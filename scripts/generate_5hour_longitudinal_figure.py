"""Plot the real 5+ Hour Longitudinal Autonomous Organism Rolling Ledger (`rolling_nodes_ledger.jsonl`)."""
from __future__ import annotations

import datetime
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

REPO_ROOT = Path(__file__).resolve().parent.parent


def main() -> None:
    ledger_path = REPO_ROOT / "results" / "rolling_nodes_ledger.jsonl"
    records = []
    if ledger_path.exists():
        for line in ledger_path.read_text(encoding="utf-8", errors="ignore").splitlines():
            if line.strip():
                try:
                    records.append(json.loads(line))
                except Exception:
                    pass

    if not records:
        print("No ledger records found")
        return

    t0 = datetime.datetime.fromisoformat(records[0]["timestamp"]).timestamp()
    times_hr = [(datetime.datetime.fromisoformat(r["timestamp"]).timestamp() - t0) / 3600.0 for r in records]
    domains = [r["domain"] for r in records]

    unique_doms = [
        "HDC_BTEC_COEVOLUTION",
        "NONABELIAN_HYPERWORLD_COGNITION",
        "LEAN4_POPPERIAN_DISCOVERY",
        "WAKESLEEP_SWR_CONSOLIDATION",
        "RESOURCE_FAILOVER_STRESS",
    ]
    colors = {
        "HDC_BTEC_COEVOLUTION": "#1b9e77",
        "NONABELIAN_HYPERWORLD_COGNITION": "#377eb8",
        "LEAN4_POPPERIAN_DISCOVERY": "#7570b3",
        "WAKESLEEP_SWR_CONSOLIDATION": "#d95f02",
        "RESOURCE_FAILOVER_STRESS": "#e7298a",
    }

    fig_dir = REPO_ROOT / "paper" / "figures"
    fig_dir.mkdir(parents=True, exist_ok=True)
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.2, 4.0))

    # Panel A: Cumulative autonomous nodes completed over multi-hour real wall-clock uptime
    cum_total = np.arange(1, len(records) + 1)
    ax1.plot(times_hr, cum_total, lw=2.3, color="#0f172a", label=f"Total Autonomous Nodes ({len(records)})")
    for dom in unique_doms[:3]:
        c_dom = np.cumsum([1 if d == dom else 0 for d in domains])
        ax1.plot(times_hr, c_dom, lw=1.6, ls="--", color=colors[dom], label=dom.replace("_", " ").title()[:26])
    ax1.set_xlabel("Continuous Daemon Wall-Clock Uptime (Hours)")
    ax1.set_ylabel("Cumulative Completed Goal-Driven Nodes")
    ax1.set_title("(a) Uninterrupted Local Goal-Driven Rolling Discovery Curve")
    ax1.grid(True, linestyle="--", alpha=0.35)
    ax1.legend(loc="upper left", fontsize=7.8)

    # Panel B: Synthesis of All Major Empirical Breakthroughs Across the 5+ Hour Campaign
    milestones = [
        "6L Static\nBaseline",
        "6L 48-Day\nWake-Sleep",
        "12L Stage-1\nWT103",
        "12L Dual-SWR\nWT103",
        "12L Dual-SWR\nQuantumAgent",
    ]
    ppls = [322.16, 98.879, 346.755, 165.342, 1.656]
    bar_cols = ["#94a3b8", "#15803d", "#64748b", "#0d9488", "#1d4ed8"]
    b2 = ax2.bar(milestones, ppls, color=bar_cols, width=0.52, edgecolor="#1e293b")
    ax2.set_yscale("log")
    ax2.set_ylim(0.8, 1200)
    ax2.set_ylabel("Held-Out Test Perplexity (Log Scale, Lower = Better)")
    ax2.set_title("(b) 1.58-Bit Ternary Symplectic Wake-Sleep PPL Milestones")
    ax2.grid(axis="y", linestyle="--", alpha=0.35)
    ax2.tick_params(axis="x", labelsize=8)
    for b, v in zip(b2, ppls):
        ax2.text(b.get_x() + b.get_width() / 2, v * 1.22, f"{v:.2f}", ha="center", fontweight="bold", fontsize=8.5)

    fig.tight_layout()
    out_pdf = fig_dir / "longitudinal_5hour_daemon_trace.pdf"
    fig.savefig(out_pdf, bbox_inches="tight")
    plt.close(fig)
    print(json.dumps({"ledger_nodes": len(records), "span_hours": round(max(times_hr), 3), "figure": str(out_pdf)}, indent=2))


if __name__ == "__main__":
    main()
