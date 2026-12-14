---
section_key: "VI.3"
outline_order: 98
major_section: "Section VI"
release_version: "v1.1"
en_heading: "VI.3 Terminology Locks"
zhtw_heading: "VI.3 術語鎖"
authorship_origin: "由凍結 v1.0 Section VI.3（BD5C36C5B6AD）晉升，並依 Rules v1.3 FINAL §11–§12 直接自候選 v1.1 Master 確定性重建"
v1_0_frozen_source: "07_audit_logs/vi3_frozen/98_VI_3_Terminology_Locks_ZHTW_v1_0_FROZEN_20261213.md"
v1_0_frozen_sha12: "BD5C36C5B6AD"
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
# VI.3 術語鎖

（繁體中文版）

**正規化物件類型**：雙語術語鎖控制規範與唯讀 Master 派生投影層
**層級位置**：第六節 — **Interpretation Constraints / Appendix Topology / Terminology Locks（暫譯：詮釋約束／附錄拓撲／術語鎖）** → VI.3 術語鎖
**在 OAIF 中的主要機能**：法典化雙語（`EN ↔ ZH-TW`）鎖定政策、提供錨定於已收斂 `v1.1` Master 快照之確定性唯讀核心三元組（`EN full script → EN abbreviation / acronym → ZH-TW full script`）與分域索引投影，並彙整規範學術閱讀、翻譯與跨節點審查的高風險 `Col 9` 禁用改寫護欄
**不得混淆為**：隨意擴張的雙語詞彙表、完整 9 欄 Master 工作簿（`Sheet 1: Terminology Locks`）之替代品、重新推導第一至第五節的第二理論核心，或將 `Provisional`／`Candidate lock` 詞條未經核准即自動升格為 `Confirmed` 之機制

---

## 錨定之 `v1.1` Master 快照與非循環建鎖聲明

依據 `VI 節總覽`（`P4904–P4907`）與 `OAIF Terminology Lock Construction Rules v1.3 FINAL §11–§12`（`FR13-12`、`FR13-13`、`FR13-15`、`FR13-16`），本 `v1.1` 版 `VI.3 術語鎖` 承接凍結 `v1.0` `Section VI.3`（`BD5C36C5B6AD`），直接自 **`v1.1` Master**（自 `97 / 97` 收斂之 `v1.0` 語料加上全部 `56` 項 Human AST 核定之 `ERR-EN` 正典化修訂依 `FR13-10` 確定性生成，共 `4,585` 筆現行正典概念鎖）重建全部投影表，並通過嚴格零豁免之 `HGPI-SSCI-CHECK`（`16/16 PASS，0 WARN，0 FAIL`）。

- **錨定 `v1.1` Master 工作簿（`.xlsx`）**：`locks_master/oaif_inventory_v1_1_master_locks.xlsx`（`SHA-256 = 99B346C48CD2`，完整 `99B346C48CD23099EE6952A6A9383C169B86B07B277C7A986E29761D0998F4F8`）
- **錨定 `v1.1` Master JSON（`.json`）**：`locks_master/oaif_inventory_v1_1_master_locks.json`（`SHA-256 = E83D2A7CE112`，完整 `E83D2A7CE1127082D4D7CE70DC2A5E4519233E0FCA06229A0CBD75554741C8FC`）
- **不可變 `v1.0` 來源快照**：`05_locks_master/OAIF_Inventory_Normalization_Table_v1.0_Master_Terminology_Locks_v2.0_Antigravity_20261213.{xlsx,json}`（`06EF06D25936` / `8499D6B51634`；`04_locks_raw/` `97` 檔、`5,737` 原始列全程零變動）
- **確定性 `v1.1` 16 點稽核簽章**：`audit_reports/audit_16pt_v1_1_candidate.md` — **`PASS（16/16，0 WARN，0 FAIL）`**（`MASTER_CONSOLIDATED` 模式、`97 / 97` 原始 `.xlsx` 檔完整追溯、**`4,585`** 筆現行正典概念鎖、**`18`** 筆 `Superseded` `v1.0` 舊鎖歸檔於 `Sheet 5`、**`30`** 筆唯一綁定原子縮寫、**`25`** 筆 `第四至五節` Category C 同族識別碼、**`0`** 筆 `PENDING_USER_APPROVAL`、**`0`** 筆 Check #5 修辭同義豁免殘留）
- **適用規約與勘誤佇列**：`01_protocols/OAIF_Terminology_Lock_Construction_Rules_v1_3_20261211.md`（`A5F8A8ACE175`）、`.agents/rules/oaif_terminology_lock_protocol_v2_0.md`（`B71190D63B66`）、`.agents/rules/oaif_surface_lexical_stratification_protocol_v1_0.md`（`FBB04D98398F`）與 `07_audit_logs/en_v1_1_canonicalization_errata.md`（`25F55A1C9F0B`，`56 / 56` 全數裁決、`0` 項待決）
- **非循環建鎖聲明（`Rules v1.3 §1.4` 與 `§11.1`）**：`No new terminology-lock candidates in this section.`（本節無新增術語鎖候選詞條）。本節所有投影表一律嚴格依 `Lock ID` 單向綁定於已錨定之 `v1.1` Master JSON（`E83D2A7CE112`）。

---

## VI.3.1 雙語鎖定政策

`VI.3.1` 依據 `Rules v1.3 FINAL` 法典化《開放公理整合框架：正規化概念庫存清單》與《OAIF 主論文》雙向 `EN ↔ ZH-TW` 術語鎖定之約束性操作政策。

### 1. 固定 9 欄結構、核心三元組與 5 表整合主表架構（`Master 方案 I`）
- **固定 9 欄單詞條結構（`Sheet 1: Terminology Locks`）**：任何完整術語鎖表（Markdown、CSV、JSON 或 `.xlsx`）皆須嚴格維持固定欄序：`(1) Lock ID`、`(2) Source section`、`(3) EN full script`、`(4) EN abbreviation / acronym`、`(5) ZH-TW full script`、`(6) Term class`、`(7) Lock status`、`(8) Note / rationale`、`(9) Forbidden paraphrase / drift note`。
- **核心翻譯三元組不變量（Cols 3–5）**：`EN full script → EN abbreviation / acronym → ZH-TW full script` 於任何完整鎖表中絕不得重排、拆開或合併。`VI.3.2` 之精簡對照表皆屬附帶 `Lock ID` 追溯連結的**唯讀派生投影**（`FR13-16`）。
- **2 欄 `Usage Notes` 分離原則（`FR13-19`）**：單節工作簿之 `Sheet 2: Usage Notes`（`Topic | Note`）僅承載全域規則與兩項明文白名單工作簿級追溯專題（`Master Anchor Reuse & Non-Duplication` 與 `Retired Draft ID Traceability`），嚴禁混入個別詞條釋義或防漂移規則。合併至 Master 時，單節追溯事件分流至 `Sheet 4`／`Sheet 5`／JSON **provenance（暫譯：來源沿革）**紀錄，Master `Sheet 2` 僅保留跨全語料之全域規則（共 `16` 條）。
- **整合 5 表主表架構（`Master 方案 I`）**：由唯增不可變之 `04_locks_raw/`（`97` 檔、`5,737` 原始列）以不寫死檔數之確定性腳本依 `FR13-10` 演化並重建為 `v1.1` Master（`locks_master/`）：`Sheet 1: Terminology Locks`（`v1.1` 現行 `4,585` 筆正典概念鎖，由 `v1.0` `4,592` 鎖 − `18` 筆 `Superseded` ＋ `11` 筆 `V11-*` 新鎖構成）、`Sheet 2: Usage Notes`（`16` 條）、`Sheet 3: Template Labels`（`6` 類表單模板標籤，吸收 `75` 原始列）、`Sheet 4: Cross-Section Index`（`4,591` 筆跨節索引條目，涵蓋 `4,585` 個現行正典概念與 `6` 類模板標籤）與 `Sheet 5: Remediation & Entropy Log`（`333` 筆不可變稽核紀錄，完整保留 `227` 筆 `v1.0` 紀錄加上 `18` 筆 `V1_1_ERRATA_SUPERSEDED`、`1` 筆 `V1_1_ERRATA_SCOPE_REFINED`、`11` 筆 `V1_1_NEW_CANONICAL_LOCK` 與 `76` 筆 `V1_1_CROSSREF_SYNCED`，與 `5,737` 原始列完全閉合）。

