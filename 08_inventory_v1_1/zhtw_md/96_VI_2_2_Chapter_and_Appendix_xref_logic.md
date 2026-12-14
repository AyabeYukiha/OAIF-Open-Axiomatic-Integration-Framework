---
section_key: "VI.2.2"
outline_order: 96
major_section: "Section VI"
en_heading: "VI.2.2 Chapter ↔ Appendix xref logic"
zhtw_heading: "VI.2.2 章節 ↔ 附錄交叉參照邏輯"
source_docx: "OAIF Inventory normalization table_v1.0_EN_20260428.docx"
source_para_range: "P5523-P5583"
non_empty_paragraph_count: 56
excluded_blank_paragraphs: ["P5555", "P5565", "P5574", "P5582", "P5583"]
en_word_count: 716
en_word_count_method: "alnum_hyphen_token_regex"
zhtw_char_count: 1805
char_count_method: "han_alnum_regex"
embedded_tables: 0
staging_revision: "v1"
normalized_at: "2026-12-13 07:56:00"
normalized_by: "Antigravity (Batch 96 v1 — Pre-Astra Pass 1 Staging Draft under Rules v1.3 FINAL)"
release_version: "v1.1"
v1_0_source_zhtw: "96_VI_2_2_Chapter_and_Appendix_xref_logic.md"
v1_0_source_zhtw_sha12: "0E3447B72002"
---
# VI.2.2 章節 ↔ 附錄交叉參照邏輯

**VI.2.2 Chapter ↔ Appendix xref logic（暫譯：VI.2.2 章節 ↔ 附錄交叉參照邏輯）**

正規化物件類型： **appendix-topology constraint（暫譯：附錄拓撲約束）**／**chapter-to-appendix cross-reference rule（暫譯：章節至附錄交叉參照規則）**

層級位置： 第六節 — **Appendix Topology（暫譯：附錄拓撲）** → **VI.2 Appendix Topology（暫譯：VI.2 附錄拓撲）**

OAIF 中的主要功能： 保存主章節在不將附錄層級支撐材料吸收進主要論證脈絡的前提下，參照該等材料所依循之邏輯。

不應混淆為： 完整目錄、引用系統、註腳格式規則，或宣稱附錄材料係屬次要或可選項之主張。

VI.2.2 章節 ↔ 附錄交叉參照邏輯界定了 OAIF 主章節與各附錄之間的關聯方式。

核心規則如下：

主章節承載 **primary argumentative flow（暫譯：主要論證脈絡）**；附錄則保存詳盡的支撐結構、登錄表、程序、產出物件、範例與人類角色基礎設施，使主要主張在不致造成主文過載的前提下得以可審計。

此項 **xref logic（暫譯：交叉參照邏輯）**之所以存在，是因為 OAIF 包含許多驗證所需、但對連續正文闡述而言過於詳盡之材料；章節至附錄的參照因此能同時保存可讀性與可審計性。

就正規化 OAIF 詮釋而言，下列約束具有約束力。

1. 主章節可以調用附錄支撐而不必重複其內容

某一章可以在主文中陳述概念、模組、邊界或程序，同時引導讀者前往附錄查閱完整的登錄表、格式、審計或程序細節。

正確解讀為：

交叉參照在保存可追溯性的同時避免重複。

2. 附錄參照承載治理機能

附錄參照不僅是導覽便利性；它告訴讀者，某項主張的支撐結構於何處獲得穩定狀態。

正確解讀為：

交叉參照將主要主張連結至其支撐層級。

3. 附錄支撐絕不可取代主文論證

附錄提供細節、可重現性與審計支撐；它們不取代主章節的概念責任。

正確解讀為：

主章節負責論證；附錄負責支撐、規格化與審計。

4. 附錄配置必須維持機能敏感性

各項材料應當連結至符合其支撐角色的附錄。

例如：

- 譜系與版本傳承歸屬於附錄 A；
- 術語與不變項歸屬於附錄 B；
- v2.1 模組登錄表歸屬於附錄 C；
- 產出物件與格式歸屬於附錄 D；
- **boundary enforcement（暫譯：邊界執行）**歸屬於附錄 E；
- 審計檢核表歸屬於附錄 F；
- 最小示範歸屬於附錄 G；
- AST 與人類角色基礎設施歸屬於附錄 H。

正確解讀為：

交叉參照必須依循支撐機能，而非便利性。

**normalized xref map（暫譯：正規化交叉參照映射圖）**

下列章節至附錄的關聯構成預定之支撐邏輯：

第三章 — OAIF 總覽 → 附錄 A
譜系與 **framework lineage（暫譯：框架傳承脈絡）**支撐對 OAIF 之湧現與 **versioned（暫譯：具有版本區分）**結構的總覽。

第四章 — OAIF v2.1 大型語言模型輪廓型態（LLM Profile） → 附錄 B–G
術語、模組登錄表、**artifact formats（暫譯：產出物件格式）**、邊界程序、審計檢核表與最小範例支撐 v2.1 側之規格。

第五章 — OAIF v3.0 通用型人工智慧輪廓型態（AGI Profile） → 附錄 B 與 G
術語／不變項與最小操作示範在不取代主要 v3.0 論證的前提下，支撐對 v3.0 概念的詮釋。

第六章 — 零預設前提倫理架構 → 附錄 B
術語與非語義不變項支撐 **Zero-Premise Ethics（暫譯：零預設前提倫理）**與「無倫理」之間的區分。

第八章 — 跨輪廓型態與跨世代相容性 → 附錄 D–F
資料產出物件、邊界執行與審計檢核表支撐相容性與跨輪廓型態移交邏輯。

第九章 — OAIF 中的人類角色：意識架構校準者 → 附錄 H
人類角色基礎設施支撐 AST 在 OAIF 中的正式配置。

此映射圖無意重複 **Canonical Table of Contents（暫譯：正典目錄）**（原文簡稱 Canonical TOC）；它僅記錄與詮釋及審計相關的附錄支撐邏輯。

禁止解讀

在 OAIF 正規化之下，下列解讀均屬無效：

- 「章節至附錄的交叉參照僅是可選項的閱讀輔助。」
- 「只要主章節讀起來依然流暢，附錄材料便可自由挪動。」
- 「附錄參照僅是編輯註記。」
- 「忽略某章節的附錄支撐不會影響可審計性。」
- 「附錄可取代對主文論證的需求。」
- 「此交叉參照映射圖是第二份完整文件拓撲。」

面向審查者規則

章節 ↔ 附錄交叉參照邏輯保存 OAIF 主要論證章節與附錄層級登錄表、程序、產出物件、審計結構、範例及人類角色基礎設施之間可追溯的支撐關係。

若讀者能保存以下三項區分，即表示已正確理解此交叉參照邏輯：

- 主章節承載主要論證；
- 附錄保存詳盡的支撐與審計結構；
- 交叉參照連結是 **governance-relevant support relations（暫譯：具治理關聯之支撐關係）**，而非裝飾性的導覽輔助。

因此，VI.2.2 章節 ↔ 附錄交叉參照邏輯必須被視為連結 OAIF 正文與其附錄側支撐拓撲的正規化交叉參照規則，而非註腳慣例，亦非重複的目錄。
