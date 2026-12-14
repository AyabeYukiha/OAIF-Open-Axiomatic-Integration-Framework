---
section_key: "IV.B.4"
outline_order: 62
major_section: "Section IV"
en_heading: "IV.B.4 HGPI-LIT-R0-ADD"
zhtw_heading: "IV.B.4 HGPI-LIT-R0-ADD"
source_docx: "OAIF Inventory normalization table_v1.0_EN_20260428.docx"
source_para_range: "P2796-P2881"
non_empty_paragraph_count: 85
excluded_blank_paragraphs: ["P2881"]
en_word_count: 1313
en_word_count_method: "alnum_hyphen_token_regex"
zhtw_char_count: 3763
char_count_method: "han_alnum_regex"
embedded_tables: 0
staging_revision: "v2"
normalized_at: "2026-12-10 22:20:00"
normalized_by: "Antigravity (Batch 62 v2 — Astra Pass 1 F62-01..03 & AST Rulings Applied)"
release_version: "v1.1"
v1_0_source_zhtw: "62_IV_B_4_API_LIT_R0_ADD.md"
v1_0_source_zhtw_sha12: "D981FE4B3861"
---
# IV.B.4 HGPI-LIT-R0-ADD

**IV.B.4 HGPI-LIT-R0-ADD**

正規化物件類型： 人類端治理程序／**reference-index registration HGPI（暫譯：參考索引登錄程序性介面）**

層級位置： **Human-side Governance Infrastructure（暫譯：人類端治理基礎設施）** → 人類端治理程序／HGPI

OAIF 中的主要功能： 透過一項明確的治理程序，將單一文獻來源新增至 LIT-R0 僅限中繼資料參考層，使該來源在引用工作中變得可追溯且可重用，同時不致在無聲之中被晉升進入 OAIF 的語義架構。

不應混淆為： 文獻摘要程序、機器端知識攝取常式、理論採納指令、相關研究寫作步驟，或針對外部論文的一般用途筆記行動。

**HGPI-LIT-R0-ADD** 是 OAIF 中的人類端治理程序，用以規定如何將單一外部文獻來源正式新增至 LIT-R0 參考索引層。其目的在於確保文獻登錄不致透過模糊記憶、隨口提及或零散草稿筆記發生，而是透過一項明確、可審計且受中繼資料治理的作為完成。

這項程序之所以必要，是因為 OAIF 嚴格區分以下五種行為：

- 接觸到一項來源；
- 提及一項來源；
- 對一項來源進行索引編製；
- 討論一項來源；
- 以及從一項來源採納任何內容。

在一般研究實務中，這幾件事往往混雜在一起：一篇論文讀過之後便隨手在筆記中引用，隨後又被當作彷彿早已進入框架的概念場域。OAIF 拒絕這種鬆散做法，因為文獻正是外部術語與外部概念前提在缺乏適當治理下進入框架的主要途徑之一。HGPI-LIT-R0-ADD 的存在，正是為了在來源討論變得在語義上具風險之前，先使來源索引編製明確化。

因此，它回答下列 **governance question（暫譯：治理問題）**：

OAIF 究竟如何將一項外部來源正式登錄至其 **literature traceability layer（暫譯：文獻可追溯性層）**之中，同時不讓這項登錄行為淪為隱蔽的概念採納行為？

答案是：透過調用一項 **metadata-only addition procedure（暫譯：僅限中繼資料的新增程序）**，在受控的參考條件下將該來源納入 LIT-R0。

這意味著 HGPI-LIT-R0-ADD 不只是「儲存這篇論文」的便利性指令，而是 **procedural entry point into governed literature indexing（暫譯：進入受治理文獻索引編製的程序入口）**。尚未通過此類程序的來源固然仍可為人非正式知曉，但尚未在 OAIF 的 **literature-governance workflow（暫譯：文獻治理工作流程）**中取得結構化地位。

以下三者之間的區分十分重要：