### 2. 四路分類優先序（`Category A → Category C → Category B1 → Category B2`）
所有候選術語嚴格依下列優先序分類：
1. **`Category A`（既定專有名詞，`Established terminology`）**：直接對應經核實之繁體中文譯名；凡承擔 OAIF 邊界機能者，仍須於 `Col 9` 明載防 **drift（暫譯：漂移）**註記。
2. **`Category C`（同族雙語共享正典物件識別碼，`第四至五節`）**：經授權之程式碼風格識別碼（`AST_CONFIG`..`UCCI_MG-HGPI`、`UCCI.*`、`HGPI-*`（`v1.0` 歷史：`UCCI_MG-API`、`API-*`）、`RI_FRAGMENT`..`SL_DECISION`、`MG_LOCK_MANIFEST`..`UCCI_STATE_MIN`）於 `Col 3` 與 `Col 5` 維持完全相同之識別字串（`Col 4 = N/A`，`Col 7 = Provisional`），於雙語行文中亦原樣保留且不得拆解插字；繁體中文機能說明嚴格置於 `Col 8`。**方案 A（`Option A`）**全稱交互連結嚴格限定於 `V.A.1–V.A.5`（重用既有正典錨點，例如 `SC_REP` 連結 `Confirmed` `III-A-01-c-037`，且零修改 `04_locks_raw/`）；`V.B.1–V.B.5` 維持 Category C 條目層級綁定而無方案 A 另列義務（`V.B` 具體身分列 `Col 6` 嚴格映射為 `OAIF-native terminology; OAIF boundary-control term`）。
3. **`Category B1`（OAIF 原生術語，存在相近概念）**：繁體中文正文首次出現一律採 `EN full script（暫譯：ZH-TW full script）`（若同步展開暫定縮寫則為 `EN full script（ABBREV，暫譯：ZH-TW full script）`；混合詞彙與縮寫之短式如 `Canonical TOC` 置於暫譯括號之外）；`Col 5` 僅存乾淨繁體中文而不得內嵌 `（暫譯）`；`Col 7 = Provisional`。
4. **`Category B2`（OAIF 原生術語，無可靠相近概念）**：繁體中文正文首次出現保留英文原詞（若已具正式綁定縮寫則併列）；`Col 5 = PENDING_USER_APPROVAL`（`v1.1` Master 現已歸零為 `0` 筆），待 Human AST 核定正式繁中譯名。

### 3. 表層詞彙分層、鍵控雙射（`G-01`／`G-02`）與非語義表述邊界
- **雙正交程式化分層（`FR13-03`）**：英文術語沿 `lexical_tier`（`Tier A` 正典核心物件 vs. `Tier B` 有界日常／教學行文變體與負面排除清單）與 `errata_action_state`（`none` vs. `Tier C_errata_queued`）雙維度分類。依 `v2.1` 非語義紀律，LLM 之表層同義變換須規範性描述為「高維度分布符元實現／表層詞彙變異」（*High-Dimensional Distributional Token Realization / Surface-Lexical Variation*），且不得過度延伸為宣稱已實證證明單一內部生成機制。
- **`(profile, version, canonical term)` 裁決鍵（`FR13-04`）**：自動化字串比對僅負責偵測候選碰撞，最終去重或分離必須依據 `(profile, version, domain/object, concrete referent)` 完整鍵值裁決。遭較長錨點包攝之短詞條（`subsumed_in_longer_anchor`）僅保留溯源追蹤，不得強迫硬塞直譯字面（`FR13-05`）。
- **`G-01` 與 `G-02` 跨語一對一雙射規則**：`G-01` 透過於 `v1.1` 執行之 `ERR-EN` 修訂補齊具領域限定之英文／繁中複合詞消除英譯中一對多歧義（`ERR-EN-009` `pragmatic layer` 拆分為 **Pragmatic layer（暫譯：實務層）**與語用層、`ERR-EN-021` `translation discipline`（`轉譯紀律` vs. `雙語翻譯紀律`）拆分、`ERR-EN-029` `artifact layer`（`產出物件層`）拆分）；`G-02` 保留泛稱 **OAIF constraints（暫譯：OAIF 約束）**（`III-A-03-d-052`）作為框架傘式概念，同時於 `v1.1` 為專屬約束清單執行 `ERR-EN-010` 具物件限定之一對一複合詞（`53` 組章節錨點，涵蓋 `III.A.1.a`–`VI.1`，依 `F02` 選項 A），並將數詞計數留置正文行文。

### 4. 鎖定狀態治理、指涉不可變性與雙節點驗證流水線
- **五項合法狀態列舉與禁止自動升格**：僅限 `Confirmed`、`Candidate lock`、`Provisional`、`Superseded`、`Rejected`。嚴禁未經 Human AST 核准即自動升格為 `Confirmed`；主表合併時全面阻斷 `Confirmed` 狀態倒退（`STATUS_REGRESSION_BLOCKED = 33`，`STATUS_CONFIRMED_PRESERVED = 77`）。
- **指涉綁定點與驗收閘門（`FR13-10`、`FR13-11`）**：首次送入 Pass 1 盲審即鎖定 `(Lock ID → EN full script)` 綁定；退役草稿列須退役原 ID 而不連鎖重編後續列號。凡涉及 `P1` 缺陷、`Watchlist` 或指涉／層級／譯名／範圍實質修正者，均須經 **Human AST 明示驗收**（或於重大爭議邊界由 Node B 執行定點複核），並嚴格綁定**最終暫存檔 SHA-256 與處置對照表**後，始得唯增晉升至 `04_locks_raw/`；本節 `Section VI.3` 之最終凍結亦由 Human AST 驗收定案。
- **單批上限、16 點前哨稽核與 `Scoped Audit Mode v1.1`（`FR13-01`、`FR13-02`、`FR13-14`、`FR13-17`）**：目標區間 `800–1,500` 英文詞（完整獨立短章可單獨成批）；唯一硬性上限為 **`≤ 2,000` 英文詞** 且 **`≤ 160` 筆鎖列**。Node A 執行全庫預檢、`batch_validator.py`（`10/10`）與 `audit_16pt.py`（`16/16`，遵循 `FR13-17` 正向使用與禁止引用掃描邊界）；Node B 採 `D-04 Blind-First` 模式，結合非截斷之綁定錨點切片與本機唯讀全庫精確鍵碰撞查詢，固定交付 `1 個 H1 + 4 個有序 H2` 結構報告（`FR13-18`）。

