"""Levin Kt-Normalized Epistemic Free-Energy Rolling Research Goal Scheduler.

Implements Lean 4 Module 9 Theorem 18 (`levinEpistemicRate_asymm`):
- Never relies on a static finite checklist that halts when done!
- Maintains an evolving multi-domain research frontier; every time Node `k` finishes, updates
  empirical epistemic uncertainty & compute cost estimates, synthesizes the successor research
  goal `k + 1` maximizing `expected_epistemic_gain / compute_cost`, and polls indefinitely.
"""
from __future__ import annotations

import time
from dataclasses import asdict, dataclass, field
from typing import Any


@dataclass
class RollingResearchGoal:
    node_index: int
    goal_id: str
    domain: str
    title: str
    epistemic_uncertainty_int: int  # Scaled integer epistemic gain expectation (x1000)
    levin_compute_cost_int: int     # Strictly positive expected compute cost (>= 1)
    required_workload_kind: str     # SYMBOLIC | PLASTIC_TRAINING | FRONTIER_REASONING
    params: dict[str, Any] = field(default_factory=dict)

    @property
    def priority_ratio(self) -> float:
        return self.epistemic_uncertainty_int / max(1, self.levin_compute_cost_int)


class InfiniteRollingGoalScheduler:
    """Self-replenishing local goal-driven research scheduler with zero termination horizon."""

    DOMAINS = [
        ("HDC_BTEC_COEVOLUTION", "SYMBOLIC", "10,240-bit Kanerva HDC + BTEC Zero-Float Boolean Circuit Synthesis"),
        ("WAKESLEEP_SWR_CONSOLIDATION", "PLASTIC_TRAINING", "Tononi Wake-Sleep SWR Replay & 1.58-Bit Ternary Crystallization"),
        ("RESOURCE_FAILOVER_STRESS", "FRONTIER_REASONING", "6-Tier Exhaustion Fault-Injection & Multi-Sage Council Co-Reasoning"),
        ("LEAN4_POPPERIAN_DISCOVERY", "SYMBOLIC", "Popperian Counterexample Falsification & Zero-Import Lean 4 Theorem Synthesis"),
        ("NONABELIAN_HYPERWORLD_COGNITION", "SYMBOLIC", "DAS-AGI 18-Capability Cognitive Loop + Rust HyperWorld Non-Abelian Verification"),
    ]

    def __init__(self) -> None:
        self.completed_nodes: list[dict[str, Any]] = []
        self.domain_uncertainty: dict[str, int] = {
            "HDC_BTEC_COEVOLUTION": 960,
            "WAKESLEEP_SWR_CONSOLIDATION": 940,
            "RESOURCE_FAILOVER_STRESS": 910,
            "LEAN4_POPPERIAN_DISCOVERY": 890,
            "NONABELIAN_HYPERWORLD_COGNITION": 860,
        }
        self.domain_cost: dict[str, int] = {
            "HDC_BTEC_COEVOLUTION": 12,
            "WAKESLEEP_SWR_CONSOLIDATION": 15,
            "RESOURCE_FAILOVER_STRESS": 14,
            "LEAN4_POPPERIAN_DISCOVERY": 11,
            "NONABELIAN_HYPERWORLD_COGNITION": 12,
        }
        self.domain_visits: dict[str, int] = {d[0]: 0 for d in self.DOMAINS}
        self._next_node_idx = 1

    def select_and_schedule_next_goal(self, available_tiers_summary: dict[str, Any] | None = None) -> RollingResearchGoal:
        """Select the highest `(epistemicGain / computeCost)` goal using exact cross-multiplication."""
        candidates: list[RollingResearchGoal] = []
        for dom_key, wkind, base_title in self.DOMAINS:
            visits = self.domain_visits[dom_key]
            gain = max(150, self.domain_uncertainty[dom_key])
            cost = max(1, self.domain_cost[dom_key])
            # UCB-Levin Exploration Bonus ensures every cognitive frontier receives balanced visits!
            ucb_bonus = 1100 if visits == 0 else int(420 / (visits + 1))
            effective_gain = gain + ucb_bonus
            candidates.append(
                RollingResearchGoal(
                    node_index=self._next_node_idx,
                    goal_id=f"NODE_{self._next_node_idx:04d}_{dom_key}",
                    domain=dom_key,
                    title=f"[Cycle {visits + 1}] {base_title}",
                    epistemic_uncertainty_int=int(effective_gain),
                    levin_compute_cost_int=int(cost),
                    required_workload_kind=wkind,
                    params={"visit_round": visits + 1, "scheduled_at": time.time()},
                )
            )

        # Sort strictly by exact integer cross-product `b.gain * a.cost < a.gain * b.cost` (Theorem 18!)
        best = candidates[0]
        for cand in candidates[1:]:
            if best.epistemic_uncertainty_int * cand.levin_compute_cost_int < (
                cand.epistemic_uncertainty_int * best.levin_compute_cost_int
            ):
                best = cand
        return best

    def complete_goal_and_replenish(self, goal: RollingResearchGoal, outcome: dict[str, Any]) -> RollingResearchGoal:
        """Record completed node, update epistemic posteriors from surprise/falsification, and immediately schedule Node k+1!"""
        dom = goal.domain
        self.domain_visits[dom] += 1
        self._next_node_idx += 1

        # Update epistemic uncertainty: drops when solved cleanly, spikes when new surprise/falsification emerges!
        surprise_bonus = int(outcome.get("epistemic_surprise_bonus", 95))
        self.domain_uncertainty[dom] = max(180, int(self.domain_uncertainty[dom] * 0.72) + surprise_bonus)
        # Other domains gently regain epistemic priority as backbone representations evolve
        for other in self.domain_uncertainty:
            if other != dom:
                self.domain_uncertainty[other] = min(1200, self.domain_uncertainty[other] + 65)

        actual_sec = float(outcome.get("elapsed_sec", 10.0))
        # Clamp minimum effective Levin scheduling cost >= 8 so sub-second lookups don't starve deep training!
        self.domain_cost[dom] = max(8, int(0.7 * self.domain_cost[dom] + 0.3 * max(8.0, actual_sec)))

        next_goal = self.select_and_schedule_next_goal()
        self.completed_nodes.append(
            {
                "node_index": goal.node_index,
                "goal_id": goal.goal_id,
                "domain": goal.domain,
                "title": goal.title,
                "priority_ratio": round(goal.priority_ratio, 3),
                "completed_at": time.time(),
                "outcome_summary": outcome,
                "next_scheduled_goal_id": next_goal.goal_id,
            }
        )
        return next_goal

    def snapshot(self) -> dict[str, Any]:
        nxt = self.select_and_schedule_next_goal()
        return {
            "completed_node_count": len(self.completed_nodes),
            "domain_visits": dict(self.domain_visits),
            "domain_uncertainty": dict(self.domain_uncertainty),
            "domain_cost": dict(self.domain_cost),
            "next_queued_goal": asdict(nxt),
            "recent_completed": self.completed_nodes[-10:],
        }