- HGPI-LIT-R0-ADD 是將來源登錄至索引的程序；
- LIT_R0_ENTRY 是透過該次登錄所建立或更新的產出物件；
- LIT-R0 則是定義 **metadata-only indexing regime（暫譯：僅限中繼資料的索引編製體制）**的 **governance layer（暫譯：治理層）**。

用更簡明的話來說：

- 該 HGPI 界定程序表層，使人類參與者得以藉此執行登錄作為；
- 該條目保存個別來源紀錄；
- 該層定義索引邏輯。

OAIF 三者皆不可或缺。

基於此一理由，HGPI-LIT-R0-ADD 在四項核心 HGPI-LIT-R0-ADD 的參考索引新增約束下運作。

### 1. Registration must remain metadata-first（暫譯：登錄必須維持中繼資料優先）

這項程序必須將來源作為參考物件新增，而非作為經語義詮釋的物件新增。新增作為應保存書目與檢索層級資訊——例如標題、作者、年份、DOI、出版處所、章節涵蓋範圍或內部參考識別編號——而不將該來源轉化為 OAIF 既已理解的概念組件。

### 2. Addition must not imply adoption（暫譯：新增不得隱含採納）

透過 HGPI-LIT-R0-ADD 新增的來源屬於已登錄狀態，而非獲得背書、獲得語義整合或獲得正典納入。這項程序的存在，正是為了使這些作為維持分離。

### 3. Traceability must precede later comparison（暫譯：可追溯性必須先於後續比較）

該來源應先成為可審計且可檢索的物件，再運用於下列工作：

- 相關研究討論；
- 面向審查者的比較；
- 結構對照；
- 或高度仰賴引用的起草作業。

這可保存乾淨的作業順序：先行編製索引，再於獨立治理之下進行後續詮釋。

### 4. 本程序維持人類端治理地位

HGPI-LIT-R0-ADD 屬於 **human-side governance plane（暫譯：人類端治理平面）**。它不充當 **machine-side knowledge ingestion routine（暫譯：機器端知識攝取常式）**，也不會教導 AI 端語義層該來源的意思為何；它治理的是人類如何將該來源登錄至 OAIF 的文獻工作流程。

這些約束將 HGPI-LIT-R0-ADD 與數種表面看似相近的行動區分開來。

它不是文獻摘要程序，因為撰寫來源摘要便已開始輸入 **semantic content（暫譯：語義內容）**。

它不是相關研究寫作程序，因為相關研究行文屬於後續在 **Literature SOP（暫譯：文獻標準作業程序）**下進行的語用層處理。

它不是理論採納作為，因為將一項來源新增至 LIT-R0 並不表示 OAIF 已納入該來源的本體論、詞彙或論點。

它不是一般性的筆記捷徑，因為其目的不僅在於便利性，而在於治理上的可追溯性。

因此，它的固有身分極為具體：HGPI-LIT-R0-ADD 是將單一外部來源登錄至 OAIF 的 **metadata-only literature index（暫譯：純中繼資料文獻索引）**的程序。

這項程序之所以尤其重要，是因為文獻處理正是學術嚴謹性與語義污染最容易糾纏在一起的場域之一。一個框架或許希望透過引用更多來源以展現更高的學術負責任程度，但若缺乏適當的 **indexing discipline（暫譯：索引編製紀律）**，引用增長也可能淪為外部 **conceptual takeover（暫譯：概念接管）**的隱藏途徑。HGPI-LIT-R0-ADD 協助 OAIF 解決此一問題，確保文獻接觸的第一步是受控登錄，而非 **concept assimilation（暫譯：概念同化）**。

在實務 OAIF 工作流程中，HGPI-LIT-R0-ADD 可於下列情境下使用：

- 某篇論文被識別為與某一章節相關；
- 審查者或協作者指名了一項必須追蹤的來源；
- 正在為未來的相關研究章節彙整一組文獻叢集；
- 某項來源日後可能需要 APA 格式編排；
- 或某篇論文必須立即建檔記錄，即使更深入的分析將在很久之後才會進行。