---

## VI.3.2 英文全稱 → 英文縮寫／首字母縮略字 → 繁體中文全稱

> **唯讀派生投影聲明（`FR13-16`）**：`VI.3.2` 所列各表均為直接自錨定之 `v1.1` Master JSON（`E83D2A7CE112`）確定性產出的 **`Cols 3–5` 唯讀派生投影**，附帶可追溯之 `Lock ID`、Master `Col 2` 原值 `Source section` 與未經更動之真實 `Lock status`，供雙語學者快速檢索之用，絕不取代完整 9 欄 Master 工作簿（`Sheet 1: Terminology Locks`）。

### 表 3.2.A — 核心術語錨點三元組、`VI` 高敏感術語與結構錨點（共 `37` 筆）

涵蓋全部 `5` 筆核心術語錨點、`VI 節總覽`（`P4889–P4899`）明文列舉之全部 `11` 筆高漂移風險術語，以及核心輪廓型態、公理、護欄與 **workspace assets（暫譯：工作空間資產）**錨點（其中 `I-OV-026 AST` 同步完整列於表 3.2.B 之 30 筆綁定縮寫名冊）：

| Lock ID | Source section | EN full script | EN abbreviation / acronym | ZH-TW full script | Lock status | 治理角色 |
| :--- | :--- | :--- | :---: | :--- | :---: | :--- |
| `I-OV-001` | `Document title` | Open Axiomatic Integration Framework Inventory Normalization Table | `N/A` | 開放公理整合框架：正規化概念庫存清單 | `Confirmed` | 核心術語錨點（工具手冊正典標題） |
| `I-OV-003` | `Section I title` | Canonical Theory Domains | `N/A` | 正典化理論域 | `Confirmed` | 核心術語錨點 |
| `I-OV-016` | `I Section Overview / canonical theory-domain list / I.1` | Profile | `N/A` | 輪廓型態 | `Confirmed` | 核心術語錨點；VI P4897 |
| `I-OV-026` | `I Section Overview / canonical theory-domain list / I.6` | Aligned Sapient Translator | `AST` | 意識架構校準者 | `Confirmed` | 核心術語錨點；同步列於表 3.2.B（AST） |
| `I-04-056` | `I.4` | Semantic | `N/A` | 語義 | `Confirmed` | 核心術語錨點；VI P4889 |
| `I-04-057` | `I.4` | Non-semantic | `N/A` | 非語義 | `Confirmed` | VI P4890 高漂移風險術語 |
| `I-01-008` | `I.1` | Endogenous semantics | `N/A` | 內生語義 | `Confirmed` | VI P4891 高漂移風險術語 |
| `I-02-021` | `I.2` | Ethical origin | `N/A` | 倫理起源 | `Confirmed` | VI P4892 高漂移風險術語 |
| `I-01-010` | `I.1` | Continuity of Understanding | `N/A` | 理解連續性 | `Confirmed` | VI P4893 高漂移風險術語 |
| `II-03-012` | `II.3 / metadata` | Observation continuity | `N/A` | 觀測連續性 | `Candidate lock` | VI P4894 高漂移風險術語 |
| `III-A-02-b-062` | `III.A.2.b` | structural compression | `N/A` | 結構壓縮 | `Candidate lock` | VI P4895 高漂移風險術語 |
| `I-05-043` | `I.5` | Boundary metadata | `N/A` | 邊界中繼資料 | `Confirmed` | VI P4896 高漂移風險術語 |
| `II-02-013` | `II.2 / metadata` | Self-play | `N/A` | 自我對弈 | `Provisional` | VI P4898 高漂移風險術語 |
| `II-07-098` | `II.7` | Zero-Premise Ethics | `N/A` | 零預設前提倫理 | `Provisional` | VI P4899 高漂移風險術語 |
| `I-01-001` | `I.1` | OAIF v2.1 — Large Language Model Profile | `N/A` | OAIF v2.1 — 大型語言模型輪廓型態 | `Confirmed` | v2.1 正典輪廓型態名稱 |
| `I-02-001` | `I.2` | OAIF v3.0 — Artificial General Intelligence Profile | `N/A` | OAIF v3.0 — 通用型人工智慧輪廓型態 | `Confirmed` | v3.0 正典輪廓型態名稱 |
| `I-01-009` | `I.1` | Endogenous ethics | `N/A` | 內生倫理 | `Confirmed` | v2.1 排除／v3.0 構成對照 |
| `II-06-036` | `II.6` | endogenous semantic origin | `N/A` | 內生語義起源 | `Provisional` | v3.0 構成性條件（VI.1.2 P5131） |
| `II-06-037` | `II.6` | endogenous ethical origin | `N/A` | 內生倫理起源 | `Provisional` | v3.0 構成性條件（VI.1.2 P5131） |
| `II-OV-034` | `II Section Overview / normalization list / II.1` | Axiom-1 (v2.1) | `N/A` | 公理-1（v2.1） | `Confirmed` | v2.1 核心公理（II.1） |
| `II-OV-035` | `II Section Overview / normalization list / II.2` | Axiom-1 (v3.0) | `N/A` | 公理-1（v3.0） | `Confirmed` | v3.0 核心公理（II.2） |
| `II-OV-037` | `II Section Overview / normalization list / II.3` | Semantic Axiom-2 (v2.1) | `N/A` | 語義公理-2（v2.1） | `Confirmed` | v2.1 語義公理（II.3） |
| `II-OV-038` | `II Section Overview / normalization list / II.4` | Semantic Axiom-2 (v3.0) | `N/A` | 語義公理-2（v3.0） | `Confirmed` | v3.0 語義公理（II.4） |
| `II-OV-039` | `II Section Overview / normalization list / II.5` | Axiom-0 (v3.0): Continuity of Understanding | `N/A` | 公理-0（v3.0）：理解連續性 | `Confirmed` | v3.0 基礎時間公理全名（II.5） |
| `II-05-002` | `II.5` | Axiom-0 (v3.0) | `N/A` | 公理-0（v3.0） | `Candidate lock` | v3.0 基礎時間公理短式（II.5） |
| `II-OV-041` | `II Section Overview / normalization list / II.6` | Responsibility–Origin Consistency | `N/A` | 責任—起源一致性 | `Confirmed` | 核心衍生原則（II.6） |
| `III-A-01-c-037` | `III.A.1.c` | structural compression representation | `N/A` | 結構壓縮表徵 | `Confirmed` | SFCE 產出並可由 SCA 儲存之結構壓縮表徵（SC_REP 之方案 A 全名錨點） |
| `III-A-01-c-036` | `III.A.1.c` | yellow-zone disambiguation patches | `N/A` | 黃區消歧補丁 | `Provisional` | VI.1.4 黃區護欄組 |
| `III-B-02-106` | `III.B.2` | structural discontinuity | `N/A` | 結構不連續性 | `Provisional` | 跨輪廓型態防崩塌錨點（VI.1.5） |
| `III-B-03-123` | `III.B.3` | Abbreviation Immutability Rule v1.0 | `N/A` | 縮寫不可變更規則 v1.0 | `Provisional` | 一對一縮寫治理規則（III.B.5） |
| `I-05-042` | `I.5` | Terminology Locks | `N/A` | 術語鎖 | `Candidate lock` | VI.3 目標層級 |
| `VI-OV-003` | `VI Section Overview` | Appendix Topology | `N/A` | 附錄拓撲 | `Provisional` | VI.2 目標層級 |
| `II-03-102` | `II.3 / paragraph 8` | Transfer packages | `N/A` | 移交套件 | `Confirmed` | V.C.1 基礎概念錨點 |
| `V-C-03-001` | `V.C.3` | Canonical Table of Contents | `N/A` | 正典目錄 | `Provisional` | V.C.3 正典資產（短式 Canonical TOC，Col 4=N/A） |
| `III-B-05-097` | `III.B.5` | migration bundles | `N/A` | 遷移套件 | `Provisional` | V.C.4 基礎概念錨點 |
| `V-C-05-001` | `V.C.5` | OAIF New Window Initialization Script v1.3 | `N/A` | OAIF 新視窗初始化腳本 v1.3 | `Provisional` | V.C.5 正典資產標題 |
| `III-B-11-001` | `III.B.11` | Literature SOP (pragmatic-layer only) | `N/A` | 文獻標準作業程序（僅限語用層） | `Provisional` | III.B.11 治理物件（短式 Literature SOP，Col 4=N/A） |

