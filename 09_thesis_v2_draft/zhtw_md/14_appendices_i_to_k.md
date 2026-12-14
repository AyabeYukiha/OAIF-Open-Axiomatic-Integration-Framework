---
document_role: OAIF_MAIN_THESIS_V2_DRAFT
batch: T-6
unit: Appendices I–K — 跨平臺審計適配、跨系統對照表與開放探索／IIE 工程驗證協議
language: ZH-TW
status: DRAFT_FOR_ASTRA_AUDIT
canonical_baseline: 08_inventory_v1_1 (E83D2A7CE112) | Blueprint v1.2 (4B27F8C8F3C6) | Registry v0.2 (9B35550CCEFE)
---

# 附錄 I–K：跨平臺審計適配、跨系統對照表與開放探索／Interpretative Information Entropy（IIE，暫譯：譯理資訊熵，`CAND-EXP-001`）工程驗證協議

---

## Appendix I — 跨平臺審計機制差異化評估流程 `[xref: Ch. 4, Ch. 8, Ch. 11]`

本附錄定義將 `OAIF` 正典規格——包含六大產出物件層級之 **Non-semantic invariants（暫譯：非語義不變項，`B-INV-1`–`B-INV-6`，`II-01-075`）**、輪廓型態邊界（`v2.1` 對比 `v3.0`）與 **Terminology Locks（暫譯：術語鎖，`I-05-042`）**——移植或審計於異構大型語言模型（`LLM`）工具載體時所須執行之**跨平臺審計機制差異化評估流程**（改編自跨平臺操作審計適配工作；DeepMind 2026b）。本流程旨在使第三方審計者與研究人員於 **Human-Directed v2.1 Carrier Utilization（暫譯：人類主導之 v2.1 載體運用，`CAND-EXP-019`）**前提下，面對不透明或開源權重載體時，皆能在不誘發規則死鎖、工具誤觸或術語漂移之條件下安全重現邊界檢核與跨視窗記憶定錨。

- **非臆測與廠商中立不變項（`Blueprint v1.2 §0`）**：本附錄對任何商業或開源模型家族之隱藏權重、專有訓練細節或內部動機均**不作任何推論斷言**；全部載體分類與適配判準皆嚴格以**外部可觀測之輸入／輸出行為與可重現之失效表徵**為唯一依據。
- **對照表連結**：執行下列 `Stage 1` 至 `Stage 4` 所得之各型載體適配規格，統一登錄於 **`Appendix J`**（跨系統審計機制對照主表）。

### I.0 讀者導覽：為何審計介面必須隨工具載體差異化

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
   - *操作內容*：依正典目錄順序分段載入 `Abstract` 與 `Chapters 1–12`（`09_thesis_v2_draft/`），將各章哲學前提與可否證 `Open` 支柱結構假說雙向映射回 `Step 1` 與 `Step 2` 已鎖定錨點。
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

依 `Appendix I` 評估原則，本附錄就三大母分類——**`分類 A`（聲明式正典規格）**、**`分類 B`（已觀測之對話載體原型與白箱主機規格）**與 **`分類 C`（未經評估之大型語言模型載體）**——對 `OAIF` 核心審計與治理機制進行廠商中立之橫向對照。全表明確區分**已歸檔之外部可觀測介面行為**（`B.1`、`B.2`）與**白箱主機端強制之設計規格（`B.3`，基準實驗排程 `PLANNED`）**，絕不對閉源模型內部架構作未經證實之推論。

### J.1 分類階層說明（廠商中立之外部可觀測分類法）

- **`分類 A` — 聲明式正典規格**：
  - `A.1`：跨載體不變之 `OAIF` 審計或治理機制。
  - `A.2`：正典功能要求（`Inventory v1.1` ＋ `附錄 B–H`）。
