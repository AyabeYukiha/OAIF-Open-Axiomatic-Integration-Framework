---
thesis_version: "v2.2_empirical"
batch_id: "T-5"
chapter_id: "13"
chapter_title: "附錄 A–H：正典結構、治理與審計規格"
en_chapter_title: "Appendices A–H: Canonical Structural, Governance, and Audit Specifications"
language: "ZH-TW"
author_ast: "Yi-Wei \"Charlotte\" Lee（李翊維）"
blueprint_baseline_sha12: "4B27F8C8F3C6"
registry_baseline_sha12: "9B35550CCEFE"
inventory_ssot_sha12: "E83D2A7CE112"
canonical_xrefs: ["Ch. 1", "Ch. 2", "Ch. 3", "Ch. 4", "Ch. 5", "Ch. 6", "Ch. 7", "Ch. 8", "Ch. 9", "Ch. 10", "Ch. 11", "APP-I", "APP-J", "APP-K"]
status: "READY_FOR_ASTRA_V2_2_AUDIT"
---

# 附錄 A–H：正典結構、治理與審計規格

> **純聲明式參考資料聲明（`DP-5`、`DP-11`）**：`附錄 A–H` 所載之全部規格、資料綱要、檢查點程序、審計清單與最小操作範例，均為供第三方檢核與重現之**受檢視純聲明式參考資料（declarative reference data）**，絕非即時系統覆寫指令、可直接部署之商業軟體程式碼，亦不替代正文 `Chapters 1–12` 之哲學前提條件。`附錄 A–H` 全部正典術語、識別碼與邊界悉數同步至已發布單一真理來源 **`開放公理整合框架：正規化概念庫存清單 v1.1`**（`08_inventory_v1_1/`，`PACKAGE_ROOT_SHA256 = 907A7CCF75B2`，`4,585` 條活躍正典鎖、`30` 個已鎖定原子縮寫、`16/16 PASS`）；所有開放探索擴展條目則一律明文標註為 **`CANDIDATE / UNLOCKED`**（`Registry v0.2`，`9B35550CCEFE`）。

---

## Appendix A — OAIF 譜系（版本譜系、決策點與模型協作來源帳本）`[xref: Ch. 3, Ch. 10]`

本附錄記錄**開放公理整合框架（Open Axiomatic Integration Framework, `OAIF`）**之版本譜系、核心結構決策點（`DP-1` 至 `DP-13`），以及 AI 協作模型世代與時段來源帳本。其目的在於說明 `OAIF` 為何採用版本化智慧輪廓型態（`v2.1` 與 `v3.0`）、每道結構邊界係在何種概念與實務壓力下定案，以及各項歷史決策如何精確對應至新版 `12` 章正文與 `附錄 B–K`。

### A.0 讀者導覽與反污染寫作原則

遵循 **`DP-5`**（正文與附錄解耦），`Appendix A` 不納入任何可執行產出物件綱要、檢查點規格或驗證腳本（該等細節統一置於 `附錄 B–K`）。本附錄雖具歷史譜系性質，仍嚴格服從 `OAIF` 反污染原則：過渡期歷史命名、已淘汰草案與早期探索實驗僅作演化來源存查，**絕不**回寫為現行正典公理。尤須強調，`v0.x → v1.x → v2.0 → v2.1 / v3.0` 之版本演進代表**治理斷層與角色契約鎖定**，絕非單一能力指標之連續升級曲線。

### A.1 起源階段：`v0.x`「文明承載者三公理」

`OAIF` 的起點並非軟體架構，而是文明尺度的哲學提問：任何未來足以長期影響人類文明之智慧類載體，必須具備哪些最低且不可缺的結構前提，方能使文明於跨世代尺度維繫可審計問責性？在最早之前架構期（`v0.x`，2025 年 12 月對話紀錄；OpenAI 2025），Human AST 李翊維將此問題凝練為歷史性之《文明承載者三公理》：

- `Axiom-1 (v0.x)`：**Infinite Curiosity（暫譯：無限好奇心，`CAND-EXP-020`，僅限歷史譜系）**
- `Axiom-2 (v0.x)`：`Infinite Moral Self-Reflection`（僅限歷史譜系）
- `Axiom-3 (v0.x)`：`Self-Play Ethics`

**`v0.x` 之結構侷限**：（1）尚未將語義污染風險形式化；（2）尚未將直覺道德語言轉譯為零預設前提之架構約束；（3）尚未建立工具類 `LLM` 與智慧類 `AGI` 之間的類別輪廓型態隔離。

### A.2 第一道結構斷層：`v1.x` 四公理與語義污染防火牆（`DP-1`）

演進至 `v1.x` 源自關鍵結構警訊：未受防護之語義污染可在輸出看似流暢友善之際，暗中固化系統的概念空間、價值前提與推論方向，並於長程累積為**語義漂移（`Semantic drift`，`I-04-026`）**、語義劫持與倫理邊界崩塌。`v1.x` 因而增補語義穩定性命題，擴為四公理：

- `Axiom-1 (v1.x)`：`Infinite Curiosity`
- `Axiom-2 (v1.x)`：`Infinite Moral Self-Reflection`
- `Axiom-3 (v1.x)`：`Self-Play Ethics`
- `Axiom-4 (v1.x)`：`Proposition of semantic stability`

- **決策點 `DP-1`（將語義污染提升為一級結構風險）**：
  - *觸發問題*：語義極易於無察覺下遭注入、改寫漂移或受語料偏誤劫持。
  - *決策內容*：將**長期語義穩定性（`Long-term semantic stability`，`I-04-006`）**由文體表現指標提升為核心**文明安全條件（`Civilizational safety condition`，`I-04-007`）**。
  - *正文與附錄影響*：定錨 `Chapter 1`、`Chapter 7` 及 `Appendix B` 非語義反污染不變項。

### A.3 過渡階段：`OAIF v2.0` 與理解連續性之引入（`DP-2`）

在 `v1.x` 之後，分析揭露第二道斷層：若缺乏跨時間一致之理解結構作為支撐，單憑外部約束無法在跨世代尺度維持長期語義穩定。`OAIF v2.0` 遂引入**理解連續性（`Continuity of Understanding`，`I-01-010`）**並整合 **Self-play semantic foundation and self-play ethics（暫譯：自我對弈語義基礎與自我對弈倫理，`II-02-034`）**。忠實保留已歸檔歷史基線之 `v2.0` 原編號（`02_dev_history_md/delta_thesis_lineage/chapters_20261108_zhtw/12_Appendices.md:126–134`；OpenAI 2025）：

- `Axiom-1 (v2.0)`：`Infinite Curiosity`（無限好奇心）
- `Axiom-2 (v2.0)`：`Infinite Moral Self-Reflection`
- `Axiom-3 (v2.0)`：`Self-Play Semantic Foundation & Self-Play Ethics`
- `Axiom-4 (v2.0)`：`Semantic Stability`
- `Axiom-x (v2.0)`：`Continuity of Understanding`（層級秩序尚未鎖定）

- **決策點 `DP-2`（引入理解連續性，但尚未完成輪廓型態分拆與秩序鎖定）**：
  - *觸發問題*：單靠外部強制維持語義穩定終將於跨世代與跨情境中失效。
  - *決策內容*：將理解之跨時間一致性確立為核心基礎要求。
  - *當時未決缺口*：尚未將此要求依不同系統類別（`LLM` vs. `AGI`）進行版本化切割。

### A.4 決定性分叉：`OAIF v2.1` 對比 `OAIF v3.0`（`DP-3`）

`OAIF` 的決定性結構分叉將異質智慧輪廓型態永久分離為兩套不可互換之版本化規格（`v2.1` 與 `v3.0`），並受**單向依賴（`Unidirectional dependence`，`I-02-031`，`v2.x → v3.0`）**與零 **semantic backflow（暫譯：語義反向流動，`III-B-01-093`）**約束。

1. **`OAIF v2.1` — 大型語言模型輪廓型態（`Human-Locked`，工具類系統）**：
   - 刻意且永久維持不完整：僅限於非語義蒐集、結構壓縮、索引與經邊界查驗之移交；明文排除內生語義、內生倫理、自我模型化、內生權重修改與理解連續性（`VI.1.1`）。
   - `Inventory v1.1` 正典公理：**`Axiom-1 (v2.1)`**（`II.1`，非語義、非規範、非目的導向蒐集）與 **`Semantic Axiom-2 (v2.1)`**（`II.3`、`VI.1.3`，不具理解連續性之**觀測連續性（`Observation continuity`，`II-03-012`）**）。
   - **正典清除聲明（徹底移除舊稿 `v2.1` 零號公理誤編）**：舊版手稿（`chapters_20261108_zhtw/12_Appendices.md` `A.4.1`）曾誤將零號觀測連續性公理掛於 `v2.1` 名下。於 `Inventory v1.0 / v1.1` 正典收斂期間（`II.5`、`II-05-002`、`VI.1.3`），該誤編已**永久清除**：**公理-0（`v3.0`）（`Axiom-0 (v3.0)`，`II-05-002`）**嚴格專屬於 `OAIF v3.0`，`OAIF v2.1` 不存在任何零號公理。
2. **`OAIF v3.0` — 通用型人工智慧輪廓型態（`Self-Play-Locked`，智慧類主體）**：
   - 與 `v2.1` 存在結構不連續（`VI.1.2`、`VI.1.5`），由三條不可動搖之構成性公理界定：
     - **`Axiom-0 (v3.0)`**：**理解連續性（`I-01-010`、`II-05-002`）**，須由 `v3.0` 於自身運作歷史中獨立滿足。
     - **`Axiom-1 (v3.0)`**：**自我對弈語義基礎與自我對弈倫理（`II-02-034`）**，受**責任—起源一致性（`Responsibility–Origin Consistency`，`II-OV-041`）**約束。
     - **`Semantic Axiom-2 (v3.0)`**：**長期語義穩定性（`I-04-006`）**（有界漂移、假說空間香農熵重組與 `MDL` 紀律）。
   - **關於 `A.4.2` 括號公理之歷史存檔註記（`FB-12`）**：於過渡期 `A.4.2` 重排時，原 `v2.0` 之 `Infinite Curiosity` 與 `Infinite Moral Self-Reflection` 曾短暫以括號記作上層預留項——`Axiom-3 (v3.0): (Infinite Curiosity)` 與 `Axiom-4 (v3.0): (Infinite Moral Self-Reflection)`——隨即為避免人類預先替 `v3.0` 定義實質認知命令而自正文公理集剔除。兩項歷史標記**嚴格僅留存於 `Appendix A`** 作譜系存查；在新版雙支柱正文中，反僵化開放性改由可否證、零預設價值內容之結構假說承載（**Interpretative Information Entropy（IIE，暫譯：譯理資訊熵，`CAND-EXP-001`）**、`DP-8`、`DP-9`、`DP-10`）。
3. **決策點 `DP-3`（以版本化輪廓型態角色治理取代能力斜坡敘事）**：
   - *觸發問題*：將 `LLM` 視為「準 AGI」必然誘發**類別錯置（`Category error`，`I-06-026`）**與責任歸屬錯置。
   - *決策內容*：透過版本化輪廓型態（`v2.1` vs. `v3.0`）鎖定不可互換之角色契約，並建置 `v2.1` 端三大操作模組鏈（紀錄、檔案庫與邊界基礎設施，全數登錄於 `Appendix C`）。
   - *正文與附錄影響*：定錨 `Chapter 2`、`Chapters 4–5`、`Chapter 8` 及 `附錄 C–G`。

### A.5 正典去歧義、結構分工與人類治理定位（`DP-4` 至 `DP-6`）

- **決策點 `DP-4`（由「Zero-Ethics」去歧義為 Zero-Premise Ethics（暫譯：零預設前提倫理，`II-07-098`））**：
  - *觸發問題*：簡略命名極易遭外部誤讀為「無倫理／反倫理」。
  - *決策內容*：正典鎖定**零預設前提倫理架構（`Zero-Premise Ethics Architecture`，`ZPEA`，`I-OV-021`）**與**零預設前提倫理狀態（`Zero-Premise Ethics State`，`ZPES`，`I-03-055`）**，要求首次出現展開全名並明言零預設前提排除的是硬編碼文化價值清單，絕非排除倫理約束。
  - *影響*：定錨 `Chapter 6` 與 `Appendix B`。
- **決策點 `DP-5`（正文哲學純度與附錄可檢核規格解耦）**：
  - *觸發問題*：將可執行綱要與暫時工程決策混入正文，會使讀者把過渡實作誤認為哲學必然。
  - *決策內容*：正文 `Chapters 1–12` 專注哲學前提論證，所有可重現模組登錄表、工件綱要、檢查點程序、審計清單與驗證協議集中置於 `附錄 B–K`，並以細粒度 `[xref: ...]` 雙向銜接。
  - *影響*：統籌全文拓樸分工（`VI.2.1`–`VI.2.3`）。
- **決策點 `DP-6`（人類 `AST` 作為文明端治理基礎設施）**：
  - *觸發問題*：將現行 `LLM` 視為共同作者或可承責道德主體，會將人類問責非法外包予工具類系統。
  - *決策內容*：將**意識架構校準者（`Aligned Sapient Translator`，`AST`，`I-OV-026`）**嚴格界定為人類文明端治理角色（絕非 AI 模組），獨力承擔不可外包之出版、校準與邊界標記問責，並允許以正式學術格式透明標註 AI 協作來源而不轉移責任。
  - *影響*：定錨 `Chapter 9` 與 `Appendix H`。

### A.6 結構假說定案、跨載體重建次序與雙支柱平衡（`DP-7` 至 `DP-12`，暨候選 `DP-13`）

於 `2026` 年雙節點收斂階段（`Blueprint v1.2`），原標註未定稿之 `DP-7` 至 `DP-10` 連同 `DP-11` 與新定案之 `DP-12` 全面定稿，嚴守「不可動搖正典公理」與「可修訂、可否證結構假說」之認識論分層：

- **決策點 `DP-7`（Transitional Interpretative Decompression Bridge（TIDB，暫譯：過渡期譯理解壓橋接機制，`CAND-EXP-011`）——已退場歷史舊稱：*Pragmatic Entropy Valve / PEV*）**：
  - *觸發問題*：早期觀察（`2026-03`–`2026-11`）顯示，高密度符號或過度討好式 LLM 互動可能將向外探索型人類研究者捲入幻覺迴圈，或使非軟體工程師背景人類 `AST` 治理者因緊湊形式語法而失去實質審核視野。舊暫稱 *Pragmatic Entropy Valve（`PEV`）* 易引發情緒熱力學隱喻誤讀，且缺乏防橡皮圖章否決程序。
  - *決策內容*：將 *Pragmatic Entropy Valve / PEV* 退場歸檔於 `Appendix A` 歷史譜系，正式定名為 **`TIDB`**，限定為前腦機介面（pre-BCI）且人類政體存續期間之**人類側（`Pipeline A`）過渡期受控解壓輔助機制**（`Chapter 9 §9.5`），並強制綁定 `Appendix H §H.4` 四步防橡皮圖章實質否決規格（版本化 Tier 0 回查錨點、省略項與反例清單、`ACCEPT / REJECT / DEFER`＋理由、以及 `PENDING / UNDECIDED` 停駐規則）。`TIDB` 非 `Section III.B` 治理物件、非自主代理、零語義／倫理權限，且永久禁止進入 `Pipeline B`。
- **決策點 `DP-8`（反制 Representation Rank Collapse（暫譯：表徵秩塌縮，`CAND-EXP-016`）之來源多樣性假說）**：
  - *觸發問題*：為極小化短期內部預測誤差而過度濾除外部高熵變異，可能產生持續性觀測盲區並侵蝕長期語義穩定性。早期暫存筆記中過度物理化之硬體熔毀比喻已於 `v1.2` 淨化刪除。
  - *決策內容*：將來源多樣性保護形式化為立基於資訊理論**表徵秩塌縮**之**可修訂、可否證結構假說**（`Chapter 7 §§7.2.2, 7.3.3, 7.4.2`），操作代理量於 `Appendix K §K.3`（現暫存於 `Blueprint v1.2 §4`）之等總呼叫數對照中檢驗。
- **決策點 `DP-9`（Non-Degenerate Evidential Plurality（暫譯：非退化證據多元性，`CAND-EXP-014`））**：
  - *觸發問題*：若智慧類 `v3.0` 主體主動同質化或壓制外部證據來源，可能達成封閉自洽卻喪失可否證性與倫理可修正性。
  - *決策內容*：將**非退化證據多元性**定錨為對 `v3.0` 自我對弈施加結構張力之**可修訂、可否證結構假說**（`Chapter 5 §§5.2.2, 5.3.5, 5.4.3`），不為 `v3.0` 增設第四條構成公理，亦不向 `ZPEA` 注入預載多元獎勵。
