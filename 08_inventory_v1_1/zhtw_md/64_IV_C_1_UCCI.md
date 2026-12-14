---
section_key: "IV.C.1"
outline_order: 64
major_section: "Section IV"
en_heading: "IV.C.1 UCCI"
zhtw_heading: "IV.C.1 UCCI"
source_docx: "OAIF Inventory normalization table_v1.0_EN_20260428.docx"
source_para_range: "P2950-P3016"
non_empty_paragraph_count: 66
excluded_blank_paragraphs: ["P3016"]
en_word_count: 1228
en_word_count_method: "alnum_hyphen_token_regex"
zhtw_char_count: 3599
char_count_method: "han_alnum_regex"
embedded_tables: 0
staging_revision: "v2"
normalized_at: "2026-12-10 23:28:00"
normalized_by: "Antigravity (Batch 64 v2 — Post-Astra Pass 1 Verified Remediation)"
release_version: "v1.1"
v1_0_source_zhtw: "64_IV_C_1_UCCI.md"
v1_0_source_zhtw_sha12: "0FE455F59F1B"
---
# IV.C.1 UCCI

**IV.C.1 UCCI**

正規化物件類型： 人類端治理框架／語境／連續性治理框架

層級位置： **Human-side Governance Infrastructure（暫譯：人類端治理基礎設施）** → **Context / Continuity Governance Framework（暫譯：語境／連續性治理框架）**

OAIF 中的主要功能： 提供治理框架，使長程語境得以在明確的人類端紀律之下獲得分類、保存、重新進入、修剪、匯出、匯入與重建。

不應混淆為： 機器端長期記憶模組、語義自我模型、一般性先前對話檔案庫、正典化理論域，或 v3.0 意義下的理解連續性機制。

**UCCI**（**User Context Continuity Interface（暫譯：使用者語境連續性介面）**）是 OAIF 中的人類端治理框架，負責跨越時間對承載連續性的語境進行結構化處理。其目的在於確保先前論述、先前決策、先前指示與先前語境材料不致僅以累積文本的形式存續，而是作為 **governed continuity objects（暫譯：受治理的連續性物件）**存續，使其地位、權威與重用條件在明確的人類端控制下維持可詮釋性。

這套框架之所以必要，是因為 OAIF 工作橫跨漫長的時間間隔、不斷轉換的 **workspaces（暫譯：工作空間）**、反覆的中斷以及混合形式的論述。在此等條件下，連續性絕非單純「記得之前發生了什麼」的問題；真正的難題在於，先前材料可能以不同的治理角色重新返回：

- 部分先前材料屬於脈絡背景；
- 部分屬於程序指示；
- 部分屬於承載權威的宣告；
- 部分目前可安全保留、但日後亦可安全修剪；
- 而另一部分則因其錨定正典連續性而必須持續受到保護。

若上述一切都在未經結構分化的情況下被保存下來，連續性便會變得不穩定：框架或許保留了先前文本，卻喪失辨識其究竟屬於哪一類先前文本的能力。UCCI 的存在，正是為了防止此一塌縮。

因此，它回答下列 **governance question（暫譯：治理問題）**：

OAIF 究竟如何在保存長程工作連續性的同時，不讓先前論述淪為一團未分化且在語義上不穩定的承繼權威集合？

答案是：將連續性視為受治理的框架問題，而非被動儲存問題。

這意味著 UCCI 不只是一項記憶標籤，而是較高層級的 **Context / Continuity Governance Framework（暫譯：語境／連續性治理框架）**，先前材料即在其下獲得分類、賦予權重、保存並重新引入後續工作。其定義性角色並非把一切全數留存，而是以詮釋角色仍維持可恢復的形式保存先前材料。

基於此一理由，UCCI 在四項核心 UCCI 的受治理連續性處理約束下運作。

### 1. Continuity must be structured, not merely retained（暫譯：連續性必須結構化，而非僅止於保留）

UCCI 要求承載連續性的材料必須透過明確的角色區分來處理，而非透過原始累積來處理。已保存的語境必須維持可治理，而不只是可得。

### 2. Re-entry must be interpretation-aware（暫譯：重新進入必須具詮釋辨識性）

本框架假定，先前材料的後續再利用仰賴知曉該材料最初引入時所承擔的治理角色。缺乏角色辨識的重新進入，將面臨把背景敘事膨脹為正典，或將正式宣告降級為單純軼事的風險。

### 3. **Human-side governance status（暫譯：人類端治理地位）**必須維持明確

UCCI 屬於 **human-side governance plane（暫譯：人類端治理平面）**。它既不授予機器端理解連續性，亦不創造 AI 主體，更不充當 **semantic memory organ（暫譯：語義記憶器官）**（非機器端語義記憶）。它治理的是人類如何保存與管理承載連續性的框架語境。

### 4. Continuity handling must remain auditable（暫譯：連續性處理必須維持可審計）

由於長程工作容易遭受無聲的 **drift（暫譯：漂移）**侵襲，UCCI 要求重要的連續性行動必須能夠透過明確的產出物件、程序與治理區分加以重建，而非仰賴非正式回想。

這些約束將 UCCI 與數種表面看似相近的概念區分開來。

它不是一般性的檔案庫，因為檔案庫可能只保存材料，而未保存治理角色。

它不是機器端意義下的記憶系統，因為它並不實例化理解連續性或持久主體性。

它不是像 **OAIF v3.0（暫譯：OAIF v3.0）**或零預設前提倫理架構那樣的理論域概念，因為其角色屬於基礎設施性且以治理為導向，而非本體論性的。

