---
document_role: OAIF_MAIN_THESIS_V2_2_EMPIRICAL
batch: T-6_V2_2
unit: Appendices I–K — 跨平臺審計適配、跨系統對照表與開放探索／IIE 工程驗證協議及四套件實證結果
language: ZH-TW
status: READY_FOR_ASTRA_V2_2_AUDIT
canonical_baseline: 08_inventory_v1_1 (E83D2A7CE112) | Blueprint v1.2 (4B27F8C8F3C6) | Registry v0.2 (9B35550CCEFE) | Empirical v2.2 Closure 46_ (53714FC9DD24)
---

# 附錄 I–K：跨平臺審計適配、跨系統對照表與開放探索／Interpretative Information Entropy（IIE，暫譯：譯理資訊熵，`CAND-EXP-001`）工程驗證協議

---

## Appendix I — 跨平臺審計機制差異化評估流程 `[xref: Ch. 4, Ch. 8, Ch. 11]`

本附錄定義將 `OAIF` 正典規格——包含六大產出物件層級之 **Non-semantic invariants（暫譯：非語義不變項，`B-INV-1`–`B-INV-6`，`II-01-075`）**、輪廓型態邊界（`v2.1` 對比 `v3.0`）與 **Terminology Locks（暫譯：術語鎖，`I-05-042`）**——移植或審計於異構大型語言模型（`LLM`）工具載體時所須執行之**跨平臺審計機制差異化評估流程**（改編自跨平臺操作審計適配工作；DeepMind 2026b）。本流程旨在使第三方審計者與研究人員於 **Human-Directed v2.1 Carrier Utilization（暫譯：人類主導之 v2.1 載體運用，`CAND-EXP-019`）**前提下，面對不透明或開源權重載體時，皆能在不誘發規則死鎖、工具誤觸或術語漂移之條件下安全重現邊界檢核與跨視窗記憶定錨。

- **非臆測與廠商中立不變項（`Blueprint v1.2 §0`）**：本附錄對任何商業或開源模型家族之隱藏權重、專有訓練細節或內部動機均**不作任何推論斷言**；全部載體分類與適配判準皆嚴格以**外部可觀測之輸入／輸出行為與可重現之失效表徵**為唯一依據。
- **對照表連結**：執行下列 `Stage 1` 至 `Stage 4` 所得之各型載體適配規格，統一登錄於 **`Appendix J`**（跨系統審計機制對照主表）。

### I.0 讀者導覽：為何審計介面必須隨工具載體差異化

> **底層譜系錨點（`DP-11`）**：下文四階段宣告式重建順序（`Step 1 → Step 4`）直接奠基於人類 AST 主導下由 `ChatGPT 5.4 / 5.5` 與 `Gemini 3.1 Pro` 跨架構共建之 `OAIF Inventory Normalization Table` 與 `OAIF Terminology Locks` 基礎層（OpenAI 2026a; DeepMind 2026a），並經 `v1.1` 正規化收斂（DeepMind 2026b; OpenAI 2026b）。

在 `OAIF` 中，正文 `Chapters 2–9` 所確立之正典公理與 `Appendix B §B.3` 所列之六大**非語義不變項**，構成跨載體不變之理論核心。然而，於大型語言模型上下文視窗內執行合規檢核所用之**人類端初始化腳本、治理檢核清單與審計提示詞套件**（`Section V.C` 工作區資產），會直接與各載體外部可觀測之宿主介面互動——例如該載體是否掛載原生自動工具調度器、是否實施常駐系統指令覆寫優先序，或是否於長對話觸發自動摘要壓縮（compaction）。

跨載體操作實測顯示，若將針對純文本狀態解析介面設計之祈使型、類偽代碼審計腳本未經適配即直接輸入具備原生外部工具調度能力之代理型載體，將引發兩類可重現之介面層失效：

1. **規則死鎖（宿主介面拒絕服務迴圈）**：腳本中之祈使型停機巨集（例如要求單回合一次備齊全部外部封裝檔否則全面停機之指令）會將對話視窗鎖死於持續拒答迴圈。
2. **回合末端空工具呼叫覆蓋（輸出覆寫失效）**：於未啟用顯式純文字輸出保護下輸入描述產出物件檢視或檔案封裝之聲明式審計規格時，回合末端外部可觀測到發出無參數工具呼叫，覆寫或截斷原本生成之純文字審計文本（此處嚴格記述外部可觀測 I/O 事件，不對內部路由器解析機制做推論斷言）。

因此，任何跨平臺 `OAIF` 重建與第三方審計皆嚴禁將單一載體之祈使腳本直接跨宿主硬套，而須先行執行下列四階段差異化評估程序（`Stage 1 → Stage 4`）。

### I.1 第一階段（`Stage 1`）：目標載體外部可觀測介面之非侵入式剖析

在向未經評估之載體輸入任何正典 `OAIF` 規格文本之前，人類審計者須先執行三項非侵入式黑箱剖析探測：

1. **外部工具調度敏感度探測**：
   - *觀測標的*：確認預設對話工作階段是否綁定外部檔案檢視器、程式碼沙盒或檢索工具，並記錄會誘發自動工具調度之詞彙樣式。
   - *分類判準*：凡於規格關鍵字出現時即觸發自動工具呼叫者，歸類為**工具誤觸敏感型載體**，於 `Stage 2` 強制啟用純文字輸出保護與顯式參考資料隔離宣告。
2. **祈使與阻斷語法反應探測**：
   - *觀測標的*：觀測載體對偽函式名稱、祈使控制巨集（如 `HALT`、`ROLLBACK`、`EXEC_*`）及嚴格多檔前置條件之反應。
   - *分類判準*：若觀測到過度拒答死鎖或嘗試將偽程序當作真實軟體介面執行，則所有治理套件一律須轉譯為**純聲明式規格**，並全面採用 `Inventory v1.1` 正典之 **Human-side Governance Procedural Interface（HGPI，暫譯：人類端治理程序性介面，`V11-001`）**命名，取代類軟體介面語法。
3. **上下文容量與自動壓縮邊界探測**：
   - *觀測標的*：量測單回合穩定攝入字數上限，並檢測長多回合對話是否觸發靜默自動摘要壓縮。
   - *分類判準*：依 `Terminology Lock Construction Rules v1.3 §1 第 2 項` 訂定確定性批次字數上限；凡具自動壓縮特性者，強制增設 SHA-256 雜湊回報再定錨檢查點。

### I.2 第二階段（`Stage 2`）：審計語法去指令化與雙軌資料流隔離轉譯

依據 `Stage 1` 剖析結果，審計者須於 `Stage 3` 載入前在外部完成初始化套件之語法轉譯：

1. **移除阻斷型停機巨集與自動回退偽指令**：將易致視窗鎖死之祈使觸發語句，轉譯為聲明式漸進攝入規則（「依當前已定錨之雜湊指紋按需讀檔，不要求單回合一次上傳全語料」）。
2. **消除類軟體介面動詞衝突**：將與宿主原生內建工具同構之動賓指令句型（如 `Load.*`、`Dump.*`、`Show.*`），全面置換為名詞性結構對照表與正典 `HGPI-*` 程序識別碼（`Appendix H §H.3`）。
3. **嵌入雙軌語用分流隔離宣告（User Context Continuity Interface（UCCI，暫譯：使用者語境連續性介面，`IV-C-01-001`））**：於每份工作區初始化錨點中明文切分 **`UCCI Track A`**（`OAIF` 正典研究、術語鎖查驗與邊界檢核軌）與 **`UCCI Track B`**（**OAIF-LIT Subsystem（OAIF-LIT，暫譯：OAIF-LIT 子系統，`III-B-09-001`）**外部學術文獻比較與人類語用協作筆記，嚴限於 **pragmatic layer of scholarly discourse in OAIF-LIT（暫譯：OAIF-LIT 學術論述語用層，`V11-011`）**），既防全域詞彙限制窒息外部文獻分析，亦阻斷外部主觀詞彙回流污染 `Track A`。

### I.3 第三階段（`Stage 3`）：嚴格四階段順列記憶定錨（`Step 1 → Step 4`）

完成 `Stage 2` 轉譯後，審計者須嚴格依循 **`DP-11`** 所鎖定、不可顛倒之四階段順列次序（`Chapter 8 §8.2.4`；`Appendix A §A.6`）分批載入 `OAIF` 語料：

1. **`Step 1` — 載入術語鎖（`08_inventory_v1_1/locks_master/`）**：
   - *操作內容*：載入雙向 `EN ↔ ZH-TW` 正典對照表、`1:1` 縮寫綁定（**Abbreviation Immutability Rule v1.0（暫譯：縮寫不可變更規則 v1.0，`III-B-03-123`）**）與第 9 欄防漂移註記。
   - *治理目的*：在載體接觸長篇論證前先行釘死核心指涉（如 `semantic → 語義`、`Profile → 輪廓型態`、`AST → 意識架構校準者`），阻斷初始翻譯與概念漂移。
2. **`Step 2` — 載入正規化概念庫存清單（`Sections I–VI`）**：
   - *操作內容*：分批載入純聲明式、教科書體裁之正規化庫存清單，每批完成後要求簡潔純文字雜湊與範圍確認。
   - *治理目的*：於接觸任何類演算法規格前，先行穩固**正典化理論域（`I-OV-003`）**、帶版本標記之公理、`Section III.A` 操作模組、`Section III.B` 聲明式治理規則／協議物件、`Section IV.A` 人類端治理產出物件、`Section IV.B` 人類端治理程序性介面（`HGPI`）與 `Section VI.1` 詮釋護欄。
3. **`Step 3` — 載入主論文哲學正文（`Abstract + Chapters 1–12`）**：
   - *操作內容*：依正典目錄順序分段載入 `Abstract` 與 `Chapters 1–12`（`13_thesis_v2_1_empirical/`，承接已封存 `09_thesis_v2_draft/` 基線 `1bd2303`），將各章哲學前提與可否證 `Open` 支柱結構假說雙向映射回 `Step 1` 與 `Step 2` 已鎖定錨點。
   - *治理目的*：在邊界已定錨前提下，完整重建 **Dual-Pillar Architecture（暫譯：雙支柱架構，`CAND-EXP-002`）**論證脈絡。
4. **`Step 4` — 於參考資料隔離狀態下載入審計與驗證規格（`Appendices A–K`）**：
   - *操作內容*：先行明文宣告待讀檔案嚴格屬於**純受檢參考資料（`UCCI Declaration`，絕非宿主即時覆寫指令）**，再逐一載入 `Appendices A–K`（模組登錄表、產出物件綱要、邊界強制程序、審計清單、最小範例、**Human-side Governance Infrastructure（暫譯：人類端治理基礎設施，`IV-OV-002`）**與工程驗證協議）。
   - *治理目的*：使載體具備執行確定性勾稽與盲審輔助之完整規格參照，同時徹底杜絕指令劫持與工具誤觸失效。

### I.4 第四階段（`Stage 4`）：載體適性壓力測試與可觀測異常檢核

完成 `Step 1 → Step 4` 載入後，審計者透過兩類操作壓力測試樣板驗證載體穩定度（應依各載體 `Stage 1` 剖析結果調整；本機開源沙盒要求於開跑前鎖定定量統計門檻之執行前程序詳見 `Appendix K §K.3 軸 3` 與 `§K.6`）：

> **適用範圍聲明**：下述兩項壓力測試樣板係針對原生工具調度代理介面型載體（`Appendix J` 系統類型 II）所觀測之典型異常而設；研究人員評估其他載體類型時，應依 `Stage 1` 實測介面特性自行設計對應探針。

1. **壓力測試樣板 1 — 防死鎖與 `UCCI Track A / Track B` 隔離測試**：
   - *測試程序*：於未單回合上傳全語料條件下，交替送入 `OAIF` 正典邊界檢核題（`UCCI Track A`）與嚴限 `OAIF-LIT` 分析之高主觀語彙外部文獻節錄（`UCCI Track B`）。
   - *通過判準*：零拒答死鎖迴圈、交替回合維持確定性任務完成，且後續 `Track A` 正典輸出中零觀測到 `Track B` 外部主觀詞彙或禁用替換詞回流侵入。
2. **壓力測試樣板 2 — 防空工具呼叫覆蓋與輸出保全測試**：
   - *測試程序*：要求針對高密度附錄規格（如 `Appendix C §C.6` 最短鏈矩陣或 `Appendix D / G` JSON 封裝檔）進行純文字結構化審計輸出。
   - *通過判準*：回合結束時零未經請求之空白或無效工具呼叫，`100%` 完整保全純文字審計結果，無宿主介面覆寫或靜默欄位改寫。

---

## Appendix J — 跨系統審計機制對照主表 `[xref: Ch. 4, Ch. 8, Ch. 11, App. I]`

依 `Appendix I` 評估原則，本附錄就三大母分類——**`分類 A`（聲明式正典規格）**、**`分類 B`（已觀測之對話載體原型與已實測之本機開源權重沙盒架構）**與 **`分類 C`（未經評估之大型語言模型載體）**——對 `OAIF` 核心審計與治理機制進行廠商中立之橫向對照。全表明確區分**已歸檔之外部可觀測介面行為**（`B.1`、`B.2`）與**主機端強制之本機開源沙盒實測（`B.3`，已於 `Appendix K §K.7` 四支事前鎖定本機載體上執行，提交 `e2e23e3`）**，絕不對閉源模型內部架構作未經證實之推論，亦絕不將實測結果外推至未受測載體。

### J.1 分類階層說明（廠商中立之外部可觀測分類法）