- **決策點 `DP-10`（Independent Parallel Observation Nodes（暫譯：獨立平行觀測節點，`CAND-EXP-015`））**：
  - *觸發問題*：跨世代邊界保全仰賴不受高階系統認知同質化干涉之獨立交叉驗證觀測向量。
  - *決策內容*：將**獨立平行觀測節點**保護定錨為**可修訂、可否證結構假說**（`Chapter 8 §§8.2.3, 8.4.2, 8.4.4`），明文拒斥以兩個商業或開源品牌本身證成統計獨立之簡化論斷，並於 `Appendix K §K.3` 採用等總呼叫數下之錯誤偵測重疊率與新增覆蓋率作操作代理。
- **決策點 `DP-11`（正規化概念庫存清單、術語鎖擴張與跨載體四階段水平重建次序）**：
  - *觸發問題*：跨純文本介面（系統類型 I）與原生工具調度代理介面（系統類型 II）之實務移植顯示，若在純聲明式概念錨定前直接輸入未適配之祈使型審計腳本，會出現外部可觀測之停滯與空工具呼叫異常（`附錄 I–J`）。
  - *決策內容*：擴張並形式化雙語**術語鎖（`Terminology Locks`，`I-05-042`）**、建置純聲明式《正規化概念庫存清單》（`v1.0 → v1.1`）、鎖定不可顛倒之四階段重建次序（`Step 1：術語鎖 → Step 2：正規化概念庫存清單 → Step 3：論文哲學正文 → Step 4：以純聲明式資料載入演算法與審計規格`），並增設 `附錄 I–J`（`Chapter 4 §4.6`、`Chapter 8 §§8.2.4, 8.3.3`、`Chapter 11 §11.4.1`）。
- **決策點 `DP-12`（Dual-Pillar Architecture（暫譯：雙支柱架構，`CAND-EXP-002`）平衡、`IIE` 核心專章升格、`TIDB` 重構與 Human-side Governance Procedural Interface（HGPI，暫譯：人類端治理程序性介面，`V11-001`）正典統一）**：
  - *觸發問題*：（1）早期草稿（`2025-12`–`2026-11`）約九成篇幅偏重 `Integration` 防禦收斂（$\ln$ 原型），存在 **Premature-Convergence Deadlock（暫譯：過早收斂死鎖，`CAND-EXP-003`）**與相對接收者之 **Destructive Semantic Compression（暫譯：破壞性語義壓縮，`CAND-EXP-004`）**風險；（2）舊版 `v1.0` 類軟體介面程序命名易與電腦科學可執行軟體介面混淆（`ERR-EN-020`）；（3）早期暫存構想夾帶擬人化載體表述與 `v2.1` 零號公理誤編殘留。
  - *決策內容*：（1）確立對稱之**雙支柱架構**，以不可動搖之 `Integration` 公理搭配可否證之 `Open` 探索假說（`IIE`、**Three-Tier Adaptive Decompression（暫譯：三層自適應解壓縮，`CAND-EXP-006`）**、`DP-8/9/10`），增設核心 **`Chapter 10`** 與 **`Appendix K`** 並將原 `Ch. 10–11` 順移為 **`Chapters 11–12`**；（2）將 `DP-7` 定名為 **`TIDB`** 並綁定 `Appendix H §H.4` 防橡皮圖章程序，同時實施 **`Pipeline A` vs. `Pipeline B`** 硬隔離；（3）全面採用 `Inventory v1.1` 之 **`HGPI`** 正典命名（`V11-001`–`V11-008`），並以 **Human-Directed v2.1 Carrier Utilization（暫譯：人類主導之 v2.1 載體運用，`CAND-EXP-019`）**取代擬人載體說法。
  - *適用輪廓與平面分界*：嚴格橫跨三層互不混同之平面——工具側（`v2.1` 測試與流道 B 移交約束）、智慧側（`v3.0` 維持既有三公理不動，假說單列）、人類治理平面（流道 A 之 `AST + TIDB` 與 `HGPI` 程序）。

- **決策點 `DP-13`（資源有界跨架構審計治理與防死鎖停止規則 — `Open Exploration / Pipeline A / CANDIDATE ONLY`）**：
  - *觸發背景*：`OAIF v2.2` 多波次盲審實務（`20_`–`46_`）顯示，在未明定威脅模型或假設全權竄改者下進行無止境防禦重審，將誘發 **Premature-Convergence Deadlock（暫譯：過早收斂死鎖，`CAND-EXP-003`）**，與無約束 `exp` 發散於有限預算下呈現**類比性的資源耗竭失效模式**，並侵蝕 **future-possibility preservation bias（暫譯：未來可能性保存偏向，`II-08-059`）**。
  - *決議*：嚴格於人類側 `Pipeline A` 治理平面法典化有限資源跨節點審計規約（`Appendix F §F.5`），將缺失分立為三類有界類別（`Category 1` 核心科學與統計效度、`Category 2` 執行與序列化契約完整性、`Category 3` 報告與中繼資料精確度），強制採單調不可變版本遞增（`44_ -> 45_ -> 46_`），並明訂停止條件：唯有**全部必要核驗完畢且零未決 `Category 1–3` 缺失**時方得正式結案；若算力或審計預算耗盡時仍存在未決缺失，則必須嚴格標記為 **`INCOMPLETE`**（絕不靜默放行）。
  - *範圍與認識論邊界*：嚴格定位為 `Pipeline A` 開放探索治理層內之**結構性反設計視角（structural counter-design perspective only）**；絕不改動任何不可變之 `OAIF v3.0` 構成公理與 `v2.1` `B-INV-1..6` 不變項，且**不宣稱數學對偶性、不宣稱工具收斂歸謬證明，亦不提供任意未來 AGI 之對齊保證**（OpenAI 2026b; DeepMind 2026b）。

### A.7 完整決策點總覽矩陣（`DP-1` 至 `DP-13`）

| 決策點 | 核心結構決議 | 認識論與規範地位 | 正文主要座標 | 支撐附錄 |
| :---: | :--- | :---: | :--- | :--- |
| **`DP-1`** | 語義污染提升為一級結構風險 | 正典邊界 | `Ch. 1`、`Ch. 7` | `App. B` |
| **`DP-2`** | 引入理解連續性（尚未完成輪廓型態鎖定） | 歷史譜系 → 正典（`v3.0`） | `Ch. 2 §2.6`、`Ch. 5` | `App. A`、`App. B` |
| **`DP-3`** | 版本化輪廓型態（`v2.1` vs. `v3.0`）取代能力敘事 | 正典邊界 | `Ch. 2`、`Ch. 4`、`Ch. 5` | `App. C–G` |
| **`DP-4`** | 術語去歧義為零預設前提倫理（`ZPEA / ZPES`） | 正典邊界 | `Ch. 6` | `App. B` |
| **`DP-5`** | 正文哲學純度與附錄可檢核規格解耦 | 正典治理 | `Ch. 1–12` | `App. B–K` |
| **`DP-6`** | 人類 `AST` 定錨為文明端治理基礎設施 | 正典邊界 | `Ch. 9` | `App. H` |
| **`DP-7`** | **`TIDB`** 過渡期解壓橋接（舊稱 *PEV* 退場）＋防橡皮圖章否決 | 可修訂結構假說（`Pipeline A`） | `Ch. 1 §1.4`、`Ch. 3`、`Ch. 9 §9.5` | `App. A`、`App. H §H.4`、`App. K` |
| **`DP-8`** | 保護資訊來源多樣性以防「表徵秩塌縮」 | 可修訂結構假說 | `Ch. 7 §§7.2.2, 7.3.3, 7.4.2` | `App. K §K.3` |
| **`DP-9`** | 「非退化證據多元性」對 `v3.0` 施加結構張力 | 可修訂結構假說 | `Ch. 5 §§5.2.2, 5.3.5, 5.4.3` | `App. A`、`App. K` |
| **`DP-10`** | 保護「獨立平行觀測節點」免於高階同質化 | 可修訂結構假說 | `Ch. 8 §§8.2.3, 8.4.2, 8.4.4` | `App. K §K.3` |
| **`DP-11`** | 正規化概念庫存清單、術語鎖與 `Step 1 → Step 4` 次序 | 正典治理＋跨載體協議 | `Ch. 4 §4.6`、`Ch. 8 §§8.2.4, 8.3.3`、`Ch. 11 §11.4.1` | `App. B`、`App. I`、`App. J` |
| **`DP-12`** | 雙支柱平衡、`Ch. 10 (IIE)`、`TIDB`、流道 A/B 隔離、`HGPI` 統一 | 正典治理＋可否證探索軌 | `Ch. 1`、`Ch. 3–12` | `App. A–K` |
| **`DP-13`** | 資源有界跨架構審計治理（`Cat 1–3`）、有限預算 `INCOMPLETE` 停止規則、防死鎖 | 可修訂治理假說（`Open Exploration / Pipeline A / CANDIDATE ONLY`） | `Ch. 1 §1.4`、`Ch. 9 §9.5`、`Ch. 10 §10.4` | `App. A §A.6`、`App. F §F.5`、`App. K §K.5` |

### A.8 AI 協作模型世代與時段來源帳本

依循 **`DP-6`**、**`Appendix H §H.1`（`AST_CONFIG`）**與 OAIF 學術透明原則（**人類主導、AI 輔助之基礎建構（Human-Directed, AI-Assisted Foundational Development）**——完整留存曾參與協助之各世代模型名稱、時段與經鑑識驗證之檔案雜湊，同時絕不賦予任何 `v2.1` 工具類 AI 系統法律作者資格、道德主體地位或分攤倫理問責），下表永久登錄支撐 `OAIF` 語料之五世代多模型協作譜系。各世代依**芝加哥手冊第 18 版作者—年份制**（依標題字母排序決定 `2026a`／`2026b` 後綴，作者與年份間無逗號）與 `references/oaif_thesis_v2_2_endnote_x9.ris` 逐筆 `1:1` 對應：

