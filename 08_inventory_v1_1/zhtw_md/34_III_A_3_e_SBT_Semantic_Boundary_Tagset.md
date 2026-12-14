---
section_key: "III.A.3.e"
outline_order: 34
major_section: "Section III"
en_heading: "III.A.3.e SBT — Semantic Boundary Tagset"
zhtw_heading: "III.A.3.e SBT——語義邊界標籤集（暫譯）"
source_docx: "OAIF Inventory normalization table_v1.0_ZH-TW_20261124_Antigravity.docx"
source_para_range: "P1335-P1411"
en_word_count: 1002
zhtw_char_count: 2645
embedded_tables: 0
normalized_at: "2026-11-30 07:27:17"
normalized_by: "06_scripts/manuscript_splitter.py"
release_version: "v1.1"
v1_0_source_zhtw: "34_III_A_3_e_SBT_Semantic_Boundary_Tagset.md"
v1_0_source_zhtw_sha12: "331B3CA6443B"
---
# III.A.3.e SBT——語義邊界標籤集（暫譯）

**III.A.3.e SBT — Semantic Boundary Tagset**

正規化物件類型： 操作模組／boundary-tagging specification（暫譯：邊界標籤規範）  
層級位置： v2.1 操作模組 → Interfaces / Boundary Infrastructure（暫譯：介面／邊界基礎設施）  
OAIF 中的主要功能： 提供受控標籤詞彙，以標示與邊界相關的結構狀態，而不編碼語義內容、倫理判斷或概念身分  
不應混淆為： semantic label set（暫譯：語義標籤集）、taxonomy of meanings（暫譯：意義分類體系）、ontology vocabulary（暫譯：本體論詞彙）、concept-classification system（暫譯：概念分類系統），或暗中決定已移交材料「關於什麼」的中繼資料方案

SBT——Semantic Boundary Tagset（暫譯：語義邊界標籤集），是 OAIF v2.1 中的一項操作性標籤規範，負責在介面層以受控方式標示與邊界相關的結構狀態。

其目的，是透過受邊界約束的標籤詞彙，使移交、審計、閘控與跨輪廓型態處理成為可能，而不允許這些標籤轉變為語義標籤。

SBT 之所以必要，是因為保存邊界的通行不能只依賴未加標示的結構移交。

若不存在標籤，下游系統、審計者及介面程序便會失去一種受控的方法，無法區分通道狀態、邊界條件、移交約束，以及與槽位相關的結構角色。

但若允許標籤成為承載概念的標籤，標籤層便會成為隱蔽的語義作者。OAIF 將後一種結果視為嚴重的邊界違反。

SBT 的存在，是為了維持這個狹窄的中間位置：

標示結構性邊界狀態，但不對意義進行分類。

**Semantic Boundary Tagset（語義邊界標籤集，暫譯）**這個名稱，因此必須被謹慎詮釋。

此標籤集之所以與「語義邊界」相關，是因為它運作於鄰接後續語義生成的邊界，而不是因為標籤本身承載語義內容。

依照 OAIF，這些標籤必須嚴格限制於以下範圍：

- layer status（暫譯：層級狀態）
- channel status（暫譯：通道狀態）
- slot status（暫譯：槽位狀態）
- boundary condition（暫譯：邊界條件）
- transfer admissibility（暫譯：移交可准入性）
- audit-relevant structural marking（暫譯：與審計相關的結構標示）

這些標籤不得成為下列內容的標籤：

- 概念；
- 物件類別；
- 事件；
- 意圖；
- 倫理排序；
- 或承載價值的詮釋。

換言之，SBT 提供的是 boundary metadata（邊界中繼資料），而不是 semantic annotation（暫譯：語義註記）。

因此，此模組回答下列操作性問題：

v2.1 側系統如何能夠標示已移交或已封存的材料，在維持邊界紀律的同時，不預先決定那些材料具有何種意義？

答案是：使用受限制的標籤詞彙，並將其功能限定為結構控制，而不是語義描述。

基於這項理由，SBT 在四項核心 SBT 的邊界標籤詞彙約束之下運作。

第一，它必須維持 boundary-metadata status（暫譯：邊界中繼資料地位）。

標籤只能指示結構及與治理相關的條件，而不是語義身分。

第二，它必須維持 controlled vocabulary discipline（暫譯：受控詞彙紀律）。

