# Open Axiomatic Integration Framework (OAIF) — `v2.2.0` Bilingual Preprint & Multi-Wave Reproducibility Archive

- **Author / Human Aligned Sapient Translator (`AST`)**: Yi-Wei "Charlotte" Lee（李翊維）, Independent AI Alignment Researcher ([ORCID: `0009-0008-0492-0935`](https://orcid.org/0009-0008-0492-0935))
- **Release Version / Date**: **`v2.2.0`** (`2026-12-24`)
- **Zenodo Concept DOI (Always Resolves to Latest Release)**: [`10.5281/zenodo.25204050`](https://doi.org/10.5281/zenodo.25204050)
- **Hugging Face Organization (`Wave 3` Datasets, Models & Live Zero-GPU `S-Layer e5` Space)**: [Open-Axiomatic-Integration-Framework](https://huggingface.co/Open-Axiomatic-Integration-Framework)
- **Canonical Main Thesis `v2.2` r3 Package Root (`49_`, `112` files, EN + ZH-TW + `FIG_01–16` + `20:20` EndNote X9 RIS, Astra `17/17 CLOSED`)**: **`49F81FA7A26F`** (Manifest `2FB9E6ED1CED`)
- **Final Multi-Wave Empirical Closure Root (`46_`, `26` historical baseline groups + `46_` closure)**: **`B681B0EBCAA4`** (Manifest `53714FC9DD24`)
- **Hardened Deterministic `S-Layer v2.2 (e5)` Engine**: **`30C003F33967`** (`66/66` tests + `240/240` Exp 1.2 parity)
- **Preserved Immutable `v2.1` Heritage**: Main Thesis `v2.1` (`71A63AA90F0E`), 4-Suite Empirical Milestone (`9EECF80C37C8`), Inventory `v1.1` (`907A7CCF75B2`, `4,585` active locks), Pre-Empirical Thesis `v2.0` (`29EAB7C31489`)

---

## 1. Repository Architecture (Immutable Layered Baselines + `.gitattributes` Hygiene)

> **Line-Ending Governance (`.gitattributes`):** All historical `v2.1` archived paths (`06_scripts/`..`14_arxiv_zenodo_release_staging/`) are explicitly pinned with `-text` so Git never alters their original bytes (see `v2_2_empirical_archive/phase1_errata/V2_1_GITHUB_LINE_ENDING_ERRATA_104.json`), while all `v2.2+` source, Markdown, CSV, JSON, SVG, and script files enforce clean `LF` endings with deterministic `SHA256SUMS_V2_2_RELEASE.txt`.

| Directory | Contents | Cryptographic Anchor / Status |
| :--- | :--- | :--- |
| **`v2_2_thesis/`** | **Canonical Main Thesis `v2.2` (`r3`)** (`en_md/` + `zhtw_md/` 16+16 files, `Complete.md`, `FIG_01–16` Visio-2016 SVGs EN/ZH-TW, `20:20` EndNote X9 RIS `99CC3C1D7944`, Master Empirical Registry `7415E3E125FD`) | **`49F81FA7A26F`** (`2FB9E6ED1CED`, Astra `17/17 CLOSED`) |
| **`v2_2_slayer_e5/`** | **Hardened Deterministic `S-Layer v2.2 (e5)`** (`oaif_slayer_engine_v2_2_e5.py`, `66`-test suite + `240/240` Exp 1.2 parity + portable verifier) | **`30C003F33967`** (`66/66 PASS`) |
| **`v2_2_empirical_archive/`** | **Multi-Wave Audited Summaries, Ledgers, Runners & Colab Notebooks** (`Phase 1 Errata`, `Wave 2A r3`, `Wave 2B r3`, `Wave 2C P2-6 r3`, `Wave 2C P2-6X r2`) | **`B681B0EBCAA4`** (`53714FC9DD24`, `26/26` baselines) |
| `08_inventory_v1_1/` .. `14_arxiv_zenodo_release_staging/` | Preserved Frozen `v2.1.0-preprint` & `v2.0` Baselines (Inventory `v1.1`, 4 consumer-hardware suites, `v2.1` thesis) | `907A7CCF75B2` / `9EECF80C37C8` / `71A63AA90F0E` |

*(Large pretrained model weights [`OAIF-Nano-19M` Twin Models & `Qwen2.5-VL-3B` Research-Only LoRA v2], massive `78k` compressed ledgers, and printable monochrome Word/PDF preprints are hosted on [Hugging Face](https://huggingface.co/Open-Axiomatic-Integration-Framework) and [Zenodo `10.5281/zenodo.25204050`](https://doi.org/10.5281/zenodo.25204050) to keep Git clones lightweight and fast.)*

---

## 2. Executive Summary of `OAIF v2.2` Multi-Wave Empirical Evidence (`Appendix K §K.8`)

All suites evaluate **OAIF v2.1 (`Human-Locked`, Tool-Class)** deterministic boundary gates (`Pipeline B`) and external `Pipeline A` operational proxies only (**no OAIF v3.0 system is claimed or implemented**). Every `PASS / SUPPORTED`, `NEGATIVE / FALSIFIED`, `INCONCLUSIVE / UNDERPOWERED`, and `EXPLORATORY` result is disclosed symmetrically under **`§K.5`** and **`DP-13`**:

1. **Deterministic `S-Layer v2.2 (e5)` Hardening (`30C003F33967`)**: Separates `single_artifact_status`, `chain_status`, `batch_status` (`CP-7` 1-to-1 bijection scoped to `TRANSFER_MANIFEST`), and `transfer_eligible`; passes `66/66` adversarial tests (duplicate JSON keys, non-finite floats, cyclic graphs, 4,301-digit integer bombs, reverse cross-generation `IG_TAG_MAP` injection) and `240/240` legacy `Exp 1.2` parity with `0` silent scrubbing (**`PASS / SUPPORTED`**). Live zero-GPU browser demo: [OAIF-SLayer-Deterministic-Auditor](https://huggingface.co/spaces/Open-Axiomatic-Integration-Framework/OAIF-SLayer-Deterministic-Auditor).
2. **Wave 2A r3 (`A-ECC / A-Cost`, `U-1b`, `U-2b`, `U-4b/E2b`, `U5-R/P/L`)**:
   - `A-ECC` real bit-level 3-copy voting confirms `T1+2` `5000/5000` vs `T0` `1163/5000` under `R1` bottleneck, honest `T1+2 1-copy` falsification under `R4` independent bit noise (`41/5000` vs `T0 3-copy ECC` `5000/5000`), and `T1+2 eqbyte hybrid` `4972/5000` (vs legacy mixed reference `1633/5000`).
   - `U-1b` maritime DP class-equal weighting drops `4.5m` 4-channel common-mode GNSS excursions from `4.2055 -> 2.2445 m` (`500/500 -> 0/500`), leaves `233/500` excursions at `6.0m` (mean peak `2.9982 m`), and confirms `0/500` identifiability boundary under universal 5-channel hidden bias (`R4`).
   - `U-2b` verifies zero committed payload leakage (`Channel A`) while honestly exposing operational abort-position side channels (`Channel B`).
   - `U-4b / E2b` microworld ablations bound designer-specified structural proxies (`STRUCTURAL_PROXIES`), establishing neither spontaneous ethical emergence nor general necessity.
3. **Wave 2B r3 (`P2-4` Three-Generation Neural Chain & `P2-5` Ten-Model Delimiter-Debiased `C4-new`)**:
   - `P2-4` (`4,974,720`-param, `6` lineages, `108` runs, formal `mod-11` DAG): `Arm B` structured traces preserve `100.0%` (`G0->G3`) vs `Arm A` `0.33%`; following G2 external verifiable repair, G3 without verifier maintains **`297/300 (99.00%)`** with **`0/300 (0.00%)`** planted-rule recurrence (exact paired `p = 0.03125`, `POST_CALIBRATION_INDEPENDENT_PRELOCK_PILOT_EVIDENCE`).
   - `P2-5` (`Qwen2.5` 5 scales + `Pythia` 5 scales, `78k` ledger on HF): **`0/10` integer PASS** (`8 NEGATIVE / 2 INCONCLUSIVE`); **`3/10` YES/NO numerical thresholds met** (`Qwen2.5 3B / 7B / 7B-Instruct`: `-0.2621`, `-0.2143`, `-0.5296` bits, `Holm p = 5.0e-4`) — critical scope narrowing (`POST_DEVIATION_MULTI_RUN_EMPIRICAL_EVIDENCE`).
4. **Wave 2C (`P2-6 r3` Lexical- & Layout-Blind Vision + `P2-6X r2` OCR-vs.-Framing Diagnostic)**:
   - `P2-6` (`vision_lex_blind_r10`, `2,640` L4 inferences, `192/192` cross-version lookup `== 0.5000`): **all 3 frozen VLM arms fail fixed-cohort qualification** (`3B Base` `FD=80/80`; `3B LoRA` `FA=25/80 [31.25%]`, `FD=21/80 [26.25%]`; `7B Base` `FA=70/80 [87.50%]`), supporting retention of deterministic `S-Layer` in `Pipeline B`.
   - `P2-6X` (`2,560` rows, `960/960` zero-diff parity): `Cond C1` OCR reaches `440/480` (`91.67%`) diff-span exactness (`0/480` collapse/hallucination), and two-stage `Cond C2_self` recovers ZH-TW accuracy by `+30.00 pp` (`48/80 -> 72/80`, `p=9.999e-5`) on `3B LoRA` and `+28.75 pp` (`45/80 -> 68/80`, `p=9.999e-5`) on `7B Base`, motivating **direct-vision perception-to-decision pathway dissociation** (`EXPLORATORY_MECHANISTIC_HYPOTHESIS_ONLY`).
5. **Candidate `DP-13` Bounded-Resource Anti-Deadlock Governance (`§F.5`)**: Codifies three-category bounded auditing (`Category 1–3`), monotonic immutable revision sealing, and finite-budget stopping rules as a falsifiable `Pipeline A` candidate governance protocol.

---

## 3. Instant Zero-GPU Cryptographic Verification & Portable Replay (`< 10` Seconds)

```bash
# Cross-platform zero-GPU verifier: checks SHA256SUMS_V2_2_RELEASE.txt, runs 66/66 S-Layer v2.2 (e5)
# + 240/240 Exp 1.2 parity tests, and replays Suite A (3,200 rows) into a fresh isolated folder:
python -B v2_2_slayer_e5/run_v2_2_portable_verify.py --out-dir _oaif_v2_2_verify_out
```

See [REPRODUCIBILITY.md](REPRODUCIBILITY.md) for detailed CPU and Colab L4 instructions.

---

## 4. Non-Authorship Provenance Statement (`Appendix H AST_CONFIG`)

100% of conceptual authorship, theoretical judgment, and ethical publication accountability belongs exclusively to Human AST **Yi-Wei "Charlotte" Lee**. Frontier LLM tool-class lineages (`OpenAI 2025, 2026a, 2026b`; `DeepMind 2026a, 2026b`) — including Human-Directed, AI-Assisted Foundational Development of the *OAIF Inventory Normalization Table* and *Terminology Locks* by `ChatGPT 5.4/5.5` and `Gemini 3.1 Pro`, bilingual normalization across `4,585` canonical locks, bounded cross-architecture blind auditing, and deterministic verification harnesses — operated strictly under `OAIF v2.1` non-semantic tool-class boundaries.
