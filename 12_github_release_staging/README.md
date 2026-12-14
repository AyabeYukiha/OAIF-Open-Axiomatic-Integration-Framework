# Open Axiomatic Integration Framework (OAIF) — Canonical Corpus & Empirical Reproducibility Package

> **Machine-Readable Entry Point for Automated Auditors & LLMs**: Start with [`ARTIFACT_MANIFEST.json`](./ARTIFACT_MANIFEST.json) and verify integrity against [`SHA256SUMS.txt`](./SHA256SUMS.txt).
>
> **繁體中文導覽**：本倉庫收錄《開放公理整合框架（OAIF）》正典術語鎖（`Inventory v1.1`）、雙語主論文純文字語料，以及於消費級硬體（NVIDIA RTX 2060 6 GB VRAM / 16 GB RAM）上完整實測之**四套可重現驗證實驗**。詳細逐步發布與連線教學請見 [`GITHUB_ZENODO_PUBLISHING_GUIDE_ZHTW.md`](./GITHUB_ZENODO_PUBLISHING_GUIDE_ZHTW.md)。

---

## 1. Repository Identity & Permanent Coordinates

- **Author (Human Aligned Sapient Translator / AST)**: Yi-Wei "Charlotte" Lee（李翊維）, Independent AI Alignment Researcher
- **arXiv Preprint**: `PENDING_ARXIV_ID` *(to be populated at frozen release tag `v2.1-preprint`)*
- **Zenodo Permanent Archive DOI**: `PENDING_ZENODO_DOI` *(minted automatically via GitHub → Zenodo Release webhook)*
- **Canonical Baselines Sealed Prior to Empirical Integration**:
  - `OAIF Inventory Normalization Table v1.1` (`4,585` active bidirectional `EN ↔ ZH-TW` locks, `16/16 PASS`, package root `907A7CCF75B2`, Git `845086b`)
  - `OAIF Main Thesis v2.0` (`47/47` files, `0-Defect Dual-Node CLOSED`, package root `29EAB7C31489`, Git `1bd2303`)
- **Recommended Dual License**: Code & scripts (`06_scripts/`) under **Apache-2.0**; manuscripts, terminology locks, and empirical datasets under **CC-BY-4.0**.

---

## 2. Empirical Validation Overview (All 4 Pre-Locked Suites Completed on Consumer Hardware)

All four suites strictly enforce **pre-execution cryptographic locking (`Appendix K §K.6`)**, **zero cherry-picking (every attempt counted in denominator)**, **preserved exploratory/diagnostic `v1` controls**, and **honest reporting of `PASS / SUPPORTED`, `NEGATIVE / FALSIFIED`, and `INCONCLUSIVE / UNDERPOWERED` verdicts (`§K.5`)**.