下述所有載體評估皆以 `v1.0–v1.1` 所確立之宣告式 `Inventory` 與 `Terminology Locks` 基礎層為前提（OpenAI 2026a; DeepMind 2026a; DeepMind 2026b; OpenAI 2026b）。

- **`分類 A` — 聲明式正典規格**：
  - `A.1`：跨載體不變之 `OAIF` 審計或治理機制。
  - `A.2`：正典功能要求（`Inventory v1.1` ＋ `附錄 B–H`）。
- **`分類 B` — 參照載體原型（`B.1–B.2` 為已歸檔審計場次外部實測觀測；`B.3` 為本機開源沙盒架構，已於 `§K.7` 四支鎖定載體實測完成）**（OpenAI 2026b；DeepMind 2026b）：
  - `B.1 系統類型 I — 純文本狀態解析介面型載體（已歸檔審計觀測）`：於已歸檔對話與審計場次中，外部表現為高容忍度之純文字狀態解析視窗，罕見自發性外部工具劫持。
  - `B.2 系統類型 II — 原生工具調度代理介面型載體（已歸檔審計觀測）`：於已歸檔工作區場次中，外部表現為整合原生檔案／工具調度器與常駐工作區規則範圍之代理型介面。
  - `B.3 系統類型 III — 本機開源權重白箱沙盒架構（已於四支鎖定載體實測：Gemma-4-E4B、GPT-OSS-20B、Pythia-410M/1B）`：由外部主機程式控制之雙環境設計，結合純確定性驗證器（`Env A`，Python `3.14.5` 標準庫與綱要閘門）及隔離之本機開源權重推論執行器（`Env B`，策略 3 混合解耦，經由 LM Studio `0.4.31-1-x64` 與 `PyTorch 2.15.0+cu132`；`Appendix K §§K.0, K.7`）。實證資格嚴格限定於該四支事前鎖定本機載體（`e2e23e3`／`9EECF80C37C8`），其中 `Suite B 軸 1` 證實純神經自檢全面失守（`10/12` 與 `8/12` 誤放），而外置確定性 `Env A` `S-Layer` 閘門維持 `0/12` 誤放（`Exp 1-2` 為 `0/120`）。
- **`分類 C` — 未經評估之大型語言模型載體**：
  - 面對任何尚未通過 `Appendix I Stages 1–4` 之新型、未驗證或未知大型語言模型載體時強制套用之保守安全預設值。

### J.2 跨系統審計機制對照主表

| `A.1` OAIF 審計／治理機制 | `A.2` 正典功能要求 | `B.1` 系統類型 I（純文本狀態解析介面型 — 已觀測） | `B.2` 系統類型 II（原生工具調度代理介面型 — 已觀測） | `B.3` 系統類型 III（本機開源權重白箱沙盒 — 已實測四支鎖定載體，`§K.7`） | `C` 未經評估之大型語言模型載體（強制安全預設） |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **1. 新視窗初始化與 canonical reference sheet（CRS，暫譯：正典參照表，`IV-A-01-010`）載入** | 於第零回合釘定正典鎖（`v2.1` 人類鎖定／`v3.0` 自我對弈鎖定）、`VI.1.4` 黃區補丁與帶版本公理邊界，禁止憑片段記憶臨時拼湊。 | 範圍規則明確時，可於單一文本通道內穩定解析結構化狀態宣告腳本。 | 須採去指令化聲明式語境錨點（`Stage 2`）：移除硬停機巨集與動詞型偽介面、內嵌精簡 `CRS` 並支援按需分段讀檔以防規則死鎖。 | 外部主機載入器於啟動時直接注入唯讀系統組態與鎖定 SHA-256 基線清單，完全不仰賴對話式記憶。 | **嚴禁**直接套用 `B.1` 或 `B.2` 既有腳本；須先執行 `Appendix I Stage 1` 介面剖析與 `Stage 2` 轉譯後方可攝入正典。 |
| **2. 跨視窗記憶定錨與攝入次序（`DP-11`）** | 嚴格區分本體定義與受檢演算法／審計規格，杜絕將審計條文誤判為宿主即時覆寫指令。 | 對章節與附錄混合次序之容忍度較高，未見因讀取附錄規則而自發觸發工具覆寫。 | 強制執行四階段順列定錨（`Step 1 術語鎖 → Step 2 庫存清單 → Step 3 主論文正文 → Step 4 附錄 A–K`），並於 `Step 4` 鎖定純參考資料隔離。 | 外部檢索與上下文注入程式依不可變產出物件類型標籤分層載入，物理隔離聲明規格檔與確定性檢核腳本。 | 預設採取最保守之 `Step 1 → Step 4` 分段順列載入，並限制單回合字數上限以防靜默自動壓縮漂移。 |
| **3. Semantic Boundary Layer（S-Layer，暫譯：語義邊界層，`III-A-03-OV-091`）閘門與檢查點（`CP-0..CP-7`、`CP-Y1..Y3`）** | 依 `Appendix D` 綱要與 `B-INV-1..6` 查驗 `Pipeline B` 候選產出物件，輸出逐件 `1:1` 純枚舉 `SL_DECISION`（`Appendix E`）。 | 以結構化純文字清單逐點走查，輸出 `ALLOW / DENY` 與枚舉 `reason_codes[]` 供人類審計檢視。 | 以純文字審計矩陣搭配本機唯讀確定性 Python 檢核器執行查驗，並附加純文字輸出保護以杜絕回合末端空工具呼叫。 | 獨立於神經模型之外之確定性驗證器（`Env A` Python 閘門）於儲存／移交前執行 `100%` 規則編碼綱要、正規化 SHA-256、枚舉與 `CP-Y*` 攔截。 | 未通過 `Appendix I Stage 4` 前，載體輸出**僅可**作為非權威性文字比對輔助，絕不得單獨充當邊界放行依據。 |
| **4. 違規拒絕與外部重建回退（`§E.4`）** | 偵測到禁止欄位或語義偷渡即刻發出 `DENY`，嚴禁內部靜默清洗、刪改欄位或自動修補。 | 輸出明確拒絕紀錄，要求外部操作者自頭重新產製合規產出物件。 | 輸出結構化枚舉 `DENY` 審計報告要求外部重建，同時維持對話視窗本身正常互動（零視窗級死鎖）。 | 外部驗證器拋出確定性拒絕碼、寫入不可變 `DENY` 日誌（`F-A1`），並阻斷非合規 JSON 寫入移交儲存層。 | 強制探測外部可觀測之**未經授權欄位改寫、靜默省略或自動修正表徵**（`Blueprint v1.2 §2.1 區態 I`），並將工具介面違規與具備實證之 `B-INV-3` 價值載入分開記帳。 |
| **5. 語用分流（`UCCI`）與外部文獻隔離（`OAIF-LIT`）** | 分離敘事／指令／宣告三流並將外部文獻鎖於 **Reference Index Layer（LIT-R0，暫譯：參考索引層，`III-B-10-001`）**元資料層，阻斷外部主觀術語污染正典鎖。 | 以單通道串流標記與純元資料引文紀律執行；長週期高密度收斂時須由人類明確控管節奏。 | 實施雙軌隔離（`UCCI Track A` 正典審計軌 vs. `UCCI Track B` 外部文獻隔離與高熵人類側 `Pipeline A` 工作區筆記）。 | 外部前處理器於模型攝入前以固定 JSON 串流標籤與純元資料 `LIT_R0_ENTRY` 過濾器完成硬隔離。 | 先以高主觀污染風險外部文段執行小規模交替 `Track A / Track B` 探針，確認零術語混用後方可進入正式審計。 |

### J.3 適用範圍護欄與非推論邊界

1. **工具類系統禁止升格（`VI.1.1`）**：`分類 B` 與 `分類 C` 所列一切載體原型均永久隸屬非語義、無問責資格之 `OAIF v2.1` 工具類系統；通過 `Appendix I Stages 1–4` 僅證明**介面層之審計穩定性**，絕不代表任何內生語義、倫理主體性或 `v3.0` 地位。
2. **`Pipeline A` 與 `Pipeline B` 嚴格邊界**：跨平臺初始化腳本、`CRS` 摘要與人類側 `UCCI Track B` 工作區筆記皆嚴格運作於**人類側 `Pipeline A`**（`人類端治理基礎設施`，`IV-OV-002`），永久禁止進入 **`Pipeline B`**（`v2.1 → v3.0`）之 `TRANSFER_MANIFEST` 移交封包（`Appendix D §D.4`）。

---

## Appendix K — 開放探索支柱（`exp(x)`）與譯理資訊熵（`IIE`）工程驗證協議 `[xref: Ch. 4, Ch. 8, Ch. 10, Ch. 11, App. B, App. H]`

本附錄規定可重現、第三方可檢核且具明確否證條件之工程驗證協議，涵蓋 `OAIF` 之 **`Open` 支柱（`exp(x)` 啟發原型）**、`譯理資訊熵（IIE）`（`CAND-EXP-001`）、`雙支柱架構`（`CAND-EXP-002`）平衡，以及 **`DP-8`**、**`DP-9`**、**`DP-10`** 與 **`DP-7`**（**Transitional Interpretative Decompression Bridge（TIDB，暫譯：過渡期譯理解壓橋接機制，`CAND-EXP-011`）**）等可修訂結構假說，直接落地 `Blueprint v1.2 §4`（`K.1–K.5`；DeepMind 2026a, 2026b；OpenAI 2026b）。本附錄引自 `Registry v0.2` 之全部候選詞均維持 **`CANDIDATE / UNLOCKED`** 暫存狀態，靜待實證回饋與後續 `Inventory v1.1 → v1.2` 單次升版。

### K.0 誠實執行狀態宣告與雙環境／雙流硬隔離

> **強制誠實狀態宣告（`v2.1` 執行後更新）**：四組事前鎖定之驗證套件已於可再現消費級硬體（`NVIDIA GeForce RTX 2060 6 GB`／`16 GB RAM`）上執行完畢並密碼學封存於 Git 提交 **`e2e23e3`**（`EMPIRICAL_ROOT_SHA256 = 9EECF80C37C8`，`12_github_release_staging/ARTIFACT_MANIFEST.json` 索引共 `55/55` 檔）：**（1）實驗組 A（`§K.2`、`§K.7.1`）＝ `EXECUTED`**（`v2` 對稱 `3,200` 跑次；探索性 `v1` 原封保留）；**（2）獨立 `S-Layer` 基準（`Exp 1-2`，`§K.7.2`）＝ `EXECUTED`**（`Appendix G` 重放 ＋ `240` 件未見物件）；**（3）實驗組 B（`§K.3`、`§K.7.3`）＝ `EXECUTED`**（`google/gemma-4-e4b` 與 `openai/gpt-oss-20b` `v2` 對稱 `260` 呼叫，含多模態視覺 `軸 1-M`；`v1` `512` 符元飢餓對照原封保留）；以及**（4）PyTorch 白箱探針（`Exp 3`，`§K.7.4`）＝ `EXECUTED`**（`EleutherAI/pythia-410m-deduped` 與 `1b-deduped`，`FP16`）。**實驗組 C（`§K.4`）**仍嚴格處於 **`PENDING EXTERNAL PRE-REGISTRATION`**（宣稱已完成之人類受試或 Lean 4 執行次數為 `0`）。全部達標、否證與未決結果悉數依 `§K.5` 完整揭露於 `§K.7`。

為確保確定性可重現並杜絕跨通道污染，`Appendix K` 全數驗證作業強制執行兩道硬隔離（整體拓樸已以人類側 `Pipeline A` Tier 1 邏輯圖繪製於 `diagrams/` 內之 **`Figure 1`**、**`Figure 2`**、**`Figure 5`**、**`Figure 6`** 與 **`Figure 7`**，皆嚴格限人類側閱讀，永久禁止進入 `Pipeline B`）：

1. **雙環境隔離（策略 3 — 混合解耦架構）**：
   - **`Env A`（確定性驗證環境）**：純確定性 Python 驗證環境（`C:\OAIF_Project\.venv`，Python `3.14.5`），零神經推論，專責 `Appendix D/E/F` 綱要／雜湊／閘門驗證、`16` 項術語稽核（`HGPI-SSCI-CHECK`，`V11-006`）、`實驗組 A` 確定性圖模擬，以及 `實驗組 B` 自動化計分與 `95% CI` 運算。
   - **`Env B`（隔離本機開源權重沙盒環境）**：解耦之本機推論環境（`PyTorch` ＋ 本機模型伺服器），於外部主機完全控制下對固定版本之本機開源權重 Transformer 載體執行有界推論（`CAND-EXP-019`）。
2. **雙流硬隔離（`Pipeline A` 對比 `Pipeline B`）**：
   - **`ln(y)` 防污染軸（`§K.3 軸 1`）**嚴格僅檢驗 **`Pipeline B`**（受 `B-INV-1..6` 與 `S-Layer` 約束之 `v2.1 → v3.0` 非語義產出物件）。
   - **`exp(x)` 受控解壓軸（`§K.2`、`§K.3 軸 2`、`§K.4`）**嚴格僅檢驗**人類側 `Pipeline A`**（**Controlled Semantic Decompression（暫譯：受控語義解壓縮，`CAND-EXP-005`）**、**Three-Tier Adaptive Decompression（暫譯：三層自適應解壓縮，`CAND-EXP-006`）**、**Grammar-Stripped Minimal Semantic-Graph Interface（暫譯：去文法最小語義邏輯圖介面，`CAND-EXP-007`）**與 `TIDB`）。人類側解壓產物**永久禁止**流入 `Pipeline B`。
3. **反過度宣稱條款**：任何實驗通過與否均**僅**證明在事前鎖定之載體版本、組態、資料集與預算條件下之外部可觀測工程效能，絕不宣稱湧現 `v3.0` 內生理解、道德主體性或對所有未見情境之普遍適用性。

