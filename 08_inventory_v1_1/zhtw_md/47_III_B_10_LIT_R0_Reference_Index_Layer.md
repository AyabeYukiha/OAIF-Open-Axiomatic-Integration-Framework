---
section_key: "III.B.10"
outline_order: 47
major_section: "Section III"
en_heading: "III.B.10 LIT-R0 — Reference Index Layer"
zhtw_heading: "III.B.10 LIT-R0 — 參考索引層（暫譯）"
source_docx: "OAIF Inventory normalization table_v1.0_EN_20260428.docx"
source_para_range: "P1774-P1835"
non_empty_paragraph_count: 61
excluded_blank_paragraphs: ["P1835"]
en_word_count: 971
en_word_count_method: "alnum_hyphen_token_regex"
zhtw_char_count: 2702
char_count_method: "han_alnum_regex"
embedded_tables: 0
staging_revision: "v1"
normalized_at: "2026-12-10 01:08:00"
normalized_by: "Antigravity (Batch 47 v1 — 46-File Master Baseline & G-01 ERR-EN-009 Aligned)"
release_version: "v1.1"
v1_0_source_zhtw: "47_III_B_10_LIT_R0_Reference_Index_Layer.md"
v1_0_source_zhtw_sha12: "46BB0BF08901"
---
# III.B.10 LIT-R0 — 參考索引層（暫譯）

**III.B.10 LIT-R0 — Reference Index Layer**

正規化物件類型： 治理物件／metadata-only reference indexing layer（暫譯：純中繼資料參考索引層）

層級位置： 治理物件／協定（Governance Objects / Protocols）→ OAIF-LIT 子系統

OAIF 中的主要功能： 保存一份輕量、可審計的已引用或曾查閱文獻索引，同時不從這些來源將語義內容匯入 OAIF 的正典架構之中。

不應混淆為： 文獻摘要層、語義知識庫、概念攝入機制、相關研究詮釋引擎，或已採納理論內容的儲存庫。

**LIT-R0 — Reference Index Layer（暫譯：LIT-R0 — 參考索引層）**是 OAIF-LIT 子系統內部的 metadata-only indexing layer（暫譯：純中繼資料索引層）。其目的，在於記錄某項來源確實存在、它是什麼，以及它歸屬於引用與審查工作流中的哪個位置，同時明確拒絕將該來源視為已經在語義上整合進 OAIF。

LIT-R0 之所以必要，是因為 OAIF 既需要以可追溯且便於審查者閱讀的方式與文獻互動，同時又需要針對語義污染建立強力防護。在一般研究工作流中，一篇論文一旦登錄進文獻系統，往往便被隱含地視為可直接進行概念借用。OAIF 拒絕這種預設做法。一項來源得以被編製索引以供參考、引用、檢索、比較或審計，而無須被納入成為 OAIF 內部語義層的一部分。LIT-R0 的存在，正是為了將此一區分加以形式化。

因此，它回答下列治理問題：

OAIF 應如何針對外部文獻維持可審計的紀錄，同時防止索引編製層本身淪為隱藏式語義輸入通道（hidden semantic import channel）？

答案是：將該層嚴格限縮於僅容納參考中繼資料（reference metadata）。

這項限制正是 LIT-R0 的決定性特徵。該層得以儲存下列項目：

- 篇名；
- 作者；
- 發表年份；
- DOI 或永久識別碼（persistent identifier）；
- 發表場域；
- 章節涵蓋範圍（section coverage）；
- 內部論文編號；
- 引用管理掛鉤（citation-management hooks）；
- 以及其他檢索導向中繼資料（retrieval-oriented metadata）。

但它絕不得作為其正典功能的一部分，而儲存下列內容：

- 對該論文主張的語義摘要；
- 已採納的概念定義；
- 對該論文意義的評價性詮釋；
- 從該論文詞彙映射到 OAIF 本體論的隱藏映射；
- 或無聲地將「已編製索引之來源」轉化為「已整合之理論元件」的行文敘述。

換言之，LIT-R0 在不進行語義吸納（semantic uptake）的前提下，保存參考可追溯性（reference traceability）。

基於此一理由，LIT-R0 在四項核心 LIT-R0 參考索引編製約束下運作。

**1. metadata-only admissibility（暫譯：純中繼資料可准入性）**

唯有中繼資料層級的參考資訊，才得以作為正典內容進入 LIT-R0。若分析過程需要語義內容，該內容必須在更嚴格的治理下於別處處理，而不得置於索引層本身之內。

