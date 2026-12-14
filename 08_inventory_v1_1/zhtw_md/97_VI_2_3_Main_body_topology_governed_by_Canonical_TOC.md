---
section_key: "VI.2.3"
outline_order: 97
major_section: "Section VI"
en_heading: "VI.2.3 Main-body topology governed by Canonical TOC"
zhtw_heading: "VI.2.3 由正典目錄管轄之正文拓撲"
source_docx: "OAIF Inventory normalization table_v1.0_EN_20260428.docx"
source_para_range: "P5584-P5624"
non_empty_paragraph_count: 38
excluded_blank_paragraphs: ["P5607", "P5616", "P5624"]
en_word_count: 476
en_word_count_method: "alnum_hyphen_token_regex"
zhtw_char_count: 1216
char_count_method: "han_alnum_regex"
embedded_tables: 0
staging_revision: "v1"
normalized_at: "2026-12-13 07:56:00"
normalized_by: "Antigravity (Batch 97 v1 — Pre-Astra Pass 1 Staging Draft under Rules v1.3 FINAL)"
release_version: "v1.1"
v1_0_source_zhtw: "97_VI_2_3_Main_body_topology_governed_by_Canonical_TOC.md"
v1_0_source_zhtw_sha12: "30DB1EECBBDD"
---
# VI.2.3 由正典目錄管轄之正文拓撲

**VI.2.3 Main-body topology governed by Canonical TOC（暫譯：VI.2.3 由正典目錄管轄之正文拓撲）**

正規化物件類型： **appendix-topology constraint（暫譯：附錄拓撲約束）**／**main-body topology authority rule（暫譯：正文拓撲權威規則）**

層級位置： 第六節 — **Appendix Topology（暫譯：附錄拓撲）** → **VI.2 Appendix Topology（暫譯：VI.2 附錄拓撲）**

OAIF 中的主要功能： 防止第六節成為管轄 OAIF 論文正文結構的第二個權威。

不應混淆為： 完整 OAIF 目錄之重述、附錄映射圖、章節摘要，或 V.C.3 **Canonical Table of Contents（暫譯：正典目錄）**（原文簡稱 Canonical TOC）之替代品。

VI.2.3 由正典目錄管轄之正文拓撲界定了正典目錄與第六節附錄拓撲之間的 **authority boundary（暫譯：權威邊界）**。

核心規則如下：

OAIF 論文的正文結構係由正典目錄所管轄。第六節可以記錄附錄側拓撲與章節至附錄支撐邏輯，但絕不可重複或取代正典目錄。

此項護欄之所以存在，是為了防止 **document-topology authority（暫譯：文件拓撲權威）**分裂成兩個相互競爭的來源。

就正規化 OAIF 詮釋而言，下列約束具有約束力。

1. 正典目錄管轄正文

OAIF 主論文的結構——各章、主要大節、附錄配置、參考文獻與索引位置——係由 V.C.3 正典目錄（原文簡稱 Canonical TOC）所管轄。

正確解讀為：

**main-body topology（暫譯：正文拓撲）**歸屬於正典目錄，而非第六節。

2. 第六節僅管轄附錄側支撐邏輯

第六節可以描述各附錄如何支撐主章節，但絕不可重述完整的章節階層。

正確解讀為：

第六節記錄 **support topology（暫譯：支撐拓撲）**，而非完整文件拓撲。

3. 不容許重複的拓撲權威

倘若正文結構在第六節中被重複列述，後續讀者或許會無法確定究竟以正典目錄還是第六節為權威。

正確解讀為：

同一框架絕不可包含兩個相互競爭的文件拓撲權威來源。

4. 附錄 **xref logic（暫譯：交叉參照邏輯）**不取代章節結構

章節至附錄的參照說明支撐關係；它們不重新界定正文結構。

正確解讀為：

交叉參照邏輯支撐導覽與可審計性；它不管轄章節順序。

禁止解讀

在 OAIF 正規化之下，下列解讀均屬無效：

- 「第六節是第二份完整目錄。」
- 「附錄拓撲可以重新界定正文結構。」
- 「正典目錄與第六節對 **chapter topology（暫譯：章節拓撲）**共享同等權威。」
- 「章節至附錄的交叉參照決定主章節的排列順序。」
- 「正文結構應當於第六節內部重新展開。」
- 「第六節可在文件導覽上取代 V.C.3 正典目錄（原文簡稱 Canonical TOC）。」

面向審查者規則

正典目錄是 OAIF 正文拓撲之權威；第六節僅保存 **appendix-side support structure（暫譯：附錄側支撐結構）**與交叉參照邏輯。

若讀者能保存以下三項區分，即表示已正確理解本護欄：

- 正典目錄管轄正文；
- 附錄拓撲管轄附錄側支撐結構；
- 交叉參照邏輯支撐詮釋與可審計性，而不取代章節拓撲。

因此，VI.2.3 由正典目錄管轄之正文拓撲必須被視為正規化的拓撲權威規則，防止第六節重複或取代正典目錄。
