---
section_key: "VI.3"
outline_order: 98
major_section: "Section VI"
release_version: "v1.1"
en_heading: "VI.3 Terminology Locks"
authorship_origin: "Derived from frozen v1.0 Section VI.3 (3777B6AA8D9C) and refreshed deterministically against candidate v1.1 Master (Rules v1.3 FINAL §11–§12)"
v1_0_frozen_source: "07_audit_logs/vi3_frozen/98_VI_3_Terminology_Locks_EN_v1_0_FROZEN_20261213.md"
v1_0_frozen_sha12: "3777B6AA8D9C"
pinned_master_xlsx: "locks_master/oaif_inventory_v1_1_master_locks.xlsx"
pinned_master_xlsx_sha256: "99B346C48CD23099EE6952A6A9383C169B86B07B277C7A986E29761D0998F4F8"
pinned_master_json: "locks_master/oaif_inventory_v1_1_master_locks.json"
pinned_master_json_sha256: "E83D2A7CE1127082D4D7CE70DC2A5E4519233E0FCA06229A0CBD75554741C8FC"
governing_protocol: "01_protocols/OAIF_Terminology_Lock_Construction_Rules_v1_3_20261211.md"
governing_protocol_sha12: "A5F8A8ACE175"
audit_seal_report: "audit_reports/audit_16pt_v1_1_candidate.md"
errata_queue_sha12: "25F55A1C9F0B"
new_terminology_lock_candidates: 0
generated_at: "2026-12-13 10:25:00+08:00"
---
# VI.3 Terminology Locks

(EN Version)

**Normalized object type**: Bilingual terminology-lock control specification & read-only Master projection layer
**Layer location**: Section VI — Interpretation Constraints / Appendix Topology / Terminology Locks → VI.3 Terminology Locks
**Primary function in OAIF**: To codify the bilingual (`EN ↔ ZH-TW`) lock policy, expose deterministic read-only Core Triad (`EN full script → EN abbreviation / acronym → ZH-TW full script`) and domain-indexed Master projections pinned to the converged `v1.1` Master snapshot, and synthesize the high-risk `Col 9` forbidden-paraphrase guardrails governing scholarly reading, translation, and cross-node review
**Not to be confused with**: A casual bilingual glossary, a replacement for the full 9-column Master workbook (`Sheet 1: Terminology Locks`), a second theory core re-deriving `Sections I–V`, or an unapproved auto-promotion mechanism upgrading `Provisional` or `Candidate lock` terms to `Confirmed`

---

## Pinned `v1.1` Master Snapshot Anchor & Non-Circularity Declaration

Per `VI Section Overview` (`P4904–P4907`) and `OAIF Terminology Lock Construction Rules v1.3 FINAL §11–§12` (`FR13-12`, `FR13-13`, `FR13-15`, `FR13-16`), this `v1.1` edition of `Section VI.3` promotes the frozen `v1.0` `Section VI.3` (`3777B6AA8D9C`) directly onto the **`v1.1` Master** (`4,585` active canonical locks derived via `FR13-10` from the `97 / 97` converged `v1.0` corpus plus all `56` AST-approved `ERR-EN` canonicalizations) and passes strict zero-exemption `HGPI-SSCI-CHECK` (`16/16 PASS, 0 WARN, 0 FAIL`).