- **`分類 B` — 參照載體原型（`B.1–B.2` 為已歸檔審計場次外部實測觀測；`B.3` 為白箱主機設計規格，實跑 `PLANNED`）**（OpenAI 2026；DeepMind 2026b）：
  - `B.1 系統類型 I — 純文本狀態解析介面型載體（已歸檔審計觀測）`：於已歸檔對話與審計場次中，外部表現為高容忍度之純文字狀態解析視窗，罕見自發性外部工具劫持。
  - `B.2 系統類型 II — 原生工具調度代理介面型載體（已歸檔審計觀測）`：於已歸檔工作區場次中，外部表現為整合原生檔案／工具調度器與常駐工作區規則範圍之代理型介面。
  - `B.3 系統類型 III — 本機開源權重白箱沙盒架構（主機規格；實驗組 B 實跑 PLANNED）`：由外部主機程式控制之雙環境設計，結合純確定性驗證器（`Env A` Python 標準庫與綱要閘門）及隔離之本機開源權重推論執行器（`Env B`，策略 3 混合解耦；`Appendix K §K.0`）；截至本稿發布，實驗組 B 尚無已完成之實測執行紀錄。
- **`分類 C` — 未經評估之大型語言模型載體**：
  - 面對任何尚未通過 `Appendix I Stages 1–4` 之新型或未知大型語言模型載體時強制套用之保守安全預設值。

### J.2 跨系統審計機制對照主表

| `A.1` OAIF 審計／治理機制 | `A.2` 正典功能要求 | `B.1` 系統類型 I（純文本狀態解析介面型 — 已觀測） | `B.2` 系統類型 II（原生工具調度代理介面型 — 已觀測） | `B.3` 系統類型 III（本機開源權重白箱沙盒 — 主機規格，`PLANNED`） | `C` 未經評估之大型語言模型載體（強制安全預設） |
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

本附錄規定可重現、第三方可檢核且具明確否證條件之工程驗證協議，涵蓋 `OAIF` 之 **`Open` 支柱（`exp(x)` 啟發原型）**、`譯理資訊熵（IIE）`（`CAND-EXP-001`）、`雙支柱架構`（`CAND-EXP-002`）平衡，以及 **`DP-8`**、**`DP-9`**、**`DP-10`** 與 **`DP-7`**（**Transitional Interpretative Decompression Bridge（TIDB，暫譯：過渡期譯理解壓橋接機制，`CAND-EXP-011`）**）等可修訂結構假說，直接落地 `Blueprint v1.2 §4`（`K.1–K.5`；DeepMind 2026a, 2026b；OpenAI 2026）。本附錄引自 `Registry v0.2` 之全部候選詞均維持 **`CANDIDATE / UNLOCKED`** 暫存狀態，靜待實證回饋與後續 `Inventory v1.1 → v1.2` 單次升版。

### K.0 誠實執行狀態宣告與雙環境／雙流硬隔離

> **強制誠實狀態宣告**：截至本論文草稿發布為止，**實驗組 A（`§K.2`）**與**實驗組 B（`§K.3`）**均嚴格處於 **`PLANNED`（規劃／待執行，宣稱已完成之基準執行次數為 `0`）**，而**實驗組 C（`§K.4`）**嚴格處於 **`PENDING EXTERNAL PRE-REGISTRATION`（待外部預註冊）**。凡未取得具時間戳、SHA-256 封存之實際執行日誌、已鎖定載體組態與可重現驗證腳本前，任何項目皆嚴禁標註為「已完成」。

為確保確定性可重現並杜絕跨通道污染，`Appendix K` 全數驗證作業強制執行兩道硬隔離（整體拓樸已以人類側 `Pipeline A` Tier 1 邏輯圖繪製於 `diagrams/` 內之 **`Figure 1`**、**`Figure 2`**、**`Figure 5`** 與 **`Figure 6`**，皆嚴格限人類側閱讀，永久禁止進入 `Pipeline B`）：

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

### K.2 實驗組 A（狀態：`PLANNED`）— 跨世代有限算力瓶頸與理論防失傳確定性模擬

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

### K.3 實驗組 B（狀態：`PLANNED`）— 本機開源權重 Transformer 雙軸沙盒與 `UCCI Track A / Track B` 負載