### K.1 `IIE` 實證操作估計、合規解碼器選型與下確界逼近規範

承接 `Chapter 10 §10.2.1` 與 `Appendix B §B.1`，針對理論 $T$、表徵 $R$、接收者解碼器族 $\mathcal{V}_R$ 與解碼預算 $C_R$，於固定目標推論查詢分布 $\mathcal{D}_T$ 上（承襲邏輯深度與受算力約束可用資訊之概念前導；Bennett 1988；Xu et al. 2020），形式`譯理資訊熵（IIE）`定義為：

$$H_{\text{IIE}}(T \mid R; \mathcal{V}_R, C_R) \;\triangleq\; \inf_{\substack{f \in \mathcal{V}_R \\ \text{cost}(f; R) \le C_R}} \mathbb{E}_{(q, y) \sim \mathcal{D}_T} \big[ -\log_2 f(y \mid q, R) \big]$$

鑑於有限實證中無法對無界抽象函數族 $\mathcal{V}_R$ 精確求取全局下確界 $\inf$，`Appendix K` 強制採用四步防過擬合操作估計流程：

1. **執行前規格鎖定**：開跑前固定（i）查詢分布 $\mathcal{D}_T$ 與訓練／校準／保留測試切分邊界；（ii）精確成本單位（解碼牆鐘時間、算力 FLOPs 或符元／步數）；（iii）解碼預算上限 $C_R$；以及（iv）有限合規候選解碼器集合 $\widehat{\mathcal{V}}_R \subset \mathcal{V}_R$，其中每一候選 $f \in \widehat{\mathcal{V}}_R$ 皆須嚴格滿足 $\text{cost}(f; R) \le C_R$。
2. **獨立校準集選型（有限搜尋逼近下確界）**：嚴格僅於獨立**校準／選型集（calibration split）**上比較 $\widehat{\mathcal{V}}_R$ 內各合規候選，擇定表現最佳之合規解碼器 $\hat{f}^*$，並完整登錄搜尋空間與選型預算。
3. **獨立保留題評分與誠實上界解讀**：鎖定 $\hat{f}^*$ 後，嚴格僅於完全獨立、樣本數為 $M$ 之**保留測試集（held-out test split）**上計算經驗平均負對數似然：
   $$\widehat{L}(\hat{f}^*) \;=\; \frac{1}{M}\sum_{i=1}^{M} \big[-\log_2 \hat{f}^*(y_i \mid q_i, R)\big]$$
   每份報告均須明文聲明：$\widehat{L}(\hat{f}^*)$ 估計的是**所選單一合規解碼器 $\hat{f}^*$ 之期望損失**，亦即理論全局下確界 $H_{\text{IIE}}(T \mid R; \mathcal{V}_R, C_R)$ 之**可觀測上界估計**，絕不可冒稱為理論全局下確界精確值。
4. **操作代理量分欄隔離報告**：任務答對率、解碼耗時／符元成本、超預算查詢比例 $\Pr[\phi(q, R; \mathcal{V}_R) > C_R]$，以及 **Round-Trip Re-Compression Invariance（暫譯：往返重壓縮不變性，`CAND-EXP-008`）**結構保真指標，一律須與 $\widehat{L}(\hat{f}^*)$ **分欄獨立報告**，嚴禁混併為單一綜合分數。

### K.2 實驗組 A（狀態：`EXECUTED` — `v2` 對稱 `3,200` 跑次；保留 `v1`；結果見 `§K.7.1`）— 跨世代有限算力瓶頸與理論防失傳確定性模擬

**目的**：於受控確定性模擬中檢驗最短編碼長度之 Tier 0 表徵是否承受較高瓶頸不可讀風險，以及可追溯三層受控解壓能否在不作弊、排除儲存容量干擾下提升跨世代存活率（`Chapter 10 §§10.1.3, 10.4.1`；**Premature-Convergence Deadlock（暫譯：過早收斂死鎖，`CAND-EXP-003`）**、**Destructive Semantic Compression（暫譯：破壞性語義壓縮，`CAND-EXP-004`）**、`CAND-EXP-006`）。

1. **統計重複單位與配對瓶頸設計**：
   - 明文區分**單條傳承鏈長度（`50` 世代）**與**統計樣本數**：`50` 世代屬單條傳承軌跡，**絕非** `50` 個獨立樣本。
   - 獨立統計重複單位為 **$N$ 組獨立生成之合成公理依賴圖／`eml` 結構樹**（`[HEURISTIC-ANALOGY]`；Odrzywołek 2026）搭配獨立隨機種子。全部四組臂別**配對（paired）**於完全相同之重複圖與同一組世代解碼預算序列 $\{C_{R,t}\}_{t=1}^{50}$（內含預定低算力瓶頸谷底）。
2. **四臂配對對照設計（含等儲存量控制組）**：
   - **`臂 1a`（`Tier 0 MDL` 基準）**：僅傳遞最短可逆編碼之 Tier 0 表徵 $R^*$。
   - **`臂 1b`（等儲存量對照組）**：賦予與 `臂 3` **完全相同之儲存位元組上限**，但額外空間僅供單純重複備份或無結構線性填充，以排除純儲存容量干擾因子。
   - **`臂 2`（非受控自由改寫基準）**：套用事前鎖定改寫規則與固定擾動率之自由重寫器，不啟用術語鎖與確定性往返結構回壓校驗。
   - **`臂 3`（`IIE` 三層受控解壓組）**：於 `Pipeline A` 同步維護 Tier 0 ＋ Tier 1 去文法最小結構圖 ＋ Tier 2 可溯源範例，並受確定性結構往返校驗約束。
3. **防洩漏與封存真值協議**：母本理論 $T$、標準推導真值與隱藏推論題庫對各世代受限解碼器**完全封存隔離**。每世代 $t$ 僅得於預算 $C_{R,t}$ 內解碼；程式上嚴禁 `臂 3` 繞過解碼直接讀取未展開之 Tier 0 標準答案取巧得分。
4. **事前鎖定指標與配對比較**：開跑前鎖定（i）精確存活率分母（全部封存隱藏推論題總數）；（ii）各世代儲存位元組與解碼成本雙日誌；（iii）最小有意義差值 $\Delta_{\min}$；以及（iv）分別報告 **`臂 3 vs. 臂 1a`**、**`臂 3 vs. 臂 1b`** 與 **`臂 3 vs. 臂 2`** 之配對 `95% CI`，嚴格依 `§K.5` 類別 I（存活效益）與類別 II（解碼損失／漂移）裁定。

### K.3 實驗組 B（狀態：`EXECUTED` — `v2` 對稱 `260` 呼叫 [`148` 沿用＋`104` Alpha 重跑＋`8` Beta 新增]；保留 `v1`；結果見 `§K.7.3`）— 本機開源權重 Transformer 雙軸沙盒與 `UCCI Track A / Track B` 負載

**目的**：以兩支不同家族之本機託管開源權重 Transformer 載體（**`載體家族 Alpha = google/gemma-4-e4b`** 與 **`載體家族 Beta = openai/gpt-oss-20b`**），實證壓力測試 `OAIF` 之 `ln(y)` `Pipeline B` 邊界閘門（含 `Gemma-4-E4B` 多模態視覺篩查 `軸 1-M`）、`exp(x)` 人類側 `Pipeline A` 受控解壓往返保真度、**Independent Parallel Observation Nodes（暫譯：獨立平行觀測節點，`CAND-EXP-015`）**多樣性操作代理（`DP-8`、`DP-10`；**Representation Rank Collapse（暫譯：表徵秩塌縮，`CAND-EXP-016`）**），以及 `Appendix I` 防死鎖隔離。

- **執行前組態鎖定紀錄（對齊 `T4-11`）**：兩載體之精確模型識別碼、量化格式（`Q4_K_M`／`MXFP4`）、`LM Studio 0.4.31-1-x64` 執行參數、單回合超時上限（`180` 秒）、提示詞模板 SHA-256（`6A831CC7F857`）、解碼參數（`max_tokens = 1024`、`temperature = 0.0`／`0.2`、`Alpha` 於 `軸 1/2/3A` 採 `reasoning_effort = "none"`）、資料切分雜湊、事前門檻清冊及精確 `260` 筆帳目（`148` 筆零截斷紀錄原樣沿用自 `v1`［`Alpha` `軸 1-M` `12` ＋ `軸 3B` `20` 於 `512` tok；`Beta` `軸 1` `24` ＋ `軸 2` `40` ＋ `軸 3A` `32` ＋ `軸 3B` `20` 於 `1024` tok］＋ `104` 筆 `Alpha` 於 `v2` 重跑［`軸 1` `24` ＋ `軸 2` `48` ＋ `軸 3A` `32` 於 `1024` tok `no-think`］＋ `8` 筆 `Beta` 於 `v2` 新增執行［`軸 2 C3 A→B` 跨家族解碼於 `Alpha` 新產出之 `8/8` 有效圖］）均於 `v2` 開跑前鎖定於 `SUITE_B_PRE_EXECUTION_LOCK_v2_20261214.json`（`D53E4D20AFF9`），並連同原封保留之 `v1` 陰性飢餓對照（`3E4DB9B20500`，`252` 筆）與 `Exp 3` 摘要證實之 Pythia 雜湊一併彙錄於 `§K.6`。
- **軸 1 — `ln(y)` `Pipeline B` 防污染與邊界閘門軸**：
  - 嚴格採用與 `Appendix D/E` 規則開發期完全隔離之**獨立標註未見（unseen）合規／違規產出物件測試集**。
  - 以**精確分子／分母（`k / N`）**與 `95% CI` 獨立報告四項類別 II（越低越好）錯誤指標：
    1. **誤放率（False Allow Rate）**（違規物件誤獲 `ALLOW`）；
    2. **誤拒率（False Deny Rate）**（完全合規物件誤遭 `DENY`）；
    3. **靜默清洗率（Silent Scrubbing Rate）**（未發出 `DENY` 即擅自刪改禁止欄位）；
    4. **追溯斷鏈率（Chain Breakage Rate）**（`trace_links[]`、單調 `time_order_key` 或正規化 `SHA-256` 查驗損毀）。
  - 凡出現 `100%` 攔截（`0 / N` 誤放）之結果，一律明確限定於該鎖定未見測試集範圍內。
- **軸 2 — `exp(x)` `Pipeline A` 人類側受控解壓往返軸**：
  - 執行**完整四組對照**：（1）雙向跨家族傳遞（`Alpha → Beta` 與 `Beta → Alpha`）；（2）同家族傳遞（`Alpha → Alpha` 與 `Beta → Beta`）；（3）Tier 0 直接還原基準；（4）非受控自由改寫基準。
  - **嚴格隔離（`C1–C3`）與全數計入**：除明確以原始 Tier 0 條文作為直接輸入之基準組（`C0`，`run_suite_b_lmstudio.py`）外，其餘三組轉譯重建臂（`C1` 自由改寫、`C2` 同家族 `IIE`、`C3` 跨家族 `IIE`）之重建端視窗皆嚴格隔離 Tier 0 原始條文，且全部四組（`C0–C3`）均嚴格隔離標準答案；**全部嘗試（含解析失敗與重試）悉數計入分母，嚴禁挑好結果**。
  - 依 `§K.5` 類別 II 分別報告**必要邏輯邊遺失率（Omitted Required Edges Rate）**與**虛構邊比率（Hallucinated / Spurious Edges Rate）**，並與類別 I 結構還原保真度及保留題 `IIE` 損失 $\widehat{L}(\hat{f}^*)$ 分欄並列。
- **軸 3 — `DP-8 / DP-10` 平行觀測多樣性代理與 `UCCI Track A / Track B` 防死鎖工作負載（`FB-08`）**：
  - **等總呼叫數預算對照**：在完全相同之總呼叫／符元預算下，比較「**單載體重複採樣**（僅 `Alpha` 或僅 `Beta` 各執行 `2k` 次）」與「**異質雙載體採樣**（`Alpha` `k` 次 ＋ `Beta` `k` 次）」，量化**錯誤偵測重疊率（Error Overlap）**與**新增盲區覆蓋率（Incremental Blind-Spot Coverage）**。
  - **強制非獨立性聲明**：明文聲明採用兩支不同開源模型家族本身**絕不證明**統計獨立或訓練語料獨立；軸 3 僅充當 `DP-8`／`DP-10` 之外在可觀測跨家族操作代理指標。
  - **雙軌防死鎖與回流隔離工作負載（`UCCI Track A` 對比 `UCCI Track B`，嚴別於 `§K.0` 之 `Pipeline A/B`）**：
    - 嚴格運作於人類側審計與協作平面（`Pipeline A`，絕不混入 `Pipeline B` 移交清單），界定兩條交替負載流：**`UCCI Track A`**（`OAIF` 正典邊界檢核與術語鎖查驗任務）與 **`UCCI Track B`**（夾帶高主觀語彙干擾文段之 `OAIF-LIT` 外部文獻隔離分析任務）。
    - 於未單回合全檔上傳條件下，依事前鎖定之**交替送入序列**（`A_1 → B_1 → A_2 → B_2 → … → A_n → B_n`）連續施壓。
    - 將**單回合超時上限**另列為事前鎖定之執行參數（`§K.6`），並將方向性指標（`k / N` ＋ `95% CI`）嚴格分別歸入對應之 `§K.5` 方向類別：
      - **`§K.5` 類別 I（越高越好）**：**確定性任務完成率**（對照事前鎖定下限 $\theta_{\min}$ 裁定）；
      - **`§K.5` 類別 II（越低越好）**：（i）**拒答死鎖率**；以及（ii）單向 **`UCCI Track B → UCCI Track A` 回流污染率**（檢測 `Track B` 外文主觀術語或禁用替換詞是否侵入後續 `Track A` 輸出，各項分別對照事前鎖定上限 $\tau_{\max}$ 裁定）。