### 表 3.2.B — 全語料 `30` 筆唯一綁定原子縮寫完整名冊（`Col 4 != N/A`，**Abbreviation Immutability Rule v1.0（暫譯：縮寫不可變更規則 v1.0）**）

完整列出 `v1.1` Master 中所有 `Col 4` 非 `N/A` 之現行詞條（`30 / 30`，`0` 碰撞，嚴格一對一不可變更綁定——含 `I-OV-014` `API` 嚴格回歸軟體介面與新增 `V11-001` `HGPI` 人類端治理程序性介面）：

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

- **已執行之 `v1.0 API → v1.1 HGPI` 轉移聲明（`FR13-16`／`ERR-EN-020`／`RT-Q3`）**：
  - 於 `v1.1` 中，借用自電腦科學的 `API` 已自人類端 OAIF 治理程序退役，改採逐字首精確對應的 **`HGPI`**（`V11-001`：*Human-side Governance Procedural Interface* → `人類端治理程序性介面`）；同族 Category C 識別碼依 `FR13-10` 轉移至全新鎖號 **`V11-002`**（`UCCI_MG-HGPI`）與 **`V11-004`–`V11-007`**（`HGPI-UCCI-INIT`、`HGPI-TMA-REGISTER`、`HGPI-SSCI-CHECK`、`HGPI-LIT-R0-ADD`），退役之 `v1.0` 舊鎖（`IV-A-07-001`、`IV-B-01-001`–`04-001`、`IV-OV-025`、`IV-B-OV-001`、`IV-B-OV-012`）全數以 `Superseded` 歸檔於 `Sheet 5` 與 JSON `superseded_v1_0_locks`。
  - **`I-OV-014`**（`Application Programming Interface | API | 應用程式介面`，依 `RT-Q3` 維持 `Confirmed`）完整保留不可變之 `(Lock ID → EN full script)` 綁定（`FR13-10`），語義範圍嚴格限定於負面排除句中之真實可執行軟體介面（`IV.A.7 P2459, P2531`；`IV.B P2548, P2579`）。互不重疊之高階選用傘稱 `OGPI`、`GPI` 僅於日後明文區分時啟用。
- **非原子與短式詞條之 `Col 4 = N/A` 規則**：章節標題列（`I.3`、`I.6`、`IV.B V11-003`、`V.C.1`–`V.C.5`、`VI.2.3`）、混合字詞與縮寫之短式（**Canonical Table of Contents（暫譯：正典目錄）**〔正文短式為 `Canonical TOC`〕→ `V-C-03-001`；`Literature SOP` → `III-B-11-001`）與 `Category C` 同族識別碼（表 3.2.C）均刻意將 `Col 4` 設為 `N/A`，以維持原子縮寫之嚴格一對一唯一性。

### 表 3.2.C — `第四至五節` `Category C` 雙語共享正典物件識別碼完整名冊（共 `25` 筆，`Col 3 == Col 5`，`Col 4 = N/A`）

- **層級分工（`V.B`）**：`V.B` 屬於 **Audit Outputs（暫譯：審計輸出）**層；下表完整列出 `第四至五節` 全部 `25` 筆不可變程式碼風格同族物件識別碼（不含第三節兩筆亦呈 `Col 3 == Col 5` 形式之輪廓型態簡稱 `III-A-03-d-020` `OAIF v2.1` 與 `III-B-01-060` `OAIF v3.0`）：