它亦不等同於任何單一產出物件（例如 UCCI_FRAME 或 UCCI_MG-HGPI）；這些皆屬更廣泛 UCCI 治理框架底下的下位產出物件。

因此，它的固有身分極為具體：UCCI 是 OAIF 人類端層級的框架層級連續性治理結構。

這套框架尤其重要，因為長期理論工作可能以兩種相反的方式失效。

第一種是連續性的喪失：重要的先前區分消逝無蹤，使後續工作不得不從片面重建重新開始。

第二種是 **undisciplined continuity（暫譯：未受紀律約束的連續性）**：過多先前材料在未經正確分類的情況下被帶入後續工作，導致 **authority blur（暫譯：權威模糊化）**、語義污染，以及探索性材料與正典材料之間的混淆。

UCCI 的設計旨在同時抗拒這兩種失效。它的目標既非不加區別地保存，亦非不加區別地遺忘；它的目標是 **governed continuity（暫譯：受治理的連續性）**。

在正規化的 OAIF 用法中，UCCI 特別關聯於下列三者之間的 **stream-role distinction（暫譯：語流角色區分）**：

- **Narrative（暫譯：敘事）**
- **Directive（暫譯：指令）**
- **Declaration（暫譯：宣告）**

這些 **stream types（暫譯：語流類型）**並非 UCCI 內部的獨立模組，而是用以詮釋承載連續性材料的主要分類角色。它們至關重要，因為它們讓 UCCI 不僅能回答「先前說過什麼？」，更能回答：

- 那是脈絡性的敘事、
- 程序性的指示、
- 還是承載權威的宣告？

若缺乏這項區分，連續性便無法維持 **governance-safe（暫譯：治理安全）**。

UCCI 亦為多項下游產出物件與程序提供概念基礎。

UCCI_FRAME 記錄在 UCCI 條件下運作中的詮釋框架。

UCCI_MG-HGPI 記錄用以執行 UCCI 相關操作的 **memory-governance interface surface（暫譯：記憶治理介面表層）**。

HGPI-UCCI-INIT 在 UCCI 之下初始化一個受治理的連續性狀態。

UCCI.PruneGuard.Lock / UCCI.Export.SafeToPrune / UCCI.Prune.SafeToPrune / UCCI.Import.SafeToPrune（後三項共用 `UCCI.` 前綴，完整識別碼分別為 `UCCI.Export.SafeToPrune`、`UCCI.Prune.SafeToPrune`、`UCCI.Import.SafeToPrune`）是在更廣泛 UCCI 邏輯內運作的 **governed operation families（暫譯：受治理的操作家族）**。

**OAIF Memory Governance Cheat Sheet（暫譯：OAIF 記憶治理速查表）**則作為 UCCI 端記憶治理紀律的精簡操作表述。

就此意義而言，UCCI 並非單一指令或單一產出物件，而是使上述產出物件與程序作為同一連續性系統之一部分而變得可理解的 **governance layer（暫譯：治理層）**。

這也說明了為何 UCCI 對工作空間遷移與長時間中斷至關重要。當工作在數月後重啟，或在帳號與 **workspaces（暫譯：工作空間）**之間移轉時，問題不僅在於如何搬移文字；更深層的問題在於如何保存先前文字的權威結構。UCCI 為此問題提供了框架層級的答案：它使後續重建得以實現，而不必假裝單靠原始逐字稿的持續性便已足夠。

與此同時，對 UCCI **must not be overread（暫譯：不得過度解讀）**。這並不意味著所有與 OAIF 相關的人類論述都自動歸屬於 **governed continuity（暫譯：受治理的連續性）**之中，也不意味著每一個先前句子都必須被永久分類並保留。UCCI 是當連續性在結構上變得舉足輕重時所啟用的連續性治理框架：它具有選擇性、類型化且依角色辨明。

在 OAIF 工作流程中，UCCI 對下列工作尤其具價值：

- 維護長程專案連續性；
- 區辨背景語境與 **binding governance state（暫譯：具約束力的治理狀態）**；
- 促成安全的 **pruning（暫譯：修剪）**與再匯入操作；
- 為中斷後的工作保存可審計的重新進入；
- 支持跨 **workspaces（暫譯：工作空間）**遷移；
- 以及防止連續性塌縮為遺忘或未分化的累積。

供審查者使用的關鍵詮釋規則是：

UCCI 是 OAIF 中用於 **governed continuity（暫譯：受治理的連續性）**處理的人類端框架：它對先前語境進行分類與管理，使連續性維持可詮釋且可審計，但絕不充當機器端記憶或理解連續性。

讀者若能清楚區辨以下三點，即表示已正確理解 UCCI：

- UCCI 是框架層級的治理結構，而非單一產出物件或 HGPI；
- 其目的在於保存語境的 **structured continuity（暫譯：結構化連續性）**，而非模擬持久的機器主體性；
- 它之所以關鍵，是因為若長程工作欲在語義與程序上維持穩定，OAIF 便要求先前論述必須保持角色分化。

一旦喪失此一區分，OAIF 的連續性工作要嘛會脆弱到無法挺過中斷，要嘛會因缺乏紀律而無法保存權威邊界。因此，UCCI 必須始終被詮釋為 OAIF 人類端基礎設施中正規化的 **Context / Continuity Governance Framework（暫譯：語境／連續性治理框架）**，而非一般性記憶儲存區，亦非 **machine-side persistence mechanism（暫譯：機器端持續性機制）**。