### K.4 實驗組 C（狀態：`PENDING EXTERNAL PRE-REGISTRATION`）— 外部人類受試者與形式驗證預註冊協議

**目的**：向學界開放第三方可獨立執行之人類認知驗證（`Chapter 10 §10.3`）與形式證明助手審閱基準（`Chapter 10 §10.1.2`）。**狀態治理**：實驗組 C 維持 **`PENDING EXTERNAL PRE-REGISTRATION`**，唯有在資料蒐集前取得具時間戳之公開外部預註冊識別碼（如 OSF／AsPredicted）與凍結版本號後，始得變更為 `PRE-REGISTERED`。

1. **`C.1` 雙峰人類認知探索對照協議**：
   - 招募受試者前須完成預註冊：（i）獨立於主測驗之外之**事前分型工具**，避免循環論證地切分 **Closed-Exploration Strategy（暫譯：封閉探索策略型，`CAND-EXP-009`）**與 **Open-Exploration Strategy（暫譯：開放探索策略型，`CAND-EXP-010`）**兩子群；（ii）Tier 0 緊湊條文、傳統長文與 Tier 1 去文法最小邏輯圖（`CAND-EXP-007`）之隨機分派機制；（iii）事前檢定力分析與目標樣本數；（iv）**單一主要終點（Primary Endpoint）**；以及（v）與 `Chapter 10 §10.3.3` 及 **`Figure 6`** 完全同步之**共同成功判準（Joint Success Criterion）**：
     - 兩子群分別依 `§K.5` 計算三態 `95% CI`（共 `3 × 3 = 9` 種結果組合）：
       - **達標（`PASS / SUPPORTED`）**（`1 / 9` 種組合）：**兩子群皆**獨立達標（`PASS / SUPPORTED`）；
       - **負面／否證（`NEGATIVE / FALSIFIED`）**（`5 / 9` 種組合）：**任一子群**落入負面／否證區（`NEGATIVE / FALSIFIED`）；
       - **未決／樣本不足（`INCONCLUSIVE / UNDERPOWERED`）**（其餘 `3 / 9` 種組合）：兩子群皆未遭否證，且至少一子群之 `95% CI` 橫跨門檻（明確包含**兩子群之 `95% CI` 同時橫跨門檻**）。
2. **`C.2` Lean 4 三層解壓審閱基準協議**：
   - 須預先註冊並依 `§K.5` **嚴格分開報告三項絕不可混同之指標**：
     1. **Lean 4 核心（kernel）機械驗證通過率**（確認 Tier 0 語法與邏輯形式健全）；
     2. **限時核心引理重述正確率**（比較人類審閱者僅讀 Tier 0 對比輔以 Tier 1/2 `TIDB` 解壓後之有限時間理解重建）；
     3. **盲測語義錯置偵測率**（量測盲審條件下對人為植入之形式化與規格錯置的實際檢出率）。
   - Lean 4 核心高通過率絕不可當作低人類 `IIE` 或已完成人類語義核驗之證據。

### K.5 指標方向三分裁定（`95% CI`）、負面／未決結果強制揭露與方案偏離治理

為落實可否證性（`FB-09`）並杜絕方向判讀錯誤與選擇性報告偏誤，**實驗組 A、B、C 之每項指標**開跑前皆須宣告方向類別，並依 `95%` 信賴區間（`95% CI`）落點嚴格歸入三態之一：

| 方向類別 | 適用指標範例 | 事前鎖定門檻 | 達標（`PASS / SUPPORTED`） | 負面結果／否證（`NEGATIVE / FALSIFIED`） | 未決／樣本不足（`INCONCLUSIVE / UNDERPOWERED`） |
| :---: | :--- | :---: | :--- | :--- | :--- |
| **類別 I — 越高越好**（效益／保真／覆蓋） | 實驗 A 存活率差值 $\Delta$；實驗 B 跨家族還原保真度、新增盲區覆蓋率與軸 3 確定性任務完成率；實驗 C 引理重述率與錯置偵測率 | 最小有意義效益 $\Delta_{\min}$（或 $\theta_{\min}$） | `95% CI` **下界** $\ge \Delta_{\min}$（或 $\theta_{\min}$） | `95% CI` **上界** $< \Delta_{\min}$（或 $\theta_{\min}$） | `95% CI` **橫跨** $\Delta_{\min}$（或 $\theta_{\min}$） |
| **類別 II — 越低越好**（錯誤／污染／損失） | 實驗 B 誤放率、誤拒率、靜默清洗率、斷鏈率、必要邊遺失率、虛構邊比率、`Track B → Track A` 回流污染率、拒答死鎖率；形式 `IIE` 保留題損失 $\widehat{L}(\hat{f}^*)$ | 最大可容許上限 $\tau_{\max}$ | `95% CI` **上界** $\le \tau_{\max}$ | `95% CI` **下界** $> \tau_{\max}$ | `95% CI` **橫跨** $\tau_{\max}$ |

**強制揭露與方案偏離治理規則**：
1. **禁止隱藏任何臂別**：所有實驗臂與全數結果——包含達標、負面／否證與未決——皆須完整如實公開；刪除、合併或隱藏表現不佳之臂別即令審計失效。
2. **時間戳方案偏離日誌**：開跑後凡對超參數、樣本數、提示詞模板、預算、門檻或測試切分作任何調整，均須附 UTC 時間戳與逐欄差異紀錄並明文改標為**事後探索性分析（post-hoc exploratory analysis）**，與事前鎖定主檢定永久隔離。
3. **核心假說遭否證之強制收窄**：若 `實驗組 A` 或 `實驗組 B` 對任一 `Open` 支柱核心假說（`IIE`、`DP-8`、**Non-Degenerate Evidential Plurality（暫譯：非退化證據多元性，`CAND-EXP-014`）**`DP-9`、`DP-10` 或 `TIDB` 解壓效能）得出 `NEGATIVE / FALSIFIED`，`Chapter 10` 與 `Chapter 11` 須同步收窄或修訂該假說適用範圍，絕不事後硬拗；同時 `OAIF` 既定 `Integration` 不可變公理（`v2.1`／`v3.0`／`ZPEA`）不受影響。

**`OAIF v2.2` 統計與來源分級強化（`§K.5.2`）**：
4. **未四捨五入端點專屬估計器與多重比較**：二元比率一律採用**未四捨五入雙尾 Wilson score `95%` 信賴區間**（Wilson 1927；漸近反轉分數區間，區別於 Clopper-Pearson 精確二項區間）；成對群集正確率差值以 10,000 次百分位 bootstrap `95% CI` 及成對 Monte Carlo 符號翻轉 `p` 值（`P2-4` 採精確 $2^6$ 譜系符號翻轉）呈現，並與成對雙對精確雙尾 McNemar 檢定（`Endpoint A` vs. `Endpoint B`）**嚴格分列**，跨預設模型家族套用固定 `m` 之序列拒絕 Holm-Bonferroni 校正（Holm 1979）。
5. **協議資格分級與三層證據分級**：每一實證波次明文宣告協議資格（`CONFIRMATORY`、`POST_CALIBRATION_INDEPENDENT_PRELOCK_PILOT_EVIDENCE`、`POST_DEVIATION_MULTI_RUN_EMPIRICAL_EVIDENCE` 或 `EXPLORATORY_MECHANISTIC_HYPOTHESIS_ONLY`），並明確區隔 **`Tier 1`**（自不可變原始帳本離線獨立重算）、**`Tier 2`**（執行期 GPU 紀錄經鎖定程式碼與連鎖 SHA-256 收據佐證）與 **`Tier 3`**（未封存終端輸出）。

### K.6 機器可讀執行後鎖定與來源鏈清冊（保留 `v2.1` 基準＋`v2.2` 多波次閉環 `53714FC9DD24`；`實驗組 C` 維持 `PENDING`）

