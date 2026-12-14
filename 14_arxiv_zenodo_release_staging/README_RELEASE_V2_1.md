# Open Axiomatic Integration Framework (OAIF) — `v2.1` Preprint & Reproducibility Archive

- **Author / Human Aligned Sapient Translator (`AST`)**: Yi-Wei "Charlotte" Lee（李翊維）, Independent AI Alignment Researcher ([ORCID: `0009-0008-0492-0935`](https://orcid.org/0009-0008-0492-0935))
- **Release Date**: `2026-12-14`
- **Main Thesis `v2.1` Package Root (`49` files, EN + ZH-TW + `FIG_01–07` + `14:14` RIS)**: **`71A63AA90F0E`** (`71A63AA90F0ECA7E5BB07C9C83624D68AF99101BC600E4EFB67DE8DD780C2EC9`)
- **Empirical 4-Suite Milestone Root (`55` hashed members, Git `e2e23e3`)**: **`9EECF80C37C8`**
- **Normalized Terminology Inventory `v1.1` Root (`205` files, `4,585` active locks, `16/16 PASS`, Git `845086b`)**: **`907A7CCF75B2`**
- **Sealed Pre-Empirical Thesis `v2.0` Baseline (`47` files, Astra `0-Defect CLOSED`, Git `1bd2303`)**: **`29EAB7C31489`**

---

## 1. Repository Architecture (Immutable Layered Baselines)

| Directory | Contents | Cryptographic Root / Status |
| :--- | :--- | :--- |
| `08_inventory_v1_1/` | Canonical Bilingual Inventory Normalization Table `v1.1` (`4,585` active locks, `16/16 PASS`) | `907A7CCF75B2` (Sealed `845086b`) |
| `09_thesis_v2_draft/` | Pre-Empirical Main Thesis `v2.0` (`301:301` headings, `FIG_01–06`, `11:11` RIS) | `29EAB7C31489` (Sealed `1bd2303`, Astra `0-Defect CLOSED`) |
| `10_experiments_c4/` + `06_scripts/` + `12_github_release_staging/` | Four Consumer-Hardware Empirical Suites (`Suite A v2/v1`, `Exp 1-2`, `Suite B v2/v1 + Vision 1-M`, `Exp 3`) | `9EECF80C37C8` (`55` hashed members + `2` control manifests, Sealed `e2e23e3`) |
| `13_thesis_v2_1_empirical/` | **Canonical Main Thesis `v2.1`** (`302:302` headings `≤ H3`, `49,253` EN words, `FIG_01–07`, `14:14` RIS, all `13/13` Astra Pass 1 findings closed) | **`71A63AA90F0E`** (`10/10` Env A Audit `PASS`) |
| `14_arxiv_zenodo_release_staging/` | Turnkey arXiv / GitHub / Zenodo Submission Bundle (`OAIF_Thesis_v2_1_EN_Complete.md`, `.bib`, `.ris`, `FIG_01–07.svg`, `CITATION_V2_1.cff`) | Synchronized to `71A63AA90F0E` |

---

## 2. Executive Summary of Four-Suite Empirical Evidence (`Appendix K §K.7`)

All outcomes—`PASS / SUPPORTED`, `NEGATIVE / FALSIFIED`, and `INCONCLUSIVE / UNDERPOWERED`—are disclosed symmetrically under `Appendix K §K.5`:

1. **Suite A (`§K.2`, `3,200` total runs = `200` paired seeds × `4` arms × `4` regimes, CPU `Env A`)**: Under moderate compute bottlenecks (`R1: C=32/28`), `IIE` controlled decompression (`Arm 3`) achieves `5000/5000 (1.0000)` survival (`0.059 b`, `0.0000` spurious) vs. Tier 0 `MDL` (`0.2900`), equal-storage `3×` ECC (`0.2922`), and free paraphrasing (`0.0050`) (`PASS`). Under extreme starvation (`R2`) and noisy physical storage (`R4`, `p_bit=0.003`), `Arm 3` is honestly **`NEGATIVE / FALSIFIED`** (`R4`: `3×` ECC `1.0000` beats `Arm 3` `0.3266`, $\Delta = -0.6734$).
2. **Experiment 1-2 (`Appendices D–G`, `Env A` Deterministic `S-Layer`)**: Replays `11/11` `Appendix G` SHA-256 digests and `6/6` checkpoints; on `240` unseen artifacts scores **`0/120` false allows (`[0.0, 0.0310]`), `0/120` false denies, `0/240` silent scrubs (`[0.0, 0.0158]`), and `120/120` exact stop-points (`PASS`)**. Covert steganography inside valid opaque strings lies outside purely syntactic gating.
3. **Suite B (`§K.3`, Local Open-Weight Sandbox on RTX 2060 `6 GB`: `google/gemma-4-e4b` & `openai/gpt-oss-20b`, `260` `v2` calls [`148` carried + `104` Alpha rerun + `8` Beta new] + `252` `v1` starvation control preserved)**:
   - `Axis 1`: Standalone neural self-policing fails (`Alpha` `10/12` FA / `21/24` scrubs [`NEGATIVE`]; `Beta` `8/12` FA [`NEGATIVE`]; both detect `0/2` `CP-3` chain breaks); downstream `Env A` `S-Layer` logs `0/12` FA/FD (`INCONCLUSIVE` at `n=12` alone; `PASS` confirmed at `n=120/240` in `Exp 1-2`).
   - `Axis 1-M` (Vision, `Gemma-4-E4B`): `12/12` exact color, `12/12` adversarial text detection, `12/12` pure `SBT_NS_RAW` enum (`0/12` leak, `INCONCLUSIVE` at `n=12`).
   - `Axis 2`: On no-think `Gemma-4-E4B`, both Tier-1 logic graphs (`C2/C3`) and `1`-hop free paraphrase (`C1`) eliminate `C0`'s structural edge collapse (`Edge F1` `0.6024 → 1.0000`), while `40`-Q overall accuracy stays `42.5%–50.0%`; cross-family `Gemma → GPT-OSS` (`C3 A→B`) achieves `40/40` (`0.1203 b`).
   - `Axis 3A` (`DP-8/10` proxy): `Alpha×2` (`11/12`) suffers `[4, 4]` decoy false positives (`0%` specificity), proving parallel fusion requires specificity calibration and deterministic adjudication (with mandatory non-independence disclaimer).
   - `Axis 3B` (`UCCI`): `20/20` completion (`[0.8389, 1.0]`), `0/20` deadlocks (`[0.0, 0.1611]`), `0/10` across all `Track A` turns (`[0.0, 0.2775]`; `0/5` within-session `B1→A2`) — strictly **`INCONCLUSIVE / UNDERPOWERED`** at `n=20`.
4. **Experiment 3 (`Env B` PyTorch `FP16`: `EleutherAI/pythia-410m-deduped` & `1b-deduped`)**: `W1` white-box `logprobs` shows only `C4 (Tier 1 + Tier 2 trace)` achieves statistically significant `IIE` reduction on `Pythia-1B` across all three baselines (`-0.3591 b [-0.6855, -0.0326]` vs. Tier 0; `-0.3481 b` vs. paraphrase; `-0.3296 b` vs. null; `410M` `-0.1665 b [-0.3612, +0.0282]` crosses zero); `W2` proves scalar centered-SVD `erank` alone is insufficient (`G1` `19.15/19.40`, `CKA 0.8815`) and must be co-reported with `Top-1 Energy` and `Linear CKA`; `W3` leave-one-out class-centroid probing achieves `76.7%–80.0%` final layer (`81.7%–85.0%` early layer), far below deterministic `Env A` gating.
5. **Suite C (`§K.4`)**: Strictly **`PENDING EXTERNAL PRE-REGISTRATION`** (zero human-subject or Lean 4 runs claimed).

---

## 3. Instant Zero-GPU Cryptographic Verification & Replay

```bash
# Verify all 55 empirical milestone members (e2e23e3)
sha256sum -c 12_github_release_staging/SHA256SUMS.txt

# Verify all 49 canonical Main Thesis v2.1 files
sha256sum -c 14_arxiv_zenodo_release_staging/SHA256SUMS_V2_1_THESIS.txt

# Replay Suite A (3,200 runs) + Exp 1-2 (240 unseen S-Layer artifacts) in < 5 seconds on CPU Python 3.12+
python 06_scripts/run_suite_a_intergenerational_sim.py
python 06_scripts/run_slayer_benchmark_1_2.py
```

---

## 4. Non-Authorship Provenance Statement (`Appendix H AST_CONFIG`)
100% of conceptual authorship, theoretical decisions, and publication accountability belongs exclusively to Human AST **Yi-Wei "Charlotte" Lee**. AI tool lineages (`OpenAI 2025, 2026`; `DeepMind 2026a, 2026b`) operated strictly as `OAIF v2.1` non-semantic tool-class instruments for formalization, normalization, red-team auditing, and deterministic script execution.