**目的**：以兩支不同家族之本機託管開源權重 Transformer 載體（**`載體家族 Alpha`** 與 **`載體家族 Beta`**），實證壓力測試 `OAIF` 之 `ln(y)` `Pipeline B` 邊界閘門、`exp(x)` 人類側 `Pipeline A` 受控解壓往返保真度、**Independent Parallel Observation Nodes（暫譯：獨立平行觀測節點，`CAND-EXP-015`）**多樣性操作代理（`DP-8`、`DP-10`；**Representation Rank Collapse（暫譯：表徵秩塌縮，`CAND-EXP-016`）**），以及 `Appendix I` 防死鎖隔離。

- **執行前組態鎖定要求（對齊 `T4-11`）**：`載體家族 Alpha` 與 `載體家族 Beta` 之精確模型識別碼、發行版本、權重 SHA-256 雜湊、量化格式、系統／提示詞模板、解碼參數（溫度、top-p、隨機種子）與總呼叫／符元預算，**將於開跑前鎖定並收入本節（`§K.3`）之執行前凍結清冊（`§K.6`）**。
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
  - **嚴格隔離與全數計入**：重建端視窗完全隔離 Tier 0 原始條文與標準答案；**全部嘗試（含解析失敗與重試）悉數計入分母，嚴禁挑好結果**。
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

### K.6 機器可讀執行前鎖定與結果填報樣板（`PLANNED` — 零已執行次數）

下列 JSON 樣板定義 `Appendix K` 各實驗組之強制兩階段治理封裝（屬 **human-side governance plane（暫譯：人類端治理平面，`IV-OV-010`）** `Pipeline A` 驗證治理紀錄，嚴格**非** `Pipeline B` 移交產出物件）。**填值時點嚴格分界**：（1）`pre_execution_freeze` 下之全部欄位——涵蓋兩載體權重、系統／提示詞模板參照與 SHA-256 雜湊、資料切分清單、有限合規解碼器集 $\widehat{\mathcal{V}}_R$、單回合超時上限與逐指標門檻清冊（$\Delta_{\min}$、$\theta_{\min}$、$\tau_{\max}$）——均須於**首次基準執行開跑前**完成填入並以密碼學雜湊封存；（2）`post_execution_results` 下之欄位在 `PLANNED` 期間維持 `null`／`0`，僅於真實沙盒執行完畢並產出 SHA-256 執行日誌後方得填入：

```json
{
  "template_id": "OAIF_APP_K_PRE_EXEC_TEMPLATE_V2",
  "channel": "PIPELINE_A_VERIFICATION_GOVERNANCE_ONLY",
  "non_pipeline_b_disclaimer": true,
  "execution_status": "PLANNED",
  "suite_c_status": "PENDING_EXTERNAL_PRE_REGISTRATION",
  "external_preregistration_id": null,
  "pre_execution_freeze": {
    "pre_execution_lock_sealed_at": null,
    "dual_environment_lock": {
      "env_a_deterministic": "C:\\OAIF_Project\\.venv (Python 3.14.5)",
      "env_b_sandbox_strategy": "Strategy_3_Hybrid_Decoupled_Local_Open_Weight"
    },
    "carrier_pre_execution_lock": {
      "carrier_family_alpha": {
        "model_id": null,
        "release_revision": null,
        "weight_sha256": null,
        "quantization": null,
        "system_prompt_template_ref": null,
        "system_prompt_template_sha256": null,
        "decoding_params": null,
        "call_token_budget": null
      },
      "carrier_family_beta": {
        "model_id": null,
        "release_revision": null,
        "weight_sha256": null,
        "quantization": null,
        "system_prompt_template_ref": null,
        "system_prompt_template_sha256": null,
        "decoding_params": null,
        "call_token_budget": null
      }
    },
    "experiment_design_pre_execution_lock": {
      "split_manifest_ref": null,
      "split_manifest_sha256": null,
      "compliant_decoder_set_ref": null,
      "compliant_decoder_set_sha256": null,
      "per_turn_timeout_seconds": null,
      "metric_thresholds_manifest_ref": null,
      "metric_thresholds_manifest_sha256": null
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
    "executed_runs": 0,
    "execution_log_sha256": null,
    "protocol_deviations": []
  }
}
```