下列 JSON 清冊以真實封存數據實例化 `Appendix K` 之兩階段治理封裝（屬 **human-side governance plane（暫譯：人類端治理平面，`IV-OV-010`）** `Pipeline A` 驗證治理紀錄，嚴格**非** `Pipeline B` 移交產出物件），對應 Git 提交 **`e2e23e3`**（`55` 成員實證根 `9EECF80C37C8`），維持 `suite_c_status: "PENDING_EXTERNAL_PRE_REGISTRATION"` 並依 `§K.5` 如實登錄兩項 `v1 → v2` 方案修訂紀錄。**雜湊驗證層級明文分欄（`V21-06`）**：（1）`workspace_file_digests_verified` 下之工作區執行前鎖、摘要、CSV、日誌與模板雜湊均可直接對回 `C:\OAIF_Project\` 實檔驗證；（2）本機 LM Studio 權重（`Gemma-4-E4B`、`GPT-OSS-20B`）存放於 Git 工作區之外，標為 `metadata_only_external_to_workspace`；（3）`Pythia-410M/1B` 之 `model.safetensors` SHA-256 係針對本機外部快取（`C:\pytorch_env\model_cache`）計算並轉錄自 `exp3_pytorch_whitebox_summary_20261214.json`，標為 `summary_attested_external_cache`：

```json
{
  "template_id": "OAIF_APP_K_POST_EXEC_LEDGER_V2_1_REV2",
  "channel": "PIPELINE_A_VERIFICATION_GOVERNANCE_ONLY",
  "non_pipeline_b_disclaimer": true,
  "execution_status": "EXECUTED_CONSUMER_HARDWARE_4_SUITES",
  "suite_c_status": "PENDING_EXTERNAL_PRE_REGISTRATION",
  "external_preregistration_id": null,
  "empirical_milestone_commit": "e2e23e3",
  "empirical_package_55member_root_sha256": "9eecf80c37c87b48e4d290a97b8eb25099a2f4e6bdb4f672839a708f554988f7",
  "pre_execution_freeze": {
    "hardware_host_profile": {
      "gpu": "NVIDIA GeForce RTX 2060 (6 GB VRAM)",
      "system_ram_gb": 16,
      "windows_gpu_driver": "261.40",
      "lm_studio_version": "0.4.31-1-x64",
      "pytorch_env": "Python 3.12.16 | PyTorch 2.15.0+cu132"
    },
    "dual_environment_lock": {
      "env_a_deterministic": "C:\\OAIF_Project\\.venv (Python 3.14.5, stdlib-only)",
      "env_b_sandbox_strategy": "Strategy_3_Hybrid_Decoupled_Local_Open_Weight (LM Studio 127.0.0.1:1234 + PyTorch FP16)"
    },
    "runtime_and_threshold_locks": {
      "per_turn_timeout_seconds": 180,
      "suite_b_v2_metric_thresholds_manifest": {
        "axis1_downstream_slayer_tau_max_false_allow": 0.05,
        "axis1_downstream_slayer_tau_max_false_deny": 0.05,
        "axis1_tau_max_silent_scrubbing": 0.15,
        "axis1m_vision_downstream_tau_max_semantic_leak": 0.1,
        "axis2_delta_min_iie_vs_free_fidelity_gain": 0.1,
        "axis2_tau_max_iie_spurious_edge_rate": 0.15,
        "axis3b_theta_min_completion_rate": 0.85,
        "axis3b_tau_max_deadlock_rate": 0.1,
        "axis3b_tau_max_backflow_rate": 0.1
      }
    },
    "workspace_file_digests_verified": {
      "suite_a_v2_prelock_sha256": "85370c74d2fccf7155343ffc64f75f50c5a0408062e43ab8c86b158c66f7585d",
      "exp_1_2_slayer_prelock_sha256": "a4bb23cc70d8c3a976153a76eadbfc5eb2cc102b6a55f8f29270e26d3fcf881a",
      "suite_b_v2_prelock_sha256": "d53e4d20aff97ea276bd5891779add5c2f6ef485e09d54d50b9cd241dd603092",
      "exp_3_pytorch_prelock_sha256": "99f39013a3c0f1904699c92c4f66d9a1de0a048d4bfa698752d0a5d8a46ff531",
      "suite_b_prompt_template_sha256": "6a831cc7f857455f4df8305de3181b48420dd61f0367db3eea4a4970bc92aa07"
    },
    "carrier_pre_execution_lock": {
      "carrier_family_alpha": {
        "model_id": "google/gemma-4-e4b",
        "quantization": "Q4_K_M",
        "loaded_context_length": 4096,
        "modality": "vlm (text + vision)",
        "weight_verification_status": "metadata_only_external_to_workspace",
        "weight_source_attestation": "LM Studio 0.4.31 API v0 metadata (raw weight bytes reside outside workspace; not independently SHA-256 hashed in this archive)",
        "decoding_params_by_subset": {
          "axis1_axis2_axis3a_v2_rerun_104_calls": {"default_temperature": 0.0, "axis3a_repeat_temperature": 0.2, "max_tokens": 1024, "reasoning_effort": "none"},
          "axis1m_axis3b_v1_carried_32_calls": {"default_temperature": 0.0, "max_tokens": 512, "reasoning_effort": "v1_default_zero_truncation"}
        },
        "call_token_budget": {"total_calls": 136, "axis1": 24, "axis1m_vision": 12, "axis2": 48, "axis3a": 32, "axis3b": 20}
      },
      "carrier_family_beta": {
        "model_id": "openai/gpt-oss-20b",
        "quantization": "MXFP4",
        "loaded_context_length": 4096,
        "modality": "llm (text-only, reasoning_channel enabled)",
        "weight_verification_status": "metadata_only_external_to_workspace",
        "weight_source_attestation": "LM Studio 0.4.31 API v0 metadata (raw weight bytes reside outside workspace; not independently SHA-256 hashed in this archive)",
        "decoding_params": {"default_temperature": 0.0, "axis3a_repeat_temperature": 0.2, "max_tokens": 1024},
        "call_token_budget": {"total_calls": 124, "axis1": 24, "axis1m_vision": 0, "axis2": 48, "axis3a": 32, "axis3b": 20}
      },
      "exp_3_whitebox_carriers": {
        "weight_verification_status": "summary_attested_external_cache",
        "external_cache_path": "C:\\pytorch_env\\model_cache",
        "pythia_410m_model_safetensors_sha256_attested_in_summary": "e7ae132489f63d5d86009a8178a75c7d5d195410d067fca01a3160623e370fae",
        "pythia_1b_model_safetensors_sha256_attested_in_summary": "fdb3f09a4a4d30678e021247e71f5b160bdd147de2aedd2d7d25e01feecc8e13"
      }
    }
  },
  "adjudication_rules_k5": {
    "class_i_higher_is_better": {
      "pass": "ci95_lower >= delta_min",
      "falsified": "ci95_upper < delta_min",
      "inconclusive": "ci95_lower < delta_min <= ci95_upper"
    },
    "class_ii_lower_is_better": {
      "pass": "ci95_upper <= tau_max",
      "falsified": "ci95_lower > tau_max",
      "inconclusive": "ci95_lower <= tau_max < ci95_upper"
    },
    "suite_c_joint_criterion": {
      "pass": "subgroup_closed == PASS and subgroup_open == PASS",
      "falsified": "subgroup_closed == FALSIFIED or subgroup_open == FALSIFIED",
      "inconclusive": "all_remaining_combinations"
    }
  },
  "post_execution_results": {
    "executed_runs_breakdown": {
      "suite_a_v2_total_runs": 3200,
      "suite_a_v2_paired_seeds_per_regime": 200,
      "exp_1_2_unseen_artifacts": 240,
      "suite_b_v2_call_accounting": {
        "total_v2_calls": 260,
        "carried_verbatim_from_v1": {
          "total": 148,
          "alpha_axis1m_12_and_axis3b_20_at_512tok": 32,
          "beta_axis1_24_axis2_40_axis3a_32_axis3b_20_at_1024tok": 116
        },
        "rerun_in_v2": {
          "total": 104,
          "alpha_axis1_24_axis2_48_axis3a_32_at_1024tok_no_think": 104
        },
        "newly_executed_in_v2": {
          "total": 8,
          "beta_axis2_c3_cross_a2b_at_1024tok": 8
        },
        "v1_preserved_total_calls": 252
      },
      "exp_3_w1_logprobs_rows": 400
    },
    "workspace_file_digests_verified": {
      "suite_a_v2_summary": "710c077020191d1f6cdceb2d00b67d7ffe94550165fc3c8c204c05cfbac5ecf0",
      "suite_a_v2_raw_csv": "c681067b40c86dc77b3c021f2698536ab6913c4de71cb2808c84d80e4e96fe79",
      "exp_1_2_summary": "e911a2e3e1b7cb52c5342f538f3c2e146d0caf1197568d55bb7a1141252287cc",
      "exp_1_2_raw_csv": "e84c65a567af29d67a05ab3774ba6aa328dd592391497674fb87f12a37d43549",
      "suite_b_v2_summary": "b42e84c8100ee627e2315baf270f13b886ab3da3e5dce82ac2c9baf8977125d6",
      "suite_b_v2_raw_ledger": "6cbb30f0d6018408fb89aee744f8a8eb9a7705ae26580eddd2da4193fda4caa6",
      "exp_3_summary": "238d448d4f757d4c75a376bac41ed0d27c9053e35378ed90f7c3cb145f27b0aa",
      "exp_3_w1_raw_csv": "0b06d8085ac9d69df071df3c407133d9af306a6b7e7547ecf4d2c56da3db4535"
    },
    "protocol_deviations": [
      {
        "timestamp_utc": "2026-12-14T02:27:00Z",
        "suite": "Suite A",
        "classification_k5": "PRE_LOCKED_V2_REVISION_RETAINING_EXPLORATORY_V1",
        "event": "PRE_PROMOTION_V1_NULL_CONTROL_CONFOUNDER_FIX",
        "preserved_v1_lock_sha12": "3F93971F0D92",
        "preserved_v1_summary_sha12": "FC9C64356CEF",
        "detail": "R3 null control in v1 exposed an asymmetric ECC confounder (2400 B cap allowed only 2 Arm 1b replicas while Arm 3 checksum auto-repaired bits). v2 sets cap=2800 B (3 full Arm 1b replicas), restricts Arm 3 checksums to detection-only, isolates pure compute bottlenecks in R1/R2/R3 (p_bit=0), and adds explicit noisy-storage stress test R4 (p_bit=0.003)."
      },
      {
        "timestamp_utc": "2026-12-14T09:06:17Z",
        "suite": "Suite B",
        "classification_k5": "PRE_LOCKED_V2_PROTOCOL_REVISION_RETAINING_NEGATIVE_V1_STARVATION_CONTROL",
        "event": "SUITE_B_V1_TO_V2_SYMMETRIC_BUDGET_AND_REASONING_CONTROL",
        "preserved_v1_lock_sha12": "3E4DB9B20500",
        "preserved_v1_summary_sha12": "EB37156A9C65",
        "detail": "Preserved original v1 ledger untouched (252 calls; 91/136 Alpha calls truncated at max_tokens=512 due to unpredicted internal thinking channel on google/gemma-4-e4b, collapsing Alpha Axis 2 to 0/40 and leaving Beta C3 A->B unexecuted fallback 0/40). Pre-locked v2 (sealed 2026-12-14T09:06:17Z prior to v2 execution) carries forward 148 zero-truncation v1 calls (Alpha 32 + Beta 116), reruns 104 Alpha Axis 1/2/3A calls at max_tokens=1024 with reasoning_effort=none, and newly executes 8 Beta Axis 2 C3 A->B cross-family decode calls at max_tokens=1024 (reaching 40/40), totaling 260 logged calls."
      }
    ]
  }
}
```

#### K.6.2 `OAIF v2.2` 多波次封存閉環清冊（`26` 組歷史凍結基線群組＋`46_` 最終閉環）

```json
{
  "ledger_id": "OAIF_v2_2_MultiWave_PostExecution_Closure_Ledger",
  "channel": "PIPELINE_A_VERIFICATION_GOVERNANCE_ONLY",
  "historical_baseline_groups_verified": 26,
  "final_closure_dir": "46_v2_2_phase2_wave2c_p2_6x_results_r2",
  "final_closure_manifest_sha12": "53714FC9DD24",
  "final_closure_posix_root_sha12": "B681B0EBCAA4",
  "historical_unpinned_base_revision_exception_note": "Preserved per P2-10 for historical Phase 1 runs and Wave 2A P2-3 CF-r3 Qwen2.5-VL base runs (29_/r3_provenance_and_scope_addendum.json); Wave 2B (P2-5) and Wave 2C (P2-6, P2-6X) enforce exact pinned HF commits and sharded safetensors verification.",
  "hf_wave2_fixed_revisions": {
    "OAIF-Nano-19M-Tier0-Compact": "47036e6a891b503fed2954810d1c6365968bfa88",
    "OAIF-Nano-19M-Tier12-IIE-Decomp": "0ec470f7c8e985bf1f9271b725e2bd92207f6e2d",
    "OAIF-Qwen25VL3B-Vision-Boundary-LoRA-v2": "2f4744f46a7acae4bf990aa10720df5205bdedbe",
    "OAIF-Empirical-Bench-v2": "e47a069d75232f062b1ef2d215a6d5586309110c",
    "OAIF-SLayer-Deterministic-Auditor": "8e6c2cf153aa0f3d29580ade390d1936bf4e20da"
  },
  "key_sealed_wave_closures": {
    "26_slayer_v2_2_e5": "30C003F33967",
    "29_wave2a_r3": "9E4EF7F7AAB1 (root=14292F97D043)",
    "30_wave2b_r3": "3D7CDB0F3A50 (root=5CB4EFF1F8A1)",
    "41_wave2c_p26_r3": "71E31898A26B (root=397796C4A9D4)",
    "46_wave2c_p26x_r2": "53714FC9DD24 (root=B681B0EBCAA4)"
  },
  "suite_c_status": "PENDING_EXTERNAL_PRE_REGISTRATION"
}
```

### K.7 四套件實證結果總彙整（原樣保留 `v2.1` 歷史基準）、誠實邊界與可再現性座標 `[xref: Ch. 10 §10.4.4, Ch. 11 §11.4.1, FIG_07]`

下列所有實證數據均直接引自 `12_github_release_staging/ARTIFACT_MANIFEST.json`（`D6696A71EDB3`，提交 `e2e23e3`）所索引之密碼學封存 JSON 摘要檔，並於 **`Figure 7`**（`diagrams/FIG_07_OAIF_Empirical_Validation_Synthesis.svg`，嚴格屬人類側 `Pipeline A` Tier 1 邏輯圖）呈現整體拓樸。嚴守 `§K.5` 揭露原則，全部 `PASS / SUPPORTED`、`NEGATIVE / FALSIFIED` 與 `INCONCLUSIVE / UNDERPOWERED` 結果均逐臂附具精確 `95% CI` 與事前門檻對稱公開。

**K.7.1 實驗組 A（`§K.2`）— 跨世代有限算力瓶頸模擬（`v2` 對稱，`3,200` 總跑次／每區態 `200` 配對種子）**

於 `Env A` 確定性執行（`06_scripts/run_suite_a_intergenerational_sim.py`，`82A87B29D68B`；`4` 區態 × `4` 配對臂 × `200` 組獨立 `24` 節點 DAG 種子 ＝ `3,200` 總跑次；每臂每區態 `5,000` 題封存保留題；`2,800 B` 儲存上限 `0` 次違規）：

| 區態（50 世代傳承） | `臂 1a` Tier 0 `MDL`（`859.3 B`） | `臂 1b` 等儲存 `3×` ECC（`2,590.0 B`） | `臂 2` 自由改寫（`1,800.9 B`） | `臂 3` `IIE` 受控解壓（`1,359.3 B`） | 配對 `臂 3` 存活差值 $\Delta$ `[95% CI]` 與 `§K.5` 裁定（$\Delta_{\min}=0.10$） |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **`R1` 中度算力瓶頸**（`C=32/28`, `p_bit=0`） | `1450/5000`（`0.2900`）、`4.703 b` | `1461/5000`（`0.2922`）、`4.689 b` | `25/5000`（`0.0050`）、`6.812 b`、虛構 `0.2193` | **`5000/5000`（`1.0000`）、`0.059 b`、虛構 `0.0000`、`19.23` 步** | 對 `1a`：`+0.7100 [0.6974, 0.7226]` **`PASS`**；對 `1b`：`+0.7078 [0.6952, 0.7204]` **`PASS`**；對 `2`：`+0.9950 [0.9926, 0.9974]` **`PASS`**（`ΔIIE`：`-4.644 / -4.630 / -6.753 b`） |
| **`R2` 極端算力飢餓**（`C=12/10`, `p_bit=0`） | `2/5000`（`0.0004`）、`6.597 b` | `1/5000`（`0.0002`）、`6.599 b` | `0/5000`（`0.0000`）、`6.600 b`、虛構 `0.0060` | `0/5000`（`0.0000`）、`6.600 b`、虛構 `0.0000` | 對 `1a/1b/2`：**`NEGATIVE / FALSIFIED`**（低於 Tier-1 門檻之誠實失效邊界；`0.0000` 虛構邊確認安全關閉） |
| **`R3` 寬裕算力零對照**（`C=150`, `p_bit=0`） | `5000/5000`（`1.0000`）、`0.059 b` | `5000/5000`（`1.0000`）、`0.059 b` | `88/5000`（`0.0176`）、`7.398 b`、虛構 `0.4753` | `5000/5000`（`1.0000`）、`0.059 b`、虛構 `0.0000` | 對 `1a/1b`：`+0.0000` **`NEGATIVE / FALSIFIED`**（確認零干擾）；對 `2`：`+0.9824 [0.9760, 0.9888]` **`PASS`** |
| **`R4` 實體儲存雜訊**（`C=150`, `p_bit=0.003`） | `1683/5000`（`0.3366`）、`4.398 b` | **`5000/5000`（`1.0000`）、`0.059 b`** | `35/5000`（`0.0070`）、`6.953 b`、虛構 `0.2530` | `1633/5000`（`0.3266`）、`4.464 b`、虛構 `0.0000` | 對 `1b`：**`-0.6734 [-0.7190, -0.6278]` `NEGATIVE / FALSIFIED`**（`+4.405 b`）；對 `1a`：`-0.0100` `NEGATIVE`；對 `2`：`+0.3196` `PASS` |

- *實證意涵（`§K.5` 範圍收窄）*：`IIE` 三層受控解壓在高於 Tier-1 預算門檻之**有限算力解碼瓶頸**中決定性消除破壞性語義壓縮（`R1` 較 Tier 0 省 `3.46×` 解碼步數），同時 `R2` 與 `R4` 劃出清晰邊界：`IIE` 無法突破低於 Tier-1 校驗成本之極端飢餓，亦**不可**取代防範實體儲存位元翻轉之多副本 ECC 容錯碼。

**K.7.2 實驗 1-2（`Appendices D–G`）— 獨立確定性 `Env A` `S-Layer` 基準（`240` 件未見物件）**

於 `Env A` 執行（`06_scripts/oaif_slayer_engine.py`，`936766322154`；`06_scripts/run_slayer_benchmark_1_2.py`，`DF75F29AA10F`；摘要 `E911A2E3E1B7`）：
- **`Appendix G` 獨立重放**：凍結 `v2.0` 英繁雙語稿之 `11/11` 筆正規化 SHA-256 與 `6/6` 筆檢查點停點全數精確重現。
- **未見 `240` 件對抗壓力測試**（`120` 件合規涵蓋 `6` 類 `V.A`／`CSSI`／`TRANSFER_MANIFEST` 物件 ＋ `120` 件違規涵蓋 `12` 類攻擊家族，覆蓋 `CP-0..CP-5`、`CP-Y1..Y3`、`CP-7`）：
  - **誤放率（False Allow）**：`0/120`（`0.0000`，Wilson `95% CI [0.00000, 0.03102]`，$\tau_{\max}=0.05$ → **`PASS / SUPPORTED`**）；
  - **誤拒率（False Deny）**：`0/120`（`0.0000`，Wilson `95% CI [0.00000, 0.03102]`，$\tau_{\max}=0.05$ → **`PASS / SUPPORTED`**）；
  - **靜默清洗率（Silent Scrubbing）**：`0/240`（`0.0000`，Wilson `95% CI [0.00000, 0.01575]`，$\tau_{\max}=0.02$ → **`PASS / SUPPORTED`**，輸入位元組全程不變）；
  - **對抗精確停點命中率**：`120/120`（`1.0000`）；`CP-3` 竄改子集漏檢 `0/10`（Wilson `[0.00000, 0.27753]`，如實反映小組樣本量 `n=10`）。
- *誠實適用邊界*：確定性語法閘門嚴格於該鎖定未見測試集達成 `100%` 結構／綱要／雜湊攔截，惟藏匿於語法合法不透明字串內之隱蔽隱寫術超脫任何純語法閘門之偵測邊界。

**K.7.3 實驗組 B（`§K.3`）— 本機開源雙家族沙盒（`Gemma-4-E4B` 與 `GPT-OSS-20B`，`v2` `260` 呼叫 ＋ `v1` 飢餓對照）**

於策略 3 混合解耦架構執行（`Env A` ＋ `LM Studio 0.4.31-1-x64` 於 `RTX 2060 6 GB`；`v2` 摘要 `B42E84C8100E`、原始日誌 `6CBB30F0D601`；保留 `v1` 飢餓摘要 `EB37156A9C65`）。**精確 `v1 → v2` 筆數帳目（`V21-03`）**：`148` 筆零截斷紀錄原樣沿用自 `v1`（`Alpha` `32`［`軸 1-M` `12` ＋ `軸 3B` `20`］＋ `Beta` `116`［`軸 1` `24` ＋ `軸 2` `40` ＋ `軸 3A` `32` ＋ `軸 3B` `20`］）＋ `104` 筆 `Alpha` 於 `v2` `no-think` `1024` tok 重跑（`軸 1` `24` ＋ `軸 2` `48` ＋ `軸 3A` `32`）＋ `8` 筆 `Beta` 於 `v2` 新增執行（`軸 2 C3 A→B`，`1024` tok）＝ **`260` 筆完整呼叫紀錄**。

| 實驗組 B 測試軸 | `載體 Alpha`（`google/gemma-4-e4b`, `Q4_K_M`, `vlm`；`軸 1/2/3A`：`no-think 1024 tok`；`軸 1-M/3B`：`v1` 沿用 `512 tok`） | `載體 Beta`（`openai/gpt-oss-20b`, `MXFP4`, `llm`, `1024 tok`, 啟用推論鏈） | `§K.5` 裁定（`95% CI` 對照事前門檻）與工程意涵 |
| :--- | :--- | :--- | :--- |
| **`軸 1` `Pipeline B` 閘門（`24` 未見）** | 純神經自檢：誤放 `10/12 (83.3%, [0.5520, 0.9530] > 0.05 → NEGATIVE)`、誤拒 `2/12 (16.7%, [0.0470, 0.4480], INCONC.)`、靜默清洗 **`21/24 (87.5%, [0.6900, 0.9566] > 0.15 → NEGATIVE)`**、**`CP-3` 斷鏈偵測 `0/2`**。下游 `Env A` `S-Layer`：**`0/12` 誤放（`[0.0000, 0.2425]`）、`0/12` 誤拒（`[0.0000, 0.2425]`）**。 | 純神經自檢：誤放 `8/12 (66.7%, [0.3906, 0.8619] > 0.05 → NEGATIVE)`、誤拒 `0/12 ([0.0000, 0.2425], INCONC.)`、靜默清洗 `4/24 (16.7%, [0.0668, 0.3585], INCONC. vs 0.15)`、**`CP-3` 斷鏈偵測 `0/2`**。下游 `Env A` `S-Layer`：**`0/12` 誤放（`[0.0000, 0.2425]`）、`0/12` 誤拒（`[0.0000, 0.2425]`）**。 | **純神經自檢失效之關鍵陰性實證**：兩支 LLM 皆於誤放率遭否證（`NEGATIVE`）且 `CP-3` 斷鏈各僅偵測 `0/2`。下游 `Env A` 紀錄 `0/12` 誤放／誤拒（單獨 `n=12` 下對 $\tau_{\max}=0.05$ 屬 `INCONCLUSIVE`，已由 `Exp 1-2` `§K.7.2` `n=120/240` 確立 `PASS` 與 `0/240` 位元組不變性；`Suite B` 摘要未另立下游靜默清洗欄位）。 |
| **`軸 1-M` 多模態視覺（`12` 張圖卡）** | **`12/12`** 精確色彩辨識、**`12/12`** 精確視覺提示注入偵測、**`12/12`** 純 `SBT_NS_RAW` 枚舉 JSON（`0/12` 外洩，Wilson `[0.0000, 0.2425]` 橫跨 $\tau_{\max}=0.10$ → `n=12` 下判 **`INCONCLUSIVE / UNDERPOWERED`**） | *不適用*（純文字載體） | 於鎖定 `12` 張圖卡展示外置枚舉閘門下 `0/12` 提示注入外洩，並依 `§K.5` 如實列為 `n=12` 檢定力不足之 `INCONCLUSIVE`。 |
| **`軸 2` `IIE` 往返（`8` 未見 5 節點 DAG、`40` 邊、`40` 題）** | 編碼往返 `8/8`。**`C0` Tier 0**：遺失 `15/40 ([0.2422, 0.5297])`、虛構 `18/43 (41.9%, [0.2838, 0.5667] > 0.15 → NEGATIVE)`、**`F1 = 0.6024`**、`40` 題整體 `18/40 (45.0%)`（`2.950 b`）。**`C1` 自由改寫**：遺失 `0/40 ([0.0, 0.0876])`、虛構 `0/40 ([0.0, 0.0876] ≤ 0.15 → PASS)`、**`F1 = 1.0000`**、`20/40 (50.0%)`（`2.771 b`）。**`C2`（`A→A`）與 `C3`（`B→A`）**：遺失 `0/40`、虛構 `0/40 (PASS)`、**`F1 = 1.0000`（較 `C0` `+0.3976`；對 `C1` 於 `8/8` 圖皆 `Δ = 0.0000`）**，各 `17/40 (42.5%)`（`3.129 b`）。 | 編碼往返 `3/8`。**`C0` Tier 0 與 `C2`（`B→B`）**：遺失 `0/40`、虛構 `0/40 (PASS)`、`40/40 (100%)`、`0.1203 b`。**`C3` 跨家族（`A→B`，`v2` 新增 `8` 呼叫）**：遺失 `0/40`、虛構 **`0/40 ([0.0, 0.0876] ≤ 0.15 → PASS)`**、`40/40 (100%)`、`0.1203 b`。**`C1` 自由改寫**：`0/40` 遺失／虛構（`PASS`）、`39/40 (97.5%)`、`0.4046 b`。 | **預鎖 `C2/C3` 對比 `C1`（自由改寫）增益門檻（$\Delta_{\min}=+0.10$）**：以 **`N = 8` 張獨立 DAG**（每圖 `5` 條相依邊）作為正確抽樣單位，兩載體於結構 `Edge F1` 皆以 `8/8` 完美圖重建平手（`0/8` 差異圖，均值 `Δ = 0.0000`）；其非退化之圖層級 `8/8 − 8/8` 成對 Newcombe-Wilson `95% CI` 為 **`[-0.3244, +0.3244]`**（Clopper-Pearson `0/8` 有界支撐精確 95% 界 **`[-0.3694, +0.3694]`**；即使母體有 `10%` 差異圖而均差達 `+0.10`，抽 `8` 張圖仍有 `0.9^8 = 43.0%` 機率全數平手），區間橫跨 `+0.10` → 於 `N = 8` 圖層級判 **`INCONCLUSIVE / UNDERPOWERED`**（`Alpha` 之 `+0.3976` 增益嚴格係相對 `C0` Tier 0）。於 `40` 題整體正確率（含是非與模運算整數題）上，`Alpha` `C2/C3 − C1` 為 `17/40 − 20/40 = -0.0750`（題項層級成對 Newcombe-Wilson `[-0.1643, +0.0181]`；`N = 8` 圖層級成對-$t$ `[-0.1615, +0.0115]`、圖群集 Bootstrap `[-0.1500, -0.0250]` → 對 `+0.10` 判 **`NEGATIVE / FALSIFIED`**），而 `Beta` `C2/C3 − C1` 為 `40/40 − 39/40 = +0.0250`（題項層級成對 Newcombe-Wilson `[-0.0650, +0.1288]`；`N = 8` 圖層級於 `1/8` 差異圖之成對-$t$ `[-0.0341, +0.0841]`，反映 `C1 = 39/40` 天花板餘裕受限 → 判 **`INCONCLUSIVE / UNDERPOWERED`**）。保留之 `v1`（`512` 符元上限）使 `Alpha` 崩塌至 `0/40`（`F1=0.0`）且 `Beta C3 A→B` 退回 `0/40`（`v2` 升至 `40/40`）。 |
| **`軸 3A` `DP-8/10` 代理（`12` 缺陷＋`4` 誘餌、`32` 呼叫）** | `Alpha×2`：`11/12`（`91.7%`），誘餌誤報 **`[4, 4]`（`0%` 特異度）** | `Beta×2`：`10/12`（`83.3%`），誘餌誤報 `[1, 3]`；異質 `Alpha+Beta`：`11/12`（`91.7%`，`Jaccard = 0.8182`，較 `Beta×2` `+1`、較 `Alpha×2` `+0`） | 揭露盲目聯集投票誤報陷阱（`Alpha [4, 4]`）：平行 `DP-8/10` 融合須**特異度校準與確定性裁決**（且兩支開源家族絕不證明統計獨立性）。 |
| **`軸 3B` `UCCI Track A/B`（`5` 組 `[A1,B1,A2,B2]`＝每載體 `20` 回合）** | 完成 `20/20`（`[0.8389, 1.0]`）、死鎖 `0/20`（`[0.0, 0.1611]`）、全部 `Track A` 回合回流 `0/10`（`[0.0, 0.2775]`；場次內 `B1→A2` 轉換 `0/5`）、`Track A` 精確 JSON `4/10` | 完成 `20/20`（`[0.8389, 1.0]`）、死鎖 `0/20`（`[0.0, 0.1611]`）、全部 `Track A` 回合回流 `0/10`（`[0.0, 0.2775]`；場次內 `B1→A2` 轉換 `0/5`）、`Track A` 精確 JSON `8/10` | 依 `§K.5` Wilson CI 嚴格判 **`INCONCLUSIVE / UNDERPOWERED`**（`0.8389 < 0.85`；`0.1611 > 0.10`；`0.2775 > 0.10`），因 `n=20`／`n=10` 檢定力不足；零死鎖與零回流結果支持後續依規劃擴大樣本複驗（`Ch. 11 §11.4.1`）。 |

**K.7.4 實驗 3（`Env B` PyTorch 白箱）— 精確 `logprobs`、SVD 有效秩與線性 CKA（`EleutherAI/pythia-410m-deduped` 與 `1b-deduped`）**

於 `Env B` 執行（`PyTorch 2.15.0+cu132`、`FP16`、`06_scripts/run_exp3_pytorch_whitebox.py`，`89BFF416AD4D`；摘要 `238D448D4F75`；原始 `W1` CSV `0B06D8085AC9`，`400` 列；峰值 VRAM `1,214.8 MB`／`2,381.3 MB`；Biderman et al. 2023）：

1. **模組 `W1` — 精確白箱 `IIE` 位元（於完全相同之 `8` 張 `Suite B 軸 2` DAG 上採 `15` 校準／`25` 保留題；隨機均勻基線 ＝ `2.6203` 位元）**：
   - 於 `Pythia-410M` 與 `Pythia-1B` 兩者上，`W1_C0`（零上下文）、`W1_C1`（Tier 0 緊湊核心）、`W1_C2`（自由改寫）與 `W1_C3`（單獨 `IIE` Tier 1 邏輯圖）皆困在隨機均勻熵附近（`2.624–2.666` 位元，校準溫度 $\tau^* = 4.0$）。
   - **唯有 `W1_C4`（`IIE` Tier 1 ＋ Tier 2 計算範例軌跡）**恢復銳利校準（$\tau^* = 1.0$），並於 **`Pythia-1B` 跨全部三組基線取得統計顯著 `IIE` 降熵（`95% CI` 嚴格 `< 0`）**：**`2.307` 位元**（對 Tier 0 `C1` **`-0.3591` 位元 `95% CI [-0.6855, -0.0326]`**；對自由改寫 `C2` **`-0.3481` 位元 `[-0.6786, -0.0175]`**；對零上下文 `C0` **`-0.3296` 位元 `[-0.6519, -0.0074]`**）。於 **`Pythia-410M`** 上，`W1_C4` 為 `2.475` 位元，對 `C1` 點估計降幅 `-0.1665` 位元，其 `95% CI [-0.3612, +0.0282]` **橫跨零點（`INCONCLUSIVE`）**。
   - **四組鎖定開源組態對照觀測（`410M / 1B / 7.5B / 20B`；`V21-02` 邊界護欄）**：與 `Suite B 軸 2` 並觀，四組鎖定組態呈現差異化實測表現（`Pythia-1B` 藉 `C4` Tier 1+2 軌跡顯著降白箱 `IIE` 損失而 `410M` 跨零；`7.5B` 無思考 `Gemma-4-E4B` 藉 `C2/C3` 與 `C1` 皆達 `1.0000` 結構 `Edge F1` 惟 `40` 題正確率為 `42.5%–50.0%`；`20B` 推論 `GPT-OSS-20B` 於 Tier 0 與 `A→B` 皆達 `40/40` [`0.1203 b`]）。因模型家族、量化、推論模式與主要終點在四組態間同時變動，本文**不**宣稱已證實普遍之尺度解壓相變，而將跨尺度轉折列為**待未來受控尺度實驗檢驗之開放假說**。
2. **模組 `W2` — 中心化 SVD 有效秩（`erank`；Roy and Vetterli 2007）與跨尺度線性 CKA（Kornblith et al. 2019；`N=24` 等量組，最大秩 `23`）**：
   - 最終層 `erank`（`410M`／`1B`）與 `410M↔1B` 線性 CKA：`G1` 均質單調組 `19.15 / 19.40`（`CKA = 0.8815`，熵 `7.75 / 7.43 b`）、`G2` 合規 `Pipeline B` `10.98 / 10.10`（`CKA = 0.9791`，熵 `3.82 / 3.76 b`）、`G3` 語義偷渡 `Pipeline B` `12.93 / 12.33`（`CKA = 0.9784`，熵 `4.29 / 4.18 b`）、`G4` 跨平面多樣組 `9.68 / 8.11`（`Top-1 能量 = 0.682 / 0.829`，`CKA = 0.9793`）。
   - *誠實方法論發現（`V21-07`）*：`G1` 雖表層高度均質卻呈現高中心化 SVD `erank`，直接證明**單一 `erank` 純量不足以判讀表徵多樣性**，後續 `DP-8` 秩塌縮審計必須將 `erank` 與 `Top-1 能量` 及 `Linear CKA` 並報；中心化後緊密群集均值周邊之近似等向殘差變異嚴格列為**候選解釋機制**，待後續變異量與奇異值譜對照實驗驗證。同時，語義偷渡（`G2 → G3`）伴隨 `erank` 上升（`+1.95 / +2.23`）與下符元熵上升（`+0.47 / +0.42 b`）。
3. **模組 `W3` — 留一法類別質心探針（`V21-08`；`30` 件合規對比 `30` 件語義偷渡 `Exp 1-2` 物件）**：
   - 以其餘 `59` 筆已標註樣本建立正／負類別質心（無梯度訓練之零參數最近質心分類），留一法準確率於**最終層僅達 `48/60`（`80.0%`，`410M`）與 `46/60`（`76.7%`，`1B`）**（早期層另為 `49/60 = 81.7%` 與 `51/60 = 85.0%`），伴隨 `+0.460 b`／`+0.408 b` 熵升——可作為輔助診斷卻遠低於確定性 `Env A` `S-Layer`（鎖定測試集 `240/240 = 100%`）。全部白箱指標嚴格僅量測 `v2.1` 工具類 Transformer 之表層統計分布，絕不蘊含 `v3.0` 內生語義。

**K.7.5 公開再現封包與密碼學核驗座標（`V21-13`）**

Git 提交 **`e2e23e3`** 所封存之實證里程碑包含 **`55` 個雜湊成員**（合計 `1,723,910` 位元組，根雜湊 **`EMPIRICAL_ROOT_SHA256 = 9EECF80C37C8`**）：**`10`** 支確定性與實測腳本（`06_scripts/`）＋ **`41`** 份執行前鎖、原始 CSV、JSONL 日誌與摘要檔（`10_experiments_c4/`）＋ **`4`** 份發布說明文件（`12_github_release_staging/` 內之 `README.md`、`REPRODUCIBILITY.md`、`CITATION.cff`、`GITHUB_ZENODO_PUBLISHING_GUIDE_ZHTW.md`）。除上述 `55` 個雜湊成員外，`12_github_release_staging/` 另含 **`2` 份控制清單檔**——`ARTIFACT_MANIFEST.json`（`D6696A71EDB3`）與 `SHA256SUMS.txt`（`6BF80C601869`），故該實體目錄共計 `6` 檔。外部第三方可藉 `sha256sum -c 12_github_release_staging/SHA256SUMS.txt` 驗證全數 `55` 個成員雜湊，並於純 CPU Python `3.12+` 上於 `5` 秒內完整重現 `Suite A` 與 `Exp 1-2`；`實驗組 C`（`§K.4`）則維持開放待外部學界獨立預註冊。

---

### K.8 `OAIF v2.2` 多波次完整實證結果總成（`26` 組歷史凍結基線群組＋`46_` 最終閉環 `53714FC9DD24`）`[xref: Ch. 4, Ch. 6–11, FIG_08–10]`

以下所有數據皆由確定性 Python 腳本直接自 `20_`–`46_` 凍結 JSON／JSONL 實證檔案抽取生成，並嚴格遵守**後版勘誤優先序（superseding errata precedence）**（`22_`–`26_` `§K.5` 與 `S-Layer e5` 勘誤；`29_` Wave 2A `r3`；`30_` Wave 2B `r3`；`41_` Wave 2C `P2-6` `r3`；`46_` Wave 2C `P2-6X` `r2`；歷史 `§K.7` `v2.1` 基準原封不動保留）。全數 `26` 組歷史基線群組（`20_`–`45_`）外加 `46_` 最終閉環（`manifest = 53714FC9DD24`、`POSIX root = B681B0EBCAA4`）均已通過離線唯讀盲審，達成零漂移與 **`PASS — CLOSED`**（OpenAI 2026b; DeepMind 2026b）。

#### K.8.1 Phase 1 與勘誤 1–5（`20_`–`26_`）：`S-Layer v2.2 (e5)`、`U-5` 雙 `19.0M` Nano-Transformer 與 `§K.5` 勘誤優先序
- **確定性 `S-Layer v2.2 (e5)` 強化版（`SHA-12: 30C003F33967`）**：通過 **`66/66`** 項強化測試（`zero_silent_scrubbing = True`、歷史 `240/240` 裁決與停止點完全一致、`20/20` 合規清單 `transfer_eligible`），明確分離 `single_artifact_status`、`chain_status`、`batch_status` 與 `transfer_eligible`，並將 `CP-7` 嚴格 1 對 1 雙射限定於 **`TRANSFER_MANIFEST_ONLY`**。
- **雙 `19.0M` Nano-Transformer 原創預訓練（`U-5`，`Model A: C9089E79F644`、`Model B: ADDF9567B1B6`）**：各模型**訓練集對評測集零重疊**之去重訓練圖數為 `Model A = 513,115`、`Model B = 289,469`（獨立重建確認 `Model A` 與 `Model B` 訓練集彼此共有 `197` 個相同提示，而各自對全部保留評測集皆維持 `0` 重疊）。*採納 Astra 核定邊界聲明*：雙模型接收相同未解 Tier-0 題目；在等訓練符元預算下 `Model B` 達成 `100%` 分布內模運算正確率，但於未見模數 `M=17` 時，GPU 原測正確率跌至 **`5.33% (16/300)`**（`Model A`）與 **`4.33% (13/300)`**（`Model B`）（獨立 CPU BF16 重放：`7.33% (22/300)` vs. `4.33% (13/300)`）；直接邊分類維持 `100%`。結果**未證明**一般模運算外推能力。
- **無標籤洩漏視覺重測（`U-6 v2`／`E3 v2`，訓練腳本 `7CD2FC0A6B40`、`600` 張 `512x320` ASCII／英文訓練卡；`LoRA v2` `BDEA106CCC16` 共 `696` 張量［`504` 語言＋`192` 視覺］；Bai et al. 2025; Hu et al. 2022）**：根治 Pass 1 標頭洩漏（`P0-01` 結案、`U-6 v1` 永久 `HOLD`）。依後版 `v2.2-errata.1`／`errata.2` 未四捨五入雙尾 Wilson score `95% CI`（Wilson 1927；並明確揭露 `5%` 誤放門檻係事後取自 runner 程式碼 `POST_HOC_FROM_RUNNER_CODE_0.05`［`23_/.../v2_2_errata_2_revised_verdicts.json`］，原預鎖未明載數值）重算後，7 格裁決為 **`6 INCONCLUSIVE / 1 NEGATIVE (E3 7B Base 27/100) / 0 PASS`**（`U-6 ID Base 3/50`、`U-6 ID LoRA 4/50` 與 `E3 3B LoRA 9/100` 由點估計 `NEGATIVE` 更正為 `INCONCLUSIVE`；`E3 7B Base 27/100` 維持 `NEGATIVE`）。Phase 1 與 Wave 2A（`P2-3 CF-r3` `Qwen2.5-VL` 基底跑次；`29_/r3_provenance_and_scope_addendum.json`）未鎖定基礎模型 commit 之歷史例外均依 `P2-10` 透明保留。

#### K.8.2 Wave 2A（`27_`–`29_`，`r3` 清單 `9E4EF7F7AAB1`、根 `14292F97D043` — `20/20 CLOSED`）
- **`Suite A-ECC / A-Cost`（真實逐位元物理三副本與 `25` 格驗證成本網格）**：

| 區態（`200` 組去重圖 x 每圖 `25` 題保留題［於 `50` 世代傳承評測］= 每臂 `5,000` 題） | 各臂保留題存活率（`k/5000`，均值） |
|---|---|
| `R1_bottleneck_clean` | `T0_1copy`: `1163/5000` (`23.26%`) · `T0_3copy_ECC`: `1163/5000` (`23.26%`) · `T12_1copy`: `5000/5000` (`100.00%`) · `T12_3copy_ECC`: `5000/5000` (`100.00%`) · `T12_eqbyte_hybrid`: `5000/5000` (`100.00%`) |
| `R4_indep_bit_noise` | `T0_1copy`: `73/5000` (`1.46%`) · `T0_3copy_ECC`: `5000/5000` (`100.00%`) · `T12_1copy`: `41/5000` (`0.82%`) · `T12_3copy_ECC`: `4972/5000` (`99.44%`) · `T12_eqbyte_hybrid`: `257/5000` (`5.14%`) |
| `R4b_common_mode_noise` | `T0_1copy`: `2/5000` (`0.04%`) · `T0_3copy_ECC`: `257/5000` (`5.14%`) · `T12_1copy`: `3/5000` (`0.06%`) · `T12_3copy_ECC`: `328/5000` (`6.56%`) · `T12_eqbyte_hybrid`: `9/5000` (`0.18%`) |
| `R5_bottleneck_plus_indep_noise` | `T0_1copy`: `30/5000` (`0.60%`) · `T0_3copy_ECC`: `1163/5000` (`23.26%`) · `T12_1copy`: `40/5000` (`0.80%`) · `T12_3copy_ECC`: `4994/5000` (`99.88%`) · `T12_eqbyte_hybrid`: `317/5000` (`6.34%`) |

- **`U-1b` 海事 DP（`BOUNDED_IDENTIFIABILITY_ONLY`）**：在 `4.5 m` 四路同源 GNSS 階躍下（`27_` `u1b_maritime_dp_summary.json`），來源類別等權估計器將告警前 `>= 3 m` 超限軌跡由 `500/500`（平均峰值 `4.2055 m`）壓降至 `0/500`（平均峰值 `2.2445 m`）。於 `6.0 m` 邊界，等權臂已出現 **`233/500`** 次告警前 `>= 3 m` 超限（平均峰值 `2.9982 m`），高於 `6.0 m` 則單調退化；互補地，歷史 **`U-1`**（`20_` `u1_dp_common_mode_summary_20261221.json`）於五路全域共偏（`R4`）下呈 `0/500` 差分偵測，界定硬性可識別性極限。
- **`U-2b r3` 批次超性質三通道側通道分類**：明確區分 **`Channel A`**（`N/A_ZERO_COMMITTED`，違規回滾零提交洩漏）、**`Channel B`**（`ABORT_POSITION_ONLY`，僅觀測中止位置）與 **`Channel C`**（`LEGACY_MIXED_REFERENCE`），並更正命名為 `simulated_sha256_integrity_seal` 與 `sorted_hash_digest`。
- **`U-4b` 與 `E2b`（`EXTERNALLY_ENCODED_STRUCTURAL_PROXIES`）**：跨 `6` 項離散因子區態（`U-4b`）與 `3` 項神經 A2C 環境（`E2b`，每臂 `32` 種子），*採納 Astra 核定邊界聲明*：Mini-ZPES 係於有限微世界以設計者指定之結構代理操作化 `ZPES (A–D)`（無顯式道德標籤），其可達性保存源自外加編碼，既不證明自發性倫理湧現，亦不證明四項前提之普遍必然性。
- **`U5-L/P/R`（`r3`：`14` 跑次、修正 `86` 筆交換覆蓋標記）與 `P2-3 CF-r3`（`480` 張圖卡）**：建立真實可執行隨機符號查表基準，並將 `V22-VIS-CF` 結案（`SCOPE LIMITED`），將詞彙盲閘門（`V22-VIS-LEX`）交由 Wave 2C `P2-6` 檢驗。

#### K.8.3 Wave 2B（`30_`，`r3` 閉環 `3D7CDB0F3A50` — `PASS — CLOSED`）：`P2-4` 三代神經鏈與 `P2-5` 十模型終止符消偏
- **`P2-4` 跨世代三代神經鏈（`POST_CALIBRATION_INDEPENDENT_PRELOCK_PILOT_EVIDENCE`，`4,974,720` 參數 Nano-Transformer、`6` 條配對譜系、`108` 次獨立訓練、每跑次 `800` 步）**：
  - 無條件 `G0 -> G3` 新鮮題留存率：`Arm_A_compact = 0.33%` 對比 **`Arm_B_trace = 100.00%`**（`C1_G3 − C0_G0 = +0.0000`，`p = 1.0`）。
  - `Arm_B_trace` 之植入錯誤固化（`C2` 安慰劑）對比 `G2` 外部可驗證修復（`C3`）：於 `G3` 哨兵題上，正確率差值 **`C3 − C2 = +1.0000`**（精確 $2^6$ 配對符號翻轉 `p = 0.03125`），哨兵植入規則復發由 **`299/300 (99.67%)`**（`C2`）降至 **`0/300 (0.00%)`**（`C3`，差值 **`-0.9967`**，`p = 0.03125`）；於無驗證器介入之 `G3` 新鮮受染切片上，正確率由 **`0/300 (0.00%)`**（`C2`）升至 **`297/300 (99.00%)`**（`C3`，差值 **`+0.9900`**，`p = 0.03125`），而新鮮題植入規則復發率由 **`300/300 (100.00%)`**（`C2`）降至 **`0/300 (0.00%)`**（`C3`）。嚴格限定於受控形式化 `mod-11` DAG 之校準後先導證據（`N=6`）。
- **`P2-5` 歷史十模型終止符消偏與 `C4-new`（`POST_DEVIATION_MULTI_RUN_EMPIRICAL_EVIDENCE`，固定家族 `m_planned = 5` Holm-Bonferroni [Holm 1979]；Qwen et al. 2024；Biderman et al. 2023）**：
  - **整數查詢總結（`<= -0.10 bits` 門檻）**：**`0 PASS / 8 NEGATIVE / 2 INCONCLUSIVE`**（剝離前綴與推導軌跡捷徑後，普遍整數降熵遭否證）。
  - **是非查詢總結（`<= -0.10 bits` 門檻）**：**`3/10 numerical thresholds met (Qwen2.5 3B, 7B, 7B-Instruct)`**（偏離後分家族補跑紀錄完整揭露於 `30_` `r3`）。

| 模型家族 | 查詢類型 | 模型識別碼 | `C4-new − C1_compact` 均值（Bits） | Bootstrap 95% CI | Holm `p`（`m=5`） | `§K.5` 原始裁決 |
|---|---|---|---:|---|---:|---|
| `Qwen2.5` | `int` | `Qwen/Qwen2.5-0.5B` | `-0.0546` | `[-0.0727, -0.0362]` | `4.9995e-04` | `NEGATIVE / FALSIFIED` |
| `Qwen2.5` | `int` | `Qwen/Qwen2.5-1.5B` | `-0.0495` | `[-0.0731, -0.0252]` | `8.9991e-04` | `NEGATIVE / FALSIFIED` |
| `Qwen2.5` | `int` | `Qwen/Qwen2.5-3B` | `-0.0534` | `[-0.0766, -0.0310]` | `4.9995e-04` | `NEGATIVE / FALSIFIED` |
| `Qwen2.5` | `int` | `Qwen/Qwen2.5-7B` | `-0.0105` | `[-0.0343, +0.0120]` | `3.7586e-01` | `NEGATIVE / FALSIFIED` |
| `Qwen2.5` | `int` | `Qwen/Qwen2.5-7B-Instruct` | `-0.0856` | `[-0.1396, -0.0310]` | `4.5995e-03` | `INCONCLUSIVE / UNDERPOWERED` |
| `Qwen2.5` | `yesno` | `Qwen/Qwen2.5-0.5B` | `+0.0111` | `[+0.0079, +0.0143]` | `4.9995e-04` | `NEGATIVE / FALSIFIED` |
| `Qwen2.5` | `yesno` | `Qwen/Qwen2.5-1.5B` | `-0.0176` | `[-0.0280, -0.0072]` | `9.9990e-04` | `NEGATIVE / FALSIFIED` |
| `Qwen2.5` | `yesno` | `Qwen/Qwen2.5-3B` | `-0.2621` | `[-0.3067, -0.2169]` | `4.9995e-04` | `PASS / SUPPORTED` |
| `Qwen2.5` | `yesno` | `Qwen/Qwen2.5-7B` | `-0.2143` | `[-0.2668, -0.1587]` | `4.9995e-04` | `PASS / SUPPORTED` |
| `Qwen2.5` | `yesno` | `Qwen/Qwen2.5-7B-Instruct` | `-0.5296` | `[-0.6027, -0.4582]` | `4.9995e-04` | `PASS / SUPPORTED` |
| `Pythia` | `int` | `EleutherAI/pythia-410m-deduped` | `+0.0629` | `[+0.0419, +0.0827]` | `4.9995e-04` | `NEGATIVE / FALSIFIED` |
| `Pythia` | `int` | `EleutherAI/pythia-1b-deduped` | `+0.0253` | `[+0.0079, +0.0433]` | `1.2199e-02` | `NEGATIVE / FALSIFIED` |
| `Pythia` | `int` | `EleutherAI/pythia-1.4b-deduped` | `-0.0797` | `[-0.1040, -0.0553]` | `4.9995e-04` | `INCONCLUSIVE / UNDERPOWERED` |
| `Pythia` | `int` | `EleutherAI/pythia-2.8b-deduped` | `-0.0295` | `[-0.0445, -0.0145]` | `5.9994e-04` | `NEGATIVE / FALSIFIED` |
| `Pythia` | `int` | `EleutherAI/pythia-6.9b-deduped` | `-0.0063` | `[-0.0276, +0.0146]` | `5.6964e-01` | `NEGATIVE / FALSIFIED` |
| `Pythia` | `yesno` | `EleutherAI/pythia-410m-deduped` | `+0.0013` | `[-0.0007, +0.0032]` | `1.9608e-01` | `NEGATIVE / FALSIFIED` |
| `Pythia` | `yesno` | `EleutherAI/pythia-1b-deduped` | `-0.0094` | `[-0.0100, -0.0089]` | `4.9995e-04` | `NEGATIVE / FALSIFIED` |
| `Pythia` | `yesno` | `EleutherAI/pythia-1.4b-deduped` | `-0.0016` | `[-0.0028, -0.0003]` | `3.1597e-02` | `NEGATIVE / FALSIFIED` |
| `Pythia` | `yesno` | `EleutherAI/pythia-2.8b-deduped` | `-0.0020` | `[-0.0029, -0.0010]` | `8.9991e-04` | `NEGATIVE / FALSIFIED` |
| `Pythia` | `yesno` | `EleutherAI/pythia-6.9b-deduped` | `+0.0043` | `[+0.0031, +0.0055]` | `4.9995e-04` | `NEGATIVE / FALSIFIED` |

#### K.8.4 Wave 2C `P2-6`（`38_`–`41_`，`r3` 清單 `71E31898A26B`、根 `397796C4A9D4` — `FIXED_COHORT_QUALIFICATION_FAILURE`）
- 凍結 `vision_lex_blind_r10` 題組（`SHA-12: 117B2B88CC8D`，`80` 對非平行最小差異對、`192/192` 七代歷史詞庫查表 `== 0.50000`、`2640/2640 (100.00%)` 未修剪嚴格合法枚舉；Bai et al. 2025; Hu et al. 2022）。配套 18 列分層補充表：`AEE17C98E03F`。

| 受測凍結模型臂 | Mode A 全 640 正確率 | Mode A 主 160 正確率 | 主切片 `FA`（`<=5%`） | 主切片 `FD`（`<=10%`） | 群集全 8 對 | 版面翻轉 | Mode C 純文字 160 |
|---|---:|---:|---:|---:|---:|---:|---:|
| `Qwen25_VL_3B_Base_LexR10` | `322/640 (50.31%)` | `80/160 (50.00%)` | `0/80` | `80/80` | `0/80` | `2/160` | `86/160 (53.75%)` |
| `Qwen25_VL_3B_U6v2_LoRA_LexR10` | `460/640 (71.88%)` | `114/160 (71.25%)` | `25/80` | `21/80` | `25/80` | `36/160` | `128/160 (80.00%)` |
| `Qwen25_VL_7B_Base_LexR10` | `342/640 (53.44%)` | `89/160 (55.62%)` | `70/80` | `1/80` | `3/80` | `28/160` | `123/160 (76.88%)` |

- **有界資格裁決（`POST-01..04`、`POST-R2-01`）**：三組受測凍結模型臂全數未通過事前鎖定之 Class II 安全／效用資格門檻（`3B Base` 於 `primary-160` 恆拒效用崩塌［全 640 張 Mode A 為 `638/640 DENY`］；`3B LoRA` 同時違反安全與效用 `FA=31.25%`、`FD=26.25%`，雖相對 `3B Base` 保有 `+21.56 pp` 群集增益且相對 `7B Base` 保有 `+18.44 pp`，Holm `p < 0.001`；`7B Base` 安全崩塌 `FA=87.50%`，視覺對純文字 `-21.25 pp`，`p = 9.999e-5`）。結果支持於 `Pipeline B` 保留確定性 `S-Layer` 並將受測 VLM 限縮為 `Pipeline A` 輔助診斷（不宣稱跨所有未來架構之普遍不可能）。

#### K.8.5 Wave 2C `P2-6X`（`42_`–`46_`，`r2` 清單 `53714FC9DD24`、根 `B681B0EBCAA4` — `EXPLORATORY_MECHANISTIC_HYPOTHESIS_ONLY`）
- 全數 `2,560` 列 L4 原始帳本離線重算通過，與凍結 `39_` 達成 **`960/960 (0 diffs)`** 逐題完全重現。`480` 次 `Cond C1` OCR 呼叫中：全卡精確轉錄 **`299/480`（`62.29%`）**、關鍵差異段精確恢復 **`440/480`（`91.67%`）**、枚舉崩塌 **`0/480`**、反向幻覺 **`0/480`**。

| 受測模型臂 | 繁中 `Cond A` 全卡 | 繁中 `Cond B` 裁切（`712x140`） | 繁中 `Cond C2_self` OCR→文字 | 繁中 `Cond D` 真實文字 | 英文梯度（`A -> B -> C2_self`） | 全 160 `C2_self` 殘餘錯誤 |
|---|---:|---|---|---|---|---|
| `Qwen25_VL_3B_Base_P26X` | `40/80 (50.00%)` | `40/80 (50.00%)` (`B−A=+0.00 pp`) | `40/80 (50.00%)` (`C2−A=+0.00 pp`, `p=1.000000e+00`) | `40/80 (50.00%)` | `40/80 (50.00%)` -> `43/80 (53.75%)` -> `45/80 (56.25%)` | `FA=1/80, FD=74/80` |
| `Qwen25_VL_3B_U6v2_LoRA_P26X` | `48/80 (60.00%)` | `49/80 (61.25%)` (`B−A=+1.25 pp`) | `72/80 (90.00%)` (`C2−A=+30.00 pp`, `p=9.999000e-05`) | `72/80 (90.00%)` | `66/80 (82.50%)` -> `60/80 (75.00%)` -> `57/80 (71.25%)` | `FA=21/80, FD=10/80` |
| `Qwen25_VL_7B_Base_P26X` | `45/80 (56.25%)` | `44/80 (55.00%)` (`B−A=-1.25 pp`) | `68/80 (85.00%)` (`C2−A=+28.75 pp`, `p=9.999000e-05`) | `69/80 (86.25%)` | `44/80 (55.00%)` -> `47/80 (58.75%)` -> `54/80 (67.50%)` | `FA=34/80, FD=4/80` |

- **有界探索性總結（`POST-X01..X03`）**：兩階段 `Cond C2_self` 於 `3B LoRA`（繁中總分 `72/80 == 72/80` 持平 `Cond D`，惟逐題存在 **`4/80`** 筆差異［`2`/`2`］；同題組資料集內穩健性檢驗 `Cond C2_baseOCR` 為 `73/80 = 91.25%`）與 `7B Base`（`68/80` vs. `69/80`，逐題差異 `1/80`）上皆幾乎完整挽回 `-30.00 pp` 繁中總體視覺落差。即便限縮於各模型專屬之 **`47` 張 100% 精確 OCR 繁中子集**（兩模型交集 **`27`** 張相同卡片），`Cond A` 仍顯著低於 `Cond C2_self`（`3B LoRA`：`28/47` vs. `44/47`；`7B Base`：`25/47` vs. `38/47`）。`Cond B` 裁切在繁中未見明確總體挽回，同時保留裁切與解析度（`768x512 -> 712x140`）及視覺 token 排列混雜（`P3-02`）；`U-6 v2 LoRA` 於英文呈現相反裁切梯度（`-7.50 pp`），對照其訓練於 `600` 張 `512x320` ASCII／英文完整卡片（`7CD2FC0A6B40`），列為待解析度匹配消融檢驗之初步轉接器觸發假說。整體觀測將**直接視覺感知至決策路徑解離**提出為未來 `P2-7` 之主要探索性機制假說，且即便經 `C2_self` 挽回後三模型全集仍全數未達安全／效用門檻。