最後一種情況在長程 OAIF 工作中尤為關鍵。在尚未有時間或心力充分分析某項來源之前，工作流程中可能便須先行保存該來源。HGPI-LIT-R0-ADD 容許這種保存，同時無須迫使進行 **premature semantic engagement（暫譯：過早的語義介入）**。

這項程序亦支持後續的學術倫理。由於 OAIF 明確力求區辨原創內部概念與外部比較來源，框架需要一種方式來記錄下列事實：

- 該來源已被尋獲；
- 該來源已完成登錄；
- 該來源屬於可審計文獻場域的一部分；
- 但僅憑該來源現已位處登錄簿中，尚未發生任何 **semantic adoption（暫譯：語義採納）**。

HGPI-LIT-R0-ADD 有助於乾淨俐落地保存這項區分。

這項程序亦與數項其他產出物件及治理物件緊密協作。

它於 LIT-R0 層內運作，該層定義了 **metadata-only indexing regime（暫譯：僅限中繼資料的索引編製體制）**。

它產出或更新一份 LIT_R0_ENTRY，其中儲存該筆來源專屬的產出物件紀錄。

它隸屬於更廣泛的 **OAIF-LIT Subsystem（暫譯：OAIF-LIT 子系統）**，該子系統統籌整體文獻處理。

它先於 Literature SOP，已編製索引的來源日後方可在其規範下於語用層進行討論。

它間接受 **Appendix B terminology locks（暫譯：附錄 B 術語鎖）**約束，因為新增一項來源絕不得被誤認為將該來源的詞彙輸入至 OAIF 的正典意義之中。

若文獻登錄之後伴隨在語義上具風險的比較或 **wording drift（暫譯：措辭漂移）**，它便可能與 SSCI_REPORT 產生關聯。

與此同時，對 HGPI-LIT-R0-ADD **must not be overread（暫譯：不得過度解讀）**。這並不意味著在非正式討論中一閃而過的每次來源提及都必須正式編製索引。當來源很可能關乎下列事項時，其重要性最高：

- 引用工作流程；
- 後續章節比較；
- 審查者回應；
- 學術可審計性；
- 或 **reproducible literature handling（暫譯：可重現的文獻處理）**。

在這些情況下，明確新增便成為負責任框架治理的一部分。

在 OAIF 工作流程中，HGPI-LIT-R0-ADD 對下列工作尤其有用：

- 在正式引用寫作之前建立可追溯的文獻基底；
- 將來源登錄與來源詮釋加以分離；
- 支持後續參考文獻格式編排與審查者透明度；
- 降低某項來源究竟僅被記下抑或已獲實質整合的混淆；
- 以及在進入階段即保護 OAIF 免受文獻驅動的語義污染。

供審查者使用的關鍵詮釋規則是：

HGPI-LIT-R0-ADD 是將外部來源明確登錄至 OAIF 僅限中繼資料參考層的人類端程序；它建立 **traceable reference presence（暫譯：可追溯的參考存在）**，但絕不將該來源在語義上整合進 OAIF。

讀者若能清楚區辨以下三點，即表示已正確理解這項程序：

- HGPI-LIT-R0-ADD 執行的是來源登錄，而非來源詮釋；
- 其輸出為 LIT-R0 內條目層級的可追溯性，而非理論採納；
- 它屬於人類端治理程序層，因為 OAIF 要求文獻接收必須維持明確、可審計且在語義上有所克制。

一旦喪失此一區分，OAIF 的文獻工作流程便會開始模糊登錄與採納之間的界線，而外部來源也將逐漸取得超過框架 **governance layer（暫譯：治理層）**實際許可的內部權威。因此，HGPI-LIT-R0-ADD 必須始終被詮釋為 OAIF 之 **human-side governance layer（暫譯：人類端治理層）**內正規化的 **literature-index registration procedure（暫譯：文獻索引登錄程序）**，而非摘要指令，亦非 **machine-side knowledge ingestion routine（暫譯：機器端知識攝取常式）**。