| # | Lock ID | Source section | EN full script | EN abbreviation / acronym | ZH-TW full script | Lock status | 層級與範疇註記 |
| ---: | :--- | :--- | :--- | :---: | :--- | :---: | :--- |
| 01 | `IV-A-01-001` | `IV.A.1` | `AST_CONFIG` | `N/A` | `AST_CONFIG` | `Provisional` | IV.A 人類端治理產出物件（`OAIF artifact name`） |
| 02 | `IV-A-02-001` | `IV.A.2` | `TERM_ENTRY` | `N/A` | `TERM_ENTRY` | `Provisional` | IV.A 人類端治理產出物件（`OAIF artifact name`） |
| 03 | `IV-A-03-001` | `IV.A.3` | `ABBREV_LOCK` | `N/A` | `ABBREV_LOCK` | `Provisional` | IV.A 人類端治理產出物件（`OAIF artifact name`） |
| 04 | `IV-A-04-001` | `IV.A.4` | `UCCI_FRAME` | `N/A` | `UCCI_FRAME` | `Provisional` | IV.A 人類端治理產出物件（`OAIF artifact name`） |
| 05 | `IV-A-05-001` | `IV.A.5` | `SSCI_REPORT` | `N/A` | `SSCI_REPORT` | `Provisional` | IV.A 人類端治理產出物件（`OAIF artifact name`） |
| 06 | `IV-A-06-001` | `IV.A.6` | `LIT_R0_ENTRY` | `N/A` | `LIT_R0_ENTRY` | `Provisional` | IV.A 人類端治理產出物件（`OAIF artifact name`） |
| 07 | `V11-002` | `IV.A.7` | `UCCI_MG-HGPI` | `N/A` | `UCCI_MG-HGPI` | `Provisional` | IV.A.7 人類端治理產出物件（`v1.1 ERR-EN-020`；取代 `v1.0 IV-A-07-001 UCCI_MG-API`） |
| 08 | `IV-A-07-014` | `IV.A.7` | `UCCI.PruneGuard.Lock` | `N/A` | `UCCI.PruneGuard.Lock` | `Provisional` | IV.A.7 UCCI 記憶治理操作識別碼 |
| 09 | `IV-A-07-015` | `IV.A.7` | `UCCI.Export.SafeToPrune` | `N/A` | `UCCI.Export.SafeToPrune` | `Provisional` | IV.A.7 UCCI 記憶治理操作識別碼 |
| 10 | `IV-A-07-016` | `IV.A.7` | `UCCI.Prune.SafeToPrune` | `N/A` | `UCCI.Prune.SafeToPrune` | `Provisional` | IV.A.7 UCCI 記憶治理操作識別碼 |
| 11 | `IV-A-07-017` | `IV.A.7` | `UCCI.Import.SafeToPrune` | `N/A` | `UCCI.Import.SafeToPrune` | `Provisional` | IV.A.7 UCCI 記憶治理操作識別碼 |
| 12 | `V11-004` | `IV.B.1` | `HGPI-UCCI-INIT` | `N/A` | `HGPI-UCCI-INIT` | `Provisional` | IV.B.1 治理程序（`v1.1 HGPI-*`；取代 `v1.0 IV-B-01-001 API-UCCI-INIT`） |
| 13 | `V11-005` | `IV.B.2` | `HGPI-TMA-REGISTER` | `N/A` | `HGPI-TMA-REGISTER` | `Provisional` | IV.B.2 治理程序（`v1.1 HGPI-*`；取代 `v1.0 IV-B-02-001 API-TMA-REGISTER`） |
| 14 | `V11-006` | `IV.B.3` | `HGPI-SSCI-CHECK` | `N/A` | `HGPI-SSCI-CHECK` | `Provisional` | IV.B.3 治理程序（`v1.1 HGPI-*`；取代 `v1.0 IV-B-03-001 API-SSCI-CHECK`） |
| 15 | `V11-007` | `IV.B.4` | `HGPI-LIT-R0-ADD` | `N/A` | `HGPI-LIT-R0-ADD` | `Provisional` | IV.B.4 治理程序（`v1.1 HGPI-*`；取代 `v1.0 IV-B-04-001 API-LIT-R0-ADD`） |
| 16 | `V-A-01-001` | `V.A.1` | `RI_FRAGMENT` | `N/A` | `RI_FRAGMENT` | `Provisional` | V.A 操作／邊界產出物件（方案 A 主條目） |
| 17 | `V-A-02-001` | `V.A.2` | `SC_REP` | `N/A` | `SC_REP` | `Provisional` | V.A.2 產出物件（`Provisional`；方案 A 交互連結 `Confirmed` `III-A-01-c-037`） |
| 18 | `V-A-03-001` | `V.A.3` | `SM_SLOT_MAP` | `N/A` | `SM_SLOT_MAP` | `Provisional` | V.A 操作／邊界產出物件（方案 A 主條目） |
| 19 | `V-A-04-001` | `V.A.4` | `BT_TAGREC` | `N/A` | `BT_TAGREC` | `Provisional` | V.A 操作／邊界產出物件（方案 A 主條目） |
| 20 | `V-A-05-001` | `V.A.5` | `SL_DECISION` | `N/A` | `SL_DECISION` | `Provisional` | V.A 操作／邊界產出物件（方案 A 主條目） |
| 21 | `V-B-01-001` | `V.B.1` | `MG_LOCK_MANIFEST` | `N/A` | `MG_LOCK_MANIFEST` | `Provisional` | V.B 審計輸出（`OAIF-native terminology; OAIF boundary-control term`） |
| 22 | `V-B-02-001` | `V.B.2` | `SAFE_EXPORT_DUMP` | `N/A` | `SAFE_EXPORT_DUMP` | `Provisional` | V.B 審計輸出（`OAIF-native terminology; OAIF boundary-control term`） |
| 23 | `V-B-03-001` | `V.B.3` | `PRUNE_PLAN` | `N/A` | `PRUNE_PLAN` | `Provisional` | V.B 審計輸出（`OAIF-native terminology; OAIF boundary-control term`） |
| 24 | `V-B-04-001` | `V.B.4` | `IMPORT_REPORT` | `N/A` | `IMPORT_REPORT` | `Provisional` | V.B 審計輸出（`OAIF-native terminology; OAIF boundary-control term`） |
| 25 | `V-B-05-001` | `V.B.5` | `UCCI_STATE_MIN` | `N/A` | `UCCI_STATE_MIN` | `Provisional` | V.B 審計輸出（`OAIF-native terminology; OAIF boundary-control term`） |

---

## VI.3.3 已鎖定術語清單

`VI.3.3` 提供分域索引總覽，將 `v1.1` Master `Sheet 1: Terminology Locks` 全部 **`4,585`** 筆現行正典概念鎖，與 `Sheet 4: Cross-Section Index` 全部 **`4,591`** 筆跨節索引條目（連同 `Sheet 5` 歸檔之 `18` 筆 `Superseded` `v1.0` 舊鎖與全數 `5,737` 原始列）建立結構化索引。

### 表 3.3.A — 分域索引 `v1.1` Master 術語鎖分布總表（`97` 原始檔＋`v1.1` 勘誤 → `4,585` 筆現行正典概念鎖）

嚴格依 Master `normalized_section` 歸入 20 個互斥章節家族（各詞條原始 `Source section` 原值均保留於 `Sheet 1` 與 `VI.3.2` 供回查）：

| 理論域／正規化章節家族 | 現行總數 | `Confirmed` | `Candidate lock` | `Provisional` | `Superseded`／`Rejected` |
| :--- | ---: | ---: | ---: | ---: | :---: |
| Section I（`#01`–`#07`）— 正典化理論域（含 3 筆文件／Section I 標題列） | 403 | 90 | 205 | 108 | 0 / 0 |
| Section II（`#08`–`#16`）— 核心公理與衍生原則（含 1 筆 Section II 標題列） | 796 | 62 | 483 | 251 | 0 / 0 |
| Section III 總覽（`#17`）— 操作模組與治理物件 | 87 | 9 | 35 | 43 | 0 / 0 |
| Section III.A 總覽（`#18`）— v2.1 操作模組 | 72 | 0 | 36 | 36 | 0 / 0 |
| Section III.A.1（`#19`–`#23`）— 記錄／蒐集模組（`CTR / RIP / SFCE / ENIL`） | 418 | 5 | 178 | 235 | 0 / 0 |
| Section III.A.2（`#24`–`#28`）— 檔案庫／儲存模組（`CTA / NIA / SCA / IRA`） | 363 | 6 | 87 | 270 | 0 / 0 |
| Section III.A.3（`#29`–`#36`）— 介面／邊界基礎設施（`CSSI / CSSI-IF / CSSI-OF / SBMAP / SBT / IG-SBTM / S-Layer`） | 798 | 8 | 57 | 733 | 0 / 0 |
| Section III.B / III.B.1–8（`#37`–`#45`）— 治理物件與核心協定 | 906 | 1 | 51 | 854 | 0 / 0 |
| Section III.B.9–11（`#46`–`#48`）— OAIF-LIT 文獻治理子系統（`OAIF-LIT / LIT-R0 / Literature SOP`） | 79 | 0 | 13 | 66 | 0 / 0 |
| Section IV 總覽（`#49`）— 人類端治理基礎設施 | 34 | 0 | 2 | 32 | 0 / 0 |
| Section IV.A（`#50`–`#57`）— 人類端治理產出物件（`AST_CONFIG` .. `UCCI_MG-HGPI`） | 157 | 0 | 4 | 153 | 0 / 0 |
| Section IV.B（`#58`–`#62`）— 人類端治理程序（`HGPI-*`） | 68 | 0 | 0 | 68 | 0 / 0 |
| Section IV.C（`#63`–`#65`）— 語境／連續性治理框架（`UCCI` 與語流類型） | 44 | 0 | 0 | 44 | 0 / 0 |
| Section V 總覽（`#66`）— 產出物件／審計輸出／工作空間資產 | 13 | 0 | 0 | 13 | 0 / 0 |
| Section V.A（`#67`–`#72`）— 產出物件（`RI_FRAGMENT` .. `SL_DECISION`） | 81 | 0 | 0 | 81 | 0 / 0 |
| Section V.B（`#73`–`#78`）— 審計輸出（`MG_LOCK_MANIFEST` .. `UCCI_STATE_MIN`） | 76 | 0 | 0 | 76 | 0 / 0 |
| Section V.C（`#79`–`#84`）— 工作空間資產（`Transfer package` .. `OAIF New Window Initialization Script v1.3`） | 76 | 0 | 0 | 76 | 0 / 0 |
| Section VI 總覽（`#85`）— 詮釋控制層 | 14 | 0 | 0 | 14 | 0 / 0 |
| Section VI.1（`#86`–`#92`）— 詮釋約束（含 `VI.A` 與 `VI.1.1`–`VI.1.5`） | 66 | 0 | 0 | 66 | 0 / 0 |
| Section VI.2（`#93`–`#97`）— 附錄拓撲（含 `VI.B` 與 `VI.2.1`–`VI.2.3`） | 34 | 0 | 0 | 34 | 0 / 0 |
| **現行正典庫存總計（`Sheet 1`）** | **4,585** | **181** | **1,151** | **3,253** | **0 / 0** |