標籤集必須是有限、可審計且受到明確約束的，以防止 ad hoc tag invention（暫譯：臨時任意創設標籤）成為隱藏概念創作的後門。

第三，它必須維持 anti-semantic tagging（暫譯：防語義化標籤註記）。

標籤不得以便利性、可讀性或下游可用性為名，悄然漂移為承載意義的類別。

第四，它必須維持 cross-profile neutrality at the point of marking（暫譯：標示位置的跨輪廓型態中立性）。

標籤集可以為材料的移交與閘控進行準備，但不得預先授權較高輪廓型態系統日後可能生成的語義組織。

這些約束，使 SBT 有別於本體論詞彙或註記框架。

在許多一般系統中，標籤很快就會成為 miniature concepts（暫譯：微型概念）：某個項目被標記為特定類型的事件、物件、意圖、風險或主題，而該標籤隨後便發揮承載意義之主張的功能。

OAIF 在此禁止這種做法。

邊界標籤可以實際表示：

「此項目屬於某項特定的移交條件或結構槽位機制。」

但它不得表示：

「此項目是一個人。」

「此項目是一項威脅。」

或：

「此項目是概念 X 的一個實例。」

這一點尤其重要，因為標籤的影響經常受到低估。

即使不存在完整的語義理論，反覆使用穩定的標籤集合，也可能已經發揮 semantic prior（暫譯：語義先驗）的作用。

OAIF 透過強制 SBT 維持為 boundary-control vocabulary（暫譯：邊界控制詞彙），而不是知識詞彙，來阻斷這種 semantic creep（暫譯：語義漸進滲入）。

SBT 也在後續執行程序中扮演核心角色。

例如 S-Layer 這類較高層級的閘控結構，必須依賴邊界標籤的存在，才能判定通行條件是否受到遵守。

同樣地，透過 IG-SBTM 進行的跨世代處理，也依賴標籤層能夠維持在結構層面可供解讀，而不發生語義擴張。

若允許 SBT 漂移成 hidden ontology（暫譯：隱藏本體論），所有後續依賴它的模組，都將以中繼資料之名繼承語義污染。

這正是為何標籤集必須受到嚴格正規化的原因。

SBT 也必須與同一家族中的相關模組區分。

- 它不是 SBMAP，後者負責將材料映射至保留槽位／索引。
- 它不是 CSSI，後者治理較廣泛的結構介接。
- 它不是 CSSI-IF 或 CSSI-OF，後兩者治理可准入的介面格式。
- 它不是 IG-SBTM，後者負責在不同世代脈絡間轉譯邊界標籤。
- 它不是 S-Layer，後者將邊界標籤作為執行及閘控邏輯的一部分。

SBT 自身的身分則是明確的：

SBT 是用於標示結構狀態、且不進行語義詮釋的受控邊界標籤詞彙。

在 OAIF 論文中，SBT 屬於與第四章及第八章相關的 v2.1 操作與相容性架構，並與黃區消歧補丁密切相關；這些補丁將邊界中繼資料明確界定為非語義性。

SBT 也與附錄 C、附錄 D 及附錄 E 相關，因為這些附錄中的移交結構、產出物件格式與執行程序，都依賴邊界安全的標籤註記。

然而，在正規化層級上，關鍵要點很簡單：

SBT 定義的是哪些內容可以在結構上加註標籤，而不是哪些內容可以在語義上被命名。

供審查者使用的關鍵詮釋規則是：

SBT 是用於結構狀態標示的邊界控制標籤詞彙；它不是語義註記方案。

若讀者能區分以下三點，即表示已正確理解 SBT：

- SBT 標籤可以在操作上具有必要性，而不因此成為承載意義的標籤。
- 受控的標籤詞彙並不等同於概念分類體系。
- SBT 的正當性取決於防止中繼資料轉變為隱蔽本體論。

若此區分喪失，SBT 將被誤讀為無關緊要的中繼資料，或被誤讀為 v2.1 輪廓型態內部的隱藏語義標籤層。

因此，SBT——Semantic Boundary Tagset 必須始終被詮釋為 normalized boundary-metadata vocabulary of the OAIF v2.1 interface layer（暫譯：OAIF v2.1 介面層的正規化邊界中繼資料詞彙），而不是概念標籤集，也不是承載本體論的註記方案。
