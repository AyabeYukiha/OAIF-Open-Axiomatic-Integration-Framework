---
section_key: "V.C.3"
outline_order: 82
major_section: "Section V"
en_heading: "V.C.3 Canonical TOC"
zhtw_heading: "V.C.3 正典目錄"
source_docx: "OAIF Inventory normalization table_v1.0_EN_20260428.docx"
source_para_range: "P4547-P4643"
non_empty_paragraph_count: 95
excluded_blank_paragraphs: ["P4642", "P4643"]
en_word_count: 1466
en_word_count_method: "alnum_hyphen_token_regex"
zhtw_char_count: 3661
char_count_method: "han_alnum_regex"
embedded_tables: 0
staging_revision: "v2"
normalized_at: "2026-12-11 06:01:00"
normalized_by: "Antigravity (Batch 82 v2 — Post-Astra Pass 1 Verified Remediation + AST Plan A)"
release_version: "v1.1"
v1_0_source_zhtw: "82_V_C_3_Canonical_TOC.md"
v1_0_source_zhtw_sha12: "12532ABE91BD"
---
# V.C.3 正典目錄

**V.C.3 Canonical TOC（暫譯：V.C.3 正典目錄）**

正規化物件類型： 工作空間資產／**canonical document-topology asset（暫譯：正典文件拓撲資產）**

層級位置： **Artifacts / Audit Outputs / Workspace Assets（暫譯：產出物件／審計輸出／工作空間資產）** → **Workspace Assets（暫譯：工作空間資產）**

OAIF 中的主要功能： 保存 OAIF 論文或框架文件組具權威性的結構拓撲，使後續 **workspaces（暫譯：工作空間）**、審查階段與遷移語境皆能復原正確的章／節／附錄組織架構，而無須從零散的 **drafts（暫譯：草稿）**中重新拼湊文件架構。

不應混淆為： 完整論文正文自身、一般大綱草圖、隨意寫作計畫、單純頁次清單、理論物件，或整體正典參照層的替代品。

Canonical TOC——**Canonical Table of Contents（暫譯：正典目錄）**——是 OAIF 中保存框架正典書面形式具權威性文件拓撲結構的工作空間資產。其目的在於確保框架的章的順序、節的層級關係、附錄連結與交叉參照結構，在後續撰寫、遷移、審查與重建過程中始終保持穩定、可攜且可恢復。

這項資產之所以必要，是因為 OAIF 不僅是一套概念框架，同時也是一套龐大且具結構的書面系統。隨著時間推移，本框架可能累積：

- 多個章節；
- 多層巢狀的節層級結構；
- 附錄交叉連結；
- 特定輪廓型態的章節邊界；
- 面向審查者的結構修訂；
- 以及分階段文件變異版本。

倘若該書面結構具權威性的拓撲未以明確形式保存，後續工作便容易遭受數種 **drift（暫譯：漂移）**之害：

- 各節可能遭錯置或錯誤合併；
- 附錄參照可能喪失其目標邏輯；
- 章節角色可能變得模糊；
- 早期的結構決策可能意外遭逆轉；
- 或後續環境可能重建出看似合理卻與原架構並不相同的結構。

Canonical TOC 的存在，正是為了防止這種不穩定性。

因此，它回答下列問題：

究竟是哪一項工作空間層級資產，保存了 OAIF 文件架構具權威性的結構，使後續撰寫與審查得以從正確的拓撲出發，而非仰賴記憶或局部草稿習慣？

它的答案是：一份正典目錄。

這意味著 Canonical TOC 不僅是「一份標題清單」。它是一項受治理的工作空間資產，其 **legitimacy（暫譯：正當性）**取決於同時滿足兩項條件：

- 它必須保存文件具權威性的結構順序；以及
- 它必須持續可用作後續工作的重新進入與遷移錨點。

正是這項雙重功能界定了本資產。

基於這項原因，Canonical TOC 在四項核心 Canonical TOC 的權威文件拓撲約束之下運作。

1. **Topological explicitness（暫譯：拓撲明確性）**

一份 Canonical TOC 必須保存文件組具權威性的結構順序。於相關情境下，這包含：

- 章節排序；
- 節次編號；
- 子節層級；
- 附錄結構；
- 參照／索引配置；
- 以及承載交叉參照的拓撲。

其目的在於使文件架構明確呈現，而非仰賴推論。

2. **Canonical rather than provisional status（暫譯：正典而非暫定之地位）**

本資產必須保存當前具權威性的拓撲，而非眾多局部變異中僅屬其一的可能大綱。這正是將 Canonical TOC 與探索性大綱區隔開來的關鍵。

3. **Structural guidance without full-text substitution（暫譯：不取代全文之結構指引）**

Canonical TOC 必須維持作為拓撲資產，而非文件正文自身的替代品。它告訴後續工作文件的組織位置與組織方式，而非各節的完整內容。

4. **Cross-environment reusability（暫譯：跨環境可重用性）**

本資產必須維持足夠穩定，使後續 **windows（暫譯：對話視窗）**、工作空間、面向審查者的語境與遷移程序在重建或接續 OAIF 撰寫時，皆能以它作為結構錨點。

這些約束將 Canonical TOC 與數種表面上相似的物件區分開來。

它不等同於完整的 OAIF 論文，因為它保存的是結構，而非完整正文內容。

它不是 **informal outline（暫譯：非正式大綱）**，因為非正式大綱可能是局部性、暫定性或探索性的，而 Canonical TOC 保存的是具權威性的文件拓撲。

它不等同於 **Canonical Reference Sheet（CRS，暫譯：正典參照表）**，因為 CRS 除了拓撲之外，還保存更廣泛的正典參照表層，當中可包含鎖定、公理表、登錄冊與術語錨點；相較之下，Canonical TOC 專注於文件結構權威。