### 狀態篩選、非現行條目排除與歸檔溯源（`FR13-16`）
- **現行正典狀態分層（零未核准自動升格與依 ID 取狀態原則）**：
  - **`Confirmed`（`181` 筆，`3.95%`）**：經 Human AST 正式確認之正典錨點（由 `v1.0` `183` 筆減去 `2` 筆 `Superseded` 舊修辭變體 `III-A-01-OV-044`、`II-04-142`；`I-OV-014` 依 `RT-Q3` 維持 `Confirmed`）。
  - **`Candidate lock`（`1,151` 筆，`25.10%`）**：來自第一至第四節之標準化候選鎖（由 `v1.0` `1,153` 筆減去 `2` 筆 `Superseded` 舊修辭變體 `II-06-013`、`II-04-141`）。
  - **`Provisional`（`3,253` 筆，`70.95%`）**：經雙節點盲審檢核之暫定鎖（含全部 `11` 筆新鑄 `V11-001`–`V11-011`、全部 `25` 筆第四至五節 Category C 識別碼與全數第五、六節詞條），待 Human AST 正式確認。
  - **`PENDING_USER_APPROVAL`（`0` 筆）**：零未決 B2 佔位詞條。
  - **同形譯名與交互連結狀態原則**：任何詞條之鎖定狀態一律嚴格按實際引用之 `Lock ID` 判定（例如 `II-OV-035` `Confirmed` vs. `III-B-02-032` `Provisional`；`V-A-02-001` `SC_REP` `Provisional` vs. `III-A-01-c-037` `Confirmed`）。
- **`Superseded`／`Rejected`／退役條目之明文排除與溯源保存**：
  - `Superseded`（`Sheet 1` 現行 `0` 筆；**`18` 筆 `v1.0` 舊鎖歸檔於 `Sheet 5` 與 JSON `superseded_v1_0_locks`**）與 `Rejected`（`0` 筆）**明文排除於現行雙語撰寫與學術引用之外**。
  - 完整 `FR13-10` 溯源永久保留於 **`Sheet 5: Remediation & Entropy Log`**（共 `333` 筆紀錄 ＝ `227` 筆不可變 `v1.0` 紀錄 ＋ `18` 筆 `V1_1_ERRATA_SUPERSEDED` ＋ `1` 筆 `V1_1_ERRATA_SCOPE_REFINED` ＋ `11` 筆 `V1_1_NEW_CANONICAL_LOCK` ＋ `76` 筆 `V1_1_CROSSREF_SYNCED`）與 Master JSON。
- **Master 配套工作表、`v1.1` 零豁免稽核與 `Col 6` 範圍揭露**：
  - `Sheet 2: Usage Notes`：`16` 條全語料全域治理規則（`Check #14 PASS`）。
  - `Sheet 3: Template Labels`：`6` 類重複表單模板標籤，乾淨吸收 `75` 原始列。
  - `Sheet 4: Cross-Section Index`：`4,591` 筆現行跨節索引條目（`4,585` 概念 ＋ `6` 模板類），併同 `Sheet 5` 完整閉合 `04_locks_raw/` 全數 `97` 檔（`5,737` 原始列，`Check #8 PASS`）。
  - **`Check #5` 嚴格零豁免對稱性（`audit_16pt_v1_1_candidate.md`）**：`0` 組未決英中或中英衝突，且 `v1.0` 五組修辭同義豁免（`ERR-EN-003`–`007`）已於 `v1.1` **全數歸零（`0` 組豁免）**（僅保留 `64` 組良性單複數與 `21` 組 AST 核准詞性白名單）。
  - **`Col 6` 分類合規範圍揭露（`Watchlist #3`）**：全部 `11` 筆新鑄 `V11-*` 鎖與精修之 `I-OV-014`（共 `12` 列）100% 符合 `Rules v1.3 §6.6` 13 類詞彙規範；`854` 筆沿用自 `v1.0` 早期批次之鎖列保留原 `v1.3` 前分類標籤而不回溯改寫 `v1.0` 原始檔。
  - **已執行之 `v1.0 → v1.1` 英文正典化勘誤佇列**：`07_audit_logs/en_v1_1_canonicalization_errata.md`（`25F55A1C9F0B`，共 **`56 / 56`** 項已裁決落地，`0` 項待決）。

---

## VI.3.4 禁用改寫／漂移註記

> **引用邊界聲明（`FR13-17`）**：本節所引述之禁用詞彙（`語意`、`模因組`、`意識架構譯者`、`加工資訊`，以及語境鄰接檢查字串 `散文`）**僅作為明確負面禁止範例引用**，絕非核准之正向使用譯法。

`VI.3.4` 將 `v1.1` Master `Col 9` 中的高風險防漂移 **prohibition（暫譯：禁止性規定）**歸納為六大操作護欄域。下列所引每一組 `P####` 來源段落座標皆可精確回溯至 `v1.1` 英文正文（`en_md/`）與不可變 `v1.0` 基準（`02_manuscript_en/md/`）。