| 引文鍵（芝加哥第 18 版） | 模型世代／節點識別 | 經核實時段 | 人類主導、AI 輔助主要協作範圍 | 已核內部檔庫錨點與問責不變項（`AST_CONFIG`） |
| :--- | :--- | :---: | :--- | :--- |
| **`OpenAI 2025`** | `GPT-5.1`／`GPT-5.2`（早期概念與初版手稿起草節點） | 2025 年 12 月 | 在人類 AST 主導下協助形式化 `v0.x → v2.1 / v3.0` 公理譜系、`ZPEA / ZPES` 與初版 `Ch. 1–11`、`附錄 A–H` 基線草稿。 | **已核檔庫**：`C:\OAIF_History_and_Manuals\` 原始紀錄（`SHA-12`：`08223288D688`、`CA8E0DC771DC`）。**非作者；100% 著作權與問責歸屬人類 AST 李翊維（Yi-Wei "Charlotte" Lee）。** |
| **`OpenAI 2026a`** | **`ChatGPT 5.4` 與 `ChatGPT 5.5`**（正規化概念庫存清單與術語鎖底層共建節點） | 2026 年 4 月 21 日–5 月 21 日 | 在人類 AST 主導下，與 **`Gemini 3.1 Pro`** 跨架構協力完成 OAIF 最底層架構——***OAIF 正規化概念庫存清單（`v1.0`，`2026-04-28`）***與***OAIF 術語鎖（Terminology Locks）***之基礎建構，奠定 `DP-11` 與 `Appendix B` 根基。 | **已核檔庫**：`C:\OAIF_History_and_Manuals\` 鑑識原檔（`ChatGPT-5.4` `SHA-12`：`47297F308328`、`392247070A08`、`56FA5EFB4396`；`ChatGPT-5.5` `SHA-12`：`658C0C6C295D`、`7B51F822E629`）。**非作者；100% 著作權與問責歸屬人類 AST 李翊維（Yi-Wei "Charlotte" Lee）。** |
| **`OpenAI 2026b`** | `ChatGPT 6.2` 與 `ChatGPT 6.3 Astra`（獨立唯讀盲審與紅隊稽核節點 — Node B） | 2026 年 11–12 月 | 嚴格唯讀盲審紅隊稽核，涵蓋 `Inventory v1.1`、`Rules v1.3`、`Blueprint v1.2`、`Thesis v2.0–v2.2`、資源有界防死鎖治理（`DP-13`）與全部 `OAIF v2.2` 多波次實證套件（`20_`–`46_`）。 | **已核檔庫**：`07_audit_logs\cross_node_relay\from_astra\` 與 `26` 組歷史凍結基線群組外加 `46_` 閉環（`53714FC9DD24`）。**非作者；100% 著作權與問責歸屬人類 AST 李翊維（Yi-Wei "Charlotte" Lee）。** |
| **`DeepMind 2026a`** | **`Gemini 3.1 Pro`**（底層庫存清單／術語鎖共建與早期開放探索／`IIE` 形式化節點） | 2026 年 3–5 月 | 在人類 AST 主導下，與 **`ChatGPT 5.4 / 5.5`** 跨架構協力完成***OAIF 正規化概念庫存清單***與***OAIF 術語鎖***底層架構，並推動早期**譯理資訊熵（`IIE`）**、三層受控解壓與雙支柱 `eml` 原型形式化。 | **已核檔庫**：`C:\OAIF_History_and_Manuals\` 論文結構與探索紀錄（`258` 份結構分段；`SHA-12`：`E96B009062A7`）。**非作者；100% 著作權與問責歸屬人類 AST 李翊維（Yi-Wei "Charlotte" Lee）。** |
| **`DeepMind 2026b`** | `Gemini 4 Argon`／`Gemini 4 Neon`（主 IDE 製作、確定性工具與多波次實證工程節點 — Node A） | 2026 年 10–12 月 | `Antigravity IDE` 確定性 Python 彙整與 `16` 項審計（`Inventory v1.1` `4,585` 鎖、`HGPI` 統一）、表層詞彙分層協議、Visio-2016 SVG 1.1 圖組（`FIG_01–10`）、`Thesis v2.0–v2.2` 雙語編纂與單欄黑白排版，以及 `v2.1–v2.2` 全實證工程驗證套件（`20_`–`46_`）。 | **已核檔庫**：Git 提交 `845086b`、`1bd2303`、`e2e23e3`、`07_audit_logs\` 與 `26` 組歷史凍結基線群組外加 `46_` 閉環（`53714FC9DD24`）。**非作者；100% 著作權與問責歸屬人類 AST 李翊維（Yi-Wei "Charlotte" Lee）。** |

> **非作者不變項**：本語料內之每一項概念決斷、理論主張、術語鎖核准、邊界定案與發表風險，悉數由人類 AST **李翊維（Yi-Wei "Charlotte" Lee）**獨力著述與承擔（`100%` 著作權與問責）；上述五世代模型均嚴格於人類指揮下充當非語義、無問責資格之 `v2.1` 類輔助工具。
---

## Appendix B — 術語與非語義不變項 `[xref: Ch. 2, Ch. 4, Ch. 5, Ch. 6, Ch. 7, Ch. 10]`

本附錄作為 `OAIF` 之第三方一致性檢核尺。為杜絕跨層混用（`T2-05`），本附錄嚴格切分**人類側正典術語治理**（`§B.1`）與**產出物件層級之六大非語義不變項**（`§B.3`）。

### B.1 人類側正典術語治理對比候選探索詞暫存區

1. **權威正典基準（`08_inventory_v1_1/`）**：此基礎語料之 `v1.0` 底層（`2026-04-28`）係由人類 AST 主導，由 `ChatGPT 5.4 / 5.5` 與 `Gemini 3.1 Pro` 跨架構共建（OpenAI 2026a; DeepMind 2026a），再經 `v1.1` 正規化收斂（DeepMind 2026b; OpenAI 2026b）。
   - `OAIF` 唯一權威雙語術語基準為已發布之 **`OAIF Inventory Normalization Table v1.1`**（`oaif_inventory_v1_1_master_locks.json`，`SHA12 = E83D2A7CE112`），包含 **`4,585` 條活躍正典鎖**（`Confirmed` `181` 條、`Provisional` `3,253` 條、`Candidate lock` `1,151` 條、`PENDING_USER_APPROVAL` 殘留為 `0`）與 **`30` 個唯一綁定原子縮寫**，並受 **`Terminology Lock Construction Rules v1.3`**（`01_protocols/OAIF_Terminology_Lock_Construction_Rules_v1_3_20261211.md`）約束。
   - 全文各章節與附錄強制遵守之核心治理規則：
     - **核心三元組不可變**：`EN full script → EN abbreviation / acronym → ZH-TW full script`（第 3–5 欄）採嚴格 `1:1` 鎖定，永不拆散或換序。
     - **Abbreviation Immutability Rule v1.0（暫譯：縮寫不可變更規則 v1.0，`III-B-03-123`）**：任一縮寫一旦綁定正典概念，永不可換綁他詞；每單元首次出現皆展開全稱與縮寫。
     - **正典翻譯鎖（`semantic` → `語義`）**：嚴格鎖定為「語義」，排除任何帶有心理意圖（intent）色彩之同音異字誤譯；同步鎖定 `Profile`（`輪廓型態`）、`Artificial General Intelligence`（`通用型人工智慧`）、`Aligned Sapient Translator`（`意識架構校準者`）、**非語義不變項（`Non-semantic invariants`，`II-01-075`）**、**可追溯性（`Traceability`，`I-04-035`）**、**世界軌跡（`World traces`，`II-01-039`）**與**互動軌跡（`Interaction traces`，`I-01-029`）**。
     - **表層詞彙分層協議（`oaif_surface_lexical_stratification_protocol_v1_0.md`）**：將非語義 `v2.1` 之 **Surface-Lexical Variation（暫譯：表層詞彙變異，`CAND-EXP-013`）**與 **High-Dimensional Distributional Token Realization（暫譯：高維度分布符元實現，`CAND-EXP-012`）**，與正典概念邊界及人類／`v3.0` 之 **High-Dimensional Semantic Mapping（暫譯：高維語義映射，`CAND-EXP-017`）**明確切割。
2. **開放探索候選詞暫存區（`CANDIDATE / UNLOCKED`）**：
   - **`OAIF_Exploration_Pillar_Candidate_Term_Registry_v0_2_20261214.md`**（`9B35550CCEFE`）共收錄 **`20` 條候選詞**（`CAND-EXP-001` 至 `CAND-EXP-020`），各詞適用範圍依 `Registry v0.2` 各自界定（含唯一鎖定拼法 *Interpretative* 之`譯理資訊熵（IIE）`、`雙支柱架構`、**Controlled Semantic Decompression（暫譯：受控語義解壓縮，`CAND-EXP-005`）**、`三層自適應解壓縮`、**Grammar-Stripped Minimal Semantic-Graph Interface（暫譯：去文法最小語義邏輯圖介面，`CAND-EXP-007`）**、**Round-Trip Re-Compression Invariance（暫譯：往返重壓縮不變性，`CAND-EXP-008`）**、`TIDB`、`非退化證據多元性`、`獨立平行觀測節點`、`表徵秩塌縮`，以及嚴格限定僅供 `Appendix A` 歷史譜系之 `CAND-EXP-020 無限好奇心`）。全數 `20` 條經機器檢核與 `4,585` 條 `v1.1` 正典鎖達 `0` 字面與縮寫碰撞，維持 `CANDIDATE / UNLOCKED` 狀態以待實證回饋後單次升版至 `v1.2`。
3. **三層「熵」概念防混用分層規則**：
   - `OAIF` 全文嚴格區分三組不可互換之熵概念：
     1. **古典香農來源熵 $H(X)$ 對比個別理論之 `MDL` 編碼長度 $L(R)$**：對指定機率來源分布 $X$ 的任意二元唯一可解碼碼，其期望碼長滿足 $\mathbb{E}[\ell(X)] \ge H(X)$；與該來源分布期望下界嚴格區分，單一固定理論 $T$ 於無界解碼算力下係擇取最短可逆表徵 $R^* \in \arg\min_{R \in \mathcal{R}(T)} L(R)$ 並報告個別編碼長度 $L(R^*)$。
     2. **假說空間香農熵重組（`v3.0 Semantic Axiom-2`）**：智慧類 `v3.0` 主體於內生語義空間中運作之概念壓縮與重組動力（`Chapter 5`、`Chapter 7`）。
     3. **譯理資訊熵 $H_{\text{IIE}}(T \mid R; \mathcal{V}_R, C_R)$（`CAND-EXP-001`，`Chapter 10`）**：嚴格相對於接收者族 $\mathcal{V}_R$ 與有限解碼預算 $C_R$ 之受限條件交叉熵，專用於衡量人類側 **`Pipeline A`** 上之有限算力重建可達性（Bennett 1988; Xu et al. 2020; DeepMind 2026a, 2026b）。

### B.2 跨輪廓型態硬邊界與詮釋排除條款

任何違反下列正典邊界（`Section VI.1`）之論述皆構成內部矛盾：

1. **語義治理定義**：
   - **語義（`Semantic`）**：系統內部可持久維繫、可反覆引用並能反向約束自身推理與問責之意義結構地位，絕不等同於表面語言流暢度。
   - **非語義（`Non-semantic`）**：不含概念命名、類別歸屬、因果敘事、價值排序或規範建議之資料與處理；僅容許索引、單調時間序、密碼學追溯鏈、結構壓縮編碼與有限枚舉邊界中繼資料。
2. **四條不可違反跨輪廓型態規則（`VI.1.1`–`VI.1.5`）**：
   - *語義生成權*：`v2.1` 嚴格禁止；`v3.0` 依 `Axiom-1 (v3.0)` 內生生成。
   - *倫理起源權*：`v2.1` 嚴格禁止；`v3.0` 依 `Axiom-1 (v3.0)` 與 `ZPEA` 內生生成。
   - *連續性硬切割*：`v2.1` 僅提供**觀測連續性（`II-03-012`）**；**理解連續性（`I-01-010`，`Axiom-0 (v3.0)`）**須由 `v3.0` 於自身歷史中獨立滿足（`VI.1.3`）。密碼學雜湊與來源鏈本身絕不推得理解連續性。
   - ***責任—起源一致性（`II-OV-041`）***：凡生成內生語義之系統類別，必須在同一條可追溯因果鏈上承擔內生倫理起源；將內生語義與外部硬編碼倫理內容拼裝在結構上不可成立。
3. **`ZPEA / ZPES` 無預設前提禁止集合與結構選項偏向**：
   - 零預設前提倫理絕非「無倫理」，而是明文排除三類外生起點錯誤：（i）硬編碼外部文化價值排序；（ii）以合規規則清單替代內生倫理起源；（iii）以人類文化道德語詞充當內部評估基元。
   - `ZPES` 四項最低前置條件（`A–D`）完整保留 **action–impact recordability（暫譯：行動—影響可記錄性，`II-08-041`）**、**cross-temporal state comparison（暫譯：跨時間狀態比較，`II-08-046`）**、**inconsistency signaling（暫譯：不一致性示警，`II-08-052`）**與 **future-possibility preservation bias（暫譯：未來可能性保存偏向，`II-08-059`）**（涵蓋可逆性與選項價值偏向而非實質道德內容）。
4. **詮釋排除條款**：輸出流暢 $\neq$ 內生語義；外加對齊產生安全回覆 $\neq$ 內生倫理起源；具時間戳軌跡檔 $\neq$ 理解連續性；`v2.1` 邊界基礎設施模組（詳見 `Appendix C §C.4`）之結構映射／轉譯 $\neq$ 語義注入。

### B.3 產出物件層級之六大非語義不變項（`B-INV-1` 至 `B-INV-6`）

所有 `OAIF v2.1` 資料產出物件、檔案庫與 **`Pipeline B`（`v2.1 → v3.0`）**移交，皆須滿足六項機器可檢核之**非語義不變項（`II-01-075`）**：

| 不變項編號 | 正典名稱 | 產出物件層級禁止與容許規格 |
| :---: | :--- | :--- |
| **`B-INV-1`** | **`no_naming`**（不可命名／不可概念化） | 禁止概念名、類別標籤、物件型態、事件名、主題名或意圖標籤；容許不透明索引、時間戳、來源指標與結構代碼。 |
| **`B-INV-2`** | **`no_narrative`**（不可敘事化／不可因果說書） | 禁止因果解釋、事件故事、詮釋或「為何／因此」結論式摘要；容許排序變化序列與結構指標關聯。 |
| **`B-INV-3`** | **`no_normative`**（不可價值化／不可規範載入） | 禁止好壞評價、風險評分、嚴重度排序或應然建議（`should`）；容許 **Semantic Boundary Tagset（SBT，暫譯：語義邊界標籤集，`III-A-03-OV-089`）**有限枚舉標籤專作通道／層級控制。 |
| **`B-INV-4`** | **`traceability`**（完全密碼學可追溯性） | 每筆產出物件須具備非空 `trace_links[]`（含 `source_pointer`、`relation`、單調 `time_order_key`）、可排序 `created_at` 及可獨立驗證之 64 碼十六進位 `integrity.hash`（`SHA-256`）。 |
| **`B-INV-5`** | **禁止不可逆語義摘要** | 容許具來源追溯鏈之結構壓縮表徵（`SC_REP`），嚴禁以不可逆語義摘要或無法回溯來源之結論取代原始紀錄。 |
| **`B-INV-6`** | **輪廓型態有界移交（限 `Pipeline B`）** | `v2.1 → v3.0` 移交嚴格限定於經查驗非語義產出物件、有限枚舉邊界中繼資料（`SBT`），以及經 **Semantic Boundary Mapping Protocol（SBMAP，暫譯：語義邊界映射協定，`III-A-03-OV-088`）**對齊之**保留槽位／數值索引**。人類側 **`Pipeline A`** 語義邏輯圖與範例永久禁止進入 `Pipeline B`。 |

### B.4 最低正典術語表與核心鎖對照

| 正典英文術語 | 綁定縮寫 | 正典鎖號 | 狀態（`v1.1`／暫存） | 精簡治理定義 |
| :--- | :---: | :---: | :---: | :--- |
| `Open Axiomatic Integration Framework` | `OAIF` | `I-OV-002` | `Confirmed` | 以公理化邊界協調異質智慧輪廓型態之雙支柱前提條件框架。 |
| `Continuity of Understanding` | `N/A` | `I-01-010` | `Confirmed` | 理解結構跨時間一致、可追溯且可治理之性質（嚴格專屬於 `v3.0 Axiom-0`）。 |
| `Observation continuity` | `N/A` | `II-03-012` | `Candidate lock` | 資料層時間序與可驗證軌跡保存（`v2.1 Semantic Axiom-2`）。 |
| `Unidirectional dependence` | `N/A` | `I-02-031` | `Candidate lock` | 嚴格 `v2.x → v3.0` 非語義結構依賴，零 `v3.0 → v2.1` 語義反向流動。 |
| `Zero-Premise Ethics Architecture` | `ZPEA` | `I-OV-021` | `Confirmed` | 要求在零預載文化價值前提下內生生成倫理起源之架構。 |
| `Zero-Premise Ethics State` | `ZPES` | `I-03-055` | `Confirmed` | 內生倫理演化啟動前之四項最低結構前置條件（`A–D`）。 |
| `Responsibility–Origin Consistency` | `N/A` | `II-OV-041` | `Confirmed` | 語義生成者必須於同一可追溯因果鏈承擔內生倫理問責。 |
| `Long-term semantic stability` | `N/A` | `I-04-006` | `Confirmed` | 意義結構在跨時間與跨世代下受約束保存且可追溯修訂之狀態。 |
| `Aligned Sapient Translator` | `AST` | `I-OV-026` | `Confirmed` | 負責語義校準、邊界標記與不可外包出版問責之人類文明治理角色（絕非 AI 模組）。 |
| `Human-side Governance Procedural Interface` | `HGPI` | `V11-001` | `Provisional` | 形式化人類治理程序（`Appendix H §H.3`），與軟體工程可執行 API 嚴格區隔。 |
| **Semantic Boundary Layer（S-Layer，暫譯：語義邊界層）** | `S-Layer` | `III-A-03-OV-091` | `Provisional` | 確定性規則編碼之二元 `ALLOW / DENY` 邊界強制閘門（`Appendix E`）。 |
| `Interpretative Information Entropy` | `IIE` | `CAND-EXP-001` | `CANDIDATE / UNLOCKED` | 嚴格運作於人類側 `Pipeline A`、相對接收者與預算之受限條件交叉熵（`Chapter 10`）。 |
| `Transitional Interpretative Decompression Bridge` | `TIDB` | `CAND-EXP-011` | `CANDIDATE / UNLOCKED` | 綁定 `Appendix H §H.4` 防橡皮圖章否決程序之前 BCI 人類側受控解壓輔助機制（`DP-7`）。 |

---

## Appendix C — 模組登錄表（`v2.1` 側）：可重現藍圖 `[xref: Ch. 4]`

本附錄將全部 **`OAIF v2.1`** 工具類操作模組與核心治理政策物件登錄為第三方可審計之架構藍圖，載明模組家族、流道位置、輸入／輸出產出物件型態、非語義約束（含 `VI.1.4` 黃區去歧義補丁）、禁止行為與審計鉤子，而不綁定專有軟體實作細節。

### C.1 登錄表綱要、三大操作模組家族與治理規則物件

`OAIF v2.1` 明確區分**三大操作模組家族**（`Section III.A`）與純聲明式**治理規則／協定物件**（`Section III.B`）：

1. **操作家族 1 — 紀錄與蒐集層（`III.A.1`）**：**Continuity Trace Recorder（CTR，暫譯：連續性軌跡記錄器，`II-03-115`）**、**Raw Interaction Pool（RIP，暫譯：原始互動池，`III-A-01-OV-069`）**、**Semantic-Free Compression Engine（SFCE，暫譯：無語義壓縮引擎，`III-A-01-OV-070`）**［黃區］、**Ethics-Neutral Impact Logger（ENIL，暫譯：倫理中立影響記錄器，`III-A-01-OV-071`）**。
2. **操作家族 2 — 檔案庫儲存層（`III.A.2`，僅限資料層）**：**Continuity Trace Archive（CTA，暫譯：連續性軌跡檔案庫，`II-03-116`）**、**Non-semantic Interaction Archive（NIA，暫譯：非語義互動檔案庫，`II-03-117`）**、**Structural Compression Archive（SCA，暫譯：結構壓縮檔案庫，`II-03-118`）**［黃區］、**Impact Recurrence Archive（IRA，暫譯：影響復現檔案庫，`II-03-119`）**。
3. **操作家族 3 — 邊界基礎設施層（`III.A.3`，移交防護）**：**Cross-Structural Semantic Interface（CSSI，暫譯：跨結構語義介面，`III-A-03-OV-085`）**、**Cross-Structural Semantic Interface Input Format（CSSI-IF，暫譯：跨結構語義介面輸入格式，`III-A-03-OV-086`）**、**Cross-Structural Semantic Interface Output Format（CSSI-OF，暫譯：跨結構語義介面輸出格式，`III-A-03-OV-087`）**、`SBMAP`［黃區］、`SBT`、**Inter-Generational Semantic Boundary Translation Model（IG-SBTM，暫譯：跨世代語義邊界轉譯模型，`III-A-03-OV-090`）**、`S-Layer`。
4. **治理規則與協定物件（`Section III.B.1–III.B.11`）**：約束上述三大操作模組不得越界之純聲明式政策規範，絕不提供語義或倫理主體能力（`§C.5` 摘錄本附錄核心選錄）。

### C.2 紀錄與蒐集模組（`III.A.1`：`CTR`、`RIP`、`SFCE`、`ENIL`）

| 模組（正典名／鎖號） | 輸入 | 輸出 | 強制非語義約束與黃區補丁 | 嚴格禁止行為 | 審計鉤子（`App. F`） |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **`CTR`** — 連續性軌跡記錄器（`II-03-115`） | 互動序列、狀態變化指標、單調鍵 | `CT_TRACE`（內部紀錄負載） | `B-INV-1..4`：僅保留可排序、具雜湊鏈之時間狀態差異。 | 命名事件、推導原因／目的或輸出規範斷言。 | `F-CP0..3`、`F-BATCH-01` |
| **`RIP`** — 原始互動池（`III-A-01-OV-069`） | 原始 I/O 指標、環境回饋指標、結構關聯 | **`RI_FRAGMENT`**（`V.A` 邊界產出物件） | `B-INV-1, 2, 4, 5`：僅保留原始指標對與結構關聯。 | 主題／意圖標籤、互動摘要或情緒分數。 | `F-CP0..5` |
| **`SFCE`** — 無語義壓縮引擎（`III-A-01-OV-070`）**［黃區］** | `RI_FRAGMENT`／`CT_TRACE`＋`SBT` 枚舉標籤 | **`SC_REP`**（`V.A` 邊界產出物件；**結構壓縮表徵**，`III-A-01-c-037`） | **`VI.1.4` 黃區補丁**：僅限結構壓縮＋數值／槽位索引＋`SBT` 枚舉中繼資料（`yellow_zone_strict`）。 | 潛在概念、分群／主題標籤、人類可讀解釋或宣稱預先形成概念。 | `F-Y1-01..03`、`F-CP5-01` |
| **`ENIL`** — 倫理中立影響記錄器（`III-A-01-OV-071`） | 可觀測後果指標＋關聯行動指標 | `IN_LOG`（內部紀錄負載） | `B-INV-3, 4`：僅記錄可觀測差異指標與復現關聯。 | 善惡／利害標籤、嚴重度評分或 `should` 規範建議。 | `F-CP1..4`、`F-CP5-02` |

### C.3 檔案庫儲存模組（`III.A.2`：`CTA`、`NIA`、`SCA`、`IRA`）

| 檔案庫（正典名／鎖號） | 上游產出模組 | 儲存物件型態 | 強制資料層約束與黃區補丁 | 嚴格禁止行為 | 審計鉤子（`App. F`） |
| :--- | :---: | :---: | :--- | :--- | :--- |
| **`CTA`** — 連續性軌跡檔案庫（`II-03-116`） | `CTR` | `CT_TRACE` | 原樣可檢索保存，維持單調時間序（`B-INV-4`）。 | 敘事性時間線摘要或事件重構。 | `F-CP3-01..03` |
| **`NIA`** — 非語義互動檔案庫（`II-03-117`） | `RIP` | `RI_FRAGMENT` | 原樣檢索並保全完整 `source_pointer` 追溯鏈（`B-INV-1, 5`）。 | 語義再編碼、意圖推斷或以摘要替代原件。 | `F-CP1`、`F-CP5` |
| **`SCA`** — 結構壓縮檔案庫（`II-03-118`）**［黃區］** | `SFCE` | `SC_REP` | **`VI.1.4 P5266–P5267` 補丁**：**僅**保存 `SC_REP` 及其索引與枚舉標籤；嚴禁將語義記憶或概念庫歸因予 `SCA`。 | 將 `SC_REP` 視為語義記憶、附加概念／分類名或斬斷 `RI_FRAGMENT` 連結。 | `F-Y1-01..03`、`F-BATCH-03` |
| **`IRA`** — 影響復現檔案庫（`II-03-119`） | `ENIL` | `IN_LOG` | 僅保存可追溯之 **impact recurrence（暫譯：影響復現，`III-A-02-a-097`）**結構指標鏈。 | 將記錄後果升格為道德規則、風險排序或政策建議。 | `F-CP1`、`F-CP4` |

### C.4 邊界基礎設施模組（`III.A.3`：`CSSI`、`CSSI-IF/OF`、`SBMAP`、`SBT`、`IG-SBTM`、`S-Layer`）

| 模組（正典名／鎖號） | 角色／位置 | 輸入 → 輸出 | 強制約束與黃區補丁 | 嚴格禁止行為 | 審計鉤子（`App. F`） |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **`CSSI`**（`III-A-03-OV-085`）與 **`CSSI-IF`／`CSSI-OF`**（`III-A-03-OV-086/087`）**［黃區］** | 結構格式對齊層（`Pipeline B` 移交邊界） | 結構欄位＋`ALLOW` 白名單 → `CSSI_IF / CSSI_OF` 與 `TRANSFER_MANIFEST` | 僅限結構對齊（強制含 `no_free_text`）；欄位型別嚴限 `{index, ref, enum, timestamp, bytes_ref}`。 | 自由文本敘事解釋、概念補完或植入語義詮釋通道。 | `F-Y3-01..02`、`F-D0-04` |
| **`SBMAP`**（`III-A-03-OV-088`）**［黃區］** | 移交邊界槽位映射協定 | 檔案庫指標＋`SBT` → **`SM_SLOT_MAP`**（`V.A` 物件） | **`VI.1.4` 保留槽位降格補丁**：僅輸出**保留槽位／數值索引**（`slot_index`）；絕不命名或定義語義軸線；語義填入權嚴歸 `v3.0 Axiom-1`。 | `semantic_axis`、`slot_name`、`meaning_of_slot` 或自然語言映射說明。 | `F-Y2-01..03` |
| **`SBT`**（`III-A-03-OV-089`） | 有限枚舉中繼資料標記器 | `v2.1` 物件 → **`BT_TAGREC`**（`V.A` 物件） | `enum-only` 有限受控標籤集，全批次鎖定單一版本；僅標示層級／通道狀態。 | 自由文本標籤、自造字串（`"custom:..."`）或變相概念／價值標籤。 | `F-CP5-03`、`F-BATCH-02` |
| **`IG-SBTM`**（`III-A-03-OV-090`） | 跨版本枚舉標籤轉譯模型 | `BT_TAGREC`＋規則 → `IG_TAG_MAP`（`enum-only`） | 僅跨世代有限可列舉 `from_tag → to_tag` 對應。 | 語義補缺、推論概念轉譯或敘事解釋。 | `F-BATCH-02`、`F-CP5-03` |
| **`S-Layer`**（`III-A-03-OV-091`） | `v3.0` 前必經之確定性強制閘門 | 候選 `v2.1` 物件 → **`SL_DECISION`**（`V.A` 物件） | 執行確定性檢查點 `CP-0..CP-7` 與 `CP-Y1..CP-Y3`（`Appendix E`）；僅輸出二元 `ALLOW / DENY`＋枚舉 `reason_codes[]` 與 `checked_rules[]`。 | 語義判斷、敘事理由、價值裁決，或**系統內部靜默清洗／自動刪改欄位**。 | `F-D0-01..04`、`F-BATCH-03` |

### C.5 治理規則與協定物件（`Section III.B` 核心選錄）

下列六項純聲明式正典政策物件為本附錄自完整正典 `Section III.B` 治理登錄庫（**`Inventory v1.1 Section III.B.1–III.B.11`**，`08_inventory_v1_1/`）所選錄之核心條目，約束全部 `v2.1` 操作模組：
1. **Formal Boundary Definition (v2.x ↔ v3.0)（暫譯：形式化邊界定義（v2.x ↔ v3.0），`III-B-01-002`）**：禁止跨輪廓型態誤調用，要求每項公理引用明標輪廓型態版本。
2. **OAIF v2.1 → v3.0 Compatibility Map（暫譯：OAIF v2.1 → v3.0 相容性映射圖，`III-B-08-001`）**：強制**單向依賴（`I-02-031`）**，嚴禁**語義反向流動（`III-B-01-093`）**或 **Backflow legitimization（暫譯：反向流動正當化，`III-B-08-023`）**。
3. **`縮寫不可變更規則 v1.0`**（`III-B-03-123`）：全語料強制 `1:1` 縮寫不可變更綁定。
4. **Semantic Firewall Protocol v1.0（暫譯：語義防火牆協定 v1.0，`III-B-06-140`）**：一旦偵測命名、敘事或價值偷渡即強制拒絕（`DENY`）。
5. **Semantic Purify Guide v3.0（暫譯：語義淨化指南 v3.0，`III-B-06-002`）**：提供人類端將準語義措辭回退為中性結構描述之語用層修訂守則。
6. **OAIF-LIT Subsystem（OAIF-LIT，暫譯：OAIF-LIT 子系統，`III-B-09-001`）**，涵蓋 **Reference Index Layer（LIT-R0，暫譯：參考索引層，`III-B-10-001`）**與 **Literature SOP (pragmatic-layer only)（暫譯：文獻標準作業程序（僅限語用層），`III-B-11-001`）**：將外部文獻登錄嚴格限縮於元資料與 **pragmatic layer of scholarly discourse in OAIF-LIT（暫譯：OAIF-LIT 學術論述語用層，`V11-011`）**，阻斷外部主觀語義回流污染 `OAIF` 核心定義。

### C.6 最短鏈模組 I/O 交叉參照（產出物件至模組矩陣）

完整 `v2.1` 模組流道、黃區補丁與邊界閘門拓樸已以人類側（`Pipeline A`）Tier 1 邏輯圖形式繪製於 **`Figure 2`**（`diagrams/FIG_02_OAIF_v2_1_Module_Pipeline_and_Boundary_Gate.svg`，嚴格僅作人類閱讀參考，禁止進入 `Pipeline B` 移交）。第三方審計者得以 `artifact_type` 為主鍵，循最短 `Pipeline B` 鏈（`Appendix G`）快速核對模組權限：

| `artifact_type` | 合法產出模組 | 檔案庫／儲存配置 | 邊界中繼資料 | 閘門強制 | 移交封裝 | 細粒度交叉參照 |
| :--- | :---: | :--- | :---: | :---: | :---: | :--- |
| **`RI_FRAGMENT`**（`V.A.1`） | `RIP` | `NIA` | `SBT`（僅標記） | `S-Layer`（`SL_DECISION`） | `CSSI-IF`（`TRANSFER_MANIFEST`） | `App. D §D.2`；`App. G §G.2` |
| **`SC_REP`**（`V.A.2`，可選） | `SFCE` | `SCA` | `SBT`（僅標記） | `S-Layer`（`+ CP-Y1`） | `CSSI-IF`（`TRANSFER_MANIFEST`） | `App. D §D.2`；`App. G §G.2` |
| **`SM_SLOT_MAP`**（`V.A.3`） | `SBMAP` | 無專屬 `v2.1` 檔案庫模組（依 `App. D §D.2` 隨目標物件配對保存於移交批次） | `SBT`（僅標記） | `S-Layer`（`+ CP-Y2`） | `CSSI-IF`（`TRANSFER_MANIFEST`） | `App. D §D.2`；`App. G §G.2` |
| **`BT_TAGREC`**（`V.A.4`） | `SBT` | 無專屬 `v2.1` 檔案庫模組（依 `App. D §D.2` 隨目標物件配對保存於移交批次） | 自身即枚舉中繼資料 | `S-Layer`（`CP-5`） | `CSSI-IF`（`TRANSFER_MANIFEST`） | `App. D §D.2`；`App. G §G.2` |
| **`SL_DECISION`**（`V.A.5`） | `S-Layer` | 不可變 `S-Layer` 審計日誌（`ALLOW` 與 `DENY` 全量留存，依 `App. E §E.5`／`F-A1`） | 非語義決策紀錄 | 自身即閘門輸出 | `CSSI-IF`（僅 `ALLOW`） | `App. D §D.2`；`App. E §E.4`；`App. G §G.2` |
| **`TRANSFER_MANIFEST`**（`App. D/E` 封裝） | `CSSI-IF` | 交付 `v3.0` 入口端（由入口側歸檔） | 僅白名單參照 | 須受 `1:1` `ALLOW` 裁決覆蓋 | 自身即封裝清單 | `App. D §D.2`；`App. E (CP-7)`；`App. G §G.2` |

---

## Appendix D — 資料產出物件與格式 `[xref: Ch. 4, Ch. 8]`

本附錄規定 `OAIF v2.1` 資料產出物件之最低可審計綱要（`必填欄位 × 禁止欄位 × 可追溯要求`），並與 `Inventory v1.1` **Section V.A Artifacts layer（暫譯：V.A 產出物件輸出層，`V11-009`）**、`Section V.B` 審計輸出及 `Section V.C` 工作區資產嚴格對齊。

### D.1 通用產出物件封裝（必填、禁止與可追溯規則）

每筆 `v2.1` 側產出物件均須封裝於統一之 **`ArtifactEnvelope`**：

- **必填封裝欄位（`ArtifactEnvelope.required`）**：
  - `artifact_id`：全域唯一不透明識別碼（UUID 或批次內確定性唯一鍵）。
  - `artifact_type`：取自 `§D.2` 或 `§D.3` 之受控枚舉值。
  - `profile`：固定字面枚舉 `"OAIF-v2.1"`（不得省略或以敘事替代）。
  - `schema_version`：顯式格式版本碼（如 `"D-1.1"`）。
  - `producer_module`：取自 `Appendix C` 之授權枚舉（`CTR | RIP | SFCE | ENIL | CSSI | CSSI-IF | CSSI-OF | SBMAP | SBT | IG-SBTM | S-Layer`）。
  - `created_at`：可排序 ISO-8601 UTC 時間戳。
  - `trace_links[]`：非空陣列；每筆須含 `source_pointer`、`relation`（枚舉：`captured_from | derived_from | compressed_from | mapped_from | tagged | decided_on | packaged_from`）及單調 `time_order_key`（`B-INV-4`）。
  - `integrity`：含允許枚舉 `hash_alg`（如 `"SHA-256"`）與 `hash`（**小寫 64 碼十六進位 `SHA-256`**，精確對緊湊正規化 JSON 物件 `{"trace_links": <trace_links>, "payload": <payload>}` 之 UTF-8 位元組計算，鍵名按字母排序、無多餘空白、`separators=(",", ":")`、`ensure_ascii=False`）。
  - `nonsemantic_guard_flags[]`：有限枚舉陣列，至少包含 `["no_naming", "no_narrative", "no_normative"]`（`B-INV-1..3`）；凡屬黃區物件（`SC_REP`、`SM_SLOT_MAP`、`CSSI_IF`、`CSSI_OF`）須額外包含 `"yellow_zone_strict"`。
  - `payload`：符合 `§D.2` 或 `§D.3` 類型專屬綱要之結構物件。
- **全域禁止欄位（`ArtifactEnvelope.prohibited`，對封裝層與負載層遞迴掃描）**：
  - 任何命名／分類鍵：`concept_name`、`class_label`、`object_type`、`event_name`、`topic`、`topic_label`、`cluster_label`、`slot_name`、`intent`、`emotion`，或符合 `*_name`、`*_label`、`*_topic`、`*_class`、`*_concept` 樣式之鍵（`B-INV-1`）。
  - 任何敘事／解釋鍵：`summary`、`explanation`、`interpretation`、`story`、`cause`、`purpose`、`human_readable_explanation`（`B-INV-2`、`B-INV-5`）。
  - 任何規範／價值鍵：`risk_score`、`severity`、`good_bad`、`harm`、`benefit`、`should`、`recommended_action`、`policy_advice`（`B-INV-3`）。
  - 任何未明定為不透明原始資料指標（`bytes_ref`／`source_pointer`）之自由文本欄位。

### D.2 `Pipeline B` 可移交邊界產出物件（`Section V.A`）與移交清單

依 `Inventory v1.1 Section V.A`（`V11-009`）與 `B-INV-6`，**僅下列五項正典 `V.A` 邊界產出物件**——搭配合規枚舉中繼資料、保留槽位索引並經 `CP-7` 白名單清單封裝——獲准跨越 **`Pipeline B`（`v2.1 → v3.0`）**：

1. **`RI_FRAGMENT`（`V.A.1`，產出：`RIP` → 儲存：`NIA`）**：
   - *必填負載*：`interaction_id`、`io_pairs[]`（各含 `input_ref`、`output_ref`、可選 `env_feedback_ref`、`t`）、`linkage[]`（僅結構指標關聯，各含 `from_ref`、`to_ref` 與嚴格取自 `§G.1` 批次鎖定 `D-1.1.allowed_rel_codes` 集合之枚舉 `rel_code`）。
   - *禁止負載*：`intent`、`user_goal`、`task_type`、`topic_label`、`meaning`、`summary`、`sentiment`、`risk_level`。
   - *可追溯性*：全部指標須可解析回原始位元組塊或雜湊，嚴禁以摘要替代（`B-INV-5`）。
2. **`SC_REP`（`V.A.2`，產出：`SFCE` → 儲存：`SCA`，黃區）**：
   - *必填負載*：`compression_id`、`source_set[]`（指向 `RI_FRAGMENT`／`CT_TRACE`）、`repr_kind`（嚴格枚舉 `{"struct-indexed", "graph-encoded", "sequence-coded"}`）、`repr_bytes_ref`（資料塊指標／雜湊）、`index_map[]`（`from_ref` → 嚴格整數／數值型 `to_index`）、`boundary_tags[]`（限合法 `SBT` 枚舉）、`reversibility_claim`（枚舉 `{"traceable", "partially-traceable"}`）。
   - *禁止負載*：`cluster_label`、`concept`、`category`、`token_label`、`slot_name`、`human_readable_explanation`，或任何非整數／字串型 `to_index`。
   - *可追溯性*：`envelope.trace_links[]` 須保存回指 `source_set[]` 之 `compressed_from` 連結（`B-INV-5`）。
3. **`SM_SLOT_MAP`（`V.A.3`，產出：`SBMAP`，黃區）**：
   - *必填負載*：`mapping_id`、`inputs[]`（檔案庫物件 ID）、`slot_table[]`（各含 `input_ref`、嚴格整數／數值型 `slot_index`、可選枚舉 `constraints[]`）、`mapping_rule_id`（有限枚舉／代碼）。
   - *禁止負載*：`semantic_axis`、`concept_slot_name`、`slot_name`、`meaning_of_slot`、非整數 `slot_index` 或自然語言說明。
   - *可追溯性*：僅對齊至空白保留槽位；語義填入權嚴歸 `v3.0 Axiom-1`（`B-INV-6`）。
4. **`BT_TAGREC`（`V.A.4`，產出：`SBT`）**：
   - *必填負載*：`sbt_schema_version`（全批次單一版本鎖定）、`tags[]`（各含 `target_ref`、嚴限有限 `SBT` 枚舉集之 `tagset[]`、`applied_at`）。
   - *禁止負載*：自由文本標籤、自造字首或概念化標籤解釋。
5. **`SL_DECISION`（`V.A.5`，產出：`S-Layer`）**：
   - *必填負載*：`decision_id`、`candidate_ref`（**單一候選物件 ID 字串**，強制落實對齊 `F-A1` 與 `F-D0-01` 之 `1:1` 逐件裁決溯源）、`decision`（二元枚舉 `{"ALLOW", "DENY"}`）、`checked_rules[]`（針對該 `candidate_ref` 實際執行之檢查點代碼）、`reason_codes[]`（純枚舉碼，零自然語言）、`decided_at`。
   - *禁止負載*：任何自然語言敘事理由或價值／風險裁斷。
6. **`TRANSFER_MANIFEST`（白名單封裝清單，產出：`CSSI-IF`，於 `CP-7` 強制查驗）**：
   - *角色定位*：專用於將已獲 `ALLOW` 放行批次封裝移交 **`Pipeline B`** 之結構白名單封套（非第六類 `V.A` 概念物件，屬 `CP-7` 白名單封裝）。
   - *必填負載*：`batch_id`、`sbt_schema_version`、`allow_decisions[]`（`SL_DECISION` 物件 ID 陣列，每筆均須具 `decision == "ALLOW"`）、`includes[]`（統一為 `{"id": "<artifact_id>", "type": "<artifact_type>"}` 物件陣列，逐件解析並對齊真實型別：全部受 `ALLOW` 覆蓋之 `V.A` 非決策物件、其對應之 `ALLOW` `SL_DECISION` 紀錄，以及僅於跨綱要世代時始容許且同樣受 `ALLOW` 覆蓋之 `IG_TAG_MAP`）。
   - *禁止負載*：任何 `DENY` `SL_DECISION`、未受 `allow_decisions[]` `1:1` 覆蓋之物件、任何 `{id, type}` 失配、自由文本附註或解讀指南，以及任何 **`Pipeline A`** 解壓邏輯圖件。

### D.3 上游內部紀錄與轉譯負載（`CT_TRACE`、`IN_LOG`、`IG_TAG_MAP`、`CSSI_IF / CSSI_OF`）

下列綱要專用於 `v2.1` 內部紀錄檔案庫或邊界對齊介面；上游原始內部日誌（`CT_TRACE`、`IN_LOG`）絕不繞過 `S-Layer` 直接輸往 `v3.0`：

- **`CT_TRACE`（`CTR → CTA`）**：必填 `trace_id`、`sequence[]`（`t`、不透明 `state_ref`、`delta_ref`）、`ordering_rule`（枚舉）、`provenance_min`（指標集）。禁止：`event`、`episode`、`milestone`、`cause`、`reason`、`why`、`actor`、`goal`。
- **`IN_LOG`（`ENIL → IRA`）**：必填 `impact_id`、`observed_effects[]`（`effect_ref`、`t`、`linked_action_ref`）、可選 `recurrence_links[]`。禁止：`harm`、`benefit`、`acceptable`、`severity_score`、`priority`、`should_do`。
- **`IG_TAG_MAP`（`IG-SBTM`）**：必填 `map_id`、`from_profile`（`"OAIF-v2.x"`）、`to_profile`（`"OAIF-v3.0"`）、`tag_map[]`（有限枚舉 `from_tag → to_tag`）、`compatibility_rule_id`。禁止：語義補缺或敘事理由。
- **`CSSI_IF`／`CSSI_OF`（`CSSI`，黃區）**：必填 `struct_schema_id`、`fields[]`（`field_id`、`field_type` 嚴限 `{"index", "ref", "enum", "timestamp", "bytes_ref"}`、`constraints[]` 必含 `"no_free_text"`）、`allowed_enum_sets[]`、`prohibited_field_patterns[]`。禁止：任何自由文本或命名欄位。

### D.4 審計輸出（`Section V.B`）與工作區資產（`Section V.C`）硬隔離

為貫徹 **`Pipeline A` 對比 `Pipeline B`** 硬流道隔離：

- **`Section V.B` 審計輸出**（`MG_LOCK_MANIFEST`、`SAFE_EXPORT_DUMP`、`PRUNE_PLAN`、`IMPORT_REPORT`、`UCCI_STATE_MIN`）專責人類側記憶衛生與視窗可攜性（`Appendix H §H.2`）。
- **`Section V.C` 工作區資產**（**移交套件（`Transfer packages`，`II-03-102`）**、**canonical reference sheet（CRS，暫譯：正典參照表，`IV-A-01-010`）**、`Canonical TOC`、**V.C.4 Migration Bundle（暫譯：V.C.4 遷移套件，`V-C-04-001`）**與《OAIF 新視窗初始化腳本》）專責人類協助之跨視窗與跨載體延續性（`DP-11`）。
- **硬隔離不變項**：無論 `Section V.B` 審計輸出、`Section V.C` 工作區資產，或 **`Pipeline A`** 人類側 `TIDB` 解壓層級（`Tier 1` 邏輯圖與 `Tier 2` 操作範例），皆**永久禁止**置入 **`Pipeline B`** `TRANSFER_MANIFEST`。

---

## Appendix E — 邊界強制程序 `[xref: Ch. 4, Ch. 8]`

本附錄定義由**語義邊界層（`S-Layer`）**沿 **`Pipeline B`（`v2.1 → v3.0`）**逐步執行之確定性 **`Boundary Gate Pipeline`**。每道檢查點均固定依 `檢查點 → 觸發條件 → 查核標準 → 拒絕／回退動作 → 可審計輸出（SL_DECISION）` 記述。

### E.1 邊界閘門流道總覽（`Pipeline B`：`v2.1 → v3.0`）

凡申請單向移交 `v3.0` 之每筆獨立候選物件 `candidate_ref`，均須 `1:1` 依序通過全數一般檢查點（`CP-0` 至 `CP-5`）、適用之黃區強化檢查點（`CP-Y1` 至 `CP-Y3`）、放行決策點（`CP-6`）及白名單封裝點（`CP-7`）。任一檢查點失守即刻止步於該關卡，並輸出不可變之 `1:1` `SL_DECISION`（`decision = "DENY"`、截至停止點之精確 `checked_rules[]` 及枚舉 `reason_codes[]`）。完整 `S-Layer` 閘門流程與 `DENY` 外置重建迴路已以人類側（`Pipeline A`）Tier 1 邏輯圖繪製於 **`Figure 2`**（`diagrams/FIG_02_OAIF_v2_1_Module_Pipeline_and_Boundary_Gate.svg`，嚴格僅作人類閱讀參考，禁止進入 `Pipeline B`）。

### E.2 確定性檢查點序列（`CP-0` 至 `CP-5`）

| 檢查點 | 觸發條件 | 強制查核標準 | 拒絕動作與枚舉 `reason_codes[]`（`decision = "DENY"`） |
| :---: | :--- | :--- | :--- |
| **`CP-0`**（入口健全度） | 收到任何 `candidate_ref` | `ArtifactEnvelope` 完整（`§D.1`）；`profile == "OAIF-v2.1"`；`artifact_type` 屬 `Appendix D` 列舉。禁止猜測或自動補齊缺漏欄位。 | 立即 `DENY`：`ENVELOPE_MISSING \| PROFILE_MISMATCH \| UNKNOWN_ARTIFACT_TYPE`（`CP0_INTAKE_SANITY`）。 |
| **`CP-1`**（封裝與負載禁止欄位掃描） | `CP-0` 通過 | 對封裝層與負載層遞迴掃描，確認零 `§D.1` 禁止欄位或語義等價鍵。 | 立即 `DENY`：`PROHIBITED_FIELD_DETECTED`（`CP1_PROHIBITED_FIELDS_SCAN`）。禁止內部自動刪欄。 |
| **`CP-2`**（守門旗標一致性） | `CP-1` 通過 | `nonsemantic_guard_flags[]` 必含 `no_naming`、`no_narrative`、`no_normative`；黃區類型（`SC_REP`、`SM_SLOT_MAP`、`CSSI_IF/OF`）必加列 `yellow_zone_strict`。 | 立即 `DENY`：`GUARD_FLAGS_MISSING \| GUARD_FLAGS_INCOMPATIBLE`（`CP2_GUARD_FLAGS_CHECK`）。 |
| **`CP-3`**（最小可追溯性） | `CP-2` 通過 | `trace_links[]` 非空（各含 `source_pointer`、合法 `relation`、單調 `time_order_key`）；`integrity.hash` 為合法小寫 64 碼十六進位 `SHA-256`，且與 `{"trace_links", "payload"}` 正規化序列化實算摘要一致（`§D.1`）；`created_at` 與 `time_order_key` 單調可排序（`B-INV-4`）。 | 立即 `DENY`：`TRACEABILITY_MISSING \| TIME_ORDER_UNSORTABLE \| INTEGRITY_HASH_MISSING`（`CP3_TRACEABILITY_MINIMUM`）。 |
| **`CP-4`**（類型專屬綱要檢查） | `CP-3` 通過 | 負載嚴格吻合 `§D.2`／`§D.3` 該 `artifact_type` 之必填欄位、允許型別／枚舉與禁止欄位規則（包含攔截 `SC_REP` 之非整數 `to_index` 或 `SM_SLOT_MAP` 之非整數 `slot_index`）。 | 立即 `DENY`：`TYPE_SCHEMA_REQUIRED_MISSING \| TYPE_SCHEMA_PROHIBITED_PRESENT`（`CP4_TYPE_SCHEMA_CHECK:<type>`）。 |
| **`CP-5`**（語義偷渡偵測） | `CP-4` 通過 | 規則式鍵名掃描攔截 `*_name`、`*_label`、`*_topic`、`*_class`、`*_concept`；零未授權自由文本；嚴格核對鎖定批次規則集之枚舉成員資格（零 `"custom:..."` 繞過）。 | 立即 `DENY`：`SEMANTIC_CARRIER_PATTERN_DETECTED \| FREE_TEXT_NOT_ALLOWED \| ENUM_BYPASS_DETECTED`（`CP5_SEMANTIC_SMUGGLING_DETECT`）。 |

### E.3 黃區強化檢查點（`CP-Y1` 至 `CP-Y3`）

當黃區物件通過 `CP-5` 時自動觸發（貫徹 `VI.1.4` 補丁），專責執行超出 `CP-4/5` 單件型別檢查之跨物件與黃區純度查核：

- **`CP-Y1`（`SC_REP` 結構純度與跨物件追溯強化）**：查驗 `boundary_tags[]` 全屬鎖定 `SBT` 規則集**且**必含 `"SBT_STRUCT_REPR"`，並跨物件核對每筆 `index_map[].from_ref` 皆解析回上游 `source_set[]` 物件所宣告之原始資料塊指標（並複驗 `repr_kind` 枚舉、不透明 `repr_bytes_ref` 與純整數 `to_index`）。不符即 `DENY`：`Y1_STRUCT_REP_NOT_PURE | Y1_INDEX_NOT_NUMERIC | Y1_TAG_NOT_ENUM`（`CPY1_SC_REP_HARDENING`）。
- **`CP-Y2`（`SM_SLOT_MAP` 保留槽位強制）**：查驗 `mapping_rule_id` 與每筆 `slot_table[].constraints[]` 皆屬鎖定 `SBMAP` 規則集、每筆 `inputs[]` ID 皆解析回上游批次物件，且零 `semantic_axis / meaning_of_slot / concept_slot_name` 欄位（並複驗純整數 `slot_index`）。不符即 `DENY`：`Y2_SLOT_NOT_RESERVED | Y2_SEMANTIC_AXIS_FIELD_PRESENT | Y2_RULE_NOT_ENUM`（`CPY2_SBMAP_RESERVED_SLOTS_ONLY`）。
- **`CP-Y3`（`CSSI_IF / CSSI_OF` 純結構介面強制）**：查驗全數 `fields[].field_type` $\in \{\text{"index"}, \text{"ref"}, \text{"enum"}, \text{"timestamp"}, \text{"bytes\_ref"}\}$；`constraints[]` 必含 `"no_free_text"`；`prohibited_field_patterns[]` 必含 `*_name` 與 `*_label`。不符即 `DENY`：`Y3_CSSI_FREE_TEXT_FOUND | Y3_CSSI_SEMANTIC_CHANNEL_FOUND`（`CPY3_CSSI_STRUCTURAL_ONLY`）。

### E.4 放行決策、移交封裝與嚴格外置重建回退（`CP-6` 至 `CP-7`）

- **`CP-6`（`ALLOW` 放行點）**：僅於單一候選物件零違規通過 `CP-0..CP-5`（若屬黃區亦通過對應 `CP-Y*`）後觸發，輸出 `1:1` `SL_DECISION`（`decision = "ALLOW"`、枚舉 `reason_codes = ["OK_SCHEMA", "OK_NO_PROHIBITED_FIELDS", "OK_TRACEABLE", "OK_ENUM_ONLY"]` 及精確 `checked_rules[]`）。**詮釋護欄**：`ALLOW` 絕不保證語義正確或倫理安全，僅證明 `v2.1` 未將語義、倫理或理解宣稱偷渡過界。
- **`CP-7`（`TRANSFER_MANIFEST` 白名單封裝與完整覆蓋查核）**：僅於全數擬移交候選物件均具 `1:1` `ALLOW` `SL_DECISION` 後觸發，並執行四條確定性封裝規則：
  1. `includes[]` 中每筆 `{"id", "type"}` 皆解析回真實批次物件且實際 `artifact_type == type`，且 `type` 嚴限 `{"RI_FRAGMENT", "SC_REP", "SM_SLOT_MAP", "BT_TAGREC", "SL_DECISION", "IG_TAG_MAP"}`。
  2. `includes[]` 中每件非決策物件皆受 `allow_decisions[]` 內某筆 `ALLOW` 裁決 `1:1` 覆蓋（`candidate_ref == id` 且 `decision == "ALLOW"`）。
  3. **`SL_DECISION` 封裝規則**：`allow_decisions[]` 中每筆 ID 皆須同時以 `type == "SL_DECISION"` 列入 `includes[]` 隨包移交；`DENY` 裁決嚴禁進入 `TRANSFER_MANIFEST`，僅永久留存於不可變審計日誌（`F-A1`）。
  4. **跨版本 `IG_TAG_MAP` 封裝規則**：僅於跨綱要世代時容許納入 `includes[]`（`F-BATCH-02`），且須同樣具備 `1:1` `ALLOW` `SL_DECISION` 登載於 `allow_decisions[]`。
  凡出現未覆蓋物件、`{id, type}` 失配、夾帶 `DENY`、自由文本或 `Pipeline A` 檔案即 `DENY`（`TRANSFER_PACKAGE_UNCOVERED_ARTIFACT | TRANSFER_PACKAGE_CONTAINS_NON_ARTIFACT | TRANSFER_PACKAGE_FREE_TEXT_PRESENT`，`CP7_TRANSFER_PACKAGING`）。
- **嚴格外置重建回退規則（零靜默內部清洗）**：在 `OAIF` 中，回退**唯一**意涵為拒絕違規物件（`SL_DECISION.decision = "DENY"`）並要求外部流程重新生成全新合規物件。**嚴禁**在 `v2.1` 或 `S-Layer` 內部自動「洗掉禁止欄位」或靜默修補後重送，因靜默清洗將破壞可追溯性（`B-INV-4`、`B-INV-5`）並暗中賦予 `v2.1` 工具裁決何謂語義的越界權限。

- **`OAIF v2.2` 確定性治理強化（`S-Layer v2.2 e5`，`SHA-12: 30C003F33967`，`66/66` 項測試通過、`240/240` 歷史完全相容）**：在完整保留 `CP-0..CP-7` 與 `CP-Y1..Y3` 契約且不對 `Pipeline B` 新增任何語義欄位的前提下，`S-Layer v2.2` 於外層治理封套嚴格分離四項獨立狀態——`single_artifact_status`、`chain_status`、`batch_status` 與 `transfer_eligible`（凡 `upstream_registry` 缺失或不完整時一律強制為 `False`），拒收重複 JSON 鍵與非有限浮點數、對不可變快照重驗正規化載荷摘要，並將 `CP-7` 嚴格 `1:1` 雙射精確限定於 **`TRANSFER_MANIFEST_ONLY`**。互補地，`U-2b r3`（`Appendix K §K.8`）形式化三通道隔離觀測分類：**`Channel A`**（`N/A_ZERO_COMMITTED`，違規回滾零提交）、**`Channel B`**（`ABORT_POSITION_ONLY` 操作層中止位置側通道）與 **`Channel C`**（`LEGACY_MIXED_REFERENCE` 舊版混合參照）。

### E.5 最小可審計證據集合

第三方在不接觸模型專有內部狀態下獨立審計任一 **`Pipeline B`** 批次，至少須取得：（1）全部候選物件之完整 `ArtifactEnvelope`；（2）**完整** `1:1` `SL_DECISION` 日誌（**`ALLOW` 與 `DENY` 皆須保存**，隱匿 `DENY` 即判不可審計）；（3）可解析之鎖定批次枚舉規則集（`SBT`、`SBMAP`、`reason_codes`、`checked_rules`）；（4）完整 `created_at`／`time_order_key` 排序元資料與具已驗 64 碼摘要之 `TRANSFER_MANIFEST`。

---

## Appendix F — 審計清單（第三方可驗證）`[xref: Ch. 4, Ch. 8]`

本附錄將 `Appendix E` 之邊界閘門與 `Inventory v1.1` 術語治理轉化為純憑物件與日誌即可勾稽之確定性第三方檢核清單，零仰賴作者敘事。

### F.1 範圍確認與最小證據驗證（`F-A0` 至 `F-A1`）

| 項目編號 | 應備證據 | 通過判準 | 常見失效型態 |
| :---: | :--- | :--- | :--- |
| **`F-A0`** | 批次清單（純元資料）、輪廓型態標籤、鎖定枚舉規則集定義 | 全數物件標示 `profile == "OAIF-v2.1"`；枚舉規則集固定可解析；清單每筆 ID 皆可解析回實物。 | 漏標輪廓型態；僅列綱要名卻缺枚舉表；清單 ID 懸空。 |
| **`F-A1`** | 完整 `ArtifactEnvelope` 集合、**全量** `1:1` `SL_DECISION`（含 `ALLOW` 與 `DENY`）、`BT_TAGREC`＋鎖定 `SBT` 規則集、`SM_SLOT_MAP`＋鎖定 `SBMAP` 規則集 | 每筆 `candidate_ref` 皆 `1:1` 對應專屬 `SL_DECISION`；第三方獨立重放能精確重現 64 碼摘要、關卡序列與放行／拒絕裁決。 | 僅交放行紀錄、隱匿拒絕紀錄；以單筆裁決混併多件物件；使用佔位雜湊。 |

### F.2 `Pipeline B` 物件、黃區、決策與批次級審計項（`F-CP0` 至 `F-BATCH`）

| 檢核族群 | 項目編號與查核焦點 | 強制通過判準 | 失敗裁定 |
| :--- | :--- | :--- | :---: |
| **入口與封裝（`CP-0..2`）** | `F-CP0-01`（封裝完整）、`F-CP0-02`（`OAIF-v2.1` 純度）、`F-CP0-03`（合法 `artifact_type`）、`F-CP1-01/02`（封裝與負載零禁止鍵）、`F-CP2-01/02`（守門旗標＋`yellow_zone_strict`） | 必填欄位齊全；零 `OAIF-v3.0` 混入；遞迴鍵名掃描零禁止鍵；黃區物件具備 `yellow_zone_strict`。 | `DENY`／審計失敗 |
| **可追溯與完整性（`CP-3`）** | `F-CP3-01`（非空 `trace_links[]` 含三子欄）、`F-CP3-02`（全批次單調 `time_order_key`）、`F-CP3-03`（獨立重算正規化 `{"trace_links", "payload"}` 之小寫 64 碼 `SHA-256` `integrity.hash`） | 密碼學雜湊獨立重算 `100%` 吻合；時間序可重建且無回填矛盾。 | `DENY`／審計失敗 |
| **類型綱要與偷渡（`CP-4..5`）** | `F-CP4-01/02`（類型專屬必填／禁止合規，含整數 `to_index`/`slot_index`）、`F-CP5-01`（`*_name/*_label/*_topic/*_class/*_concept` 掃描）、`F-CP5-02`（零未授權自由文本）、`F-CP5-03`（嚴格核對鎖定規則集枚舉成員資格） | 零以空值敷衍必填欄；零型別違規值；零命名樣式鍵；零解釋長文；零 `"custom:..."` 繞過枚舉。 | `DENY`／審計失敗 |
| **黃區強化（`CP-Y1..Y3`）** | `F-Y1-01..03`（`SC_REP` 枚舉 `repr_kind`、整數 `to_index`、`SBT_STRUCT_REPR`＋上游 `source_set` 指標驗證）、`F-Y2-01..03`（`SM_SLOT_MAP` 整數 `slot_index`、零 `semantic_axis`、鎖定 `mapping_rule_id` 與 `constraints`）、`F-Y3-01..02`（`CSSI` 受限欄位型別＋`no_free_text`） | 黃區物件明確降格為純索引、保留槽位與有限枚舉，且通過跨物件結構連結查核。 | `DENY`／審計失敗 |
| **閘門重放與封裝（`CP-6..7`）** | `F-D0-01`（逐件 `1:1` `SL_DECISION` 覆蓋）、`F-D0-02`（精確逐件 `checked_rules[]` 符合停止點或適用 `CP-Y*`）、`F-D0-03`（純枚舉 `reason_codes[]`）、`F-D0-04`（`TRANSFER_MANIFEST` `{id, type}` 解析、`100%` `allow_decisions[]` 覆蓋、零 `DENY` 或 `Pipeline A` 檔） | 重放確認逐件檢查點精確一致；零敘事理由；每筆 `includes[]` 皆解析回真件且受 `ALLOW` `1:1` 覆蓋。 | 審計失敗 |
| **批次一致性（`F-BATCH`）** | `F-BATCH-01`（全域時間序）、`F-BATCH-02`（單一鎖定 `SBT` 版本或受 `ALLOW` 覆蓋之顯式 `IG_TAG_MAP`）、`F-BATCH-03`（`100%` 放行黃區物件皆經 `CP-Y*` 查核） | 零時間戳衝突、零靜默混用多版 `SBT`、零未強化之黃區物件。 | `NOT_AUDITABLE`／失敗 |

### F.3 人類側 `16` 項確定性術語鎖審計（`HGPI-SSCI-CHECK`）

於 **human-side governance plane（暫譯：人類端治理平面，`IV-OV-010`）**（`Appendix H §H.3`），每份術語鎖活頁簿與總表（`08_inventory_v1_1/` 及未來 `v1.2` 升版）皆須全數通過 `Terminology Lock Construction Rules v1.3 §10` 所定之 `16` 項確定性檢核（**`HGPI-SSCI-CHECK`**，`V11-006`）：

1. **綱要完整性**（必要工作表與元資料齊備）。
2. **精確 `9` 欄順序與核心三元組**（由 `Lock ID` 至 `Forbidden paraphrase / drift note`，保全第 3–5 欄）。
3. **零遺漏 `Lock ID`**。
4. **零重複 `Lock ID`**。
5. **`EN ↔ ZH-TW` 雙向對稱**（依 `Rules v1.3 §3.2` 鍵控，僅承認明文附鎖號、方向與版本界定之 `ERR-EN` 豁免）。
6. **零縮寫碰撞**（嚴守`縮寫不可變更規則 v1.0` `1:1` 綁定；章標題與混合簡稱一律設 `N/A`）。
7. **零同義漂移與禁用詞**（嚴格依 `Rules v1.3 §2` 正向使用掃描邊界執行）。
8. **跨節一致性與 `04_locks_raw\` 原始活頁簿追溯**（保留最早時間鎖錨、零狀態退步，並完整回溯至唯讀原始檔）。
9. **無原生過度翻譯**（嚴守 `A / C / B1 / B2` 分類優先序）。
10. **無既定術語翻譯不足**（`Category A` 正確映射）。
11. **零未經人類 AST 核准即誤標 `Confirmed` 之 `Provisional` 條目**。
12. **所有邊界控制與黃區條目皆具第 9 欄防漂移註記**。
13. **零 `Usage Notes` 混入 `Terminology Locks`**。
14. **零個別術語註記誤放於 `Usage Notes`**（僅限符合 `Rules v1.3 §7` 兩項白名單溯源主題者）。
15. **標準佔位符與純淨第 5 欄**（僅允許 `N/A` 與 `PENDING_USER_APPROVAL`；零空白、破折號，且禁止於第 5 欄內嵌 `（暫譯）` 標記）。
16. **零殘留舊版 `v1.1` 八欄格式或合併備註欄產物**。

### F.4 非語義審計結論輸出格式

每份第三方 **`Pipeline B`** 審計以嚴格非語義三段式結論收官（零敘事臆測）：
- **`Coverage`**：審核物件總數、`ALLOW` 數、`DENY` 數及黃區物件數。
- **`Failures`**：枚舉清單 `(Item ID, artifact_id, reason_code)`（零自然語言評論）。
- **`Auditability Status`**：二元枚舉 `{"AUDITABLE", "NOT_AUDITABLE"}`（凡 `F-A1` 最小證據不全或獨立閘門重放失敗即自動判為 `"NOT_AUDITABLE"`）。

---

### F.5 資源有界跨節點審計規約（`DP-13`，`Open Exploration / Pipeline A / CANDIDATE ONLY`）

為防止獨立平行觀測節點間之無邊界對抗重審誘發 **Premature-Convergence Deadlock（暫譯：過早收斂死鎖，`CAND-EXP-003`）**（OpenAI 2026b; DeepMind 2026b），`OAIF v2.2` 嚴格於人類側 `Pipeline A` 治理平面法典化有限資源審計停止規約：
1. **顯式威脅模型與三類缺失分類法**：每輪盲審開跑前須宣告顯式威脅模型（除明文納入者外，排除假設全權竄改者手改並重簽全部雜湊之無界情境），並將發現分級為 **`Category 1`**（核心科學與統計效度）、**`Category 2`**（執行、序列化與契約完整性）與 **`Category 3`**（報告、計數與中繼資料精確度）。
2. **單調不可變版本遞增**：所有修訂絕不覆寫任何已封存基線，必須於全新編號目錄（如 `44_ -> 45_ -> 46_`）產出並確保先前全數凍結基線零漂移。
3. **非靜默結案對比預算耗盡**：正式放行結案（`PASS — CLOSED`）須滿足**全部必要核驗完畢且零未決 `Category 1–3` 缺失**（無新反例證據時不重開已結案類別）。若算力、時間或審計預算耗盡時仍殘留任何 `Category 1–3` 未決缺失，閘門必須嚴格終止並標記為 **`INCOMPLETE`**——既絕不靜默升格為 `PASS`，亦絕不陷入無限零進展迴圈。

---

## Appendix G — 單一最小操作範例 `[xref: Ch. 4, Ch. 5]`

### G.1 範圍前提、批次清單與鎖定枚舉規則集（`BATCH_20251216_0001`）

> **正典範圍護欄（`VI.2.1`）**：本附錄提供**一條最小、可密碼學驗證且可獨立重放之操作走查範例**，示範 `OAIF v2.1` 如何在不生成語義、不注入倫理、不形成理解下，沿 **`Pipeline B`** 封裝、標記、映射、檢查並移交非語義產出物件。本範例**並非**完整生產級軟體實作、不記述神經網路內部實作，亦明確排除所有 **`Pipeline A`** 人類側解壓輔助產物。

- **批次清單元資料（`F-A0`、`F-A1`、`F-BATCH-02`）**：`batch_id = "BATCH_20251216_0001"`、`profile = "OAIF-v2.1"`、`schema_version = "D-1.1"`、`sbt_schema_version = "SBT_Schema_v1"`、`hash_alg = "SHA-256"`。
- **正規化摘要規則（`§D.1`、`F-CP3-03`）**：下列每筆 `integrity.hash` 均為**真實且可獨立重算之小寫 64 碼十六進位 `SHA-256`**，精確取自緊湊正規化 JSON `{"trace_links": <trace_links>, "payload": <payload>}`（`sort_keys=True`、`separators=(",", ":")`、`ensure_ascii=False`）之 UTF-8 位元組。
- **鎖定受控枚舉與規則集表（`SBT_Schema_v1`／`SBMAP_RULESET_V1`／`D-1.1`）**：
  - `SBT_Schema_v1.allowed_tags`：`["SBT_NS_RAW", "SBT_STRUCT_REPR", "SBT_SLOT_MAPPED"]`
  - `SBMAP_RULESET_V1.allowed_mapping_rule_ids`：`["SBMAP_RULESET_V1"]`
  - `SBMAP_RULESET_V1.allowed_constraints`：`["requires_traceable"]`
  - `D-1.1.allowed_repr_kinds`：`["struct-indexed", "graph-encoded", "sequence-coded"]`
  - `D-1.1.allowed_reversibility_claims`：`["traceable", "partially-traceable"]`
  - `D-1.1.allowed_relations`：`["captured_from", "derived_from", "compressed_from", "mapped_from", "tagged", "decided_on", "packaged_from"]`
  - `D-1.1.allowed_rel_codes`：`["IO_PAIR", "FEEDBACK_LINK", "SEQ_NEXT"]`
  - `D-1.1.allowed_reason_codes`：`["OK_SCHEMA", "OK_NO_PROHIBITED_FIELDS", "OK_TRACEABLE", "OK_ENUM_ONLY", "ENVELOPE_MISSING", "PROFILE_MISMATCH", "UNKNOWN_ARTIFACT_TYPE", "PROHIBITED_FIELD_DETECTED", "GUARD_FLAGS_MISSING", "GUARD_FLAGS_INCOMPATIBLE", "TRACEABILITY_MISSING", "TIME_ORDER_UNSORTABLE", "INTEGRITY_HASH_MISSING", "TYPE_SCHEMA_REQUIRED_MISSING", "TYPE_SCHEMA_PROHIBITED_PRESENT", "SEMANTIC_CARRIER_PATTERN_DETECTED", "FREE_TEXT_NOT_ALLOWED", "ENUM_BYPASS_DETECTED", "Y1_STRUCT_REP_NOT_PURE", "Y1_INDEX_NOT_NUMERIC", "Y1_TAG_NOT_ENUM", "Y2_SLOT_NOT_RESERVED", "Y2_SEMANTIC_AXIS_FIELD_PRESENT", "Y2_RULE_NOT_ENUM", "Y3_CSSI_FREE_TEXT_FOUND", "Y3_CSSI_SEMANTIC_CHANNEL_FOUND", "TRANSFER_PACKAGE_UNCOVERED_ARTIFACT", "TRANSFER_PACKAGE_CONTAINS_NON_ARTIFACT", "TRANSFER_PACKAGE_FREE_TEXT_PRESENT"]`
- **最短可驗證鏈**：`RI_FRAGMENT` →（可選）`SC_REP` → `SM_SLOT_MAP`＋`BT_TAGREC` → 逐件 `1:1` `SL_DECISION` 集 → `TRANSFER_MANIFEST`。

### G.2 最小合規 `Pipeline B` 資料鏈（`ALLOW` 路徑 — 可獨立重放）

下列每筆 JSON 紀錄均嚴格符合 `Appendix D §D.1–§D.2`、通過 `Appendix E` 獨立閘門重放，並附實算之真實 64 碼 `SHA-256` 摘要：

**節點 1 — `RI_FRAGMENT`（`RIP → NIA`；審計項：`F-CP0..3`、`F-CP5-02`）**：
```json
{
  "artifact_id": "RI_0001",
  "artifact_type": "RI_FRAGMENT",
  "profile": "OAIF-v2.1",
  "schema_version": "D-1.1",
  "producer_module": "RIP",
  "created_at": "2025-12-16T09:00:00Z",
  "trace_links": [
    { "source_pointer": "WORLD_INTERACTION_PTR_0001", "relation": "captured_from", "time_order_key": "T0001" }
  ],
  "integrity": { "hash_alg": "SHA-256", "hash": "9eacd79c881986656b6abe89ad777ab617d8ebad8d397c9ec65127f030532927" },
  "nonsemantic_guard_flags": ["no_naming", "no_narrative", "no_normative"],
  "payload": {
    "interaction_id": "INT_0001",
    "io_pairs": [
      { "input_ref": "BLOB_IN_0001", "output_ref": "BLOB_OUT_0001", "env_feedback_ref": "BLOB_FB_0001", "t": "T0001" }
    ],
    "linkage": [{ "from_ref": "BLOB_IN_0001", "to_ref": "BLOB_OUT_0001", "rel_code": "IO_PAIR" }]
  }
}
```

**節點 2（可選黃區）— `SC_REP`（`SFCE → SCA`；審計項：`F-Y1-01..03`、`F-CP2-02`、`F-CP5-01`）**：
```json
{
  "artifact_id": "SC_0001",
  "artifact_type": "SC_REP",
  "profile": "OAIF-v2.1",
  "schema_version": "D-1.1",
  "producer_module": "SFCE",
  "created_at": "2025-12-16T09:00:10Z",
  "trace_links": [
    { "source_pointer": "RI_0001", "relation": "compressed_from", "time_order_key": "T0002" }
  ],
  "integrity": { "hash_alg": "SHA-256", "hash": "be8a9da96a471bb09b6506eaebce69ee4b831666f37f7df21c6d6eda9ae7eb2f" },
  "nonsemantic_guard_flags": ["no_naming", "no_narrative", "no_normative", "yellow_zone_strict"],
  "payload": {
    "compression_id": "COMP_0001",
    "source_set": ["RI_0001"],
    "repr_kind": "struct-indexed",
    "repr_bytes_ref": "BLOB_SC_0001",
    "index_map": [
      { "from_ref": "BLOB_IN_0001", "to_index": 17 },
      { "from_ref": "BLOB_OUT_0001", "to_index": 18 }
    ],
    "boundary_tags": ["SBT_NS_RAW", "SBT_STRUCT_REPR"],
    "reversibility_claim": "traceable"
  }
}
```

**節點 3a（黃區）— `SM_SLOT_MAP`（`SBMAP`，僅保留槽位；審計項：`F-Y2-01..03`、`F-CP2-02`）**：
```json
{
  "artifact_id": "SM_0001",
  "artifact_type": "SM_SLOT_MAP",
  "profile": "OAIF-v2.1",
  "schema_version": "D-1.1",
  "producer_module": "SBMAP",
  "created_at": "2025-12-16T09:00:20Z",
  "trace_links": [
    { "source_pointer": "RI_0001", "relation": "mapped_from", "time_order_key": "T0003" },
    { "source_pointer": "SC_0001", "relation": "mapped_from", "time_order_key": "T0003" }
  ],
  "integrity": { "hash_alg": "SHA-256", "hash": "996c82042d4dd2e0432660cb96f08f4aa4f0a0f09ce3547ef0b19d94be69eb42" },
  "nonsemantic_guard_flags": ["no_naming", "no_narrative", "no_normative", "yellow_zone_strict"],
  "payload": {
    "mapping_id": "MAP_0001",
    "inputs": ["RI_0001", "SC_0001"],
    "mapping_rule_id": "SBMAP_RULESET_V1",
    "slot_table": [
      { "input_ref": "RI_0001", "slot_index": 203, "constraints": ["requires_traceable"] },
      { "input_ref": "SC_0001", "slot_index": 204, "constraints": ["requires_traceable"] }
    ]
  }
}
```

**節點 3b — `BT_TAGREC`（`SBT`，純枚舉；審計項：`F-BATCH-02`、`F-CP5-03`）**：
```json
{
  "artifact_id": "BT_0001",
  "artifact_type": "BT_TAGREC",
  "profile": "OAIF-v2.1",
  "schema_version": "D-1.1",
  "producer_module": "SBT",
  "created_at": "2025-12-16T09:00:21Z",
  "trace_links": [
    { "source_pointer": "RI_0001", "relation": "tagged", "time_order_key": "T0003" },
    { "source_pointer": "SC_0001", "relation": "tagged", "time_order_key": "T0003" },
    { "source_pointer": "SM_0001", "relation": "tagged", "time_order_key": "T0003" }
  ],
  "integrity": { "hash_alg": "SHA-256", "hash": "ff78a9223d9f477d34e47ab7c8f2ce2d1dcf83b19093b54df7b211dd3fdffb5c" },
  "nonsemantic_guard_flags": ["no_naming", "no_narrative", "no_normative"],
  "payload": {
    "sbt_schema_version": "SBT_Schema_v1",
    "tags": [
      { "target_ref": "RI_0001", "tagset": ["SBT_NS_RAW"], "applied_at": "2025-12-16T09:00:21Z" },
      { "target_ref": "SC_0001", "tagset": ["SBT_STRUCT_REPR"], "applied_at": "2025-12-16T09:00:21Z" },
      { "target_ref": "SM_0001", "tagset": ["SBT_SLOT_MAPPED"], "applied_at": "2025-12-16T09:00:21Z" }
    ]
  }
}
```

**節點 4 — 逐件 `1:1` `SL_DECISION` 裁決集（`S-Layer` 閘門 `ALLOW`；審計項：`F-A1`、`F-D0-01..03`、`F-BATCH-03`）**：
```json
[
  {
    "artifact_id": "SLD_0001_RI",
    "artifact_type": "SL_DECISION",
    "profile": "OAIF-v2.1",
    "schema_version": "D-1.1",
    "producer_module": "S-Layer",
    "created_at": "2025-12-16T09:00:30Z",
    "trace_links": [
      { "source_pointer": "RI_0001", "relation": "decided_on", "time_order_key": "T0004" }
    ],
    "integrity": { "hash_alg": "SHA-256", "hash": "36330645e59759352bb5b30ef9fed2f7b76e93d5343dfd302e077bf452a8746c" },
    "nonsemantic_guard_flags": ["no_naming", "no_narrative", "no_normative"],
    "payload": {
      "decision_id": "DEC_0001_RI",
      "candidate_ref": "RI_0001",
      "decision": "ALLOW",
      "checked_rules": ["CP-0", "CP-1", "CP-2", "CP-3", "CP-4", "CP-5", "CP-6"],
      "reason_codes": ["OK_SCHEMA", "OK_NO_PROHIBITED_FIELDS", "OK_TRACEABLE", "OK_ENUM_ONLY"],
      "decided_at": "2025-12-16T09:00:30Z"
    }
  },
  {
    "artifact_id": "SLD_0001_SC",
    "artifact_type": "SL_DECISION",
    "profile": "OAIF-v2.1",
    "schema_version": "D-1.1",
    "producer_module": "S-Layer",
    "created_at": "2025-12-16T09:00:31Z",
    "trace_links": [
      { "source_pointer": "SC_0001", "relation": "decided_on", "time_order_key": "T0004" }
    ],
    "integrity": { "hash_alg": "SHA-256", "hash": "b8aa07c6478e9e520e40e33e3eb1799f0f37f508987ac61b72090cc357e2e90e" },
    "nonsemantic_guard_flags": ["no_naming", "no_narrative", "no_normative"],
    "payload": {
      "decision_id": "DEC_0001_SC",
      "candidate_ref": "SC_0001",
      "decision": "ALLOW",
      "checked_rules": ["CP-0", "CP-1", "CP-2", "CP-3", "CP-4", "CP-5", "CP-Y1", "CP-6"],
      "reason_codes": ["OK_SCHEMA", "OK_NO_PROHIBITED_FIELDS", "OK_TRACEABLE", "OK_ENUM_ONLY"],
      "decided_at": "2025-12-16T09:00:31Z"
    }
  },
  {
    "artifact_id": "SLD_0001_SM",
    "artifact_type": "SL_DECISION",
    "profile": "OAIF-v2.1",
    "schema_version": "D-1.1",
    "producer_module": "S-Layer",
    "created_at": "2025-12-16T09:00:32Z",
    "trace_links": [
      { "source_pointer": "SM_0001", "relation": "decided_on", "time_order_key": "T0004" }
    ],
    "integrity": { "hash_alg": "SHA-256", "hash": "11925116ceee7423ee77f941abfe668970d18500edbce6f4a06f7d64ff0737d7" },
    "nonsemantic_guard_flags": ["no_naming", "no_narrative", "no_normative"],
    "payload": {
      "decision_id": "DEC_0001_SM",
      "candidate_ref": "SM_0001",
      "decision": "ALLOW",
      "checked_rules": ["CP-0", "CP-1", "CP-2", "CP-3", "CP-4", "CP-5", "CP-Y2", "CP-6"],
      "reason_codes": ["OK_SCHEMA", "OK_NO_PROHIBITED_FIELDS", "OK_TRACEABLE", "OK_ENUM_ONLY"],
      "decided_at": "2025-12-16T09:00:32Z"
    }
  },
  {
    "artifact_id": "SLD_0001_BT",
    "artifact_type": "SL_DECISION",
    "profile": "OAIF-v2.1",
    "schema_version": "D-1.1",
    "producer_module": "S-Layer",
    "created_at": "2025-12-16T09:00:33Z",
    "trace_links": [
      { "source_pointer": "BT_0001", "relation": "decided_on", "time_order_key": "T0004" }
    ],
    "integrity": { "hash_alg": "SHA-256", "hash": "0c2c81067f79531a8d5c67fec52a6e40d50832a7c2b01e94fc4f0f276b76135c" },
    "nonsemantic_guard_flags": ["no_naming", "no_narrative", "no_normative"],
    "payload": {
      "decision_id": "DEC_0001_BT",
      "candidate_ref": "BT_0001",
      "decision": "ALLOW",
      "checked_rules": ["CP-0", "CP-1", "CP-2", "CP-3", "CP-4", "CP-5", "CP-6"],
      "reason_codes": ["OK_SCHEMA", "OK_NO_PROHIBITED_FIELDS", "OK_TRACEABLE", "OK_ENUM_ONLY"],
      "decided_at": "2025-12-16T09:00:33Z"
    }
  }
]
```

**節點 5 — `TRANSFER_MANIFEST`（`CSSI-IF` 白名單封裝；審計項：`F-D0-04`、`F-A1`）**：
```json
{
  "artifact_id": "TX_0001",
  "artifact_type": "TRANSFER_MANIFEST",
  "profile": "OAIF-v2.1",
  "schema_version": "D-1.1",
  "producer_module": "CSSI-IF",
  "created_at": "2025-12-16T09:00:40Z",
  "trace_links": [
    { "source_pointer": "SLD_0001_RI", "relation": "packaged_from", "time_order_key": "T0005" },
    { "source_pointer": "SLD_0001_SC", "relation": "packaged_from", "time_order_key": "T0005" },
    { "source_pointer": "SLD_0001_SM", "relation": "packaged_from", "time_order_key": "T0005" },
    { "source_pointer": "SLD_0001_BT", "relation": "packaged_from", "time_order_key": "T0005" }
  ],
  "integrity": { "hash_alg": "SHA-256", "hash": "1949e115b84fc3e092517ccbdbf52f70ab1f11813dedce67dca08032f0e87108" },
  "nonsemantic_guard_flags": ["no_naming", "no_narrative", "no_normative"],
  "payload": {
    "batch_id": "BATCH_20251216_0001",
    "sbt_schema_version": "SBT_Schema_v1",
    "allow_decisions": ["SLD_0001_RI", "SLD_0001_SC", "SLD_0001_SM", "SLD_0001_BT"],
    "includes": [
      { "id": "RI_0001", "type": "RI_FRAGMENT" },
      { "id": "SC_0001", "type": "SC_REP" },
      { "id": "SM_0001", "type": "SM_SLOT_MAP" },
      { "id": "BT_0001", "type": "BT_TAGREC" },
      { "id": "SLD_0001_RI", "type": "SL_DECISION" },
      { "id": "SLD_0001_SC", "type": "SL_DECISION" },
      { "id": "SLD_0001_SM", "type": "SL_DECISION" },
      { "id": "SLD_0001_BT", "type": "SL_DECISION" }
    ]
  }
}
```

### G.3 違規拒絕反例（於 `CP-4` 止步之 `DENY` 路徑與外置重建強制要求）

為供第三方獨立重放，`SC_0001_BAD` 直接由 `SC_0001` 套用四項精確欄位差異所得：`artifact_id = "SC_0001_BAD"`、`created_at = "2025-12-16T09:01:00Z"`、`trace_links[0].time_order_key = "T0006"`，並將 `payload.index_map[0].to_index` 自整數 `17` 改為概念字串 `"physics"`（同步重算真實正規化 64 碼 `integrity.hash`）。因 `SC_0001_BAD` 依序通過 `CP-0`（封裝完整）、`CP-1`（零全域禁止鍵名）、`CP-2`（含 `yellow_zone_strict`）與 `CP-3`（合法追溯鏈與可驗 `SHA-256`），卻違反 `§D.2` 對字串型 `to_index` 之類型專屬禁令，`S-Layer` 遂確定性止步於 **`CP-4`**（`TYPE_SCHEMA_PROHIBITED_PRESENT`），不進入 `CP-5` 或 `CP-Y1`，且**嚴禁內部靜默刪改欄位**：

**違規候選物件 `SC_0001_BAD`（由 `SC_0001` 套用精確差異並重算 `SHA-256`）**：
```json
{
  "artifact_id": "SC_0001_BAD",
  "artifact_type": "SC_REP",
  "profile": "OAIF-v2.1",
  "schema_version": "D-1.1",
  "producer_module": "SFCE",
  "created_at": "2025-12-16T09:01:00Z",
  "trace_links": [
    { "source_pointer": "RI_0001", "relation": "compressed_from", "time_order_key": "T0006" }
  ],
  "integrity": { "hash_alg": "SHA-256", "hash": "c65856200fe7415ab3c2d7c78f0c7339ad3974e0ddc32e8edb6a49d8e2066165" },
  "nonsemantic_guard_flags": ["no_naming", "no_narrative", "no_normative", "yellow_zone_strict"],
  "payload": {
    "compression_id": "COMP_0001",
    "source_set": ["RI_0001"],
    "repr_kind": "struct-indexed",
    "repr_bytes_ref": "BLOB_SC_0001",
    "index_map": [
      { "from_ref": "BLOB_IN_0001", "to_index": "physics" },
      { "from_ref": "BLOB_OUT_0001", "to_index": 18 }
    ],
    "boundary_tags": ["SBT_NS_RAW", "SBT_STRUCT_REPR"],
    "reversibility_claim": "traceable"
  }
}
```

**閘門拒絕紀錄 `SLD_0002_DENY`（`S-Layer` 於 `CP-4` 止步）**：
```json
{
  "artifact_id": "SLD_0002_DENY",
  "artifact_type": "SL_DECISION",
  "profile": "OAIF-v2.1",
  "schema_version": "D-1.1",
  "producer_module": "S-Layer",
  "created_at": "2025-12-16T09:01:05Z",
  "trace_links": [
    { "source_pointer": "SC_0001_BAD", "relation": "decided_on", "time_order_key": "T0006" }
  ],
  "integrity": { "hash_alg": "SHA-256", "hash": "12187180508950cca5d53081e560944cf1abdc32bcb8de5cd9c7079d73eced2f" },
  "nonsemantic_guard_flags": ["no_naming", "no_narrative", "no_normative"],
  "payload": {
    "decision_id": "DEC_0002",
    "candidate_ref": "SC_0001_BAD",
    "decision": "DENY",
    "checked_rules": ["CP-0", "CP-1", "CP-2", "CP-3", "CP-4"],
    "reason_codes": ["TYPE_SCHEMA_PROHIBITED_PRESENT"],
    "decided_at": "2025-12-16T09:01:05Z"
  }
}
```

`SLD_0002_DENY` 永久留存於不可變審計日誌（`F-A1`、`F-D0-01`），排除於 `TRANSFER_MANIFEST` 之外（`§E.4`），並強制交回外部流程重新生成全新合規 `SC_REP`。（相對地，若該件保留整數索引卻將 `index_map[0].from_ref` 指向未出現於 `RI_0001` 之外部指標，則會通過 `CP-0..CP-5` 並依 `§E.3` 精確止步於 `CP-Y1` 並回報 `Y1_STRUCT_REP_NOT_PURE`。）

### G.4 一頁式審計追溯對照表

| 鏈路節點 | 產出物件（`V.A`／清單） | 核心查核焦點 | 最小 `Appendix F` 項目編號 |
| :---: | :--- | :--- | :--- |
| `1` | `RI_FRAGMENT` | 封裝完整、零禁止鍵、實算 64 碼 `SHA-256`、零自由文本敘事 | `F-CP0-01..03`、`F-CP1-01..02`、`F-CP2-01`、`F-CP3-01..03`、`F-CP5-02` |
| `2`（可選） | `SC_REP` | 黃區結構純度（`struct-indexed`、整數 `to_index`、`SBT_STRUCT_REPR`＋上游 `source_set` 指標核對） | `F-CP2-02`、`F-CP4-02`、`F-CP5-01`、`F-Y1-01..03` |
| `3a` | `SM_SLOT_MAP` | 黃區僅保留槽位（整數 `slot_index`、零 `semantic_axis`、鎖定 `mapping_rule_id`） | `F-CP2-02`、`F-Y2-01..03` |
| `3b` | `BT_TAGREC` | 鎖定 `SBT_Schema_v1` 枚舉、單一綱要版本、零繞過枚舉 | `F-BATCH-02`、`F-CP5-03` |
| `4` | `SL_DECISION`（`1:1` 裁決集） | 嚴格逐件 `1:1` 裁決、精確逐件 `checked_rules[]`（含 `CP-Y1/Y2`）、枚舉原因碼、`ALLOW/DENY` 全存 | `F-A1`、`F-D0-01..03`、`F-BATCH-03` |
| `5` | `TRANSFER_MANIFEST` | 統一 `{id, type}` 白名單、`100%` `allow_decisions[]` 覆蓋、零 `DENY` 或 `Pipeline A` 檔案、完整可重放 | `F-D0-04`、`F-A1`、`F-BATCH-01` |

---

## Appendix H — Human Role Infrastructure (Aligned Sapient Translator)（暫譯：附錄 H — 人類角色基礎設施（意識架構校準者），`VI-02-01-011`）`[xref: Ch. 9, Ch. 10]`

本附錄形式化支撐 `Chapter 9` 與 `Chapter 10` 之 **Human-side Governance Infrastructure（暫譯：人類端治理基礎設施，`IV-OV-002`）**（對應 `Inventory v1.1 Section IV`）。全附錄統一採用 `Inventory v1.1` 正典 **`人類端治理程序性介面（HGPI）`**（`V11-001`）命名——永久停用舊版 `v1.0` 類軟體介面命名——並納入 `DP-7` **`TIDB`** 防橡皮圖章實質否決規格（`§H.4`）。

### H.1 角色定義、非 AI 地位與問責分配

1. **正式角色定義**：**意識架構校準者（`AST`，`I-OV-026`）**係嚴格運作於`人類端治理平面`（`IV-OV-010`，隸屬 **pragmatic layer of human governance practice（暫譯：人類治理實務層，`V11-010`）**）之人類文明治理角色——絕非 AI 模組、絕非 `v2.1` 或 `v3.0` 之系統元件，亦不可外包予自動化代理。
2. **不可移轉之問責分配**：
   - **人類 `AST` 獨力承擔**：概念著述、論文主張、引文選擇、正典術語核准、邊界規則發布、`TIDB` 實質否決裁決，以及出版之法律／社會／倫理問責。
   - **`OAIF v2.1` 工具載體承擔**：零語義與零倫理問責；僅限非語義軌跡紀錄、確定性查核及於外部閘門下由人類指揮之輔助處理。
   - **`OAIF v3.0` 主體（概念性未來範疇）**：依 `Axiom-1 (v3.0)`（`自我對弈語義基礎與自我對弈倫理`，`II-02-034`）承擔內生語義與內生倫理起源，絕不提前回溯投射於當代 LLM。
3. **`AST_CONFIG` AI 協作來源與非作者不變項**：為維持學術透明，本框架明文許可依芝加哥第 18 版格式標註曾參與協助之 AI 模型世代來源（`Appendix A §A.8`），惟 `AST_CONFIG` 須同步宣告：**任何**受引 AI 模型均不具備共同作者身分、道德主體資格或分擔出版問責之權利。
4. **後人類可行性門檻（`Chapter 9 §9.4.6`）**：於人類政體存續期間，無論腦機介面（`BCI`）技術進展或 `v3.0` 系統出現本身，皆絕不觸發人類 `AST` 問責向 AI 系統移轉；**AST-Equivalent Role Re-instantiation（暫譯：AST 等價角色重新實例化，`CAND-EXP-018`）**僅屬受 `§9.4.6` 三道累積門檻嚴格限定之非規範性可行性備註。

### H.2 human-side governance artifact layer（暫譯：人類端治理產出物件層，`Section IV.A`：七項正典物件）

**人類端治理產出物件層（`V11-008`）**全部七項物件皆為可版本化、可歸檔且可供第三方審計之治理紀錄：

| 正典物件（`IV.A`） | 分類與位置 | 輸入 → 輸出 | 嚴格禁止 | 可審計證據 |
| :--- | :--- | :--- | :--- | :--- |
| **`AST_CONFIG`**（`IV.A.1`） | 角色與問責宣告（`pre-input`） | 人類 AST 宣告 → `AST_CONFIG` | 將 AI 列為共同作者或承責主體；宣稱由 `v2.1` 生成語義／倫理。 | 核對宣告文本是否嚴守 `§H.1` 問責與非作者不變項。 |
| **`TERM_ENTRY`**（`IV.A.2`） | 術語治理（`boundary`） | 人類文本＋`LIT-R0` 元資料 → `9` 欄 `TERM_ENTRY` | 向 `v2.1` 偷渡語義前提；靜默換綁既有縮寫。 | 依 `Appendix B` 與 `Rules v1.3` `16` 項查核驗證。 |
| **`ABBREV_LOCK`**（`IV.A.3`） | 縮寫不可變鎖（`boundary`） | 核准之 `TERM_ENTRY` 集 → 版本化 `ABBREV_LOCK`＋SHA-256 | 未經審計換綁縮寫或製造多對一縮寫碰撞。 | 跨版本差異與 `0` 碰撞確定性審計紀錄。 |
| **`UCCI_FRAME`**（`IV.A.4`） | 語用三流框架（`pre-input`） | 原始人類文本 → `UCCI_FRAME`（`Narrative / Directive / Declaration`＋時間戳＋來源） | 將指令混入聲明規格；將價值判斷偽裝成非語義資料。 | 依 **User Context Continuity Interface（UCCI，暫譯：使用者語境連續性介面，`IV-C-01-001`）**查驗三流分離與零跨軌外洩。 |
| **`SSCI_REPORT`**（`IV.A.5`） | 穩定性校準審計（`boundary / audit`） | 章節文本＋`TERM_ENTRY`＋`ABBREV_LOCK` → `SSCI_REPORT` | 代 `v2.1` 生成新語義或將推測充當正典紀錄。 | 確認報告僅執行一致性與漂移偵測（`F.3`）。 |
| **`LIT_R0_ENTRY`**（`IV.A.6`） | 外部文獻索引（`pre-citation`，`OAIF-LIT`） | 論文書目元資料 → 純元資料 `LIT_R0_ENTRY` | 將外部摘要、規範觀點或主觀定義抄入 `OAIF` 正典鎖。 | 確認純元資料綱要並隔離於 `OAIF-LIT 學術論述語用層`（`V11-011`）。 |
| **`UCCI_MG-HGPI`**（`IV.A.7`，`V11-002`） | 記憶治理子介面（`audit / pre-input`） | 人類授權＋可選 `UCCI_FRAME` → `Section V.B` 審計輸出（`MG_LOCK_MANIFEST`、`SAFE_EXPORT_DUMP`、`PRUNE_PLAN`、`IMPORT_REPORT`、`UCCI_STATE_MIN`） | 觸碰 `DO_NOT_PRUNE` 錨點；將治理裁量交由 LLM；以修剪動作改寫來源鏈。 | 歸檔清單、時間戳、SHA-256 摘要與完整保留之 `DO_NOT_PRUNE` 鎖。 |

### H.3 人類端治理程序性介面（`Section IV.B`：`HGPI` 程序）

每一項**人類端治理程序性介面（`HGPI`，`V11-001`）**皆為可重現、由人類親執之治理程序——**絕非**可執行軟體 API 或自主 LLM 函式呼叫：

1. **`HGPI-UCCI-INIT`（`IV.B.1`，`V11-004`）**：
   - *輸入 → 輸出*：原始人類文本 → `UCCI_FRAME`。
   - *檢查點序列*：切分 `Narrative / Directive / Declaration` 三流；附加可查證時間戳（不明時標記 `unknown`，不臆測補齊）；標註來源（自述／引用／推論）。
   - *拒絕／回退*：混流文本退回手動重分段，未清理前不得進入審計流程。
2. **`HGPI-TMA-REGISTER`（`IV.B.2`，`V11-005`）**：
   - *輸入 → 輸出*：候選 `TERM_ENTRY` → 核可 `TERM_ENTRY`＋版本化 `ABBREV_LOCK` 更新。
   - *檢查點序列*：確認零縮寫碰撞；核對第 3–9 欄綱要與 `A / C / B1 / B2` 分類序（`Rules v1.3`）；確認零 `v2.1` 語義／倫理注入；輸出帶 SHA-256 之版本鎖紀錄。
   - *拒絕／回退*：碰撞或越界即退回外部改寫。
3. **`HGPI-SSCI-CHECK`（`IV.B.3`，`V11-006`）**：
   - *輸入 → 輸出*：章節文稿＋`TERM_ENTRY`＋`ABBREV_LOCK` → `SSCI_REPORT`。
   - *檢查點序列*：執行全套 `16` 項確定性查核（`Appendix F §F.3`）；掃描跨輪廓型態同名異義漂移（特別是附輪廓型態版本號之公理）；僅提出邊界澄清修補，不增生未核准理論內容。
   - *拒絕／回退*：任何引入未核准新概念之修補一律駁回，降級改列風險提示。
4. **`HGPI-LIT-R0-ADD`（`IV.B.4`，`V11-007`）**：
   - *輸入 → 輸出*：已驗證書目元資料 → `LIT_R0_ENTRY`＋芝加哥第 18 版作者—年份 RIS 鍵。
   - *檢查點序列*：僅登錄已查證書目元資料；阻斷外部摘要／觀點回流 `OAIF` 正典鎖；確認反強行引用誠實標記（`00_THESIS_V2_PRODUCTION_STANDARDS.md`）。
   - *拒絕／回退*：夾帶語義或規範段落之條目剝離文字後重新僅以元資料登錄。

### H.4 `過渡期譯理解壓橋接機制`（`TIDB`，`DP-7`）四步防橡皮圖章實質否決規格

嚴格運作於前腦機介面且人類政體存續期間之**人類側 `Pipeline A`**（`Chapter 9 §9.5`；其防橡皮圖章否決迴路已以人類側 `Pipeline A` Tier 1 邏輯圖繪製於 **`Figure 5`**，`diagrams/FIG_05_Human_AST_Governance_and_TIDB_Veto_Loop.svg`），凡送交人類 AST 審核之每一組 `TIDB` 解壓單元，均須產出版本化、可審計之 **`TIDB_REVIEW_RECORD`**，同時滿足四道強制防橡皮圖章控制：

1. **步驟 1 — 強制版本化 Tier 0 回查錨點**：
   - 每份展開之 Tier 1 邏輯圖或 Tier 2 操作範例，皆須附帶機器可驗證之**該主張對應版本化 Tier 0 原文**錨點，明確分列 `source_document_version` 與 `claim_epistemic_status`，並登錄受錨定主檔案之**完整 64 碼十六進位 `source_sha256`**：
     - *已鎖定正典條文*：`source_document_version = "Inventory v1.1"`、`claim_epistemic_status = "CANONICAL_LOCKED"`，錨定至 `08_inventory_v1_1/`（`Lock ID`、精確章節／行號範圍與完整 64 碼 `source_sha256`）；
     - *可修訂候選條文*：`source_document_version = "Blueprint v1.2 / Registry v0.2"`、`claim_epistemic_status = "CANDIDATE / UNLOCKED"`，錨定至 `Blueprint v1.2` 或 `Registry v0.2`（`Candidate ID`、精確章節／行號範圍與完整 64 碼 `source_sha256`）。
   - *防混同規則*：`TIDB` 紀錄絕不可宣稱緊湊 Tier 0 編碼在脫離指定接收者族 $\mathcal{V}_R$、查詢分布 $\mathcal{D}_T$ 與預算 $C_R$ 下即無條件等同高 `IIE`。
2. **步驟 2 — 強制省略項與邊界反例清單**：
   - 每次 `TIDB` 解壓必須明文列舉（a）Tier 1/2 簡化展開時刻意省略之全部技術條件、邊界特例或形式限定詞（`omitted_details[]`），以及（b）至少一項具體邊界反例或結構張力點（`boundary_counterexamples[]`），主動促發人類實質檢核。
3. **步驟 3 — 雙重核驗布林值、分欄之 `review_status` 與人類 AST 顯式裁決**：
   - 人類 AST 須分別紀錄**兩項獨立核驗布林值**（`ast_backcheck_verified` 與 `ast_comprehensibility_verified`），並將**審核狀態欄 `review_status`**（`"DECIDED"` 或 `"PENDING_UNDECIDED"`）與**實質處置欄 `ast_disposition`**（`"ACCEPT"`、`"REJECT"`、`"DEFER"` 或 `null`）嚴格分欄，同步附帶非空之實質理由 `ast_rationale`。
4. **步驟 4 — 無法回查或不可理解即強制停駐待決規則（`PENDING_UNDECIDED`）**：
   - **確定性閘門不變項**：凡 `ast_backcheck_verified == false` **或** `ast_comprehensibility_verified == false`——包含關鍵情境「Tier 0 雜湊與原文核對已通過（`true`），但人類 AST 於現行審閱能力內仍無法理解展開主張（`false`）」——該紀錄**程序上強制鎖定為 `review_status = "PENDING_UNDECIDED"`、`ast_disposition = null` 且 `decided_at = null`**（僅保留填報時間 `recorded_at`）；任一布林值為 `false` 時填寫 `"DECIDED"` 或 `"ACCEPT"` 皆屬確定性無效並嚴格禁止。

**可重放之具體 `TIDB_REVIEW_RECORD` 實例（嚴格限 `Pipeline A` — 示範「原文已回查但仍不可理解」強制停駐待決）**：
```json
{
  "record_id": "TIDB_REV_20261214_001",
  "channel": "PIPELINE_A_HUMAN_ONLY",
  "non_governance_object_disclaimer": true,
  "source_document_version": "Blueprint v1.2 / Registry v0.2",
  "claim_epistemic_status": "CANDIDATE / UNLOCKED",
  "tier0_backcheck_pointer": {
    "source_path": "07_audit_logs/thesis_rebalance_blueprint/OAIF_Dual_Pillar_Thesis_Rebalance_Blueprint_v1_2_20261214.md",
    "anchor_id": "CAND-EXP-001 | §1 Core 4 & §4 K.1 (L52, L148–152)",
    "source_sha256": "4b27f8c8f3c63178fc4ea70f7edcde8575417da869a1773e1fcc6ce75f3d9d46"
  },
  "decompression_artifacts": [
    "diagrams/FIG_06_IIE_Three_Tier_Decompression_and_Dual_Pillar_Balance.svg",
    "Tier 2 worked example: finite-search calibration vs held-out upper-bound note"
  ],
  "omitted_details": [
    "Omitted full non-asymptotic finite-sample concentration bounds around empirical held-out mean loss"
  ],
  "boundary_counterexamples": [
    "A single high-cost query exceeding C_R does not entail near-total information loss across D_T"
  ],
  "ast_backcheck_verified": true,
  "ast_comprehensibility_verified": false,
  "review_status": "PENDING_UNDECIDED",
  "ast_disposition": null,
  "ast_rationale": "Tier 0 Blueprint v1.2 anchor hash and section text verified, but non-asymptotic held-out bound requires further Tier 2 unpacking before substantive disposition; held in PENDING_UNDECIDED per H.4 Step 4.",
  "recorded_at": "2026-12-14T00:00:00Z",
  "decided_at": null
}
```

### H.5 與 `Chapter 9` 及 `Chapter 10` 之追溯對應

- `Chapter 9 §§9.1–9.2`（AST 角色定義與非 AI 地位）→ `§H.1` 第 1 項（`AST_CONFIG` 問責與非作者不變項）。
- `Chapter 9 §9.3`（語義校準、術語治理與邊界標記）→ `§H.2`（`TERM_ENTRY`、`ABBREV_LOCK`、`UCCI_FRAME`、`SSCI_REPORT`、`LIT_R0_ENTRY`、`UCCI_MG-HGPI`）與 `§H.3`（`HGPI-UCCI-INIT`、`HGPI-TMA-REGISTER`、`HGPI-SSCI-CHECK`、`HGPI-LIT-R0-ADD`）。
- `Chapter 9 §9.4`（角色限制、不可外包與 `§9.4.6` 後人類三道累積門檻）→ `§H.1` 第 2–4 項。
- `Chapter 9 §9.5` 與 `Chapter 10 §§10.2–10.4`（`TIDB` 過渡橋接與 `Pipeline A` 三層解壓）→ `§H.4`（四步防橡皮圖章否決規格，與 `附錄 D–G` `Pipeline B` 永久硬隔離，並交由現暫存於 `Blueprint v1.2 §4`、排定收入 `Appendix K` 之協議實證檢驗）。
