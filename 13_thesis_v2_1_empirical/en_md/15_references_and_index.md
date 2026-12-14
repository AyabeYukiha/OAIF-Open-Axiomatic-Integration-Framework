---
document_role: OAIF_MAIN_THESIS_V2_1_EMPIRICAL
batch: T-6_V2_1
unit: References and Master Cross-Reference Index
language: EN
status: READY_FOR_ASTRA_V2_1_AUDIT
canonical_baseline: 08_inventory_v1_1 (E83D2A7CE112) | Blueprint v1.2 (4B27F8C8F3C6) | Registry v0.2 (9B35550CCEFE) | Empirical e2e23e3 (9EECF80C37C8) | RIS (A32F3E9D030B)
---

# References and Master Cross-Reference Index

---

## Part I — References (Chicago Manual of Style, 18th Edition, Author-Date)

All bibliographic and provenance records below follow the **Chicago Manual of Style, 18th Edition (Author-Date)** convention (no comma between author and year in parenthetical citations; works with more than six authors display the first three authors followed by *et al.* in the reference list while preserving full author rosters in the `.ris` file) and correspond field-for-field to the native EndNote X9 UTF-8 bibliography store **`references/oaif_thesis_v2_1_endnote_x9.ris`** (`SHA-256 prefix-12: A32F3E9D030B`). Consistent with `OAIF`'s Anti-Forced-Citation & Evidence Hygiene Rule (`00_THESIS_V2_PRODUCTION_STANDARDS.md`), legacy exploratory citations lacking genuine argumentative necessity remain excluded while three verified methodological references required by `Exp 3` (`Biderman et al. 2023`, `Kornblith et al. 2019`, `Roy and Vetterli 2007`) are newly added; `§R.1`–`§R.2` mirror bibliographic fields and summarize each entry's `N1` scope note (unabridged `N1` text is retained in the `.ris` archive), while `§R.3` supplies the complete verified citation-to-section matrix across `00_abstract.md`–`14_appendices_i_to_k.md`.

### R.1 External Scholarly Literature (`OAIF-LIT` Metadata-Only Layer — 10 Entries)

All external scholarly entries below are isolated strictly inside **`OAIF-LIT Subsystem`** (`OAIF-LIT`, `III-B-09-001`) within the **`pragmatic layer of scholarly discourse in OAIF-LIT`** (`V11-011`) as metadata-only **`LIT_R0_ENTRY`** records (`Appendix H §H.2`), preventing subjective external definitions from backflowing into `OAIF` canonical locks:

1. **Bender, Emily M., Timnit Gebru, Angelina McMillan-Major, and Shmargaret Shmitchell. 2021.** "On the Dangers of Stochastic Parrots: Can Language Models Be Too Big?" In *Proceedings of the 2021 ACM Conference on Fairness, Accountability, and Transparency (FAccT '21)*, 610–623. https://doi.org/10.1145/3442188.3445922.
   - *Citation key*: `(Bender et al. 2021)` · *RIS `N1` note*: Primary PDF (`pp. 610–623`) and DOI verified by Human AST (`2026-12-14`).
2. **Bennett, Charles H. 1988.** "Logical Depth and Physical Complexity." In *The Universal Turing Machine: A Half-Century Survey*, edited by Rolf Herken, 227–257. Oxford University Press.
   - *Citation key*: `(Bennett 1988)` · *RIS `N1` note*: Conceptual precursor for logical-depth decompression cost in `Ch. 1` & `Ch. 10`. Primary chapter metadata (`pp. 227–257` in Herken 1988; open PDF mirror https://web.cs.ucdavis.edu/~doty/papers/LogicalDepthAndPhysicalComplexity.pdf) verified by Human AST (`2026-12-14`; full cross-corpus citation coordinates in `§R.3`).
3. **Biderman, Stella, Hailey Schoelkopf, Quentin Gregory Anthony, et al. 2023.** "Pythia: A Suite for Analyzing Large Language Models Across Training and Scaling." In *Proceedings of the 40th International Conference on Machine Learning (ICML 2023)*, PMLR 202: 2397–2430. https://arxiv.org/abs/2304.01373.
   - *Citation key*: `(Biderman et al. 2023)` · *RIS `N1` summary*: Source model-suite reference for `EleutherAI/pythia-410m-deduped` and `EleutherAI/pythia-1b-deduped` white-box probes in `Ch. 10` & `App. K` (`Exp 3`). Primary PMLR 202 (`pp. 2397–2430`) and `arXiv:2304.01373v2` PDF verified by Human AST & PMLR (`2026-12-14`; full 13-author list preserved in `.ris`).
4. **Huang, Lei, Weijiang Yu, Weitao Ma, et al. 2025.** "A Survey on Hallucination in Large Language Models: Principles, Taxonomy, Challenges, and Open Questions." *ACM Transactions on Information Systems* 43 (2): Article 42 (`42:1–42:55`). https://doi.org/10.1145/3703155.
   - *Citation key*: `(Huang et al. 2025)` · *RIS `N1` summary*: Primary ACM TOIS PDF (`Vol. 43, No. 2, Article 42, pp. 42:1–42:55, 55 pp.`) and DOI verified by Human AST & ACM DL (`2026-12-14`; full 11-author list preserved in `.ris`).
5. **Kaplan, Jared, Sam McCandlish, Tom Henighan, et al. 2020.** "Scaling Laws for Neural Language Models." arXiv preprint arXiv:2001.08361. https://arxiv.org/abs/2001.08361.
   - *Citation key*: `(Kaplan et al. 2020)` · *RIS `N1` summary*: Primary `arXiv:2001.08361v1` PDF (`30 pp.`) verified by Human AST (`2026-12-14`; full 10-author list preserved in `.ris`).
6. **Kornblith, Simon, Mohammad Norouzi, Honglak Lee, and Geoffrey Hinton. 2019.** "Similarity of Neural Network Representations Revisited." In *Proceedings of the 36th International Conference on Machine Learning (ICML 2019)*, PMLR 97: 3519–3529. https://arxiv.org/abs/1905.00414.
   - *Citation key*: `(Kornblith et al. 2019)` · *RIS `N1` note*: Methodological reference for cross-scale Linear CKA representation similarity in `Ch. 10` & `App. K` (`Exp 3 W2`). Primary PMLR 97 (`pp. 3519–3529`) and `arXiv:1905.00414v4` PDF (`20 pp.`) verified by Human AST & PMLR (`2026-12-14`).
7. **Odrzywołek, Andrzej. 2026.** "All Elementary Functions from a Single Binary Operator." arXiv preprint arXiv:2603.21852. https://arxiv.org/abs/2603.21852.
   - *Citation key*: `(Odrzywołek 2026)` · *RIS `N1` note*: Cited strictly as `[HEURISTIC-ANALOGY]` structural prototype for $\text{eml}(x, y) = \exp(x) - \ln(y)$. Primary `arXiv:2603.21852v2` PDF (`23 pp.`; title updated from `v1` "from a Single Operator" to `v2` "from a Single Binary Operator") verified by Human AST & arXiv (`2026-12-14`).
8. **Roy, Olivier, and Martin Vetterli. 2007.** "The Effective Rank: A Measure of Effective Dimensionality." In *Proceedings of the 15th European Signal Processing Conference (EUSIPCO 2007)*, 606–610. https://www.eurasip.org/Proceedings/Eusipco/Eusipco2007/Papers/a5p-h05.pdf.
   - *Citation key*: `(Roy and Vetterli 2007)` · *RIS `N1` note*: Methodological reference for Shannon spectral effective rank (`erank`) in `Ch. 10` & `App. K` (`Exp 3 W2`). Primary EUSIPCO 2007 proceedings PDF (`pp. 606–610`) and open-access EURASIP mirror verified by Human AST (`2026-12-14`).
9. **Xu, Yilun, Shengjia Zhao, Jiaming Song, Russell Stewart, and Stefano Ermon. 2020.** "A Theory of Usable Information under Computational Constraints." In *International Conference on Learning Representations (ICLR 2020)*. https://arxiv.org/abs/2002.10689.
   - *Citation key*: `(Xu et al. 2020)` · *RIS `N1` note*: Conceptual precursor for predictive $\mathcal{V}$-information in `Ch. 1` & `Ch. 10`. Primary ICLR 2020 and `arXiv:2002.10689v1` PDF (`24 pp.`) verified by Human AST (`2026-12-14`; full cross-corpus citation coordinates in `§R.3`).
10. **Yan, Jihui, Xiaocui Yang, Daling Wang, Shi Feng, Yifei Zhang, and Yinzhi Zhao. 2025.** "SemanticCamo: Jailbreaking Large Language Models through Semantic Camouflage." In *Findings of the Association for Computational Linguistics: ACL 2025*, 14427–14452. Vienna, Austria: Association for Computational Linguistics. https://doi.org/10.18653/v1/2025.findings-acl.745.
    - *Citation key*: `(Yan et al. 2025)` · *RIS `N1` note*: All 6 full author names (correcting legacy draft first author "Jun" to verified `Jihui Yan`), ACL 2025 Findings pagination (`pp. 14427–14452, 26 pp.`), DOI, and ACL Anthology URL (`https://aclanthology.org/2025.findings-acl.745/`) verified by Human AST & ACL Anthology (`2026-12-14`).

### R.2 AI-Co-Developed Structural Formalization Provenance (`AST_CONFIG` Non-Authorship Layer — 4 Entries)

> **Non-Authorship & Accountability Invariant (`Appendix H §H.1`, `AST_CONFIG`)**: The four entries below transparently document non-overlapping structural formalizations, bilingual normalization pipelines, empirical verification harnesses, and cross-architecture red-team audits produced with AI tool assistance under Human **Aligned Sapient Translator (`AST`, `I-OV-026`)** **Yi-Wei "Charlotte" Lee**. Recording provenance under Chicago 18th Author-Date conventions **never confers legal authorship, moral agency, or shared ethical accountability** upon any `v2.1` tool-class LLM; `100%` of conceptual authorship and publication accountability rests solely with the Human AST.

11. **DeepMind. 2026a.** *Gemini (Gemini 3.1 Pro) — Early Structural Formalizations for OAIF Open Exploration Pillar and Interpretative Information Entropy (IIE)*. Gemini 3.1 Pro (2026 early exploration sessions). Google DeepMind (2026 Exploration Session Archives; Human AST: Yi-Wei "Charlotte" Lee).
    - *Citation key*: `(DeepMind 2026a)` · *RIS `N1` archive note*: Lineage dates matched against Human AST local curation archive; exact per-session timestamp ledger flagged for final pre-arXiv audit in `Appendix A` / `H`.
12. **DeepMind. 2026b.** *Gemini (Gemini 4, Argon and Neon Session Lineages) — Bilingual Normalization (Inventory v1.1), Cross-Platform Audit Adaptation, Main Thesis v2.0–v2.1 Drafting, and Empirical Verification Harnesses*. Gemini 4 Argon / Neon (2026 normalization, drafting, and verification sessions). Google DeepMind (2026 Normalization, Drafting, and Empirical Verification Archives; Human AST: Yi-Wei "Charlotte" Lee).
    - *Citation key*: `(DeepMind 2026b)` · *RIS `N1` archive note*: Workspace release commits (`845086b`, `1bd2303`, `e2e23e3`) and empirical manifests verified in `C:\OAIF_Project\`; full session-ID provenance ledger flagged for final pre-arXiv consolidation in `Appendix A` / `H`.
13. **OpenAI. 2025.** *ChatGPT (GPT-5.1 / GPT-5.2) — Collaborative Structural Formalizations for the Open Axiomatic Integration Framework (OAIF v2.1/v3.0 Initial Manuscript and Appendix Verification Blueprints)*. GPT-5.1 and GPT-5.2 (December 2025 sessions). OpenAI (December 2025 Session Archives; Human AST: Yi-Wei "Charlotte" Lee).
    - *Citation key*: `(OpenAI 2025)` · *RIS `N1` archive note*: Lineage dates matched against Human AST local curation archive; exact per-session timestamp ledger flagged for final pre-arXiv audit in `Appendix A` / `H`.
14. **OpenAI. 2026.** *ChatGPT (ChatGPT 6.2, Astra Read-Only Audit Lineage) — Cross-Architecture Red-Team Audits and Normalization Specifications for OAIF Inventory v1.1 and Main Thesis v2.0*. ChatGPT 6.2 Astra (2026 read-only audit sessions). OpenAI (2026 Read-Only Audit Archives; Human AST: Yi-Wei "Charlotte" Lee).
    - *Citation key*: `(OpenAI 2026)` · *RIS `N1` archive note*: SHA-256 audit deliveries archived in `C:\OAIF_Project\07_audit_logs\cross_node_relay\from_astra\`; full session-ID provenance ledger flagged for final pre-arXiv consolidation in `Appendix A` / `H`.

### R.3 EndNote X9 RIS Synchronization and Bidirectional Citation-to-Section Matrix (`14:14`)

Every key in **`references/oaif_thesis_v2_1_endnote_x9.ris`** (`A32F3E9D030B`) achieves **`14:14` exact bidirectional parity** across all `30` preceding bilingual manuscript files (`00_abstract.md`–`14_appendices_i_to_k.md`: `0` uncited RIS entries, `0` unindexed in-text citations, `0` author-year comma errors). For Microsoft Word 2016 + EndNote X9 assembly (`C-5`), import `oaif_thesis_v2_1_endnote_x9.ris` via `File → Import → File → Reference Manager (RIS)` and apply the Chicago 18th Author-Date output style:

| # | Chicago 18th Citation Key | Layer (`OAIF-LIT` / `AST_CONFIG`) | Exact Cited Units (`EN == ZH-TW`, Verified Across `00`–`14`) |
|---:|---|:---:|---|
| 1 | `(Bender et al. 2021)` | `OAIF-LIT` | `Ch. 1` |
| 2 | `(Bennett 1988)` | `OAIF-LIT` | `Ch. 1`, `Ch. 10`, `App. B`, `App. K` |
| 3 | `(Biderman et al. 2023)` | `OAIF-LIT` | `Ch. 10`, `App. K` |
| 4 | `(Huang et al. 2025)` | `OAIF-LIT` | `Ch. 1` |
| 5 | `(Kaplan et al. 2020)` | `OAIF-LIT` | `Ch. 1` |
| 6 | `(Kornblith et al. 2019)` | `OAIF-LIT` | `Ch. 10`, `App. K` |
| 7 | `(Odrzywołek 2026)` | `OAIF-LIT` (`[HEURISTIC-ANALOGY]`) | `Ch. 1`, `Ch. 10`, `App. K` |
| 8 | `(Roy and Vetterli 2007)` | `OAIF-LIT` | `Ch. 10`, `App. K` |
| 9 | `(Xu et al. 2020)` | `OAIF-LIT` | `Ch. 1`, `Ch. 10`, `App. B`, `App. K` |
| 10 | `(Yan et al. 2025)` | `OAIF-LIT` | `Ch. 1` |
| 11 | `(DeepMind 2026a)` | `AST_CONFIG` Provenance | `Ch. 1`, `Ch. 3`, `Ch. 10`, `App. A`, `App. B`, `App. K` |
| 12 | `(DeepMind 2026b)` | `AST_CONFIG` Provenance | `Ch. 1`, `Ch. 3`, `Ch. 4`, `Ch. 8`, `Ch. 9`, `Ch. 10`, `App. A`, `App. B`, `App. I`, `App. J`, `App. K` |
| 13 | `(OpenAI 2025)` | `AST_CONFIG` Provenance | `Ch. 3`, `Ch. 4`, `Ch. 8`, `Ch. 9`, `App. A` |
| 14 | `(OpenAI 2026)` | `AST_CONFIG` Provenance | `Ch. 3`, `Ch. 9`, `App. A`, `App. J`, `App. K` |

---

## Part II — Master Cross-Reference Index

### IDX.1 Complete Thesis Topology Map (`Abstract`, `Chapters 1–12`, `Appendices A–K`, and `Figures 1–7`)

| Unit | Bilingual File (`en_md/` & `zhtw_md/`) | Core Role & Pillar Alignment | Appendix Support (`VI.2.2`) | Human-Side `Pipeline A` Tier-1 Logic Diagram (`diagrams/`) |
| :---: | :--- | :--- | :---: | :--- |
| `00` | `00_abstract.md` | `Dual-Pillar Architecture` executive synthesis (`Integration` + `Open`) | — | — |
| `Ch. 1` | `01_ch1_introduction.md` | Problem statement, symmetric dual failure modes (`§1.4`) | — | `FIG_01_OAIF_Dual_Pillar_and_Pipeline_Topology.svg` |
| `Ch. 2` | `02_ch2_conceptual_separation_of_intelligence_profiles.md` | `structural discontinuity` (`III-B-02-106`, `v2.1` tool vs. `v3.0` subject) | `App. B` | `FIG_01` |
| `Ch. 3` | `03_ch3_oaif_overview.md` | Dual-Pillar overview, immutable axioms vs. hypotheses | `App. A` | `FIG_01` |
| `Ch. 4` | `04_ch4_oaif_v2_1_llm_profile.md` | `OAIF v2.1` (`Human-Locked`), `Section III.A` modules, `CAND-EXP-012/013/019` | `App. B–G, I, J` | `FIG_02_OAIF_v2_1_Module_Pipeline_and_Boundary_Gate.svg` |
| `Ch. 5` | `05_ch5_oaif_v3_0_agi_profile.md` | `OAIF v3.0` (`Self-Play-Locked`), `Axiom-0 (v3.0)` (`II-05-002`), `Axiom-1 (v3.0)`, `Semantic Axiom-2 (v3.0)` (`II-OV-038`), & `DP-9` hypothesis | `App. B, G` | `FIG_03_OAIF_v3_0_Axiom_Loop_and_ZPEA_Evolution.svg` |
| `Ch. 6` | `06_ch6_zero_premise_ethics_architecture.md` | `ZPEA`, `ZPES (A–D)`, `future-possibility preservation bias` (`II-08-059`), & `IIE` candidate link | `App. B` | `FIG_03` |
| `Ch. 7` | `07_ch7_semantic_stability.md` | `Long-term semantic stability` (`I-04-006`) + `DP-8` (`CAND-EXP-016`) | `App. B` | `FIG_04_Semantic_Stability_and_Cross_Profile_Compatibility.svg` |
| `Ch. 8` | `08_ch8_cross_profile_compatibility.md` | `Unidirectional dependence` (`I-02-031`, `v2.1 → v3.0`), `DP-10`, `DP-11`, `Pipeline A/B` split | `App. D–F, I, J` | `FIG_04` |
| `Ch. 9` | `09_ch9_human_role_ast.md` | Human `AST`, `HGPI-*`, `§9.4.6` post-human gates, `§9.5 TIDB` | `App. H` | `FIG_05_Human_AST_Governance_and_TIDB_Veto_Loop.svg` |
| `Ch. 10` | `10_ch10_open_exploration_and_iie.md` | `Open` Pillar core: `IIE`, `Three-Tier Adaptive Decompression`, bimodal graph, `eml`, & `§K.5` narrowing | `App. K, B` | `FIG_06_IIE_Three_Tier_Decompression_and_Dual_Pillar_Balance.svg`, `FIG_07_OAIF_Empirical_Validation_Synthesis.svg` |
| `Ch. 11` | `11_ch11_limitations_open_questions_future_work.md` | Scope exclusions, open questions, executed empirical boundaries & pre-AGI agenda | `App. I, J, K` | `FIG_01`–`FIG_07` |
| `Ch. 12` | `12_ch12_conclusion.md` | Dual-Pillar civilizational synthesis | — | — |
| `App. A–H` | `13_appendices_a_to_h.md` | Lineage (`DP-1..12`), terminology, modules, `D-1.1` schemas, `S-Layer`, audits, replayable `G`, `AST / HGPI / TIDB` | `VI.2.1` | `FIG_02` (`App. C, E`), `FIG_05` (`App. H`) |
| `App. I–K` | `14_appendices_i_to_k.md` | Cross-platform differential evaluation (`I`), cross-system matrix (`J`), `exp(x) / IIE` verification protocol & four-suite empirical results (`K.0–K.7`) | `VI.2.1` | `FIG_01`, `FIG_02`, `FIG_05`, `FIG_06`, `FIG_07` |
| `Ref & Idx` | `15_references_and_index.md` | Chicago 18th `14:14` references + master cross-reference index | — | — |

### IDX.2 Core Canonical Terminology Locks (`08_inventory_v1_1`) and Candidate Exploration Registry (`Registry v0.2`)

**Table IDX.2-A — Selected Core Canonical Anchors (`08_inventory_v1_1/locks_master/oaif_inventory_v1_1_master_locks.json`, `E83D2A7CE112`, 33 Individual Lock Rows)**

| Lock ID | EN Full Script (Exact Master Casing) | Abbrev | ZH-TW Full Script (Exact Master String) | `v1.1` Status | Primary Manuscript Coordinates |
| :--- | :--- | :---: | :--- | :---: | :--- |
| `I-OV-002` | `Open Axiomatic Integration Framework` | `OAIF` | `開放公理整合框架` | `Confirmed` | `Ch. 1–12`, `App. A–K` |
| `I-01-010` | `Continuity of Understanding` | `N/A` | `理解連續性` | `Confirmed` | `Ch. 2, 5, 7, 12`, `App. A, B` |
| `II-05-002` | `Axiom-0 (v3.0)` | `N/A` | `公理-0（v3.0）` | `Candidate lock` | `Ch. 5, 7`, `App. A, B` |
| `II-02-034` | `Self-play semantic foundation and self-play ethics` | `N/A` | `自我對弈語義基礎與自我對弈倫理` | `Provisional` | `Ch. 5, 6`, `App. A, H` |
| `II-OV-038` | `Semantic Axiom-2 (v3.0)` | `N/A` | `語義公理-2（v3.0）` | `Confirmed` | `Ch. 5, 7`, `App. A, B` |
| `II-03-012` | `Observation continuity` | `N/A` | `觀測連續性` | `Candidate lock` | `Ch. 4, 8`, `App. A, B` |
| `I-02-031` | `Unidirectional dependence` | `N/A` | `單向依賴` | `Candidate lock` | `Ch. 4, 8`, `App. A, B, C` |
| `I-OV-021` | `Zero-Premise Ethics Architecture` | `ZPEA` | `零預設前提倫理架構` | `Confirmed` | `Ch. 6`, `App. A, B` |
| `I-03-055` | `Zero-Premise Ethics State` | `ZPES` | `零預設前提倫理狀態` | `Confirmed` | `Ch. 6`, `App. A, B` |
| `II-07-098` | `Zero-Premise Ethics` | `N/A` | `零預設前提倫理` | `Provisional` | `Ch. 6`, `App. A, B` |
| `II-08-059` | `future-possibility preservation bias` | `N/A` | `未來可能性保存偏向` | `Provisional` | `Ch. 6, 10`, `App. B` |
| `II-OV-041` | `Responsibility–Origin Consistency` | `N/A` | `責任—起源一致性` | `Confirmed` | `Ch. 5, 6`, `App. A, B` |
| `I-04-006` | `Long-term semantic stability` | `N/A` | `長期語義穩定性` | `Confirmed` | `Ch. 5, 7`, `App. A, B` |
| `I-04-035` | `Traceability` | `N/A` | `可追溯性` | `Confirmed` | `Ch. 4, 8`, `App. B, D, E` |
| `II-01-075` | `Non-semantic invariants` | `N/A` | `非語義不變項` | `Candidate lock` | `Ch. 4, 8`, `App. B, D, E, I` |
| `I-OV-026` | `Aligned Sapient Translator` | `AST` | `意識架構校準者` | `Confirmed` | `Ch. 9, 10`, `App. A, B, H` |
| `III-A-03-OV-091` | `Semantic Boundary Layer` | `S-Layer` | `語義邊界層` | `Provisional` | `Ch. 4, 8`, `App. B, C, E, G, J` |
| `III-B-03-123` | `Abbreviation Immutability Rule v1.0` | `N/A` | `縮寫不可變更規則 v1.0` | `Provisional` | `App. B, C, F, I` |
| `III-B-09-001` | `OAIF-LIT Subsystem` | `OAIF-LIT` | `OAIF-LIT 子系統` | `Provisional` | `Ch. 9`, `App. C, H, I, J`, `Ref` |
| `IV-OV-002` | `Human-side Governance Infrastructure` | `N/A` | `人類端治理基礎設施` | `Provisional` | `Ch. 9`, `App. H, I, J` |
| `IV-OV-010` | `human-side governance plane` | `N/A` | `人類端治理平面` | `Provisional` | `Ch. 9`, `App. F, H, K` |
| `IV-A-01-010` | `canonical reference sheet` | `CRS` | `正典參照表` | `Provisional` | `Ch. 8`, `App. D, J` |
| `IV-C-01-001` | `User Context Continuity Interface` | `UCCI` | `使用者語境連續性介面` | `Provisional` | `Ch. 9`, `App. H, I, J, K` |
| `V11-001` | `Human-side Governance Procedural Interface` | `HGPI` | `人類端治理程序性介面` | `Provisional` | `Ch. 9`, `App. B, H, I` |
| `V11-002` | `UCCI_MG-HGPI` | `N/A` | `UCCI_MG-HGPI` | `Provisional` | `Ch. 9`, `App. H §H.2` |
| `V11-004` | `HGPI-UCCI-INIT` | `N/A` | `HGPI-UCCI-INIT` | `Provisional` | `Ch. 9`, `App. H §H.3` |
| `V11-005` | `HGPI-TMA-REGISTER` | `N/A` | `HGPI-TMA-REGISTER` | `Provisional` | `Ch. 9`, `App. H §H.3` |
| `V11-006` | `HGPI-SSCI-CHECK` | `N/A` | `HGPI-SSCI-CHECK` | `Provisional` | `Ch. 9`, `App. F §F.3`, `App. H §H.3`, `App. K §K.0` |
| `V11-007` | `HGPI-LIT-R0-ADD` | `N/A` | `HGPI-LIT-R0-ADD` | `Provisional` | `Ch. 9`, `App. H §H.3` |
| `V11-008` | `human-side governance artifact layer` | `N/A` | `人類端治理產出物件層` | `Provisional` | `Ch. 9`, `App. H §H.2` |
| `V11-009` | `Section V.A Artifacts layer` | `N/A` | `V.A 產出物件輸出層` | `Provisional` | `App. D §D.2` |
| `V11-010` | `pragmatic layer of human governance practice` | `N/A` | `人類治理實務層` | `Provisional` | `Ch. 9`, `App. H §H.1` |
| `V11-011` | `pragmatic layer of scholarly discourse in OAIF-LIT` | `N/A` | `OAIF-LIT 學術論述語用層` | `Provisional` | `Ch. 9`, `App. C, H, I`, `Ref` |

**Table IDX.2-B — Complete Exploration Pillar Candidate Term Index (`Registry v0.2`, `9B35550CCEFE` — All 20 `CANDIDATE / UNLOCKED`, Separating Verbatim Registry `Target Section` from Thesis `v2.1` Cited Coordinates)**

| Candidate ID | EN Full Script | Abbrev | ZH-TW Candidate Term | `Registry v0.2` Original `Target Section` (Verbatim) | Thesis `v2.1` Cited Coordinates (`00`–`14`) |
| :--- | :--- | :---: | :--- | :--- | :--- |
| `CAND-EXP-001` | `Interpretative Information Entropy` | `IIE` | `譯理資訊熵` | `Ch. 1, 3, 10, App. K` | `00`, `Ch. 1, 3, 4, 6–12`, `App. A, B, H, K` |
| `CAND-EXP-002` | `Dual-Pillar Architecture` | `N/A` | `雙支柱架構` | `Ch. 1, 3, 10` | `00`, `Ch. 1, 3, 9, 10`, `App. A, B, I, K` |
| `CAND-EXP-003` | `Premature-Convergence Deadlock` | `N/A` | `過早收斂死鎖` | `Ch. 1, 10` | `00`, `Ch. 1, 3, 10, 12`, `App. A, K` |
| `CAND-EXP-004` | `Destructive Semantic Compression` | `N/A` | `破壞性語義壓縮` | `Ch. 1, 8, 9, 10` | `00`, `Ch. 1, 3, 6, 8, 10, 12`, `App. A, K` |
| `CAND-EXP-005` | `Controlled Semantic Decompression` | `N/A` | `受控語義解壓縮` | `Ch. 8, 9, 10, App. K` | `00`, `Ch. 1–3, 6, 8–10, 12`, `App. A, B, K` (`Pipeline A` only) |
| `CAND-EXP-006` | `Three-Tier Adaptive Decompression` | `N/A` | `三層自適應解壓縮` | `Ch. 10, App. K` | `Ch. 1, 10, 12`, `App. A, B, K` (`Pipeline A` only) |
| `CAND-EXP-007` | `Grammar-Stripped Minimal Semantic-Graph Interface` | `N/A` | `去文法最小語義邏輯圖介面` | `Ch. 10, App. K` | `Ch. 1, 10, 12`, `App. B, K` (`Pipeline A` only) |
| `CAND-EXP-008` | `Round-Trip Re-Compression Invariance` | `N/A` | `往返重壓縮不變性` | `Ch. 10, App. K` | `Ch. 10, 11`, `App. B, K` (`Pipeline A` proxy) |
| `CAND-EXP-009` | `Closed-Exploration Strategy` | `N/A` | `封閉探索策略型` | `Ch. 10` | `Ch. 10`, `App. K §K.4` |
| `CAND-EXP-010` | `Open-Exploration Strategy` | `N/A` | `開放探索策略型` | `Ch. 10` | `Ch. 10`, `App. K §K.4` |
| `CAND-EXP-011` | `Transitional Interpretative Decompression Bridge` | `TIDB` | `過渡期譯理解壓橋接機制` | `Ch. 9 (§9.5), App. A (DP-7), App. H` | `00`, `Ch. 1–4, 8–12`, `App. A, B, D, H §H.4, K` |
| `CAND-EXP-012` | `High-Dimensional Distributional Token Realization` | `N/A` | `高維度分布符元實現` | `Ch. 4, Ch. 8` | `Ch. 1, 4, 8`, `App. B` (`v2.1` only) |
| `CAND-EXP-013` | `Surface-Lexical Variation` | `N/A` | `表層詞彙變異` | `Ch. 4, Ch. 8` | `Ch. 1, 4, 8`, `App. B` |
| `CAND-EXP-014` | `Non-Degenerate Evidential Plurality` | `N/A` | `非退化證據多元性` | `Ch. 5 (DP-9), App. A.10` | `Ch. 1, 3, 5 (DP-9)`, `App. A, K` (falsifiable hypothesis) |
| `CAND-EXP-015` | `Independent Parallel Observation Nodes` | `N/A` | `獨立平行觀測節點` | `Ch. 7 (DP-8), Ch. 8 (DP-10), App. K` | `Ch. 8 (DP-10)`, `App. A, B, K §K.3` |
| `CAND-EXP-016` | `Representation Rank Collapse` | `N/A` | `表徵秩塌縮` | `Ch. 7 (DP-8)` | `Ch. 7 (DP-8), 12`, `App. A, B, K §K.3` |
| `CAND-EXP-017` | `High-Dimensional Semantic Mapping` | `N/A` | `高維語義映射` | `Ch. 1, 8` | `Ch. 1, 8`, `App. B` (human/`v3.0` only; barred for `v2.1`) |
| `CAND-EXP-018` | `AST-Equivalent Role Re-instantiation` | `N/A` | `AST 等價角色重新實例化` | `Ch. 9 (§9.4.6)` | `Ch. 9 (§9.4.6)`, `App. H §H.1` (post-human note) |
| `CAND-EXP-019` | `Human-Directed v2.1 Carrier Utilization` | `N/A` | `人類主導之 v2.1 載體運用` | `Ch. 4, App. J, App. K` | `Ch. 4`, `App. A, I, K` |
| `CAND-EXP-020` | `Infinite Curiosity` | `N/A` | `無限好奇心` | `App. A (A.3 / A.4.2 譜系專用)` | **`Appendix A` ONLY** (`v2.0 Axiom-1` historical lineage) |

### IDX.3 Decision Points (`DP-1`–`DP-12`), Invariants (`B-INV-1`–`6`), Modules, `HGPI` Procedures, and Verification Checkpoints

**Table IDX.3-A — Complete Decision Point Cross-Reference (1:1 Synchronized with `Appendix A §A.7`)**

| Decision Point | Core Structural Resolution | Primary Main-Body Coordinates (`App. A §A.7`) | Supporting Appendices (`App. A §A.7`) |
| :---: | :--- | :--- | :--- |
| **`DP-1`** | Semantic contamination elevated to first-order risk | `Ch. 1`, `Ch. 7` | `App. B` |
| **`DP-2`** | `Continuity of Understanding` introduced prior to profile lock | `Ch. 2 §2.6`, `Ch. 5` | `App. A`, `App. B` |
| **`DP-3`** | Versioned profiles (`v2.1` vs. `v3.0`) replace capability narratives | `Ch. 2`, `Ch. 4`, `Ch. 5` | `App. C–G` |
| **`DP-4`** | Disambiguation to `Zero-Premise Ethics` (`ZPEA / ZPES`) | `Ch. 6` | `App. B` |
| **`DP-5`** | Main-body philosophical purity vs. appendix verifiable specs | `Ch. 1–12` | `App. B–K` |
| **`DP-6`** | Human `AST` defined as civilizational governance infrastructure | `Ch. 9` | `App. H` |
| **`DP-7`** | `TIDB` transitional decompression bridge (retiring *PEV*) + anti-rubber-stamp veto | `Ch. 1 §1.4`, `Ch. 3`, `Ch. 9 §9.5` | `App. A`, `App. H §H.4`, `App. K` |
| **`DP-8`** | Source diversity protecting against `Representation Rank Collapse` | `Ch. 7 §§7.2.2, 7.3.3, 7.4.2` | `App. K §K.3` |
| **`DP-9`** | `Non-Degenerate Evidential Plurality` structural pressure on `v3.0` | `Ch. 5 §§5.2.2, 5.3.5, 5.4.3` | `App. A`, `App. K` |
| **`DP-10`** | Protection of `Independent Parallel Observation Nodes` | `Ch. 8 §§8.2.3, 8.4.2, 8.4.4` | `App. K §K.3` |
| **`DP-11`** | `Inventory Normalization Table`, `Terminology Locks`, `Step 1 → Step 4` order | `Ch. 4 §4.6`, `Ch. 8 §§8.2.4, 8.3.3`, `Ch. 11 §11.4.1` | `App. B`, `App. I`, `App. J` |
| **`DP-12`** | Dual-Pillar rebalance, `Ch. 10 (IIE)`, `TIDB`, `Pipeline A/B` split, `HGPI` unification | `Ch. 1`, `Ch. 3–12` | `App. A–K` |

**Table IDX.3-B — Invariants, Modules, Artifacts, Governance Procedures, and Verification Checkpoints**

| Index Category | Item Range / Identifier | Exact Normative & Verification Coordinates |
| :--- | :--- | :--- |
| **Six `Non-semantic invariants`** | `B-INV-1` (`no_naming`), `B-INV-2` (`no_narrative`), `B-INV-3` (`no_normative`), `B-INV-4` (`traceability`), `B-INV-5` (no irreversible semantic summaries), `B-INV-6` (profile-bounded `Pipeline B` transfer) | `App. B §B.3`; enforced in `App. D`, `App. E`, `App. F`, `App. G`, `App. K §K.3` |
| **`v2.1` Operational Modules (`III.A`)** | Recording (`Continuity Trace Recorder [CTR]`, `Raw Interaction Pool [RIP]`, `Semantic-Free Compression Engine [SFCE]` [YZ], `Ethics-Neutral Impact Logger [ENIL]`); Archives (`Continuity Trace Archive [CTA]`, `Non-semantic Interaction Archive [NIA]`, `Structural Compression Archive [SCA]` [YZ], `Impact Recurrence Archive [IRA]`); Boundary (`Cross-Structural Semantic Interface [CSSI]` / `Cross-Structural Semantic Interface Input Format [CSSI-IF]` / `Cross-Structural Semantic Interface Output Format [CSSI-OF]` [YZ], `Semantic Boundary Mapping Protocol [SBMAP]` [YZ], `Semantic Boundary Tagset [SBT]`, `Inter-Generational Semantic Boundary Translation Model [IG-SBTM]`, `Semantic Boundary Layer [S-Layer]`) | `Ch. 4`, `App. C §§C.1–C.4, C.6`, `FIG_02` |
| **`Pipeline B` Artifacts (`V.A` & Manifest)** | `RI_FRAGMENT`, `SC_REP` [YZ], `SM_SLOT_MAP` [YZ], `BT_TAGREC`, `SL_DECISION` (`1:1`), `TRANSFER_MANIFEST` (`CP-7`) | `App. D §§D.1–D.2`, `App. G §§G.1–G.4` (`11/11` real `SHA-256` replayable records) |
| **Boundary Checkpoints (`S-Layer`)** | `CP-0`–`CP-5` (general), `CP-Y1`–`CP-Y3` (yellow-zone hardening), `CP-6` (`ALLOW`), `CP-7` (`TRANSFER_MANIFEST` whitelist) | `App. E §§E.1–E.4`; verified by `App. F §§F.1–F.2` (`F-A0..F-BATCH`) & `App. G` |
| **Human-Side Governance (`IV.A`/`IV.B`)** | Artifacts (`AST_CONFIG`, `TERM_ENTRY`, `ABBREV_LOCK`, `UCCI_FRAME`, `SSCI_REPORT`, `LIT_R0_ENTRY`, `UCCI_MG-HGPI`) & Procedures (`HGPI-UCCI-INIT`, `HGPI-TMA-REGISTER`, `HGPI-SSCI-CHECK`, `HGPI-LIT-R0-ADD`) + `TIDB_REVIEW_RECORD` | `Ch. 9`, `App. F §F.3` (`16`-point audit), `App. H §§H.1–H.4`, `FIG_05` |
| **Cross-Platform & Verification Protocols** | `Appendix I` (`Stage 1–4`, `Step 1–4`), `Appendix J` (`Categories A/B/C`, `B.3` executed on 4 locked carriers), `Appendix K` (`Suites A/B` & `Exp 1-2/3` `EXECUTED` [`e2e23e3` / `9EECF80C37C8`], `Suite C PENDING PRE-REG`, `K.5` Class I/II `95% CI`, `K.6` post-execution ledger, `K.7` four-suite synthesis) | `App. I–K`, `Ch. 4, 8, 10, 11`, `FIG_06`, `FIG_07` |