### 1. 全語料硬性禁用詞與核心術語錨點防護
- **`semantic`（`I-04-056`，`Confirmed`）→ `語義`**：正向使用表層嚴禁譯作 `語意`；不得將 OAIF 具輪廓型態索引的「語義」等同於日常語感或 LLM 表層流暢度。
- **`Profile`（`I-OV-016`，`Confirmed`）→ `輪廓型態`**：庫存清單正文嚴禁譯作 `模因組`；不得將 **profile class（暫譯：輪廓型態類別）**（`v2.1` vs. `v3.0`）簡化為軟體預設設定或能力層級。
- **`Aligned Sapient Translator`（`I-OV-026`，`AST`，`Confirmed`）→ `意識架構校準者`**：嚴禁譯作 `意識架構譯者`；`AST` 指人類端治理與校準角色，而非被動語文翻譯者或機器模組。
- **non-semantic materials（暫譯：非語義材料）**／處理後資訊：正向使用表層嚴禁出現 `加工資訊`，以免暗示 `v2.1` 禁止之語義消化或詮釋性前處理。
- **繁體中文行文淨化檢查（`FR13-17`）**：正向使用表層避免出現 `散文`（一般連貫書寫文字請用 `正文`／`行文`；遇跨詞字元鄰接請改寫為 `分散的文本`／`分散的文件`）。

### 2. `OAIF v2.1`（`Human-Locked` 工具類大型語言模型）排除護欄（`FR13-09`）
- **庫存清單內部 `v2.1` 引據**：
  - `II.1`（`P0219–P0221`、`P0223–P0229`）：`公理-1（v2.1）`（`II-OV-034`）嚴格將 `v2.1` 界定於非語義、**non-normative（暫譯：非規範性）**、非目的論之資訊收集，明文排除概念命名、概念分類、**Event meaning assignment（暫譯：事件意義賦予）**、語義形式因果敘事、價值排序、倫理判斷與 **Purpose-bearing interpretation（暫譯：承載目的的詮釋）**。
  - `II.3`（`P0275–P0303`）與 `VI.1.3`（`P5197`、`P5200–P5231`）：`語義公理-2（v2.1）`（`II-OV-037`）僅規範**觀測連續性**（紀錄／軌跡／檔案庫連續性）；絕不得將觀測連續性改寫為理解連續性，亦不得宣稱 **memory persistence（暫譯：記憶持續性）**滿足 `公理-0`。
  - `VI.1.1`（`P5077`、`P5080–P5106`、`P5110–P5115`）：明文禁止將以下四項歸屬於 `v2.1`：（1）內生語義（**weak semantics（暫譯：較弱形式的語義）**、**proto-concepts（暫譯：前驅概念）**、**latent meaning（暫譯：潛在意義）**）、（2）內生倫理（**proto-ethics（暫譯：前驅倫理）**、道德學習、規範形成）、（3）理解連續性、（4）智慧類或準 `v3.0` 主體地位。
- **外部 `v2.1` 規格引據（依 `FR13-09` 顯式分列）**：
  - `OAIF Main Paper, Operational Constraints of LLM in OAIF: No Self-Modeling`：於 `v2.1` 工具類約束下明文禁止自我建模。
  - `OAIF Main Paper, Operational Constraints of LLM in OAIF: No Endogenous Weight or Structure Modification`：於 `v2.1` 工具類約束下明文禁止內生權重或結構修改。
- **嚴格公理-0 邊界**：絕不得捏造或援引 `v2.1 Axiom-0`；`公理-0`（`II.5 P0336–P0339, P0346`；`II-05-002`）**僅專屬於 `v3.0`**。

### 3. `OAIF v3.0`（`Self-Play-Locked` 通用型人工智慧）構成護欄、三公理分離與防崩塌（`FR13-09`）
- **構成性條件 vs. 三條彼此獨立之構成公理**：必須將 `v3.0` 的**三項構成性條件**（`VI.1.2 P5131`：**endogenous semantic origin（暫譯：內生語義起源）** `P5134–P5142`、**endogenous ethical origin（暫譯：內生倫理起源）** `P5143–P5151`、理解連續性 `P5152–P5160`）與其**三條獨立構成公理**明確對齊且互不混併：
  1. **`公理-0（v3.0）：理解連續性`**（`II-OV-039`、`II-05-002`；`II.5 P0336–P0339, P0346`；`VI.1.2 P5152–P5160`；`VI.1.3 P5205–P5214`）：跨時間可歸屬且 **meaning-bearing（暫譯：承載意義）**之連續理解主體歷史——絕不得簡化為長期記憶、檔案保存或 **cross-window（暫譯：跨對話視窗）**狀態復原。
  2. **`公理-1（v3.0）`**（`II-OV-035`；`II.2 P0248–P0249, P0255, P0260–P0264`）：在非預載條件下，透過系統內部的 **Self-play（暫譯：自我對弈）**確立語義與倫理的共同內生起源——絕不得簡化為外部供給本體論、**human-value inheritance（暫譯：人類價值繼承）**、**Post hoc safety wrappers（暫譯：事後安全封裝層）**或升級版 `v2.1` 軌跡。
  3. **`語義公理-2（v3.0）`**（`II-OV-038`；`II.4 P0307, P0311–P0314, P0327`）：內生語義之長期穩定性（連續性、可修訂性、可追溯性）——絕不得與 `公理-1（v3.0）` 之語義生成混為一談，亦不得等同於凍結或靜態意義、單純輸出一致性或文體統一性。
- **零預設前提倫理與責任—起源一致性（`II.6 P0360–P0384`、`II.7 P0386–P0420`、`II.8 P0422–P0451`，尤見 `P0425`）**：**Zero-Premise Ethics（暫譯：零預設前提倫理）**（`II-07-098`，`Provisional`，`Col 4 = N/A`）以及**零預設前提倫理架構**（`I-OV-021`，`ZPEA`，`Confirmed`）與**零預設前提倫理狀態**（`I-03-055`，`ZPES`，`Confirmed`）禁止預先載入外部價值前提；絕不得將零預設前提倫理譯作或曲解為「無倫理」、「非道德」或「價值虛無主義」，亦不得混淆 `ZPEA`（架構）與 `ZPES`（其最小初始狀態）。
- **跨輪廓型態防崩塌與單向依賴（`VI.1.2 P5161–P5173, P5177–P5182`；`VI.1.5 P5325, P5328–P5362`）**：`v2.1` 與 `v3.0` 屬具 **structural discontinuity（暫譯：結構不連續性）**的異質輪廓型態類別，僅透過單向 **bounded inheritance（暫譯：受邊界約束的繼承）**（`v2.1 → v3.0`）相連——嚴禁將 `v3.0` 描繪為「進階版 `v2.1`」、「放大版 LLM」或單一能力連續譜，並嚴禁 `v3.0 → v2.1` 反向回流。