它不是 **migration bundle（暫譯：遷移套件）**，因為遷移套件是較大型的跨環境資產，可包含多種已保存狀態，而 Canonical TOC 則是該較廣泛生態中專門負責文件拓撲的錨點。

它不是理論域物件，因為其角色屬於文件架構層面，而非本體論層面。

因此，它的身分十分明確：Canonical TOC 是 OAIF 書面結構工作空間層級具權威性的拓撲資產。

這項資產之所以尤為重要，是因為大型框架往往即便核心概念仍被記住，仍會因 **document-structure drift（暫譯：文件結構漂移）**而告失敗。一項專案可能仍「知道自己想說什麼」，卻逐漸迷失以下資訊：

- 哪一章承擔哪一項概念重擔；
- 哪一份附錄支撐哪一章；
- 哪些節係刻意拆分；
- 或哪些 **structural boundaries（暫譯：結構邊界）**屬於框架的論證邏輯，而非 **mere formatting（暫譯：單純格式化）**。

Canonical TOC 透過以文件形式保存論證架構，防範這類漂移。

這在數種實務情境下尤為實用。

A. 中斷後的重新進入

當工作在長時間間隔後重啟時，Canonical TOC 協助後續工作階段透過正確的文件架構重新進入專案，而不必憑記憶重建該架構。

B. 跨工作空間遷移

當 OAIF 工作在個人工作空間與商務工作空間之間移動時，Canonical TOC 不僅有助於保存概念，也有助於保存論文正確的結構骨架。

C. 面向審查者的定向引導

審查者在深入閱讀詳細行文之前，可能需要一份關於論文論證結構的穩定視圖。Canonical TOC 正可提供這項結構定向。

D. **Cross-reference integrity（暫譯：交叉參照完整性）**

由於 OAIF 使用附錄連結與章節對附錄的邏輯對應，必須有一份穩定的目錄來保存這些參照理應指向的位置。

E. **Version-sensitive reconstruction（暫譯：版本敏感重建）**

當存在多份草稿或變異版本時，Canonical TOC 有助於辨識後續工作應將哪一份拓撲結構視為具權威性。

這項資產同時體現了 OAIF 的一項實務連續性原則：**argument topology（暫譯：論證拓撲）**屬於 **canonical state（暫譯：正典狀態）**的一部分。一套大型理論框架並非僅靠定義與命題來自我保存，亦同時透過排列這些定義與命題的結構來保存自身。Canonical TOC 正是這項原則最清晰的體現之一。

與此同時，OAIF 必須避免對本資產進行 **overreading（暫譯：過度解讀）**。一份 Canonical TOC 並不意味著可以單憑標題重建整個框架，也不意味著未來一切結構精煉皆無可能。其角色更為窄化且具實務性：

除非有新的受治理修訂明確取代它，否則這就是後續撰寫、審查與遷移理應據以自我定向的具權威性文件拓撲。

這是一項工作空間治理宣稱，而非文本充分性的宣稱。

Canonical TOC 亦與框架內其他部分密切協作。

它與 CRS 密切相關，後者可參照或收錄 Canonical TOC 作為較廣泛正典參照表層的一部分。

在文件拓撲必須於跨環境移交中存續的情況下，遷移套件可收錄正典目錄。

它與 OAIF New Window Initialization Script v1.3 高度相關，因為新視窗重建往往需要正確的章節／附錄拓撲作為重新進入的一部分。

它與附錄結構互動，特別是在章節區段使用明確的交叉參照（xref）連結指向附錄之處。

它不同於移交套件，後者可包含多種類型的交接材料，而 Canonical TOC 則專門錨定文件具權威性的結構。

這說明了為何 Canonical TOC 作為一項工作空間資產而歸屬於 V.C 節。它既非局部大綱筆記，亦非單一操作的產出物件，亦非整篇論文；它是 OAIF 書面框架的可攜式具權威性拓撲錨點。

同時，Canonical TOC 亦不得遭到濫用。並非每一個章節草圖或臨時大綱都應賦予正典地位。當專案呈現以下狀態時，使用本資產最具正當理由：

- 多章節構成；
- 連結附錄；
- 面向審查者；
- 與遷移相關；
- 或在架構上已足夠穩定，使後續工作理應承襲單一具權威性的結構，而非眾多彼此競爭的結構。

在這些條件之下，Canonical TOC 便成為保存 OAIF **document-level identity（暫譯：文件層級身分）**的主要工具之一。

在 OAIF 工作流程內，Canonical TOC 對於以下任務尤具價值：

- 跨越工作空間保存具權威性的文件結構；
- 在長週期撰寫期間減少拓撲漂移；
- 支援附錄交叉參照穩定性；
- 為後續工作階段與審查者提供清晰的結構定向點；
- 以及協助遷移不僅復原內容，更能復原論證架構。

供審查者使用的關鍵詮釋規則是：

Canonical TOC 是 OAIF 的工作空間層級具權威性目錄；它為後續重新進入、審查與遷移保存框架的文件拓撲，但它不是完整論文、不是隨意大綱，也不是較廣泛正典參照層的替代品。

若讀者能夠區分以下三點，即表示已正確理解 Canonical TOC：

- Canonical TOC 保存的是具權威性的文件結構，而非完整文本內容。
- 其目的是圍繞正確的拓撲來穩定後續撰寫與重建。
- 它歸屬於工作空間資產層，是因為它跨環境支援文件架構的實務連續性。

倘若喪失這項區分，即便 OAIF 的概念仍被局部記住，其文件結構也將愈發容易遭受靜默架構漂移之害。因此，Canonical TOC 始終必須被詮釋為 OAIF 工作空間層的正規化正典文件拓撲資產，而非單純大綱，亦非整個框架正文。