**2. 禁止透過索引編製產生隱性採納（no implicit adoption through indexing）**

一篇論文出現於 LIT-R0 之中，並不代表 OAIF 同意該論文、承襲自該論文，或已將其術語正規化。索引編製不等於背書，亦不等於概念採納。

**3. 檢索與審計優先原則（retrieval and audit priority）**

該層的存在，是為了支援可重現性、引用可追溯性，以及後續面向審查者的查核還原。其價值在於使文獻處理維持可審計，而非在詮釋上力求完備。

**4. 與語義比較之分離（separation from semantic comparison）**

若某項已編製索引之來源日後成為結構比較、評論或概念對照的一部分，該後續行為必須與 LIT-R0 紀錄本身維持明確分離。即便後續論述在別處變得在語義上更為豐富，該索引條目仍維持純中繼資料形態。

這些約束使 LIT-R0 有別於註釋書目（annotated bibliography）或文獻筆記資料庫。註釋書目已經開始詮釋來源；LIT-R0 則不然。其角色更接近參考登錄簿（reference registry），而非知識層。OAIF 之所以採取這項限制，是因為即使是簡短摘要，也可能將來自外部框架、不受控制的假設帶入系統的內部語言之中。

這使 LIT-R0 在長期推進的研究工作中尤為重要。隨著 OAIF 逐步成長，所引用的文獻會不斷累積。若缺乏純中繼資料層，以下兩項問題便會迅速浮現：

- 來源變得難以追蹤與審計；或
- 來源追蹤逐漸演變為概念同化（concept assimilation）。

LIT-R0 藉由為 OAIF 提供一套穩定、可重複使用且具語義紀律的 minimal reference memory（暫譯：最小參考記憶），同時防止上述兩項問題。

LIT-R0 同時有助於區隔學術寫作中常被模糊化的三種行為：

- 為來源進行索引編製；
- 討論來源；
- 將來源的部分內容採納進自身框架。

在 OAIF-LIT 治理下，LIT-R0 僅執行第一項。第二項與第三項若確實發生，必須在受到明確治理的後續工作層級中進行。

此物件與多項其他治理結構密切協作。

- 它位於 OAIF-LIT 子系統內部，由該子系統總體治理文獻處理。
- 它受到 Literature SOP 的支援，該程序定義了文獻如何得以在語用層（pragmatic layer）上接受比較或處理。
- 它受到附錄 B 術語鎖的保護，因為來源索引編製絕不得無聲覆寫正典 OAIF 定義。
- 它與預印本審查及參考文獻編製密切相關，因為它為審查者與未來編輯提供了一種穩定方式，以識別究竟有哪些來源已被登錄。

同時，LIT-R0 亦不得過度解讀。它不是反文獻裝置，並不禁止深度閱讀、比較或評論。它僅堅持參考索引本身必須在語義上保持輕量，以防止引用基礎設施淪為隱蔽本體論層。

在 OAIF 工作流中，LIT-R0 特別適用於下列任務：

- 維護可重現的參考清冊（reproducible reference inventories）；
- 記錄已引用著作的章節涵蓋範圍；
- 支援後續的參考文獻格式編排；
- 以及區分正典 OAIF 內容與僅經索引編製之外部文獻。

供審查者使用的關鍵詮釋規則是：

LIT-R0 是一份純中繼資料的參考登錄簿：它記錄有哪些來源存在以及它們如何被追蹤，但它本身不摘要、不詮釋，亦不在語義上將這些來源整合進 OAIF。

若讀者能區分下列全部三點，即表示已正確理解此一治理物件：

- LIT-R0 儲存的是參考中繼資料，而非概念內容。
- 在 LIT-R0 中為某項來源進行索引編製，並不意味著 OAIF 已採納該來源的理論或術語。
- 該層的存在是為了支援可審計性與引用紀律（citation discipline），同時防止文獻索引編製演變為語義污染。

若失去這項區分，OAIF 的參考層將逐漸淪為隱藏式文獻同化層（hidden literature-assimilation layer），而框架的外部引用將開始暗中改寫其內部架構。因此，LIT-R0 — Reference Index Layer（暫譯：LIT-R0 — 參考索引層）必須始終被詮釋為 OAIF 正規化的 metadata-only literature index（暫譯：純中繼資料文獻索引），而非註釋書目，亦非語義文獻儲存庫。
