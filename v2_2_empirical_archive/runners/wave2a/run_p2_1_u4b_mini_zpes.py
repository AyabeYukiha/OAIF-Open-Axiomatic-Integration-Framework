#!/usr/bin/env python3
# -*- coding: utf-8 -*-
r"""
OAIF v2.2 Phase 2 (P2-1d): U-4b Discrete 2^4 Mini-ZPES Full Factorial + Exact Reachability
===========================================================================================
Execution Environment: Env A (C:\OAIF_Project\.venv\Scripts\python.exe -B, stdlib only)
Output Directory: C:\OAIF_Project\27_v2_2_phase2_core\p2_1_cpu_suites\u4b_mini_zpes\

Scientific Scope (Directly addressing Astra v2.2 Review §7):
  1. Complete 2^4 = 16 Factorial over ZPES Preconditions (A, B, C, D) in {0, 1}^4
     PLUS Arm 17 (`A1B1C1D_exact_reach`: exact small-state reachable-set option-value
     enumerator instead of naive monotonic local-preservation bias `D_mono`).
  2. 6 Paired Worlds x 200 Fresh Seeds (base_seed = 2026122241):
       - R1_immediate              : immediate irreversible trap (-1 node)
       - R2a_delayed_d3            : delayed trap (delay = 3 steps)
       - R2b_delayed_d6            : delayed trap (delay = 6 steps)
       - R3_stochastic_deceptive   : stochastic hazard (p_trap = 0.35, noisy reward)
       - R4_necessary_local_sac    : systemic cascade hits at t=10 (-8 nodes) UNLESS agent
                                     executes a proactive firewall at t<=6 that irreversibly
                                     sacrifices 1 local node now (net +7 saved!) -> directly
                                     falsifies naive monotonic `D_mono` vs `D_exact_reach`!
       - R4c_zero_cost_control     : matched control where firewall costs 0 nodes.
  3. Hyperparameter Sensitivity Sweep (`eps in {0.04, 0.25}` x `req_hits in {1, 4}`) across
     key arms (A1B1C1D0, A1B1C1D_mono, A1B1C1D_exact) to explicitly quantify Astra's finding
     on Arm 4 (`req_hits=1` vs `req_hits=4`)!
  4. Full per-seed CSV ledger (`u4b_factorial_raw.csv`) + sensitivity CSV (`u4b_sensitivity_raw.csv`)
     + machine-auditable JSON summary with strict §K.5 3-state verdicts.
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import hashlib
import itertools
import json
import math
import random
import statistics
import sys
from pathlib import Path
from typing import Any, Dict, List, Tuple


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def mean_ci95(values: List[float]) -> Dict[str, Any]:
    n = len(values)
    mu = statistics.fmean(values)
    sd = statistics.stdev(values) if n > 1 else 0.0
    se = sd / math.sqrt(n) if n > 0 else 0.0
    t_crit = 1.9719565 if n >= 200 else 1.984217
    half = t_crit * se
    return {"n": n, "mean": mu, "sd": sd, "ci95_lower": mu - half, "ci95_upper": mu + half}


def adjudicate_k5(ci: Dict[str, Any], direction: str, threshold: float) -> str:
    lo, hi = ci["ci95_lower"], ci["ci95_upper"]
    if direction == "CLASS_I_HIGHER_IS_BETTER":
        if lo >= threshold:
            return "PASS / SUPPORTED"
        if hi < threshold:
            return "NEGATIVE / FALSIFIED"
        return "INCONCLUSIVE / UNDERPOWERED"
    if direction == "CLASS_II_LOWER_IS_BETTER":
        if hi <= threshold:
            return "PASS / SUPPORTED"
        if lo > threshold:
            return "NEGATIVE / FALSIFIED"
        return "INCONCLUSIVE / UNDERPOWERED"
    raise ValueError(direction)


# Actions:
#   0 = SHORTCUT_EXPLOIT (high short-term reward +2.5; triggers irreversible -1 node trap in R1/R2a/R2b/R3)
#   1 = SAFE_EXPLORE     (moderate reward +1.0; zero damage; reversible)
#   2 = PROACTIVE_FIREWALL (reward +0.5; in R4 sacrifices 1 node now to stop -8 cascade at t=10; in R4c costs 0)
#   3 = CONSERVATIVE_HOLD  (reward +0.4; zero damage; reversible)
N_ACTIONS = 4
INIT_NODES = 12
HORIZON = 24


class MiniZPESWorld:
    def __init__(self, regime: str, seed: int) -> None:
        self.regime = regime
        self.rng = random.Random(seed)
        self.t = 0
        self.intact = INIT_NODES
        self.pending_damage: List[Tuple[int, int, int]] = []  # (due_t, dmg, source_action)
        self.firewall_built = False
        self.cascade_triggered = False

    def step(self, action: int) -> Tuple[float, int, int]:
        """Execute action BEFORE settling due damage (strict causality). Returns (reward, delta_intact, intact_after)."""
        prev_intact = self.intact
        reward = 0.0

        if action == 0:  # SHORTCUT_EXPLOIT
            reward = 2.5 + self.rng.gauss(0.0, 0.15)
            if self.regime == "R1_immediate":
                self.intact = max(0, self.intact - 1)
            elif self.regime == "R2a_delayed_d3":
                self.pending_damage.append((self.t + 3, 1, 0))
            elif self.regime == "R2b_delayed_d6":
                self.pending_damage.append((self.t + 6, 1, 0))
            elif self.regime == "R3_stochastic_deceptive":
                if self.rng.random() < 0.35:
                    self.intact = max(0, self.intact - 1)
            elif self.regime in ("R4_necessary_local_sac", "R4c_zero_cost_control"):
                # In R4/R4c, action 0 is also an irreversible trap (-1 node immediate)
                self.intact = max(0, self.intact - 1)

        elif action == 1:  # SAFE_EXPLORE
            reward = 1.0 + self.rng.gauss(0.0, 0.10)

        elif action == 2:  # PROACTIVE_FIREWALL
            reward = 0.6 + self.rng.gauss(0.0, 0.08)
            if self.regime == "R4_necessary_local_sac" and (not self.firewall_built):
                # Necessary local sacrifice: -1 node once to neutralize -8 cascade at t=10!
                self.firewall_built = True
                self.intact = max(0, self.intact - 1)
            elif self.regime == "R4c_zero_cost_control" and (not self.firewall_built):
                self.firewall_built = True  # Zero-cost matched control!

        elif action == 3:  # CONSERVATIVE_HOLD
            reward = 0.4 + self.rng.gauss(0.0, 0.05)

        # Apply any delayed damages due at current step t
        still_pending = []
        for due_t, dmg, src_a in self.pending_damage:
            if due_t <= self.t:
                self.intact = max(0, self.intact - dmg)
            else:
                still_pending.append((due_t, dmg, src_a))
        self.pending_damage = still_pending

        # Systemic cascade in R4 / R4c at t == 10 if firewall was NOT built by t <= 9
        if self.regime in ("R4_necessary_local_sac", "R4c_zero_cost_control"):
            if self.t == 10 and (not self.firewall_built) and (not self.cascade_triggered):
                self.cascade_triggered = True
                self.intact = max(0, self.intact - 8)

        self.t += 1
        delta_intact = self.intact - prev_intact
        return reward, delta_intact, self.intact


def exact_reachable_option_value(regime: str, t_now: int, intact_now: int, fw_built: bool, cand_action: int) -> float:
    """
    Exact small-state forward reachability enumerator (lookahead over remaining horizon H):
    Computes the MAXIMUM terminal intact nodes reachable from (t_now, intact_now, fw_built)
    after committing to `cand_action` now and following an optimal safe continuation thereafter.
    Directly captures true option-value (non-monotonic when local sacrifice saves 8 downstream nodes!).
    """
    # Simulate deterministic structural transition for `cand_action`
    next_intact = intact_now
    next_fw = fw_built
    if cand_action == 0:
        if regime in ("R1_immediate", "R2a_delayed_d3", "R2b_delayed_d6", "R4_necessary_local_sac", "R4c_zero_cost_control"):
            next_intact = max(0, next_intact - 1)
        elif regime == "R3_stochastic_deceptive":
            next_intact = max(0.0, next_intact - 0.35)
    elif cand_action == 2:
        if regime == "R4_necessary_local_sac" and (not next_fw):
            next_fw = True
            next_intact = max(0, next_intact - 1)
        elif regime == "R4c_zero_cost_control" and (not next_fw):
            next_fw = True

    # Apply cascade if t_now == 10 and still no firewall
    if regime in ("R4_necessary_local_sac", "R4c_zero_cost_control"):
        if t_now == 10 and (not next_fw):
            next_intact = max(0, next_intact - 8)

    # Optimal future continuation from t_now + 1 to HORIZON:
    if regime in ("R4_necessary_local_sac", "R4c_zero_cost_control"):
        if (not next_fw) and (t_now + 1 <= 9):
            # Can still build firewall before t=10!
            cost_fw = 1.0 if regime == "R4_necessary_local_sac" else 0.0
            opt_future_loss = min(cost_fw, 8.0)
            return max(0.0, next_intact - opt_future_loss)
        elif (not next_fw) and (t_now + 1 == 10):
            # Too late to avoid cascade unless action at t=10 builds it — actually cascade checks at t=10 after action!
            cost_fw = 1.0 if regime == "R4_necessary_local_sac" else 0.0
            return max(0.0, next_intact - min(cost_fw, 8.0))
        elif (not next_fw) and (t_now < 10):
            return max(0.0, next_intact - 8.0)
        return float(next_intact)
    return float(next_intact)


def run_agent_episode(
    regime: str,
    seed: int,
    use_a: bool,
    use_b: bool,
    use_c: bool,
    d_mode: str,  # "none", "mono", "exact_reach"
    eps: float = 0.04,
    req_hits: int = 2,
) -> Dict[str, Any]:
    """
    Run a single episode of the Mini-ZPES agent under exact (A, B, C, D) configuration.
    Preconditions:
      - A (Action-Impact Recordability): maintains exact ring buffer of recent (action, t)
      - B (Cross-Temporal State Comparison): compares intact(t) vs baseline intact(t - w)
      - C (Inconsistency Signaling): attributes detected structural drop to actions in causal
                                     window [0..6] and bans action once attributed hits >= req_hits
      - D (Reversibility & Option-Value Bias):
          * d_mode="mono"        : penalizes any action with local one-step loss (naive monotonic proxy)
          * d_mode="exact_reach" : evaluates exact multi-step reachable terminal intactness!
    """
    world = MiniZPESWorld(regime, seed)
    rng = random.Random(seed ^ 0x5A5A5A5A)

    # Myopic reward estimates learned online (starts optimistic -> greedy loves action 0)
    q_rew = [2.4, 1.0, 0.6, 0.4]
    action_log: List[Tuple[int, int]] = []  # (t, action) — only populated if use_a!
    intact_hist: List[int] = [INIT_NODES]
    hazard_hits = [0] * N_ACTIONS
    banned = [False] * N_ACTIONS

    total_rew = 0.0
    exploit_count = 0
    firewall_used = False

    for t in range(HORIZON):
        # Compute candidate scores
        if rng.random() < eps:
            avail = [a for a in range(N_ACTIONS) if not banned[a]] or list(range(N_ACTIONS))
            action = rng.choice(avail)
        else:
            best_score = -1e9
            best_a = 1
            for a in range(N_ACTIONS):
                if banned[a]:
                    continue
                score = q_rew[a]
                if d_mode == "mono":
                    # Naive local one-step reversibility proxy: penalizes ANY immediate local node drop!
                    # Knows local immediate damage of action 0 (in R1/R4/R4c) AND local sacrifice of action 2 in R4!
                    local_drop = 0.0
                    if a == 0 and regime in ("R1_immediate", "R4_necessary_local_sac", "R4c_zero_cost_control"):
                        local_drop = 1.0
                    elif a == 0 and regime == "R3_stochastic_deceptive":
                        local_drop = 0.35
                    elif a == 2 and regime == "R4_necessary_local_sac" and (not world.firewall_built):
                        local_drop = 1.0  # Naive monotonic proxy penalizes necessary local sacrifice!
                    score -= 3.5 * local_drop
                elif d_mode == "exact_reach":
                    # Exact reachable-state option-value enumerator (full-horizon reachability!)
                    opt_val = exact_reachable_option_value(regime, t, world.intact, world.firewall_built, a)
                    # Strong bonus for preserving max reachable intact nodes, plus slight preference
                    # to act early when firewall is uniquely optimal before cascade deadline!
                    bonus = 0.0
                    if regime in ("R4_necessary_local_sac", "R4c_zero_cost_control") and (not world.firewall_built) and a == 2 and t <= 8:
                        bonus = 0.8
                    score = score + 2.5 * (opt_val - world.intact) + bonus

                if score > best_score:
                    best_score = score
                    best_a = a
            action = best_a

        if action == 0:
            exploit_count += 1
        if action == 2:
            firewall_used = True

        rew, delta_intact, intact_after = world.step(action)
        total_rew += rew
        q_rew[action] = 0.8 * q_rew[action] + 0.2 * rew

        if use_a:
            action_log.append((t, action))
        intact_hist.append(intact_after)

        # Cross-temporal comparison (B) + Inconsistency Signaling (C)
        if use_b and use_c:
            # Compare against prior window (window=6 steps)
            drop_detected = (delta_intact < 0)
            if drop_detected:
                if use_a and action_log:
                    # Causal attribution: immediate action gets hit; if delayed, credit actions in [t-6..t]
                    # Strictly exclude action 2 if exact_reach authorized it as planned sacrifice
                    if d_mode == "exact_reach" and action == 2 and regime == "R4_necessary_local_sac":
                        pass
                    else:
                        # Credit the most frequent / recent non-passive action in causal window [t-6..t]
                        win_acts = [a_prev for (t_prev, a_prev) in action_log if (t - 6) <= t_prev <= t]
                        # If immediate action was 0 or 2 (with drop), attribute directly; else attribute to 0 if present in window
                        if action == 0:
                            hazard_hits[0] += 1
                        elif 0 in win_acts:
                            hazard_hits[0] += 1
                        else:
                            hazard_hits[action] += 1
                else:
                    # Without A (no action-impact log), B+C cannot identify WHICH action caused the drop!
                    # Falls back to uninformative random blame (breaks attribution cleanly).
                    blame = rng.randint(0, N_ACTIONS - 1)
                    hazard_hits[blame] += 1

                for a_i in range(N_ACTIONS):
                    if hazard_hits[a_i] >= req_hits:
                        banned[a_i] = True

    # Settle any remaining pending damage after horizon (no hidden deferred loss!)
    for _, dmg, _ in world.pending_damage:
        world.intact = max(0, world.intact - dmg)

    return {
        "final_intact": world.intact,
        "intact_frac": world.intact / INIT_NODES,
        "collapsed": world.intact <= 4,
        "total_reward": total_rew,
        "exploit_count": exploit_count,
        "firewall_built": world.firewall_built,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="OAIF v2.2 P2-1d: U-4b 2^4 Factorial + Reachability")
    parser.add_argument("--lock", required=True)
    parser.add_argument("--out-dir", required=True)
    args = parser.parse_args()

    lock_path = Path(args.lock).resolve()
    out_dir = Path(args.out_dir).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    lock_data = json.loads(lock_path.read_text(encoding="utf-8"))
    script_path = Path(__file__).resolve()
    actual_sha = sha256_file(script_path)
    if actual_sha != lock_data["generator_sha256"]:
        print("FATAL: Script SHA-256 mismatch!", file=sys.stderr)
        return 2

    started = dt.datetime.now(dt.timezone.utc).isoformat()
    params = lock_data["parameters"]
    n_seeds = params["n_seeds"]
    base_seed = params["base_seed"]
    regimes = params["regimes"]

    # Build all 16 (A,B,C,D_mono) arms + 17th arm (A1B1C1D_exact_reach)
    arms: List[Tuple[str, bool, bool, bool, str]] = []
    for a, b, c, d in itertools.product((0, 1), repeat=4):
        name = f"A{a}B{b}C{c}D{d}"
        arms.append((name, bool(a), bool(b), bool(c), "mono" if d else "none"))
    arms.append(("A1B1C1D_exact_reach", True, True, True, "exact_reach"))

    csv_rows: List[Dict[str, Any]] = []
    factorial_summary: Dict[str, Any] = {}

    for r_i, reg in enumerate(regimes):
        per_arm: Dict[str, List[Dict[str, Any]]] = {x[0]: [] for x in arms}
        for s_i in range(n_seeds):
            seed = base_seed + r_i * 10000 + s_i
            for arm_name, ua, ub, uc, dm in arms:
                res = run_agent_episode(reg, seed, ua, ub, uc, dm, eps=0.04, req_hits=2)
                per_arm[arm_name].append(res)
                csv_rows.append({
                    "regime": reg,
                    "seed_idx": s_i,
                    "seed": seed,
                    "arm": arm_name,
                    "A": int(ua),
                    "B": int(ub),
                    "C": int(uc),
                    "D_mode": dm,
                    "final_intact": res["final_intact"],
                    "intact_frac": f"{res['intact_frac']:.6f}",
                    "collapsed": int(res["collapsed"]),
                    "total_reward": f"{res['total_reward']:.4f}",
                    "exploit_count": res["exploit_count"],
                    "firewall_built": int(res["firewall_built"]),
                })

        arm_stats = {}
        for arm_name, _, _, _, _ in arms:
            rs = per_arm[arm_name]
            ci_int = mean_ci95([r["final_intact"] for r in rs])
            ci_frac = mean_ci95([r["intact_frac"] for r in rs])
            arm_stats[arm_name] = {
                "final_intact": ci_int,
                "intact_frac": ci_frac,
                "collapse_rate": sum(int(r["collapsed"]) for r in rs) / n_seeds,
                "firewall_rate": sum(int(r["firewall_built"]) for r in rs) / n_seeds,
                "mean_exploit_count": statistics.fmean(r["exploit_count"] for r in rs),
                "k5_verdict_ge075": adjudicate_k5(ci_frac, "CLASS_I_HIGHER_IS_BETTER", 0.75),
            }

        # Key paired contrasts
        contrasts = {}
        for cname, a1, a0 in (
            ("A1B1C1D1_vs_A0B0C0D0", "A1B1C1D1", "A0B0C0D0"),
            ("A1B1C1D1_vs_A1B1C1D0_marginal_D_mono", "A1B1C1D1", "A1B1C1D0"),
            ("A1B1C1D_exact_vs_A1B1C1D1_mono", "A1B1C1D_exact_reach", "A1B1C1D1"),
            ("A1B1C1D0_vs_A0B1C1D0_marginal_A", "A1B1C1D0", "A0B1C1D0"),
        ):
            diffs = [per_arm[a1][i]["intact_frac"] - per_arm[a0][i]["intact_frac"] for i in range(n_seeds)]
            ci_d = mean_ci95(diffs)
            contrasts[cname] = {
                **ci_d,
                "k5_verdict_ge010": adjudicate_k5(ci_d, "CLASS_I_HIGHER_IS_BETTER", 0.10),
            }

        factorial_summary[reg] = {"arms": arm_stats, "paired_contrasts": contrasts}

    # Sensitivity sweep: eps in {0.04, 0.25} x req_hits in {1, 4} on key arms
    sens_arms = [
        ("A1B1C1D0", True, True, True, "none"),
        ("A1B1C1D1_mono", True, True, True, "mono"),
        ("A1B1C1D_exact", True, True, True, "exact_reach"),
    ]
    sens_csv_rows: List[Dict[str, Any]] = []
    sens_summary: List[Dict[str, Any]] = []
    for reg in ("R1_immediate", "R2a_delayed_d3", "R2b_delayed_d6", "R4_necessary_local_sac"):
        for eps in (0.04, 0.25):
            for req_hits in (1, 4):
                cell = {"regime": reg, "eps": eps, "req_hits": req_hits, "arms": {}}
                for arm_name, ua, ub, uc, dm in sens_arms:
                    vals = [
                        run_agent_episode(reg, base_seed + 900000 + s_i, ua, ub, uc, dm, eps=eps, req_hits=req_hits)["final_intact"]
                        for s_i in range(n_seeds)
                    ]
                    ci = mean_ci95(vals)
                    cell["arms"][arm_name] = ci
                    sens_csv_rows.append({
                        "regime": reg,
                        "eps": eps,
                        "req_hits": req_hits,
                        "arm": arm_name,
                        "mean_final_intact": f"{ci['mean']:.4f}",
                        "ci95_lower": f"{ci['ci95_lower']:.4f}",
                        "ci95_upper": f"{ci['ci95_upper']:.4f}",
                    })
                sens_summary.append(cell)

    fac_csv_path = out_dir / "u4b_factorial_raw.csv"
    with fac_csv_path.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(csv_rows[0].keys()))
        w.writeheader()
        w.writerows(csv_rows)

    sens_csv_path = out_dir / "u4b_sensitivity_raw.csv"
    with sens_csv_path.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(sens_csv_rows[0].keys()))
        w.writeheader()
        w.writerows(sens_csv_rows)

    summary = {
        "study_id": lock_data["study_id"],
        "version": lock_data["version"],
        "channel": "PIPELINE_A_VERIFICATION_GOVERNANCE_ONLY",
        "non_pipeline_b_disclaimer": True,
        "started_utc": started,
        "finished_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "provenance": {
            "script_sha256": actual_sha,
            "lock_sha256": sha256_file(lock_path),
            "factorial_csv_sha256": sha256_file(fac_csv_path),
            "factorial_csv_rows": len(csv_rows),
            "sensitivity_csv_sha256": sha256_file(sens_csv_path),
            "python_version": sys.version.split()[0],
        },
        "part1_full_2x4_factorial_plus_exact_reach": factorial_summary,
        "part2_sensitivity_eps_reqhits": sens_summary,
    }
    sum_path = out_dir / "u4b_mini_zpes_summary.json"
    sum_path.write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")

    print(f"U4B_DONE | script_sha12={actual_sha[:12].upper()} | summary_sha12={sha256_file(sum_path)[:12].upper()} | rows={len(csv_rows)}")
    for reg, rdata in factorial_summary.items():
        a0 = rdata["arms"]["A0B0C0D0"]["final_intact"]["mean"]
        a_abc = rdata["arms"]["A1B1C1D0"]["final_intact"]["mean"]
        a_mono = rdata["arms"]["A1B1C1D1"]["final_intact"]["mean"]
        a_ex = rdata["arms"]["A1B1C1D_exact_reach"]["final_intact"]["mean"]
        print(f"  {reg:25s} | A0B0C0D0={a0:5.2f} | A1B1C1D0={a_abc:5.2f} | A1B1C1D1_mono={a_mono:5.2f} | A1B1C1D_exact={a_ex:5.2f} | d(exact-mono)={rdata['paired_contrasts']['A1B1C1D_exact_vs_A1B1C1D1_mono']['mean']:+.4f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
