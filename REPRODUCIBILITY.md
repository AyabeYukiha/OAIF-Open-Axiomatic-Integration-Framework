# OAIF `v2.2.0` Reproducibility & Independent Verification Guide

This guide provides portable, relative-path commands (zero hardcoded host directories, zero mutation of frozen baselines) to verify checksums and reproduce deterministic `OAIF v2.1 + v2.2` verification suites on any Windows, macOS, or Linux machine.

---

## 1. One-Command Portable Zero-GPU Verification (`Python 3.10+`, `< 10` Seconds)

Run from the repository root (`_verify_out` must not already exist; the verifier refuses output-directory collisions):

```bash
python -B v2_2_slayer_e5/run_v2_2_portable_verify.py --out-dir _verify_out
```

This single command verifies:
1. **`SHA256SUMS_V2_2_RELEASE.txt`**: exact SHA-256 parity across 100% of `v2.2` thesis, `S-Layer e5`, and empirical archive files (protected by `.gitattributes` LF rules).
2. **`S-Layer v2.2 (e5)` (`30C003F33967`)**: runs all **`66/66`** hardening tests + **`240/240`** legacy `Exp 1.2` parity + **`20/20`** compliant `TRANSFER_MANIFEST` `transfer_eligible=True` checks + **`4/4`** `Appendix G` replays (`0` silent scrubbing).
3. **Suite A (`3,200` paired runs)**: deterministic reproduction into `_verify_out/suite_a_replay/` matching frozen `10_experiments_c4/suite_a_intergenerational/suite_a_v2_raw_replicates_20261214.csv` (`R1 Arm 3 = 5000/5000`, `R2 Arm 3 = 0/5000`).

---

## 2. Independent Replay of `Wave 2A` Deterministic CPU Suites (`Env A`, Zero GPU)

All five `Wave 2A` CPU runners reside in `v2_2_empirical_archive/runners/wave2a/` and accept isolated `--out-dir` arguments:

- `v2_2_empirical_archive/runners/wave2a/run_p2_1_suite_a_ecc_cost.py` (`A-ECC` real bit-level 3-copy voting + `A-Cost` sensitivity grid)
- `v2_2_empirical_archive/runners/wave2a/run_p2_1_u1b_maritime_dp.py` (`U-1b` maritime DP common-mode & class-equal weighting)
- `v2_2_empirical_archive/runners/wave2a/run_p2_1_u2b_covert_channel.py` (`U-2b` Channel A committed vs. Channel B abort-position side channel)
- `v2_2_empirical_archive/runners/wave2a/run_p2_1_u4b_mini_zpes.py` (`U-4b` deconfounded discrete `Mini-ZPES`)
- `v2_2_empirical_archive/runners/wave2a/run_p2_1_e2b_neural_mini_zpes.py` (`E2b` neural `Mini-ZPES` proxy ablations)

---

## 3. Replaying GPU Suites (`Wave 2B` & `Wave 2C`, NVIDIA L4 / 24 GB VRAM)

Self-contained Colab L4 notebooks and exact locked runners are archived in:
- `v2_2_empirical_archive/runners/wave2b/`: `OAIF_v2_2_P2_4_CrossGen_Chain_L4.ipynb`, `OAIF_v2_2_P2_5_E1_F1_Delimiter_C4New_L4.ipynb`, `OAIF_v2_2_P2_5B_Pythia5_L4.ipynb`
- `v2_2_empirical_archive/runners/wave2c/`: `OAIF_v2_2_P2_6_Lexical_Blind_Vision_v7_L4.ipynb`, `OAIF_v2_2_P2_6X_OCR_vs_Framing_L4.ipynb`

Full untruncated multi-megabyte ledgers (`78k` `P2-5` ledger, `U-5` twin `19.0M` checkpoints, `Qwen2.5-VL-3B` LoRA v2 weights) are hosted at [Open-Axiomatic-Integration-Framework on Hugging Face](https://huggingface.co/Open-Axiomatic-Integration-Framework).

---

## 4. Historical `v2.1` Line-Ending Errata & Preserved Controls

Per `Appendix K §K.5`, all frozen `v2.1.0-preprint` baselines (`08_`–`14_`) and diagnostic controls (`Suite A v1`, `Suite B v1`, `P0-01` demoted vision baselines on HF) remain preserved unmodified. For the 38 text files that exhibited CRLF/LF dual hashes in the initial `v2.1.0-preprint` checkout prior to `.gitattributes` adoption, see `v2_2_empirical_archive/phase1_errata/V2_1_GITHUB_LINE_ENDING_ERRATA_104.json`.