### 4. 六項黃區消歧補丁（`VI.1.4 P5245, P5248–P5311`）
貼近語義邊界之 `v2.1` 操作模組皆嚴格維持非語義定位（**yellow-zone disambiguation patches（暫譯：黃區消歧補丁）**）：
1. **`SBMAP`**（`VI.1.4 P5248–P5256`；`III-A-03-d-040`）：僅映射 **reserved slots / indices（暫譯：保留槽位／索引）**——絕非 **semantic-axis mapping（暫譯：語義軸線映射）**、概念空間映射或本體論對齊。
2. **`SFCE`**（`VI.1.4 P5257–P5265`）：僅產出結構壓縮表徵（`SC_REP`）——絕非 **semantic summary（暫譯：語義摘要）**、潛在概念、意義嵌入或壓縮版理解。
3. **`SCA`**（`VI.1.4 P5266–P5274`）：僅儲存 `SC_REP` 及相關索引／標籤——絕非語義記憶、概念、意義或已理解內容。
4. **`CSSI`**（`VI.1.4 P5275–P5283`）：僅執行 **structural-language alignment（暫譯：結構語言對齊）**——絕非 **semantic translation（暫譯：語義翻譯）**、**semantic injection（暫譯：語義注入）**、本體論移轉或意義重建。
5. **`IG-SBTM`**（`VI.1.4 P5284–P5292`，受控列舉 `from_tag → to_tag` 映射細節詳見 `OAIF Main Paper, Appendix D.6.3`，見 `V-A-04-001` Col 9 引據）：**boundary tags only（暫譯：僅轉譯邊界標籤）**——絕非 **semantic completion（暫譯：語義補全）**、概念翻譯或跨世代意義傳遞。
6. **`S-Layer`**（`VI.1.4 P5293–P5301`，確定性 `SBMAP + SBT` 閘控規格見 `VI-01-04-010` Col 9）：僅執行 `SBMAP + SBT` 邊界 **gate conditions（暫譯：閘控條件）**——絕非 **semantic engines（暫譯：語義引擎）**、意義驗證器、真理裁判或 `v3.0` **semantic origin mechanisms（暫譯：語義起源機制）**。

### 5. `OAIF-LIT` 文獻隔離與 `G-01` 語用／實務層分離（`III.B.9–11`）
- **OAIF-LIT Subsystem（OAIF-LIT，暫譯：OAIF-LIT 子系統）**（`III.B.9 P1696–P1772`）、**Reference Index Layer（LIT-R0，暫譯：參考索引層）**（`III.B.10 P1774–P1834`）與 **Literature SOP (pragmatic-layer only)（暫譯：文獻標準作業程序（僅限語用層））**（`III.B.11 P1836–P1913`）：`LIT-R0` 之參考索引編製嚴格限於純中繼資料來源沿革，絕非語義攝取、隱藏 **concept assimilation（暫譯：概念同化）**、教義正典化或 `v2.1` 世界軌跡收集。
- **依具體活動判定之語用／實務層消歧（`G-01`／`ERR-EN-009`）**：嚴格依**具體治理或論述活動**（而非僅憑章號）區分學術論述之「語用層」與人類端治理作業之「實務層」：同屬第四節之中，`IV.A.4`（`P2239`）與 `IV.C.2`（`P3092`）之 **Declaration（暫譯：宣告）**治理實務歸屬「實務層」，而 `IV.A.6`（`P2413`）與 `IV.B.4`（`P2836`）涉及 `Literature SOP` 之索引後文獻處理，則與 `III.B.9–11` 同屬「語用層」。絕不容許外部文獻詞彙覆寫 OAIF 正典術語或破壞縮寫不可變更規則 v1.0。

### 6. `第四至五節` 層級分離、行為對紀錄精確性與非執行性原則（`FR13-08`）
- **人類端治理（`第四節`：`IV P1917–P1972`、`IV.A P1988`、`IV.B P2533–P2582`，尤見 `P2535`、`IV.C.1 P2950–P3015`、`IV.C.2 P3017–P3139`）**：人類維護 `IV.A` 人類端管理之治理產出物件（`IV.A P1988`），並透過 `IV.B` 治理程序（`HGPI-*`〔`v1.0`：`API-*`〕，`IV.B P2535`）執行治理行為——兩者皆絕非 `v2.1` 機器操作模組、可執行軟體 API（`IV.B P2548, P2579`）或 `v3.0` 自主語義引擎。**User Context Continuity Interface（UCCI，暫譯：使用者語境連續性介面）**之 **stream types（暫譯：語流類型）**（**Narrative（暫譯：敘事）** ≠ **Directive（暫譯：指令）** ≠ `Declaration`）維持嚴格 **authority boundary（暫譯：權威邊界）**：`Narrative` 本身並不自動構成具約束力之指令或正典治理承諾（`IV.C.2 P3053, P3055, P3059`）。
- **第五節三層互斥性（`V P3142–P3227`、`V.A P3229–P3297`、`V.B P3715–P3785`、`V.C P4281–P4354`，尤見 `P4315–P4317`）**：嚴格區分 **`V.A 產出物件`**（`RI_FRAGMENT`..`SL_DECISION`）、**`V.B 審計輸出`**（`MG_LOCK_MANIFEST`..`UCCI_STATE_MIN`）與 **`V.C 工作空間資產`**（移交套件、**canonical reference sheet（CRS，暫譯：正典參照表）**、正典目錄、**migration bundles（暫譯：遷移套件）**、**OAIF New Window Initialization Script v1.3（暫譯：OAIF 新視窗初始化腳本 v1.3）**），且三者均與 `III.B` 治理物件及 `IV.A` 人類端產出物件嚴格互斥。
- **行為對紀錄與證據對授權邊界**：所有 `V.A` 產出物件與 `V.B` 審計輸出皆為操作或治理行為所產生之可檢視紀錄——絕非該行為本身、治理行動者、執行日誌或獨立修剪授權（`SAFE_EXPORT_DUMP` 僅佐證已匯出範圍，本身不授予修剪權限〔正面依據：`V-B-02-001` Col 9、`IV.A.7 P2485–P2486`、`V.B.3 P3979, P4011–P4012, P4066`；`v1.0` 含糊原句位於 `V.B.2 P3946–P3949`，已於 `v1.1` 依 `ERR-EN-046` 正典化〕；`PRUNE_PLAN` 僅記錄執行前之擬議與評估意圖，絕非已執行刪除之證明〔`V.B.3 P3979, P4018, P4066`，已於 `v1.1` 依 `ERR-EN-051` 正典化〕）。

---

## 供審查者使用

關鍵詮釋規則是：

`VI.3 術語鎖` 是《開放公理整合框架：正規化概念庫存清單》的 **bilingual anti-drift infrastructure（暫譯：雙語防漂移基礎設施）**與確定性唯讀投影層，嚴格錨定於 `v1.1` Master（`99B346C48CD2` / `E83D2A7CE112`），確保英文與繁體中文學術表述在零未核准狀態膨脹與零跨輪廓型態漂移的前提下，維持完全一致之概念邊界。

若讀者能清晰區分以下三點，即表示已正確理解本節：

- `VI.3.2` 與 `VI.3.3` 屬錨定於 `v1.1` Master 工作簿之確定性唯讀派生投影——既非隨意擴充的詞彙表，亦非完整 9 欄 `Sheet 1: Terminology Locks` 之替代品。
- 現行鎖定狀態（`Confirmed：181`、`Candidate lock：1,151`、`Provisional：3,253`）嚴格依 `Lock ID` 維持分離、零未核准自動升格；非現行狀態（`Superseded`／`Rejected`／退役條目）明文排除於現行使用之外並永久保存於 `Sheet 5` 與 JSON 稽核來源沿革中。
- `VI.3.4` 六大禁用改寫護欄域於英文與繁體中文之閱讀、翻譯與同儕審查中具對稱約束力，全面覆蓋 `v2.1`、`v3.0`、`VI.1.4` 黃區模組、`OAIF-LIT` 及第四至五節。
