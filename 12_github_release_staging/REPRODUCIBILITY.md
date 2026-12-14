# OAIF Reproducibility & Independent Verification Guide

This document provides exact, deterministic commands to verify checksums and reproduce all four empirical suites of the **Open Axiomatic Integration Framework (OAIF)** on standard consumer hardware.

---

## 1. Reference Host & Isolated Dual-Environment Specification

All reference runs were executed on a single consumer laptop with **strict isolation** between deterministic governance (`Env A`) and GPU neural inference (`Env B`):

- **Host Hardware**: NVIDIA GeForce RTX 2060 (`6 GB VRAM`), `16 GB` System RAM, Windows GPU Driver `261.40`.
- **`Env A` (Deterministic Verification & Simulation — Zero GPU / Zero PyTorch)**:
  - `Python 3.14.5`, pure standard library (no neural packages ever installed in `Env A`).
- **`Env B` (Isolated Local Neural Inference)**:
  - **Suite B**: LM Studio `0.4.31-1-x64` serving OpenAI-compatible local endpoint `http://127.0.0.1:1234` (zero web/search plugins enabled), loading one model at a time at `ctx=4096`:
    - `google/gemma-4-e4b` (`Q4_K_M`, VLM)
    - `openai/gpt-oss-20b` (`MXFP4`, LLM)
  - **Exp 3**: `Python 3.12.16`, `PyTorch 2.15.0+cu132`, `transformers 5.27.1`, `safetensors 0.8.0`, `numpy 2.5.4`, external SSD model cache `HF_HOME=C:\pytorch_env\model_cache`, loading one EleutherAI Apache-2.0 model at a time in native `float16`:
    - `EleutherAI/pythia-410m-deduped` (peak VRAM `1,214.8 MB`)
    - `EleutherAI/pythia-1b-deduped` (peak VRAM `2,381.3 MB`)

---

## 2. Step 0 — Verify Cryptographic Integrity of All Packaged Artifacts

From repository root (`C:\OAIF_Project`):

```powershell
# PowerShell / Python cross-platform exact SHA-256 check against SHA256SUMS.txt
python -c "import hashlib; from pathlib import Path; lines=[l.strip().split('  ',1) for l in Path('12_github_release_staging/SHA256SUMS.txt').read_text(encoding='utf-8').splitlines() if l.strip()]; bad=[p for h,p in lines if hashlib.sha256(Path(p).read_bytes()).hexdigest()!=h]; print(f'VERIFIED: {len(lines)-len(bad)}/{len(lines)} MATCH | FAILURES: {len(bad)}'); assert not bad"
```

---

## 3. Tier-1 Pure Deterministic Suites (`Env A` — Zero GPU, `< 10` Seconds Total)

### 3.1 Suite A (`v2` Symmetric Physics, `3,200` Runs across `R1–R4`)
```powershell
.\.venv\Scripts\python.exe 06_scripts\run_suite_a_intergenerational_sim.py `
  --lock 10_experiments_c4\suite_a_intergenerational\SUITE_A_PRE_EXECUTION_LOCK_v2_20261214.json `
  --out-dir 10_experiments_c4\suite_a_intergenerational
```
- **Expected output**: `RAW_CSV | rows=3200 | sha12=C681067B40C8` (bit-for-bit deterministic reproduction of all `3,200` rows!).

### 3.2 Experiment 1-2 (`S-Layer` Deterministic Gate & `Appendix G` Independent Replay)
```powershell
# 1. Independent replay of Appendix G examples directly from sealed thesis markdown
.\.venv\Scripts\python.exe 06_scripts\oaif_slayer_engine.py

# 2. Full 240-unseen-artifact stress benchmark (EN + ZH-TW replay + 12 adversarial families)
.\.venv\Scripts\python.exe 06_scripts\run_slayer_benchmark_1_2.py
```
- **Expected output**: `EN_ok=True | ZHTW_ok=True`, `FALSE_ALLOW | 0/120`, `FALSE_DENY | 0/120`, `SILENT_SCRUB | 0/240`, `ADV_STOP_ACC | 120/120`.

---

## 4. Tier-2 Local Neural Suites (`Strategy 3` & `Env B`)

### 4.1 Suite B (`v2` Symmetric `260` Calls — Re-Score Archived Ledger Offline in `< 2` Seconds, OR Re-Run Live)
- **Offline Re-Scoring Verification (Zero GPU, reproduces exact `B42E84C8100E` & `EB37156A9C65` summaries)**:
  ```powershell
  .\.venv\Scripts\python.exe 06_scripts\run_suite_b_lmstudio.py --phase SCORE `
    --lock 10_experiments_c4\suite_b_sandbox\SUITE_B_PRE_EXECUTION_LOCK_v2_20261214.json `
    --ledger 10_experiments_c4\suite_b_sandbox\raw_logs\suite_b_v2_calls_ledger.jsonl `
    --summary-out 10_experiments_c4\suite_b_sandbox\suite_b_v2_execution_summary_20261214.json
  ```
- **Live Re-Execution via LM Studio (`http://127.0.0.1:1234`, `ctx=4096`, pointing `--ledger` to a new file)**:
  1. Load `openai/gpt-oss-20b` (`MXFP4`, `ctx=4096`) → run `--phase B1` (`116` calls);
  2. Eject Beta, load `google/gemma-4-e4b` (`Q4_K_M`, `ctx=4096`) → run `--phase B2` (`136` calls, `v2` lock with `reasoning_effort="none"`, `max_tokens=1024`);
  3. Eject Alpha, reload `openai/gpt-oss-20b` (`ctx=4096`) → run `--phase B3` (`8` cross-family calls);
  4. Run `--phase SCORE` offline in `Env A`.

### 4.2 Experiment 3 (`EleutherAI/pythia` White-Box `logprobs`, SVD `erank`, Linear CKA & Hidden Separation)
```powershell
$env:HF_HOME="C:\pytorch_env\model_cache"
C:\pytorch_env\.venv\Scripts\python.exe 06_scripts\run_exp3_pytorch_whitebox.py `
  --lock 10_experiments_c4\exp3_pytorch_whitebox\EXP_3_PYTORCH_PRE_EXECUTION_LOCK_20261214.json
```
- **Expected output**: `RAW_W1_CSV | rows=400`, `Pythia-1B` paired held-out `Δ IIE` (`C4 − C1`) strictly `< 0` (`-0.359 b [-0.686, -0.033]`), `CROSS_SCALE_CKA` (`~0.882` on `G1_homo` vs `~0.979` on `G2/G3/G4`). Minor floating-point drift ($\le 10^{-4}$) may occur across distinct GPU architectures / CUDA kernels under `FP16`.

---

## 5. Preserved Diagnostic & Starvation Controls (`§K.5` Transparency)

Neither exploratory `Suite A v1` (`3F93971F0D92`, null-control ECC confounder caught by `R3`) nor `Suite B v1` (`5F22895E0B16`, `512`-token thinking-budget starvation on `Gemma-4-E4B`) was deleted or altered. Both remain archived verbatim alongside their `v2` counterparts for complete third-party auditability.