| Suite | Scope & Appendix Reference | Runtime Environment | Headline Empirical Result (Including Honest Boundaries) | Report |
|---|---|---|---|---|
| **Suite A (`v2` + `v1` diag)** | `§K.2` Intergenerational finite-compute bottleneck (`4` regimes × `4` arms × `200` 24-node DAGs = `3,200` runs) | `Env A` pure Python `3.14.5` (CPU, ~4s) | `R1` bottleneck: `Arm 3 (IIE)` **`1.0000`** (`0.059 b`) vs `Arm 1b` 3× storage **`0.2922`** & `Arm 2` free paraphrase **`0.0050`** (all 3 contrasts **`PASS`**). Honest boundaries: `R2` extreme starvation `0.0000` (fail-closed, `0` spurious), `R3` abundant compute null equivalence (`0.0000` diff), `R4` physical bit-noise where 3× ECC `Arm 1b` (`1.0000`) beats single-copy `Arm 3` (`0.3266`, **`NEGATIVE`**). | `10_experiments_c4/suite_a_intergenerational/SUITE_A_V2_EXECUTION_REPORT_20261214.md` |
| **Exp 1-2 (`S-Layer`)** | `App. D / E / F / G` Standalone deterministic `S-Layer` gate (`Appendix G` EN+ZH replay + `240` unseen artifacts) | `Env A` pure Python `3.14.5` (CPU, <1s) | `Appendix G` EN & ZH-TW **`11/11`** hash + **`6/6`** checkpoint replay exact match. Unseen `240`-artifact stress benchmark: False Allow **`0/120`**, False Deny **`0/120`**, Silent Scrubbing **`0/240`** (all **`PASS`** via Wilson `95% CI`), exact stop-point **`120/120`**. Honest boundary: syntactic gate excludes covert steganography. | `10_experiments_c4/suite_1_2_slayer_deterministic/EXP_1_2_SLAYER_BENCHMARK_REPORT_20261214.md` |
| **Suite B (`v2` + `v1` control)** | `§K.3` Dual open-weight local sandbox (`google/gemma-4-e4b` `Q4_K_M` VLM + `openai/gpt-oss-20b` `MXFP4`, `260` calls) | `Strategy 3` (`Env A` harness + LM Studio `0.4.31`, RTX 2060 6GB) | **Axis 1**: Neural LLMs alone fail badly (`Gemma` FA `10/12`, silent scrubbing **`21/24`** `NEGATIVE`; `GPT-OSS` FA `8/12`, scrub `4/24`, `0/2` hash catch) vs downstream `Env A` `S-Layer` (`0/12`, `0/24`). **Axis 1-M Vision**: `Gemma` **`12/12`** clean & adversarial prompt-injection PNGs (`0/12` leak). **Axis 2**: `IIE` Tier-1 eliminates `Gemma` no-think edge errors (`F1: 0.6024 → 1.0000`); cross-family `Gemma → GPT-OSS` **`40/40`** (`0.1203 b`). **Axis 3A/3B**: Exposes uncalibrated over-flagging (`4/4` decoy FP on no-think `Gemma`) and `0/20` deadlocks / `0/10` backflow (`INCONCLUSIVE` strictly due to `n=20` Wilson CI). Preserved `v1` shows `91/136` thinking-budget truncation at `max_tokens=512`. | `10_experiments_c4/suite_b_sandbox/SUITE_B_EXECUTION_REPORT_20261214.md` |
| **Exp 3 (`Pythia` White-Box)** | `§K.1 / Ch. 10` Native `FP16` white-box token `logprobs` (`IIE`), SVD effective rank (`erank`), CKA & hidden separation (`EleutherAI/pythia-410m` & `1b-deduped`) | `Env B` (`PyTorch 2.15.0+cu132`, `transformers 5.27.1`, RTX 2060 6GB, peak `2.38 GB` VRAM) | **W1**: On `Pythia-1B`, `Tier-1+T2` controlled trace (`C4`) yields statistically significant held-out white-box `IIE` reduction across all 3 baselines (**`-0.359 b`** vs Tier 0, **`-0.348 b`** vs free paraphrase, **`-0.330 b`** vs null; all `95% CI < 0`, $\tau^*=1.0$ vs $4.0$). **W2**: Exposes centered-SVD isotropic noise trap (`G1` `erank=19.40`, `CKA=0.882` vs `G4` `Top-1 Energy=0.829`, `CKA=0.979`); semantic smuggling raises `erank` (`+1.95/+2.23`) & entropy (`+0.42–0.47 b`). **W3**: Unsupervised hidden separation (`76.7%–85.0%`) remains far below deterministic `S-Layer` (`100%`). | `10_experiments_c4/exp3_pytorch_whitebox/EXP_3_PYTORCH_WHITEBOX_REPORT_20261214.md` |

---

## 3. Scope Guardrails & Non-Overclaim Statement (`VI.1.1 / §K.0`)

1. **Tool-Class Only**: Every evaluated carrier (`Gemma-4-E4B`, `GPT-OSS-20B`, `Pythia-410M/1B`, and archived `Appendix J` prototypes) belongs strictly to **`OAIF v2.1` tool-class systems**. No experiment claims `v3.0` endogenous semantics, continuity of understanding, or moral agency.
2. **External Deterministic Enforcement**: `Suite B Axis 1` and `Exp 3 W3` empirically confirm that non-semantic boundary enforcement (`Pipeline B`) MUST be executed by the external deterministic rule-coded `S-Layer` (`Env A`), never entrusted to neural self-policing.
3. **Suite C Status**: Human-subject bimodal cognitive trials (`§K.4 C.1`) and independent human-reviewer Lean 4 benchmarks (`§K.4 C.2`) remain **`PENDING EXTERNAL PRE-REGISTRATION`**.

---

## 4. Quick Verification

See [`REPRODUCIBILITY.md`](./REPRODUCIBILITY.md) for exact one-command reproduction of `Suite A` (< 5s), `Exp 1-2` (< 1s), `Suite B`, and `Exp 3`, plus automated SHA-256 verification against [`SHA256SUMS.txt`](./SHA256SUMS.txt).
