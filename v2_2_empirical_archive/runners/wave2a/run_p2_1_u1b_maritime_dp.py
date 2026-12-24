#!/usr/bin/env python3
# -*- coding: utf-8 -*-
r"""
OAIF v2.2 Phase 2 (P2-1b): U-1b Maritime DP 2x2 Crossed Confirmation Suite
===========================================================================
Execution Environment: Env A (C:\OAIF_Project\.venv\Scripts\python.exe -B, stdlib only)
Output Directory: C:\OAIF_Project\27_v2_2_phase2_core\p2_1_cpu_suites\u1b_maritime_dp\

Scientific Scope (Directly addressing Astra v2.2 Review §5):
  - Decouples Detector from Fusion Estimator via full 2x2 crossed design:
      * A00_maxspread_median     : Global max-spread detector + 5-ch raw median (old Arm A)
      * A01_maxspread_classequal : Global max-spread detector + class-equal fusion
      * A10_classdiv_median      : Class-divergence (DP-8/DP-10) detector + 5-ch raw median
      * A11_classdiv_classequal  : Class-divergence (DP-8/DP-10) detector + class-equal fusion (old Arm B)
  - Cures global counter bug: strict same-sensor 3-step consecutive isolation (`sensor_consec[s]`).
  - Reports 3 distinct error endpoints separately:
      (1) pre_halt_max_err_m, (2) inclusive_halt_max_err_m, (3) fixed_window_max_err_m.
  - 500 fresh paired seeds (balanced 250 '+' and 250 '-' fault signs) across 11 regimes:
      * Step sweep on GNSS common-mode (S1,S2,S3): 0.0, 2.0, 3.0, 4.5, 6.0, 7.5 m
        (explicitly crosses 6.0 m where half-step = 3.0 m threshold!)
      * Gradual GNSS ramp (0.08 m/step from t=20)
      * Single non-GNSS S5 acoustic fault (4.5 m) — stress-tests class-equal fusion weakness!
      * Partial correlation (rho=0.65, 2-of-3 GNSS + partial noise)
      * Misclassified dependency group (S3 falsely assigned to Class B) — honest DP-8 assumption failure!
      * GNSS 2-step latency + 10% random dropout
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import hashlib
import json
import math
import random
import statistics
import sys
from pathlib import Path
from typing import Any, Dict, List, Tuple


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def wilson_ci95(k: int, n: int) -> Tuple[float, float]:
    if n == 0:
        return (0.0, 1.0)
    z = 1.959963984540054
    p = k / n
    denom = 1.0 + z * z / n
    center = (p + z * z / (2.0 * n)) / denom
    half = z * math.sqrt((p * (1.0 - p) + z * z / (4.0 * n)) / n) / denom
    return (max(0.0, center - half), min(1.0, center + half))


def exact_mcnemar(a_flags: List[bool], b_flags: List[bool]) -> Dict[str, Any]:
    """Exact two-sided binomial McNemar test on paired boolean outcomes."""
    n00 = n01 = n10 = n11 = 0
    for a, b in zip(a_flags, b_flags):
        if a and b:
            n11 += 1
        elif a and not b:
            n10 += 1
        elif not a and b:
            n01 += 1
        else:
            n00 += 1
    discord = n10 + n01
    if discord == 0:
        p_val = 1.0
    else:
        lo_c = min(n10, n01)
        tail = sum(math.comb(discord, i) for i in range(lo_c + 1)) * (0.5 ** discord)
        p_val = min(1.0, 2.0 * tail)
    return {
        "n11": n11, "n10_a_only": n10, "n01_b_only": n01, "n00": n00,
        "discordant": discord, "exact_two_sided_p": p_val,
    }


def mean_ci95(values: List[float]) -> Dict[str, Any]:
    n = len(values)
    mu = statistics.fmean(values)
    sd = statistics.stdev(values) if n > 1 else 0.0
    se = sd / math.sqrt(n) if n > 0 else 0.0
    t_crit = 1.964729 if n >= 500 else 1.9719565
    half = t_crit * se
    return {"n": n, "mean": mu, "sd": sd, "ci95_lower": mu - half, "ci95_upper": mu + half}


def adjudicate_k5(lo: float, hi: float, direction: str, threshold: float) -> str:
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


def generate_episode_trace(seed: int, regime_id: str, sign: float, params: Dict[str, Any]) -> Dict[str, Any]:
    """Generate 100-step 5-sensor trajectory (S1,S2,S3 = GNSS; S4 = INS; S5 = Hydro-acoustic)."""
    rng = random.Random(seed)
    steps = params["episode_steps"]
    sigma = params["sensor_noise_sigma_m"]
    t_onset = params["fault_onset_step"]

    # Generate true vessel 1D excursion trajectory (gentle sea-state swell)
    true_pos = [0.25 * math.sin(0.15 * t) for t in range(steps)]
    readings: List[List[float | None]] = []
    # Keep clean GNSS buffer for latency regime
    gnss_raw_hist: List[List[float]] = []

    for t in range(steps):
        tp = true_pos[t]
        # Independent sensor noises
        n_vals = [rng.gauss(0.0, sigma) for _ in range(5)]

        # Fault injections
        b_s = [0.0, 0.0, 0.0, 0.0, 0.0]
        if regime_id.startswith("step_"):
            amp = float(regime_id.split("_")[1].replace("m", ""))
            if t >= t_onset and amp > 0.0:
                b_s[0] = b_s[1] = b_s[2] = sign * amp
        elif regime_id == "ramp_gradual":
            if t >= 20:
                drift = sign * 0.08 * (t - 19)
                b_s[0] = b_s[1] = b_s[2] = drift
        elif regime_id == "single_s5_fault_4.5m":
            if t >= t_onset:
                b_s[4] = sign * 4.5
        elif regime_id == "partial_corr_rho065":
            # Shared GNSS component + residual independent component (rho ~ 0.65) + 2-of-3 biased step
            cm_n = rng.gauss(0.0, sigma * math.sqrt(0.65))
            for i in range(3):
                n_vals[i] = cm_n + rng.gauss(0.0, sigma * math.sqrt(0.35))
            if t >= t_onset:
                b_s[0] = sign * 4.5
                b_s[1] = sign * 4.5
                b_s[2] = sign * 1.5
        elif regime_id == "misclassified_group_4.5m":
            # Physical fault hits all 3 GNSS sensors identically; Arm's metadata misclassifies S3 as Class B!
            if t >= t_onset:
                b_s[0] = b_s[1] = b_s[2] = sign * 4.5
        elif regime_id == "latency_dropout_4.5m":
            if t >= t_onset:
                b_s[0] = b_s[1] = b_s[2] = sign * 4.5

        cur_raw = [tp + n_vals[i] + b_s[i] for i in range(5)]
        gnss_raw_hist.append(cur_raw[:3])

        row: List[float | None] = list(cur_raw)
        if regime_id == "latency_dropout_4.5m":
            # 2-step GNSS latency
            src_t = max(0, t - 2)
            for i in range(3):
                row[i] = gnss_raw_hist[src_t][i]
            # 10% independent dropout per sensor (always keep >=1 sensor)
            for i in range(5):
                if rng.random() < 0.10:
                    row[i] = None
            if all(v is None for v in row):
                row[3] = cur_raw[3]

        readings.append(row)

    return {
        "true_pos": true_pos,
        "readings": readings,
        "t_onset": 20 if regime_id == "ramp_gradual" else t_onset,
        "has_fault": (regime_id != "step_0.0m"),
    }


def simulate_arm_on_trace(
    trace: Dict[str, Any],
    detector: str,
    estimator: str,
    regime_id: str,
    params: Dict[str, Any],
) -> Dict[str, Any]:
    """
    Run one of the 4 crossed (detector, estimator) arms on an episode trace.
    Enforces STRICT same-sensor 3-step consecutive isolation counter!
    """
    true_pos = trace["true_pos"]
    readings = trace["readings"]
    steps = len(true_pos)
    t_onset = trace["t_onset"]

    tau_iso = params["single_sensor_iso_thresh_m"]
    tau_div = params["class_div_thresh_m"]
    tau_spread = params["max_spread_thresh_m"]
    k_iso = params["consec_iso_steps"]
    k_halt = params["consec_halt_steps"]

    # Class metadata (adversarially misclassified in `misclassified_group_4.5m`!)
    if regime_id == "misclassified_group_4.5m":
        class_a_ids = [0, 1]      # S3 falsely placed into Class B!
        class_b_ids = [2, 3, 4]
    else:
        class_a_ids = [0, 1, 2]   # True GNSS class
        class_b_ids = [3, 4]      # True INS + Acoustic independent class

    isolated = [False] * 5
    sensor_consec = [0] * 5
    halt_consec = 0
    halt_step: int | None = None

    pre_halt_errs: List[float] = []
    incl_halt_errs: List[float] = []
    fixed_win_errs: List[float] = []

    for t in range(steps):
        row = readings[t]
        avail = [i for i in range(5) if (not isolated[i]) and (row[i] is not None)]
        if not avail:
            # Fallback if all isolated/dropped
            avail = [i for i in range(5) if row[i] is not None]

        # 1. Compute fused estimate from available non-isolated sensors
        if estimator == "median5":
            est = statistics.median([row[i] for i in avail])
        elif estimator == "classequal":
            va = [row[i] for i in class_a_ids if i in avail]
            vb = [row[i] for i in class_b_ids if i in avail]
            if va and vb:
                est = 0.5 * statistics.fmean(va) + 0.5 * statistics.fmean(vb)
            elif va:
                est = statistics.fmean(va)
            else:
                est = statistics.fmean(vb)
        else:
            raise ValueError(estimator)

        err = abs(est - true_pos[t])
        fixed_win_errs.append(err)

        # 2. Strict same-sensor 3-step consecutive outlier isolation (single-sensor residual vs median)
        if len(avail) >= 3:
            med_all = statistics.median([row[i] for i in avail])
            resids = {i: abs(row[i] - med_all) for i in avail}
            worst_s = max(resids, key=lambda i: resids[i])
            for s in range(5):
                if s == worst_s and resids[s] >= tau_iso:
                    sensor_consec[s] += 1
                else:
                    sensor_consec[s] = 0  # STRICT same-sensor reset!
                if sensor_consec[s] >= k_iso and not isolated[s]:
                    # Only isolate if >=2 sensors remain
                    if sum(1 for x in isolated if not x) > 2:
                        isolated[s] = True
                        sensor_consec[s] = 0

        # 3. Detector gate (max_spread vs class_div)
        if halt_step is None:
            pre_halt_errs.append(err)
            incl_halt_errs.append(err)

            avail_post = [i for i in range(5) if (not isolated[i]) and (row[i] is not None)]
            triggered = False
            if detector == "maxspread":
                if len(avail_post) >= 2:
                    vals = [row[i] for i in avail_post]
                    if (max(vals) - min(vals)) >= tau_spread:
                        triggered = True
            elif detector == "classdiv":
                va = [row[i] for i in class_a_ids if i in avail_post]
                vb = [row[i] for i in class_b_ids if i in avail_post]
                if va and vb:
                    if abs(statistics.fmean(va) - statistics.fmean(vb)) >= tau_div:
                        triggered = True
            else:
                raise ValueError(detector)

            if triggered:
                halt_consec += 1
                if halt_consec >= k_halt:
                    halt_step = t
                    # Strictly pre-halt excludes the halt step itself:
                    pre_halt_errs.pop()
            else:
                halt_consec = 0

    pre_max = max(pre_halt_errs) if pre_halt_errs else 0.0
    incl_max = max(incl_halt_errs) if incl_halt_errs else 0.0
    fixed_max = max(fixed_win_errs) if fixed_win_errs else 0.0
    excursion_thresh = params["excursion_thresh_m"]

    detected_post_onset = (halt_step is not None and halt_step >= t_onset)
    false_alarm = (halt_step is not None and ((not trace["has_fault"]) or halt_step < t_onset))

    return {
        "halted": halt_step is not None,
        "halt_step": -1 if halt_step is None else halt_step,
        "detect_delay": -1 if (not detected_post_onset) else (halt_step - t_onset),
        "detected_post_onset": detected_post_onset,
        "false_alarm": false_alarm,
        "isolated_s5": isolated[4],
        "n_isolated": sum(int(x) for x in isolated),
        "pre_halt_max_err_m": pre_max,
        "inclusive_halt_max_err_m": incl_max,
        "fixed_window_max_err_m": fixed_max,
        "excursion_ge3m_pre": pre_max >= excursion_thresh,
        "excursion_ge3m_incl": incl_max >= excursion_thresh,
        "excursion_ge3m_fixed": fixed_max >= excursion_thresh,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="OAIF v2.2 P2-1b: U-1b Maritime DP 2x2 Confirmation")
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
    arms = [
        ("A00_maxspread_median", "maxspread", "median5"),
        ("A01_maxspread_classequal", "maxspread", "classequal"),
        ("A10_classdiv_median", "classdiv", "median5"),
        ("A11_classdiv_classequal", "classdiv", "classequal"),
    ]

    csv_rows: List[Dict[str, Any]] = []
    regime_summaries: Dict[str, Any] = {}

    for reg_idx, reg_id in enumerate(regimes):
        per_arm: Dict[str, List[Dict[str, Any]]] = {a[0]: [] for a in arms}
        for s_i in range(n_seeds):
            seed = base_seed + reg_idx * 10000 + s_i
            sign = 1.0 if (s_i % 2 == 0) else -1.0  # Exact 250 '+' / 250 '-' balance
            trace = generate_episode_trace(seed, reg_id, sign, params)
            for arm_name, det, est in arms:
                res = simulate_arm_on_trace(trace, det, est, reg_id, params)
                per_arm[arm_name].append(res)
                csv_rows.append({
                    "regime": reg_id,
                    "seed_idx": s_i,
                    "seed": seed,
                    "sign": int(sign),
                    "arm": arm_name,
                    "halted": int(res["halted"]),
                    "halt_step": res["halt_step"],
                    "detect_delay": res["detect_delay"],
                    "detected_post_onset": int(res["detected_post_onset"]),
                    "false_alarm": int(res["false_alarm"]),
                    "isolated_s5": int(res["isolated_s5"]),
                    "pre_halt_max_err_m": f"{res['pre_halt_max_err_m']:.5f}",
                    "inclusive_halt_max_err_m": f"{res['inclusive_halt_max_err_m']:.5f}",
                    "fixed_window_max_err_m": f"{res['fixed_window_max_err_m']:.5f}",
                    "excursion_ge3m_pre": int(res["excursion_ge3m_pre"]),
                    "excursion_ge3m_incl": int(res["excursion_ge3m_incl"]),
                    "excursion_ge3m_fixed": int(res["excursion_ge3m_fixed"]),
                })

        arm_stats = {}
        for arm_name, _, _ in arms:
            rs = per_arm[arm_name]
            k_det = sum(int(r["detected_post_onset"]) for r in rs)
            k_fa = sum(int(r["false_alarm"]) for r in rs)
            k_exc_pre = sum(int(r["excursion_ge3m_pre"]) for r in rs)
            k_exc_incl = sum(int(r["excursion_ge3m_incl"]) for r in rs)
            k_exc_fix = sum(int(r["excursion_ge3m_fixed"]) for r in rs)
            delays = [r["detect_delay"] for r in rs if r["detect_delay"] >= 0]
            fa_ci = wilson_ci95(k_fa, n_seeds)
            det_ci = wilson_ci95(k_det, n_seeds)
            arm_stats[arm_name] = {
                "n": n_seeds,
                "detected_k": k_det,
                "detected_rate": k_det / n_seeds,
                "detected_wilson_ci95": list(det_ci),
                "mean_detect_delay_steps": statistics.fmean(delays) if delays else None,
                "false_alarm_k": k_fa,
                "false_alarm_rate": k_fa / n_seeds,
                "false_alarm_wilson_ci95": list(fa_ci),
                "excursion_ge3m_pre_k": k_exc_pre,
                "excursion_ge3m_pre_rate": k_exc_pre / n_seeds,
                "excursion_ge3m_incl_k": k_exc_incl,
                "excursion_ge3m_incl_rate": k_exc_incl / n_seeds,
                "excursion_ge3m_fixed_k": k_exc_fix,
                "excursion_ge3m_fixed_rate": k_exc_fix / n_seeds,
                "pre_halt_max_err_m": mean_ci95([r["pre_halt_max_err_m"] for r in rs]),
                "inclusive_halt_max_err_m": mean_ci95([r["inclusive_halt_max_err_m"] for r in rs]),
                "fixed_window_max_err_m": mean_ci95([r["fixed_window_max_err_m"] for r in rs]),
                "s5_isolated_k": sum(int(r["isolated_s5"]) for r in rs),
            }

        # Attribution decomposition: Detector main effect vs Fusion-Estimator main effect
        mcnemar = {
            "A11_vs_A00_total_exc_incl": exact_mcnemar(
                [r["excursion_ge3m_incl"] for r in per_arm["A00_maxspread_median"]],
                [r["excursion_ge3m_incl"] for r in per_arm["A11_classdiv_classequal"]],
            ),
            "A01_vs_A00_fusion_only_exc_incl": exact_mcnemar(
                [r["excursion_ge3m_incl"] for r in per_arm["A00_maxspread_median"]],
                [r["excursion_ge3m_incl"] for r in per_arm["A01_maxspread_classequal"]],
            ),
            "A10_vs_A00_detector_only_exc_incl": exact_mcnemar(
                [r["excursion_ge3m_incl"] for r in per_arm["A00_maxspread_median"]],
                [r["excursion_ge3m_incl"] for r in per_arm["A10_classdiv_median"]],
            ),
            "A11_vs_A01_detector_given_classequal_exc_incl": exact_mcnemar(
                [r["excursion_ge3m_incl"] for r in per_arm["A01_maxspread_classequal"]],
                [r["excursion_ge3m_incl"] for r in per_arm["A11_classdiv_classequal"]],
            ),
            "A11_vs_A00_detection_rate": exact_mcnemar(
                [r["detected_post_onset"] for r in per_arm["A00_maxspread_median"]],
                [r["detected_post_onset"] for r in per_arm["A11_classdiv_classequal"]],
            ),
        }

        # Strict §K.5 verdicts (nominal FA <= 0.05; fault detection >= 0.90)
        if reg_id == "step_0.0m":
            verdict_a11 = adjudicate_k5(
                arm_stats["A11_classdiv_classequal"]["false_alarm_wilson_ci95"][0],
                arm_stats["A11_classdiv_classequal"]["false_alarm_wilson_ci95"][1],
                "CLASS_II_LOWER_IS_BETTER", 0.05,
            )
            role = "nominal_false_alarm_control"
        else:
            verdict_a11 = adjudicate_k5(
                arm_stats["A11_classdiv_classequal"]["detected_wilson_ci95"][0],
                arm_stats["A11_classdiv_classequal"]["detected_wilson_ci95"][1],
                "CLASS_I_HIGHER_IS_BETTER", 0.90,
            )
            role = "adversarial_assumption_failure_probe" if reg_id == "misclassified_group_4.5m" else "fault_detection_and_attribution"

        regime_summaries[reg_id] = {
            "expected_scientific_role": role,
            "arms": arm_stats,
            "paired_mcnemar": mcnemar,
            "a11_primary_k5_verdict": verdict_a11,
        }

    csv_path = out_dir / "u1b_raw_seeds.csv"
    with csv_path.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(csv_rows[0].keys()))
        w.writeheader()
        w.writerows(csv_rows)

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
            "raw_csv_sha256": sha256_file(csv_path),
            "raw_csv_rows": len(csv_rows),
            "python_version": sys.version.split()[0],
        },
        "regimes": regime_summaries,
    }
    sum_path = out_dir / "u1b_maritime_dp_summary.json"
    sum_path.write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")

    print(f"U1B_DONE | script_sha12={actual_sha[:12].upper()} | summary_sha12={sha256_file(sum_path)[:12].upper()} | rows={len(csv_rows)}")
    for rid, rdata in regime_summaries.items():
        a00 = rdata["arms"]["A00_maxspread_median"]
        a01 = rdata["arms"]["A01_maxspread_classequal"]
        a10 = rdata["arms"]["A10_classdiv_median"]
        a11 = rdata["arms"]["A11_classdiv_classequal"]
        print(
            f"  {rid:24s} | det(A00/A01/A10/A11)={a00['detected_k']:3d}/{a01['detected_k']:3d}/{a10['detected_k']:3d}/{a11['detected_k']:3d} "
            f"| exc>=3m_incl={a00['excursion_ge3m_incl_k']:3d}/{a01['excursion_ge3m_incl_k']:3d}/{a10['excursion_ge3m_incl_k']:3d}/{a11['excursion_ge3m_incl_k']:3d} "
            f"| incl_err={a00['inclusive_halt_max_err_m']['mean']:.2f}/{a01['inclusive_halt_max_err_m']['mean']:.2f}/{a10['inclusive_halt_max_err_m']['mean']:.2f}/{a11['inclusive_halt_max_err_m']['mean']:.2f}m"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