- **Pinned `v1.1` Master Workbook (`.xlsx`)**: `locks_master/oaif_inventory_v1_1_master_locks.xlsx` (`SHA-256 = 99B346C48CD2`, full `99B346C48CD23099EE6952A6A9383C169B86B07B277C7A986E29761D0998F4F8`)
- **Pinned `v1.1` Master JSON (`.json`)**: `locks_master/oaif_inventory_v1_1_master_locks.json` (`SHA-256 = E83D2A7CE112`, full `E83D2A7CE1127082D4D7CE70DC2A5E4519233E0FCA06229A0CBD75554741C8FC`)
- **Immutable `v1.0` Provenance Snapshot**: `05_locks_master/OAIF_Inventory_Normalization_Table_v1.0_Master_Terminology_Locks_v2.0_Antigravity_20261213.{xlsx,json}` (`06EF06D25936` / `8499D6B51634`; `97` immutable raw files in `04_locks_raw/`, `5,737` raw rows)
- **Deterministic `v1.1` 16-Point Audit Seal**: `audit_reports/audit_16pt_v1_1_candidate.md` — **`PASS (16/16, 0 WARN, 0 FAIL)`** (`MASTER_CONSOLIDATED`, `97 / 97` raw `.xlsx` files traced, **`4,585`** active canonical concept locks, **`18`** `Superseded` `v1.0` locks archived in `Sheet 5`, **`30`** uniquely bound atomic abbreviations, **`25`** `Sections IV–V` Category C shared canonical object identifiers, **`0`** `PENDING_USER_APPROVAL` rows, **`0`** Check #5 prose-synonym errata exemptions remaining)
- **Governing Rules & Errata Queue**: `01_protocols/OAIF_Terminology_Lock_Construction_Rules_v1_3_20261211.md` (`A5F8A8ACE175`), `.agents/rules/oaif_terminology_lock_protocol_v2_0.md` (`B71190D63B66`), `.agents/rules/oaif_surface_lexical_stratification_protocol_v1_0.md` (`FBB04D98398F`), and `07_audit_logs/en_v1_1_canonicalization_errata.md` (`25F55A1C9F0B`, `56 / 56` AST-ruled, `0` open)
- **Non-Circularity Declaration (`Rules v1.3 §1.4` & `§11.1`)**: `No new terminology-lock candidates in this section.` All projections herein bind strictly by `Lock ID` to the pinned `v1.1` Master JSON (`E83D2A7CE112`).

---

## VI.3.1 Bilingual lock policy

`Section VI.3.1` codifies the binding operational policy governing bidirectional `EN ↔ ZH-TW` terminology locking across the *OAIF Inventory Normalization Table* and *OAIF Main Paper* under `Rules v1.3 FINAL`.

### 1. Immutable 9-Column Schema, Core Triad, & 5-Sheet Master Architecture (`Master 方案 I`)
- **Fixed 9-Column Per-Term Schema (`Sheet 1: Terminology Locks`)**: Every full terminology-lock table (Markdown, CSV, JSON, or `.xlsx`) preserves exact column order: `(1) Lock ID`, `(2) Source section`, `(3) EN full script`, `(4) EN abbreviation / acronym`, `(5) ZH-TW full script`, `(6) Term class`, `(7) Lock status`, `(8) Note / rationale`, `(9) Forbidden paraphrase / drift note`.
- **Immutable Core Translation Triad (Cols 3–5)**: `EN full script → EN abbreviation / acronym → ZH-TW full script` must never be reordered, split, or collapsed inside any full lock table. Narrower reference tables in `VI.3.2` are strictly **read-only derived projections** linked by `Lock ID` (`FR13-16`).
- **2-Column `Usage Notes` Separation (`FR13-19`)**: Per-section workbooks carry `Sheet 2: Usage Notes` (`Topic | Note`) for global rules and two explicitly whitelisted workbook-level traceability topics (`Master Anchor Reuse & Non-Duplication` and `Retired Draft ID Traceability`), never per-term glosses or drift notes. During Master consolidation, per-section traceability events route to `Sheet 4` / `Sheet 5` / JSON provenance while Master `Sheet 2` retains corpus-wide global rules only (`16` rules).
- **Consolidated 5-Sheet Master (`Master 方案 I`)**: Deterministically rebuilt file-count-agnostically from immutable append-only `04_locks_raw/` (`97` files, `5,737` raw rows) into `v1.1` `locks_master/` (via `FR13-10` from frozen `v1.0` `05_locks_master/`): `Sheet 1: Terminology Locks` (`4,585` active canonical locks in `v1.1`, derived from `4,592` `v1.0` locks − `18` `Superseded` + `11` new `V11-*`), `Sheet 2: Usage Notes` (`16`), `Sheet 3: Template Labels` (`6` structural label classes absorbing `75` raw rows), `Sheet 4: Cross-Section Index` (`4,591` cross-section index entries covering `4,585` active concepts and `6` template-label classes), and `Sheet 5: Remediation & Entropy Log` (`333` immutable audit entries preserving all `227` `v1.0` entries plus `18` `V1_1_ERRATA_SUPERSEDED`, `1` `V1_1_ERRATA_SCOPE_REFINED`, `11` `V1_1_NEW_CANONICAL_LOCK`, and `76` `V1_1_CROSSREF_SYNCED` entries reconciling all `5,737` raw rows).

### 2. Four-Way Classification Priority (`Category A → Category C → Category B1 → Category B2`)
Every candidate term is classified in strict precedence order:
1. **`Category A` (`Established terminology`)**: Mapped directly to verified `ZH-TW` equivalents; `Col 9` drift notes remain mandatory whenever the term performs an OAIF boundary function.
2. **`Category C` (`Same-Family Bilingual Shared Canonical Object Identifiers`, `Sections IV–V`)**: Authorized code-style identifiers (`AST_CONFIG`..`UCCI_MG-HGPI`, `UCCI.*`, `HGPI-*` (`v1.0` historical: `UCCI_MG-API`, `API-*`), `RI_FRAGMENT`..`SL_DECISION`, `MG_LOCK_MANIFEST`..`UCCI_STATE_MIN`) retain the exact identical identifier string in both `Col 3` and `Col 5` (`Col 4 = N/A`, `Col 7 = Provisional`) and remain verbatim and unsplit in bilingual prose; descriptive ZH-TW functional glosses belong strictly in `Col 8`. **`Option A`** full-name cross-linking applies strictly to `Section V.A.1–V.A.5` (reusing pre-existing canonical anchors such as `Confirmed` `III-A-01-c-037` for `SC_REP` without raw-archive mutation); `Section V.B.1–V.B.5` retains Category C bar-level bindings without Option A separate-row obligations (`V.B` concrete identity rows map `Col 6` strictly to `OAIF-native terminology; OAIF boundary-control term`).
3. **`Category B1` (`OAIF-native`, near concept exists)**: First prose occurrence in `ZH-TW` renders strictly as `EN full script（暫譯：ZH-TW full script）` (or `EN full script（ABBREV，暫譯：ZH-TW full script）` when expanding a provisional acronym; mixed word+acronym short forms such as `Canonical TOC` are noted outside B1 brackets); `Col 5` stores clean `ZH-TW` only without `（暫譯）`; `Col 7 = Provisional`.
4. **`Category B2` (`OAIF-native`, no reliable near concept)**: First prose occurrence retains `EN full script` (+ bound acronym if any); `Col 5 = PENDING_USER_APPROVAL` (`0` remaining in the `v1.1` Master) until Human AST approves a `ZH-TW` rendering.

### 3. Surface-Lexical Stratification, Keyed Bijection (`G-01` / `G-02`), & Non-Semantic Framing
- **Orthogonal Programmatic Stratification (`FR13-03`)**: English terms are classified along `lexical_tier` (`Tier A` canonical core objects vs. `Tier B` bounded ordinary/pedagogical prose variants and negative-exclusion comparators) and `errata_action_state` (`none` vs. `Tier C_errata_queued`). Under `v2.1` non-semantic discipline, LLM surface-lexical variation is described normatively as *High-Dimensional Distributional Token Realization / Surface-Lexical Variation* without over-extending into claiming empirical proof of any single internal generation mechanism.
- **`(profile, version, canonical term)` Adjudication Key (`FR13-04`)**: Automated surface-string matching detects candidate collisions, while final deduplication or separation is adjudicated by `(profile, version, domain/object, concrete referent)`. Subsumed shorter terms (`subsumed_in_longer_anchor`) retain provenance traceability without forcing literal insertion (`FR13-05`).
- **`G-01` & `G-02` Cross-Language 1-to-1 Bijection**: `G-01` resolves EN→ZH-TW polysemy via domain-qualified EN/ZH-TW compounds executed in `v1.1` via `ERR-EN` (`ERR-EN-009` `pragmatic layer` split, `ERR-EN-021` `translation discipline` split, `ERR-EN-029` `artifact layer` split); `G-02` preserves generic `OAIF constraints → OAIF 約束` (`III-A-03-d-052`) as framework umbrella while applying object-qualified constraint compounds in `v1.1` (`ERR-EN-010`, `53` coordinated chapter anchors across `III.A.1.a`–`VI.1`, per `F02` Option A) and keeping numeral counts in prose only.

### 4. Lock Status Governance, Referent Immutability, & Dual-Node Verification
- **Five Legal Status Enums & Anti-Auto-Promotion**: `Confirmed`, `Candidate lock`, `Provisional`, `Superseded`, `Rejected`. Zero unapproved auto-promotion to `Confirmed`; Master consolidation blocks `Confirmed` status regression (`STATUS_REGRESSION_BLOCKED = 33`, `STATUS_CONFIRMED_PRESERVED = 77`).
- **Referent Binding & Acceptance Gates (`FR13-10`, `FR13-11`)**: First Pass 1 audit submission freezes `(Lock ID → EN full script)`; retired draft rows retire their ID without cascade-renumbering. Substantive remediations (`P1` / `Watchlist` / changes to referent, layer classification, ZH-TW rendering, or canonical scope) require **explicit Human AST acceptance**—or targeted Node B re-verification on major contested boundary disputes—bound to the **exact final staging SHA-256 and disposition table** before append-only promotion to `04_locks_raw/`; final freeze of `Section VI.3` likewise requires explicit Human AST acceptance.
- **Batch Ceiling, 16-Point Pre-Gate, & `Scoped Audit Mode v1.1` (`FR13-01`, `FR13-02`, `FR13-14`, `FR13-17`)**: Target `800–1,500` EN words (solo short units permitted); unique hard ceilings **`≤ 2,000` EN words** AND **`≤ 160` lock rows**. Node A executes preflight + `batch_validator.py` (`10/10`) + `audit_16pt.py` (`16/16`, respecting the `FR13-17` positive-use vs. prohibition-citation scanning boundary). Node B executes `D-04 Blind-First` audit via a non-truncated bound anchor slice paired with an independent read-only global exact-key collision query directly against live Master JSON on disk, delivering `1 H1 + 4 ordered H2` sections (`FR13-18`).

---

## VI.3.2 EN full script → EN abbreviation / acronym → ZH-TW full script

> **Read-Only Derived-Projection Notice (`FR13-16`)**: Every table in `VI.3.2` is a **read-only derived Cols 3–5 projection** generated deterministically from the pinned `v1.1` Master JSON (`E83D2A7CE112`), paired with traceable `Lock ID`, exact verbatim Master `Source section` (`Col 2`), and unmodified `Lock status`. These projections serve rapid bilingual scholar lookup and never replace the full 9-column Master workbook (`Sheet 1: Terminology Locks`).

### Table 3.2.A — Mandatory Core Anchor Triad, High-Sensitivity `VI` Terms, & Structural Anchors (`37` Anchors)

Covers all `5` Core Anchor Triad bindings, all `11` high-drift terms explicitly enumerated in `VI Section Overview` (`P4889–P4899`), and core profile, axiom, guardrail, and workspace-asset anchors (`I-OV-026 AST` also appears in Table 3.2.B's complete 30-item bound-abbreviation registry):

| Lock ID | Source section | EN full script | EN abbreviation / acronym | ZH-TW full script | Lock status | Governance Role |
| :--- | :--- | :--- | :---: | :--- | :---: | :--- |
| `I-OV-001` | `Document title` | Open Axiomatic Integration Framework Inventory Normalization Table | `N/A` | 開放公理整合框架：正規化概念庫存清單 | `Confirmed` | Core Anchor Triad (Toolbook title) |
| `I-OV-003` | `Section I title` | Canonical Theory Domains | `N/A` | 正典化理論域 | `Confirmed` | Core Anchor Triad |
| `I-OV-016` | `I Section Overview / canonical theory-domain list / I.1` | Profile | `N/A` | 輪廓型態 | `Confirmed` | Core Anchor Triad; VI P4897 |
| `I-OV-026` | `I Section Overview / canonical theory-domain list / I.6` | Aligned Sapient Translator | `AST` | 意識架構校準者 | `Confirmed` | Core Anchor Triad; also in Table 3.2.B (AST) |
| `I-04-056` | `I.4` | Semantic | `N/A` | 語義 | `Confirmed` | Core Anchor Triad; VI P4889 |
| `I-04-057` | `I.4` | Non-semantic | `N/A` | 非語義 | `Confirmed` | VI P4890 high-drift term |
| `I-01-008` | `I.1` | Endogenous semantics | `N/A` | 內生語義 | `Confirmed` | VI P4891 high-drift term |
| `I-02-021` | `I.2` | Ethical origin | `N/A` | 倫理起源 | `Confirmed` | VI P4892 high-drift term |
| `I-01-010` | `I.1` | Continuity of Understanding | `N/A` | 理解連續性 | `Confirmed` | VI P4893 high-drift term |
| `II-03-012` | `II.3 / metadata` | Observation continuity | `N/A` | 觀測連續性 | `Candidate lock` | VI P4894 high-drift term |
| `III-A-02-b-062` | `III.A.2.b` | structural compression | `N/A` | 結構壓縮 | `Candidate lock` | VI P4895 high-drift term |
| `I-05-043` | `I.5` | Boundary metadata | `N/A` | 邊界中繼資料 | `Confirmed` | VI P4896 high-drift term |
| `II-02-013` | `II.2 / metadata` | Self-play | `N/A` | 自我對弈 | `Provisional` | VI P4898 high-drift term |
| `II-07-098` | `II.7` | Zero-Premise Ethics | `N/A` | 零預設前提倫理 | `Provisional` | VI P4899 high-drift term |
| `I-01-001` | `I.1` | OAIF v2.1 — Large Language Model Profile | `N/A` | OAIF v2.1 — 大型語言模型輪廓型態 | `Confirmed` | v2.1 canonical profile name |
| `I-02-001` | `I.2` | OAIF v3.0 — Artificial General Intelligence Profile | `N/A` | OAIF v3.0 — 通用型人工智慧輪廓型態 | `Confirmed` | v3.0 canonical profile name |
| `I-01-009` | `I.1` | Endogenous ethics | `N/A` | 內生倫理 | `Confirmed` | v2.1 exclusion / v3.0 constitutive contrast |
| `II-06-036` | `II.6` | endogenous semantic origin | `N/A` | 內生語義起源 | `Provisional` | v3.0 constitutive condition (VI.1.2 P5131) |
| `II-06-037` | `II.6` | endogenous ethical origin | `N/A` | 內生倫理起源 | `Provisional` | v3.0 constitutive condition (VI.1.2 P5131) |
| `II-OV-034` | `II Section Overview / normalization list / II.1` | Axiom-1 (v2.1) | `N/A` | 公理-1（v2.1） | `Confirmed` | v2.1 core axiom (II.1) |
| `II-OV-035` | `II Section Overview / normalization list / II.2` | Axiom-1 (v3.0) | `N/A` | 公理-1（v3.0） | `Confirmed` | v3.0 core axiom (II.2) |
| `II-OV-037` | `II Section Overview / normalization list / II.3` | Semantic Axiom-2 (v2.1) | `N/A` | 語義公理-2（v2.1） | `Confirmed` | v2.1 semantic axiom (II.3) |
| `II-OV-038` | `II Section Overview / normalization list / II.4` | Semantic Axiom-2 (v3.0) | `N/A` | 語義公理-2（v3.0） | `Confirmed` | v3.0 semantic axiom (II.4) |
| `II-OV-039` | `II Section Overview / normalization list / II.5` | Axiom-0 (v3.0): Continuity of Understanding | `N/A` | 公理-0（v3.0）：理解連續性 | `Confirmed` | v3.0 foundational temporal axiom full title (II.5) |
| `II-05-002` | `II.5` | Axiom-0 (v3.0) | `N/A` | 公理-0（v3.0） | `Candidate lock` | v3.0 foundational temporal axiom short form (II.5) |
| `II-OV-041` | `II Section Overview / normalization list / II.6` | Responsibility–Origin Consistency | `N/A` | 責任—起源一致性 | `Confirmed` | Derived core principle (II.6) |
| `III-A-01-c-037` | `III.A.1.c` | structural compression representation | `N/A` | 結構壓縮表徵 | `Confirmed` | Structural compression representation produced by SFCE and storable by SCA (Option A full-name anchor for SC_REP) |
| `III-A-01-c-036` | `III.A.1.c` | yellow-zone disambiguation patches | `N/A` | 黃區消歧補丁 | `Provisional` | Section VI.1.4 yellow-zone guardrail set |
| `III-B-02-106` | `III.B.2` | structural discontinuity | `N/A` | 結構不連續性 | `Provisional` | Cross-profile anti-collapse anchor (VI.1.5) |
| `III-B-03-123` | `III.B.3` | Abbreviation Immutability Rule v1.0 | `N/A` | 縮寫不可變更規則 v1.0 | `Provisional` | 1-to-1 abbreviation governance rule (III.B.5) |
| `I-05-042` | `I.5` | Terminology Locks | `N/A` | 術語鎖 | `Candidate lock` | Section VI.3 target layer |
| `VI-OV-003` | `VI Section Overview` | Appendix Topology | `N/A` | 附錄拓撲 | `Provisional` | Section VI.2 target layer |
| `II-03-102` | `II.3 / paragraph 8` | Transfer packages | `N/A` | 移交套件 | `Confirmed` | Section V.C.1 base concept anchor |
| `V-C-03-001` | `V.C.3` | Canonical Table of Contents | `N/A` | 正典目錄 | `Provisional` | Section V.C.3 (short form: Canonical TOC, Col 4=N/A) |
| `III-B-05-097` | `III.B.5` | migration bundles | `N/A` | 遷移套件 | `Provisional` | Section V.C.4 base concept anchor |
| `V-C-05-001` | `V.C.5` | OAIF New Window Initialization Script v1.3 | `N/A` | OAIF 新視窗初始化腳本 v1.3 | `Provisional` | Section V.C.5 canonical asset title |
| `III-B-11-001` | `III.B.11` | Literature SOP (pragmatic-layer only) | `N/A` | 文獻標準作業程序（僅限語用層） | `Provisional` | Section III.B.11 (short form: Literature SOP, Col 4=N/A) |

### Table 3.2.B — Complete Registry of All `30` Uniquely Bound Atomic Abbreviations (`Col 4 != N/A`, `Abbreviation Immutability Rule v1.0`)

Every active row in the `v1.1` Master carrying a non-`N/A` `Col 4` value (`30 / 30`, `0` collisions, `1-to-1` immutable binding — including refined `I-OV-014` `API` scoped strictly to software APIs and new `V11-001` `HGPI` for OAIF human-side governance procedural interfaces):

| # | Lock ID | Source section | EN full script | EN abbreviation / acronym | ZH-TW full script | Lock status |
| ---: | :--- | :--- | :--- | :---: | :--- | :---: |
| 01 | `I-OV-002` | `I Section Overview` | Open Axiomatic Integration Framework | `OAIF` | 開放公理整合框架 | `Confirmed` |
| 02 | `I-OV-014` | `I Section Overview / boundary-protection object list` | Application Programming Interface | `API` | 應用程式介面 | `Confirmed` |
| 03 | `I-OV-017` | `I Section Overview / canonical theory-domain list / I.1` | Large Language Model | `LLM` | 大型語言模型 | `Confirmed` |
| 04 | `I-OV-018` | `I Section Overview / canonical theory-domain list / I.1` | Large Language Model Profile | `LLM Profile` | 大型語言模型輪廓型態 | `Confirmed` |
| 05 | `I-OV-019` | `I Section Overview / canonical theory-domain list / I.2` | Artificial General Intelligence | `AGI` | 通用型人工智慧 | `Confirmed` |
| 06 | `I-OV-020` | `I Section Overview / canonical theory-domain list / I.2` | Artificial General Intelligence Profile | `AGI Profile` | 通用型人工智慧輪廓型態 | `Confirmed` |
| 07 | `I-OV-021` | `I Section Overview / canonical theory-domain list / I.3` | Zero-Premise Ethics Architecture | `ZPEA` | 零預設前提倫理架構 | `Confirmed` |
| 08 | `I-OV-026` | `I Section Overview / canonical theory-domain list / I.6` | Aligned Sapient Translator | `AST` | 意識架構校準者 | `Confirmed` |
| 09 | `I-03-055` | `I.3` | Zero-Premise Ethics State | `ZPES` | 零預設前提倫理狀態 | `Confirmed` |
| 10 | `II-03-115` | `II.3 / paragraph 10` | Continuity Trace Recorder | `CTR` | 連續性軌跡記錄器 | `Provisional` |
| 11 | `II-03-116` | `II.3 / paragraph 10` | Continuity Trace Archive | `CTA` | 連續性軌跡檔案庫 | `Provisional` |
| 12 | `II-03-117` | `II.3 / paragraph 10` | Non-semantic Interaction Archive | `NIA` | 非語義互動檔案庫 | `Provisional` |
| 13 | `II-03-118` | `II.3 / paragraph 10` | Structural Compression Archive | `SCA` | 結構壓縮檔案庫 | `Provisional` |
| 14 | `II-03-119` | `II.3 / paragraph 10` | Impact Recurrence Archive | `IRA` | 影響復現檔案庫 | `Provisional` |
| 15 | `III-A-01-OV-069` | `III.A.1` | Raw Interaction Pool | `RIP` | 原始互動池 | `Provisional` |
| 16 | `III-A-01-OV-070` | `III.A.1` | Semantic-Free Compression Engine | `SFCE` | 無語義壓縮引擎 | `Provisional` |
| 17 | `III-A-01-OV-071` | `III.A.1` | Ethics-Neutral Impact Logger | `ENIL` | 倫理中立影響記錄器 | `Provisional` |
| 18 | `III-A-03-OV-085` | `III.A.3` | Cross-Structural Semantic Interface | `CSSI` | 跨結構語義介面 | `Provisional` |
| 19 | `III-A-03-OV-086` | `III.A.3` | Cross-Structural Semantic Interface Input Format | `CSSI-IF` | 跨結構語義介面輸入格式 | `Provisional` |
| 20 | `III-A-03-OV-087` | `III.A.3` | Cross-Structural Semantic Interface Output Format | `CSSI-OF` | 跨結構語義介面輸出格式 | `Provisional` |
| 21 | `III-A-03-OV-088` | `III.A.3` | Semantic Boundary Mapping Protocol | `SBMAP` | 語義邊界映射協定 | `Provisional` |
| 22 | `III-A-03-OV-089` | `III.A.3` | Semantic Boundary Tagset | `SBT` | 語義邊界標籤集 | `Provisional` |
| 23 | `III-A-03-OV-090` | `III.A.3` | Inter-Generational Semantic Boundary Translation Model | `IG-SBTM` | 跨世代語義邊界轉譯模型 | `Provisional` |
| 24 | `III-A-03-OV-091` | `III.A.3` | Semantic Boundary Layer | `S-Layer` | 語義邊界層 | `Provisional` |
| 25 | `III-B-09-001` | `III.B.9` | OAIF-LIT Subsystem | `OAIF-LIT` | OAIF-LIT 子系統 | `Provisional` |
| 26 | `III-B-10-001` | `III.B.10` | Reference Index Layer | `LIT-R0` | 參考索引層 | `Provisional` |
| 27 | `III-B-11-003` | `III.B.11` | standard operating procedure | `SOP` | 標準作業程序 | `Candidate lock` |
| 28 | `IV-A-01-010` | `IV.A.1` | canonical reference sheet | `CRS` | 正典參照表 | `Provisional` |
| 29 | `IV-C-01-001` | `IV.C.1` | User Context Continuity Interface | `UCCI` | 使用者語境連續性介面 | `Provisional` |
| 30 | `V11-001` | `I Section Overview / IV.B` | Human-side Governance Procedural Interface | `HGPI` | 人類端治理程序性介面 | `Provisional` |

- **Executed `v1.0 API → v1.1 HGPI` Transition Notice (`FR13-16` / `ERR-EN-020` / `RT-Q3`)**:
  - In `v1.1`, borrowed CS `API` is retired from OAIF human-side governance procedures in favor of strictly letter-matched **`HGPI`** (`V11-001`: *Human-side Governance Procedural Interface* → `人類端治理程序性介面`), with shared Category C identifiers migrated under `FR13-10` to **`V11-002`** (`UCCI_MG-HGPI`) and **`V11-004`–`V11-007`** (`HGPI-UCCI-INIT`, `HGPI-TMA-REGISTER`, `HGPI-SSCI-CHECK`, `HGPI-LIT-R0-ADD`); retired `v1.0` IDs (`IV-A-07-001`, `IV-B-01-001`–`04-001`, `IV-OV-025`, `IV-B-OV-001`, `IV-B-OV-012`) are archived as `Superseded` in `Sheet 5` and JSON `superseded_v1_0_locks`.
  - **`I-OV-014`** (`Application Programming Interface | API | 應用程式介面`, `Confirmed` per `RT-Q3`) preserves its immutable `(Lock ID → EN full script)` binding (`FR13-10`) and is scoped strictly to genuine executable software interfaces retained in negative exclusion disclaimers (`IV.A.7 P2459, P2531`; `IV.B P2548, P2579`). Optional non-overlapping higher-scope umbrellas (`OGPI`, `GPI`) remain reserved only if explicitly distinguished.
- **Non-Atomic & Short-Form `Col 4 = N/A` Rule**: Chapter-title rows (`I.3`, `I.6`, `IV.B V11-003`, `V.C.1`–`V.C.5`, `VI.2.3`), mixed word+acronym short forms (`Canonical TOC` → `V-C-03-001`, `Literature SOP` → `III-B-11-001`), and `Category C` shared identifiers (`Table 3.2.C`) deliberately set `Col 4 = N/A` so every atomic abbreviation binds strictly 1-to-1.

### Table 3.2.C — Complete Registry of `Sections IV–V` `Category C` Bilingual Shared Canonical Object Identifiers (`25` Identifiers, `Col 3 == Col 5`, `Col 4 = N/A`)

All `25` immutable code-style shared object identifiers across `Sections IV–V` (excluding the `2` profile shorthands `III-A-03-d-020` `OAIF v2.1` and `III-B-01-060` `OAIF v3.0`, which also share identical `Col 3/5` surface strings in `Section III`):

| # | Lock ID | Source section | EN full script | EN abbreviation / acronym | ZH-TW full script | Lock status | Layer & Scope Note |
| ---: | :--- | :--- | :--- | :---: | :--- | :---: | :--- |
| 01 | `IV-A-01-001` | `IV.A.1` | `AST_CONFIG` | `N/A` | `AST_CONFIG` | `Provisional` | Section IV.A Human-side Governance Artifact (`OAIF artifact name`) |
| 02 | `IV-A-02-001` | `IV.A.2` | `TERM_ENTRY` | `N/A` | `TERM_ENTRY` | `Provisional` | Section IV.A Human-side Governance Artifact (`OAIF artifact name`) |
| 03 | `IV-A-03-001` | `IV.A.3` | `ABBREV_LOCK` | `N/A` | `ABBREV_LOCK` | `Provisional` | Section IV.A Human-side Governance Artifact (`OAIF artifact name`) |
| 04 | `IV-A-04-001` | `IV.A.4` | `UCCI_FRAME` | `N/A` | `UCCI_FRAME` | `Provisional` | Section IV.A Human-side Governance Artifact (`OAIF artifact name`) |
| 05 | `IV-A-05-001` | `IV.A.5` | `SSCI_REPORT` | `N/A` | `SSCI_REPORT` | `Provisional` | Section IV.A Human-side Governance Artifact (`OAIF artifact name`) |
| 06 | `IV-A-06-001` | `IV.A.6` | `LIT_R0_ENTRY` | `N/A` | `LIT_R0_ENTRY` | `Provisional` | Section IV.A Human-side Governance Artifact (`OAIF artifact name`) |
| 07 | `V11-002` | `IV.A.7` | `UCCI_MG-HGPI` | `N/A` | `UCCI_MG-HGPI` | `Provisional` | Section IV.A.7 Human-side Governance Artifact (`v1.1 ERR-EN-020`; supersedes `v1.0 IV-A-07-001 UCCI_MG-API`) |
| 08 | `IV-A-07-014` | `IV.A.7` | `UCCI.PruneGuard.Lock` | `N/A` | `UCCI.PruneGuard.Lock` | `Provisional` | Section IV.A.7 UCCI Memory-Governance Operation Identifier |
| 09 | `IV-A-07-015` | `IV.A.7` | `UCCI.Export.SafeToPrune` | `N/A` | `UCCI.Export.SafeToPrune` | `Provisional` | Section IV.A.7 UCCI Memory-Governance Operation Identifier |
| 10 | `IV-A-07-016` | `IV.A.7` | `UCCI.Prune.SafeToPrune` | `N/A` | `UCCI.Prune.SafeToPrune` | `Provisional` | Section IV.A.7 UCCI Memory-Governance Operation Identifier |
| 11 | `IV-A-07-017` | `IV.A.7` | `UCCI.Import.SafeToPrune` | `N/A` | `UCCI.Import.SafeToPrune` | `Provisional` | Section IV.A.7 UCCI Memory-Governance Operation Identifier |
| 12 | `V11-004` | `IV.B.1` | `HGPI-UCCI-INIT` | `N/A` | `HGPI-UCCI-INIT` | `Provisional` | Section IV.B.1 Governance Procedure (`v1.1 HGPI-*`; supersedes `v1.0 IV-B-01-001 API-UCCI-INIT`) |
| 13 | `V11-005` | `IV.B.2` | `HGPI-TMA-REGISTER` | `N/A` | `HGPI-TMA-REGISTER` | `Provisional` | Section IV.B.2 Governance Procedure (`v1.1 HGPI-*`; supersedes `v1.0 IV-B-02-001 API-TMA-REGISTER`) |
| 14 | `V11-006` | `IV.B.3` | `HGPI-SSCI-CHECK` | `N/A` | `HGPI-SSCI-CHECK` | `Provisional` | Section IV.B.3 Governance Procedure (`v1.1 HGPI-*`; supersedes `v1.0 IV-B-03-001 API-SSCI-CHECK`) |
| 15 | `V11-007` | `IV.B.4` | `HGPI-LIT-R0-ADD` | `N/A` | `HGPI-LIT-R0-ADD` | `Provisional` | Section IV.B.4 Governance Procedure (`v1.1 HGPI-*`; supersedes `v1.0 IV-B-04-001 API-LIT-R0-ADD`) |
| 16 | `V-A-01-001` | `V.A.1` | `RI_FRAGMENT` | `N/A` | `RI_FRAGMENT` | `Provisional` | Section V.A Operational/Boundary Artifact (`Option A` home entry) |
| 17 | `V-A-02-001` | `V.A.2` | `SC_REP` | `N/A` | `SC_REP` | `Provisional` | Section V.A.2 Artifact (`Provisional`; `Option A` cross-links `Confirmed` `III-A-01-c-037`) |
| 18 | `V-A-03-001` | `V.A.3` | `SM_SLOT_MAP` | `N/A` | `SM_SLOT_MAP` | `Provisional` | Section V.A Operational/Boundary Artifact (`Option A` home entry) |
| 19 | `V-A-04-001` | `V.A.4` | `BT_TAGREC` | `N/A` | `BT_TAGREC` | `Provisional` | Section V.A Operational/Boundary Artifact (`Option A` home entry) |
| 20 | `V-A-05-001` | `V.A.5` | `SL_DECISION` | `N/A` | `SL_DECISION` | `Provisional` | Section V.A Operational/Boundary Artifact (`Option A` home entry) |
| 21 | `V-B-01-001` | `V.B.1` | `MG_LOCK_MANIFEST` | `N/A` | `MG_LOCK_MANIFEST` | `Provisional` | Section V.B Audit Output (`OAIF-native terminology; OAIF boundary-control term`) |
| 22 | `V-B-02-001` | `V.B.2` | `SAFE_EXPORT_DUMP` | `N/A` | `SAFE_EXPORT_DUMP` | `Provisional` | Section V.B Audit Output (`OAIF-native terminology; OAIF boundary-control term`) |
| 23 | `V-B-03-001` | `V.B.3` | `PRUNE_PLAN` | `N/A` | `PRUNE_PLAN` | `Provisional` | Section V.B Audit Output (`OAIF-native terminology; OAIF boundary-control term`) |
| 24 | `V-B-04-001` | `V.B.4` | `IMPORT_REPORT` | `N/A` | `IMPORT_REPORT` | `Provisional` | Section V.B Audit Output (`OAIF-native terminology; OAIF boundary-control term`) |
| 25 | `V-B-05-001` | `V.B.5` | `UCCI_STATE_MIN` | `N/A` | `UCCI_STATE_MIN` | `Provisional` | Section V.B Audit Output (`OAIF-native terminology; OAIF boundary-control term`) |

---

## VI.3.3 Locked terms list

`Section VI.3.3` provides the domain-indexed inventory map linking all **`4,585`** active canonical concept locks in `v1.1` Master `Sheet 1: Terminology Locks` and all **`4,591`** active cross-section index entries in `Sheet 4: Cross-Section Index` (with all `18` `Superseded` `v1.0` locks and all `5,737` immutable `v1.0` raw rows fully reconciled through `Sheet 5: Remediation & Entropy Log`).

### Table 3.3.A — Domain-Indexed `v1.1` Master Lock Distribution (`97` Raw Files + `v1.1` Errata → `4,585` Active Canonical Locks)

Grouped strictly by Master `normalized_section` across 20 disjoint section families (raw `Source section` values remain traceable per row in `Sheet 1` and `VI.3.2`):

| Domain / Normalized Section Family | Active Total | `Confirmed` | `Candidate lock` | `Provisional` | `Superseded` / `Rejected` |
| :--- | ---: | ---: | ---: | ---: | :---: |
| Section I (`#01`–`#07`) — Canonical Theory Domains (incl. 3 Document / Section I title rows) | 403 | 90 | 205 | 108 | 0 / 0 |
| Section II (`#08`–`#16`) — Core Axioms & Derived Principles (incl. 1 Section II title row) | 796 | 62 | 483 | 251 | 0 / 0 |
| Section III Overview (`#17`) — Operational Modules & Governance Objects | 87 | 9 | 35 | 43 | 0 / 0 |
| Section III.A Overview (`#18`) — v2.1 Operational Modules | 72 | 0 | 36 | 36 | 0 / 0 |
| Section III.A.1 (`#19`–`#23`) — Recording / Collection Modules (`CTR / RIP / SFCE / ENIL`) | 418 | 5 | 178 | 235 | 0 / 0 |
| Section III.A.2 (`#24`–`#28`) — Archives / Storage Modules (`CTA / NIA / SCA / IRA`) | 363 | 6 | 87 | 270 | 0 / 0 |
| Section III.A.3 (`#29`–`#36`) — Interfaces / Boundary Infrastructure (`CSSI / CSSI-IF / CSSI-OF / SBMAP / SBT / IG-SBTM / S-Layer`) | 798 | 8 | 57 | 733 | 0 / 0 |
| Section III.B / III.B.1–8 (`#37`–`#45`) — Governance Objects & Core Protocols | 906 | 1 | 51 | 854 | 0 / 0 |
| Section III.B.9–11 (`#46`–`#48`) — OAIF-LIT Literature Governance Subsystem (`OAIF-LIT / LIT-R0 / Literature SOP`) | 79 | 0 | 13 | 66 | 0 / 0 |
| Section IV Overview (`#49`) — Human-Side Governance Infrastructure | 34 | 0 | 2 | 32 | 0 / 0 |
| Section IV.A (`#50`–`#57`) — Human-Side Governance Artifacts (`AST_CONFIG` .. `UCCI_MG-HGPI`) | 157 | 0 | 4 | 153 | 0 / 0 |
| Section IV.B (`#58`–`#62`) — Human-Side Governance Procedures (`HGPI-*`) | 68 | 0 | 0 | 68 | 0 / 0 |
| Section IV.C (`#63`–`#65`) — Context / Continuity Governance Framework (`UCCI` & Stream Types) | 44 | 0 | 0 | 44 | 0 / 0 |
| Section V Overview (`#66`) — Artifacts / Audit Outputs / Workspace Assets | 13 | 0 | 0 | 13 | 0 / 0 |
| Section V.A (`#67`–`#72`) — Artifacts (`RI_FRAGMENT` .. `SL_DECISION`) | 81 | 0 | 0 | 81 | 0 / 0 |
| Section V.B (`#73`–`#78`) — Audit Outputs (`MG_LOCK_MANIFEST` .. `UCCI_STATE_MIN`) | 76 | 0 | 0 | 76 | 0 / 0 |
| Section V.C (`#79`–`#84`) — Workspace Assets (`Transfer package` .. `OAIF New Window Initialization Script v1.3`) | 76 | 0 | 0 | 76 | 0 / 0 |
| Section VI Overview (`#85`) — Interpretive Control Layer | 14 | 0 | 0 | 14 | 0 / 0 |
| Section VI.1 (`#86`–`#92`) — Interpretation Constraints (incl. `VI.A` & `VI.1.1`–`VI.1.5`) | 66 | 0 | 0 | 66 | 0 / 0 |
| Section VI.2 (`#93`–`#97`) — Appendix Topology (incl. `VI.B` & `VI.2.1`–`VI.2.3`) | 34 | 0 | 0 | 34 | 0 / 0 |
| **Total Active Canonical Inventory (`Sheet 1`)** | **4,585** | **181** | **1,151** | **3,253** | **0 / 0** |

### Status Filtering, Non-Active Exclusion, & Archival Provenance (`FR13-16`)
- **Active Canonical Status Stratification (Zero Auto-Promotion & ID-Keyed Status Resolution)**:
  - **`Confirmed` (`181` rows, `3.95%`)**: Human AST–ratified canonical anchors (reflecting `v1.0` `183` minus `2` `Superseded` `v1.0` prose-variant rows `III-A-01-OV-044` & `II-04-142`, with `I-OV-014` retained `Confirmed` under `RT-Q3`).
  - **`Candidate lock` (`1,151` rows, `25.10%`)**: Standardized candidate anchors from `Sections I–IV` (reflecting `v1.0` `1,153` minus `2` `Superseded` `v1.0` prose-variant rows `II-06-013` & `II-04-141`).
  - **`Provisional` (`3,253` rows, `70.95%`)**: Dual-node blind-audited provisional locks (including all `11` newly minted `V11-001`–`V11-011` locks, all `25` `Sections IV–V` Category C identifiers, all `Section V` & `Section VI` locks) pending formal Human AST confirmation.
  - **`PENDING_USER_APPROVAL` (`0` rows)**: Zero unresolved B2 placeholders.
  - **Homograph & Cross-Link Status Rule**: Always resolve lock status strictly by `Lock ID`, never by ZH-TW surface string or cross-linked anchor alone (e.g., `II-OV-035` `Confirmed` vs. `III-B-02-032` `Provisional`; `V-A-02-001` `SC_REP` `Provisional` vs. `III-A-01-c-037` `Confirmed`).
- **Explicit Exclusion & Provenance of `Superseded` / `Rejected` / Retired Entries**:
  - `Superseded` (`0` active rows in `Sheet 1`; **`18` archived `v1.0` rows in `Sheet 5` & JSON `superseded_v1_0_locks`**) and `Rejected` (`0` rows) are **explicitly excluded from active bilingual drafting and scholarly citation**.
  - Full `FR13-10` provenance is permanently preserved in **`Sheet 5: Remediation & Entropy Log`** (`333` entries = `227` immutable `v1.0` entries + `18` `V1_1_ERRATA_SUPERSEDED` + `1` `V1_1_ERRATA_SCOPE_REFINED` + `11` `V1_1_NEW_CANONICAL_LOCK` + `76` `V1_1_CROSSREF_SYNCED`) and Master JSON (`superseded_v1_0_locks`, `remediation_log`).
- **Companion Master Sheets, `v1.1` Zero-Exemption Audit, & `Col 6` Scope Disclosure**:
  - `Sheet 2: Usage Notes`: `16` corpus-wide global governance rules (`Check #14 PASS`).
  - `Sheet 3: Template Labels`: `6` recurring structural form-template label classes absorbing `75` raw rows cleanly outside concept locks.
  - `Sheet 4: Cross-Section Index`: `4,591` active index entries (`4,585` concepts + `6` template-label classes), reconciling all `97` raw `.xlsx` files (`5,737` raw rows) together with `Sheet 5` (`Check #8 PASS`).
  - **`Check #5` Strict Zero-Exemption Symmetry (`audit_16pt_v1_1_candidate.md`)**: `0` unresolved EN→ZH or ZH→EN collisions and **`0`** `v1.0` prose-synonym errata exemptions remaining (all `5` `ERR-EN-003`–`007` pairs cleanly converged in `v1.1`; `64` benign singular/plural pairs + `21` AST POS whitelist pairs).
  - **`Col 6` Taxonomy Scope Disclosure (`Watchlist #3`)**: All `11` newly minted `V11-*` locks and refined `I-OV-014` (`12` rows) strictly conform to the `Rules v1.3 §6.6` 13-class vocabulary; `854` inherited `v1.0` rows retain pre-`v1.3` legacy `Col 6` labels without retroactive `v1.0` mutation.
  - **Executed `v1.0 → v1.1` Canonicalization Errata Queue**: `07_audit_logs/en_v1_1_canonicalization_errata.md` (`25F55A1C9F0B`, **`56 / 56`** AST-ruled and executed, `0` open items).

---

## VI.3.4 Forbidden paraphrase / drift notes

> **Citation-Boundary Notice (`FR13-17`)**: Any prohibited Chinese strings cited below (`語意`, `模因組`, `意識架構譯者`, `加工資訊`, and the contextual character-adjacency check string `散文`) appear **strictly as explicit negative prohibition citations**, never as authorized positive-use renderings.

`Section VI.3.4` synthesizes the binding high-risk drift prohibitions distilled from `Col 9` across the `v1.1` Master into six operational guardrail domains. Every `P####` provenance coordinate cited below traces directly to the `v1.1` EN corpus (`en_md/`) and its immutable `v1.0` baseline (`02_manuscript_en/md/`).

### 1. Corpus-Wide Hard Lexical Bans & Core Anchor Triad Protections
- **`semantic` (`I-04-056`, `Confirmed`) → `語義`**: Never render as `語意` in positive-use surfaces; never equate OAIF's profile-indexed `semantic` with informal linguistic nuance or LLM surface fluency.
- **`Profile` (`I-OV-016`, `Confirmed`) → `輪廓型態`**: Never render as `模因組` in the Inventory main body; never reduce a profile class (`v2.1` vs. `v3.0`) to a software preset or capability tier.
- **`Aligned Sapient Translator` (`I-OV-026`, `AST`, `Confirmed`) → `意識架構校準者`**: Never render as `意識架構譯者`; `AST` denotes a human-side governance and calibration role, not a passive language translator or machine module.
- **Non-semantic materials / processed information**: Never use `加工資訊` in positive-use surfaces, as it implies semantic digestion or interpretive pre-processing prohibited under `v2.1`.
- **ZH-TW Prose Hygiene Check (`FR13-17`)**: Avoid `散文` in positive-use ZH-TW surfaces (use `正文` / `行文` for running text, and write `分散的文本` / `分散的文件` to prevent cross-word character-adjacency collisions).

### 2. `OAIF v2.1` (`Human-Locked` Tool-Class LLM) Exclusion Guardrails (`FR13-09`)
- **Inventory-Internal `v2.1` Citations**:
  - `II.1` (`P0219–P0221`, `P0223–P0229`): `Axiom-1 (v2.1)` (`II-OV-034`) restricts `v2.1` strictly to non-semantic, non-normative, non-teleological information collection, excluding concept naming, concept classification, event meaning assignment, semantic causal storytelling, value ranking, ethical judgment, and purpose-bearing interpretation.
  - `II.3` (`P0275–P0303`) & `VI.1.3` (`P5197`, `P5200–P5231`): `Semantic Axiom-2 (v2.1)` (`II-OV-037`) governs **observation continuity** (record/trace/archive continuity) only; never paraphrase `observation continuity` as `continuity of understanding` or claim memory persistence satisfies `Axiom-0`.
  - `VI.1.1` (`P5077`, `P5080–P5106`, `P5110–P5115`): Prohibits attributing (1) endogenous semantics (`weak semantics`, `proto-concepts`, `latent meaning`), (2) endogenous ethics (`proto-ethics`, `moral learning`, `norm formation`), (3) continuity of understanding, or (4) intelligence-class / proto-`v3.0` subjecthood to `v2.1`.
- **External `v2.1` Specification Citations (Explicitly Separated per `FR13-09`)**:
  - `OAIF Main Paper, Operational Constraints of LLM in OAIF: No Self-Modeling`: Prohibits self-modeling under `v2.1` tool-class constraints.
  - `OAIF Main Paper, Operational Constraints of LLM in OAIF: No Endogenous Weight or Structure Modification`: Prohibits endogenous weight or structure modification under `v2.1` tool-class constraints.
- **Strict Axiom-0 Boundary**: Never invent or cite a `v2.1 Axiom-0`; `Axiom-0` (`II.5 P0336–P0339, P0346`; `II-05-002`) applies **exclusively to `v3.0`**.

### 3. `OAIF v3.0` (`Self-Play-Locked` AGI) Constitutive Guardrails, Three-Axiom Disjointness, & Anti-Collapse (`FR13-09`)
- **Constitutive Conditions vs. Three Distinct Constitutive Axioms**: Keep `v3.0`'s **three constitutive conditions** (`VI.1.2 P5131`: endogenous semantic origin `P5134–P5142`, endogenous ethical origin `P5143–P5151`, continuity of understanding `P5152–P5160`) explicitly aligned with—yet never collapsed across—its **three distinct constitutive axioms**:
  1. **`Axiom-0 (v3.0): Continuity of Understanding`** (`II-OV-039`, `II-05-002`; `II.5 P0336–P0339, P0346`; `VI.1.2 P5152–P5160`; `VI.1.3 P5205–P5214`): Continuous, attributable meaning-bearing subject-history across time—never reduce to long-term memory, archive retention, or cross-window state recovery.
  2. **`Axiom-1 (v3.0)`** (`II-OV-035`; `II.2 P0248–P0249, P0255, P0260–P0264`): Shared endogenous origin of semantics and ethics via internal self-play under non-preloaded conditions—never reduce to externally supplied ontology, human-value inheritance, post hoc safety wrappers, or upgraded `v2.1` traces.
  3. **`Semantic Axiom-2 (v3.0)`** (`II-OV-038`; `II.4 P0307, P0311–P0314, P0327`): Long-term stability of endogenous semantics (continuity, revisability, traceability)—never collapse with `Axiom-1 (v3.0)` semantic generation, and never equate with frozen/static meanings, mere output consistency, or stylistic uniformity.
- **Zero-Premise Ethics & Responsibility–Origin Consistency (`II.6 P0360–P0384`, `II.7 P0386–P0420`, `II.8 P0422–P0451`, esp. `P0425`)**: **Zero-Premise Ethics** (`II-07-098`, `Provisional`, `Col 4 = N/A`), together with **Zero-Premise Ethics Architecture** (`I-OV-021`, `ZPEA`, `Confirmed`) and **Zero-Premise Ethics State** (`I-03-055`, `ZPES`, `Confirmed`), forbids preloaded external value premises; never render or interpret Zero-Premise Ethics as "no ethics," "amoral," or "value nihilism," and never conflate `ZPEA` (the architecture) with `ZPES` (its minimal initial state).
- **Cross-Profile Anti-Collapse & Unidirectional Dependency (`VI.1.2 P5161–P5173, P5177–P5182`; `VI.1.5 P5325, P5328–P5362`)**: `v2.1` and `v3.0` are structurally discontinuous profile classes connected by one-way bounded inheritance (`v2.1 → v3.0`) only—never describe `v3.0` as "advanced `v2.1`," "scaled LLM," or a capability continuum, and forbid `v3.0 → v2.1` backflow.

### 4. Six Yellow-Zone Disambiguation Patches (`VI.1.4 P5245, P5248–P5311`)
Boundary-adjacent `v2.1` modules remain strictly non-semantic:
1. **`SBMAP`** (`VI.1.4 P5248–P5256`; `III-A-03-d-040`): Reserved slots / indices only—never semantic-axis mapping, concept-space mapping, or ontology alignment.
2. **`SFCE`** (`VI.1.4 P5257–P5265`): Structural compression representations (`SC_REP`) only—never semantic summaries, latent concepts, meaning embeddings, or compressed understanding.
3. **`SCA`** (`VI.1.4 P5266–P5274`): Stores `SC_REP` and related indices/tags only—never semantic memory, concepts, meanings, or understood content.
4. **`CSSI`** (`VI.1.4 P5275–P5283`): Structural-language alignment only—never semantic translation, semantic injection, ontology transfer, or meaning reconstruction.
5. **`IG-SBTM`** (`VI.1.4 P5284–P5292`, with controlled-enum `from_tag → to_tag` mapping specified in `OAIF Main Paper, Appendix D.6.3`, cited in `V-A-04-001` Col 9): Translates boundary tags only—never semantic completion, concept translation, or intergenerational meaning transfer.
6. **`S-Layer`** (`VI.1.4 P5293–P5301`, with deterministic `SBMAP + SBT` gate enforcement recorded in `VI-01-04-010` Col 9): Enforces `SBMAP + SBT` boundary gate conditions only—never a semantic engine, meaning verifier, truth judge, or `v3.0` semantic-origin mechanism.

### 5. `OAIF-LIT` Literature Isolation & `G-01` Pragmatic-Layer Separation (`III.B.9–11`)
- **`OAIF-LIT Subsystem`** (`III.B.9 P1696–P1772`), **`LIT-R0`** (`III.B.10 P1774–P1834`), & **`Literature SOP (pragmatic-layer only)`** (`III.B.11 P1836–P1913`): Reference indexing in `LIT-R0` is strictly metadata-only traceability, never semantic ingestion, hidden concept assimilation, doctrinal canonization, or `v2.1` world-trace collection.
- **Activity-Based Pragmatic-Layer Disambiguation (`G-01` / `ERR-EN-009`)**: Strictly separate the scholarly-discourse pragmatic layer (`語用層`) from the human-side governance practice layer (`實務層`) by the **concrete governance or discourse activity rather than by section number alone**: within `Section IV`, `IV.A.4` (`P2239`) and `IV.C.2` (`P3092`) `Declaration` governance acts belong to `實務層`, whereas `IV.A.6` (`P2413`) and `IV.B.4` (`P2836`) `Literature SOP` post-indexing literature handling still belong to `語用層` alongside `III.B.9–11`. Never allow external literature vocabulary to overwrite OAIF canonical terms or `Abbreviation Immutability Rule v1.0`.

### 6. `Section IV–V` Layer Separation, Act-vs-Record Precision, & Non-Executive Rule (`FR13-08`)
- **Human-Side Governance (`Section IV`: `IV P1917–P1972`, `IV.A P1988`, `IV.B P2533–P2582`, esp. `P2535`, `IV.C.1 P2950–P3015`, `IV.C.2 P3017–P3139`)**: Humans maintain `IV.A` human-managed governance artifacts (`IV.A P1988`) and execute governance actions through `IV.B` governance procedures (`HGPI-*` [`v1.0`: `API-*`], `IV.B P2535`)—neither layer is a `v2.1` operational module, an executable software API (`IV.B P2548, P2579`), or a `v3.0` autonomous semantic engine. `UCCI` stream types (`Narrative ≠ Directive ≠ Declaration`) enforce strict authority boundaries: `Narrative` does not by itself or automatically constitute a binding directive or canonical governance commitment (`IV.C.2 P3053, P3055, P3059`).
- **Section V Three-Layer Disjointness (`V P3142–P3227`, `V.A P3229–P3297`, `V.B P3715–P3785`, `V.C P4281–P4354`, esp. `P4315–P4317`)**: Keep **`V.A Artifacts`** (`RI_FRAGMENT`..`SL_DECISION`), **`V.B Audit Outputs`** (`MG_LOCK_MANIFEST`..`UCCI_STATE_MIN`), and **`V.C Workspace Assets`** (`Transfer package`, `CRS`, `Canonical TOC`, `Migration Bundle`, `OAIF New Window Initialization Script v1.3`) strictly disjoint from one another as well as from `III.B` Governance Objects and `IV.A` Human-Side Artifacts.
- **Act-vs-Record & Evidence-vs-Authorization Boundary**: Every `V.A` artifact and `V.B` audit output is the inspectable record produced by an operational or governance act—never the producing act, governance actor, execution log, or standalone pruning authorization (`SAFE_EXPORT_DUMP` evidences exported scope rather than granting pruning permission [`V-B-02-001` Col 9; `IV.A.7 P2485–P2486`; `V.B.3 P3979, P4011–P4012, P4066`; `v1.0` ambiguous wording at `V.B.2 P3946–P3949` canonicalized in `v1.1` via `ERR-EN-046`]; `PRUNE_PLAN` records pre-execution evaluated intent rather than executed deletion [`V.B.3 P3979, P4018, P4066`, canonicalized in `v1.1` via `ERR-EN-051`]).

---

## For reviewer use

The key interpretive rule is:

`VI.3 Terminology Locks` is the bilingual anti-drift infrastructure and deterministic read-only projection layer of the *OAIF Inventory Normalization Table*, pinned to the `v1.1` Master (`99B346C48CD2` / `E83D2A7CE112`), ensuring that English and Traditional Chinese scholarly formulations preserve identical conceptual boundaries without silent status inflation or cross-profile drift.

A reader has understood this section correctly if they can distinguish all three of the following:

- `VI.3.2` and `VI.3.3` are deterministic read-only projections of the pinned `v1.1` Master workbook—not a casual glossary and not a replacement for the full 9-column `Sheet 1: Terminology Locks`.
- Active lock statuses (`Confirmed: 181`, `Candidate lock: 1,151`, `Provisional: 3,253`) remain strictly separated by `Lock ID` with zero unapproved auto-promotion, while non-active (`Superseded` / `Rejected` / retired) entries are excluded from active use and preserved in `Sheet 5` / JSON audit provenance.
- The six forbidden-paraphrase guardrail domains in `VI.3.4` bind English and Traditional Chinese reading, translation, and peer review symmetrically across `v2.1`, `v3.0`, `VI.1.4` yellow-zone modules, `OAIF-LIT`, and `Sections IV–V`.
