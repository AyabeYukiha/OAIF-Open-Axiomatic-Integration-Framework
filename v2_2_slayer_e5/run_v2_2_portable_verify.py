#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
OAIF v2.2.0 Portable Zero-GPU Independent Verifier
==================================================
Runs from any clone location on Windows / macOS / Linux (Python 3.10+, zero GPU):
  1. Verifies SHA256SUMS_V2_2_RELEASE.txt across all v2.2 files.
  2. Executes S-Layer v2.2-errata.5 full hardening suite (66/66 tests + 240/240 Exp 1.2 parity + 4/4 App G).
  3. Replays Suite A (3,200 rows) into a fresh isolated --out-dir (refuses overwriting non-empty dirs).
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

sys.dont_write_bytecode = True


def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as fh:
        for ch in iter(lambda: fh.read(65536), b""):
            h.update(ch)
    return h.hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser(description="OAIF v2.2.0 Portable Zero-GPU Independent Verifier")
    parser.add_argument("--out-dir", required=True, help="Fresh non-existing directory for isolated Suite A replay.")
    args = parser.parse_args()

    repo = Path(__file__).resolve().parents[1]
    out_dir = Path(args.out_dir).resolve()
    if out_dir.exists() and any(out_dir.iterdir()):
        print(f"[REFUSED] Output directory already exists and is non-empty: {out_dir}")
        return 2
    out_dir.mkdir(parents=True, exist_ok=True)

    # 1. Verify SHA256SUMS_V2_2_RELEASE.txt
    sums_p = repo / "SHA256SUMS_V2_2_RELEASE.txt"
    lines = [ln.strip().split("  ", 1) for ln in sums_p.read_text(encoding="utf-8").splitlines() if ln.strip()]
    bad = [rel for exp, rel in lines if not (repo / rel).is_file() or sha256_file(repo / rel) != exp]
    assert not bad, f"Checksum mismatch on {len(bad)} file(s): {bad[:5]}"
    print(f"[1/3 PASS] SHA256SUMS_V2_2_RELEASE.txt: {len(lines)}/{len(lines)} exact match")

    # 2. Verify S-Layer v2.2 (e5) engine integrity + 66/66 + 240/240 parity
    e5_dir = repo / "v2_2_slayer_e5" / "p1c_slayer_v2_2_hardening_5"
    assert sha256_file(e5_dir / "oaif_slayer_engine_v2_2_e5.py")[:12].upper() == "30C003F33967"
    # Run tests inside a temporary copy of the report check without mutating tracked report if read-only
    test_script = e5_dir / "run_slayer_v2_2_e5_tests.py"
    rep_before = (e5_dir / "slayer_v2_2_e5_hardening_report.json").read_bytes()
    try:
        proc = subprocess.run([sys.executable, "-B", str(test_script)], cwd=str(repo), capture_output=True, text=True, check=True)
    finally:
        # Restore timestamp-free frozen report bytes so running verifier never dirties git working tree!
        (e5_dir / "slayer_v2_2_e5_hardening_report.json").write_bytes(rep_before)
    print(f"[2/3 PASS] S-Layer v2.2 (e5) tests: {proc.stdout.strip().splitlines()[-1]}")

    # 3. Replay Suite A (3,200 rows) into isolated out_dir
    sa_out = out_dir / "suite_a_replay"
    sa_out.mkdir(parents=True, exist_ok=True)
    lock_p = repo / "10_experiments_c4" / "suite_a_intergenerational" / "SUITE_A_PRE_EXECUTION_LOCK_v2_20261214.json"
    orig_csv = repo / "10_experiments_c4" / "suite_a_intergenerational" / "suite_a_v2_raw_replicates_20261214.csv"
    subprocess.run(
        [sys.executable, "-B", str(repo / "06_scripts" / "run_suite_a_intergenerational_sim.py"), "--lock", str(lock_p), "--out-dir", str(sa_out)],
        cwd=str(repo), capture_output=True, text=True, check=True,
    )
    gen_csv = sa_out / "suite_a_v2_raw_replicates_20261214.csv"
    assert hashlib.sha256(gen_csv.read_bytes().replace(b"\r\n", b"\n")).hexdigest() == hashlib.sha256(orig_csv.read_bytes().replace(b"\r\n", b"\n")).hexdigest()
    agg = defaultdict(lambda: [0, 0])
    with gen_csv.open("r", encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            agg[(r["regime"], r["arm"])][0] += int(r["heldout_correct"])
            agg[(r["regime"], r["arm"])][1] += int(r["heldout_total"])
    assert agg[("R1_moderate_bottleneck", "arm_3_iie_controlled")] == [5000, 5000]
    assert agg[("R2_extreme_starvation", "arm_3_iie_controlled")] == [0, 5000]
    print("[3/3 PASS] Suite A (3,200 rows): LF-normalized exact parity (R1=5000/5000, R2=0/5000)")
    print("OAIF_V2_2_0_PORTABLE_VERIFY_ALL_PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
