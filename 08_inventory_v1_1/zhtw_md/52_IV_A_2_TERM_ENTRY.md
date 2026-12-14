---
section_key: "IV.A.2"
outline_order: 52
major_section: "Section IV"
en_heading: "IV.A.2 TERM_ENTRY"
zhtw_heading: "IV.A.2 TERM_ENTRY"
source_docx: "OAIF Inventory normalization table_v1.0_EN_20260428.docx"
source_para_range: "P2081-P2155"
non_empty_paragraph_count: 74
excluded_blank_paragraphs: ["P2155"]
en_word_count: 1318
en_word_count_method: "alnum_hyphen_token_regex"
zhtw_char_count: 3736
char_count_method: "han_alnum_regex"
embedded_tables: 0
staging_revision: "v2"
normalized_at: "2026-12-10 07:34:00"
normalized_by: "Antigravity (Batch 52 v2 — Astra Pass 1 F52-01..06 & Human AST Rulings Applied)"
release_version: "v1.1"
v1_0_source_zhtw: "52_IV_A_2_TERM_ENTRY.md"
v1_0_source_zhtw_sha12: "64E9F9AE3446"
---
# IV.A.2 TERM_ENTRY

**IV.A.2 TERM_ENTRY**

正規化物件類型： 人類端治理產出物件／**terminology-entry artifact（暫譯：術語條目產出物件）**

層級位置： **Human-side Governance Infrastructure（暫譯：人類端治理基礎設施）** → 人類端治理產出物件

OAIF 中的主要功能： 保存單一 OAIF 術語之獲授權定義、範圍、邊界條件與 **interpretive constraints（暫譯：詮釋約束）**的明確、可審計且可重用紀錄。

不應混淆為： 隨意整理的詞彙表筆記、詞典式同義詞清單、機器端 **semantic representation（暫譯：語義表徵）**、運行時期語言模型物件，或可隨意改寫而不生 **governance consequence（暫譯：治理後果）**的自由格式說明評語。

**TERM_ENTRY** 是 OAIF 中的人類端治理產出物件，用以記錄框架內個別術語的正典地位。其目的在於確保重要術語不再依賴不穩定的記憶、局部起草習慣或隨脈絡變動的改寫，而是作為明確受治理的 **lexical anchors（暫譯：詞彙錨點）**存在，得以在跨越文件、**workspaces（暫譯：工作空間）**與審查階段的歷程中受到檢視、重用、比較與審計。

這項產出物件之所以必要，是因為 OAIF 特別容易遭受術語漂移的影響。框架中許多關鍵區分仰賴極易被扁平化、過度同化或錯誤翻譯的術語，包括下列各項：

- 語義；
- 非語義；
- 連續性；
- 倫理；
- 起源；
- 輪廓型態；
- 相容性；
- 結構壓縮；
- 邊界中繼資料；
- 以及 **self-play（暫譯：自我對弈）**。

在一般寫作工作流程中，術語往往透過反覆使用而非正式地趨於穩定。OAIF 無法仰賴這種方式。由於框架架構取決於相鄰但不等同概念之間的嚴格區分，看似微小的措辭偏移就可能引發重大的結構性錯誤。TERM_ENTRY 的存在，正是為了使每一個重要術語成為可治理的明確產出物件，藉此防止此類不穩定性。

因此，它回答下列 **governance question（暫譯：治理問題）**：

當 OAIF 使用一個具有 **structural importance（暫譯：結構重要性）**的術語時，框架究竟在何處保有具權威性的紀錄，明載該術語所指為何、不指為何，以及它在何種詮釋限度內得以使用？

答案是：記錄於 TERM_ENTRY 之中，作為該詞彙項目的正規化 **terminology artifact（暫譯：術語產出物件）**。

這意味著 TERM_ENTRY 不只是詞彙表片段，更適合被理解為一項術語在 OAIF 內部正典地位的受治理紀錄。一份 TERM_ENTRY 可以正規化形式納入下列要素：

- 該術語本身；
- 其偏好全稱形式；
- 若存在，則納入獲核准之縮寫；
- 正典定義；
- 遭禁止或具危險性的誤讀；
- **profile-specific scope（暫譯：輪廓型態特有範圍）**；
- **cross-version（暫譯：跨版本）**註記；
- **translation constraints（暫譯：翻譯約束）**；
- 與相鄰術語之間的關係；
- 以及為邊界保存所需的任何已鎖定詮釋排除項。

並非每一份 TERM_ENTRY 都必須以同等詳盡程度包含全部欄位，但其定義性特徵在於它所記錄的不只是單純詞彙，而是 **governed usage conditions（暫譯：受治理的使用條件）**。

基於此一理由，TERM_ENTRY 在四項核心 TERM_ENTRY 的術語治理約束下運作。

### 1. Canonical-definition anchoring（暫譯：正典定義錨定）

一份 TERM_ENTRY 必須保存該術語在 OAIF 內部目前獲授權的定義。這並不意味著該術語在歷史上永不得精煉，而是意味著框架必須擁有一個明確位置，用以記錄當前具支配效力的定義。

### 2. Misreading control（暫譯：誤讀控制）

一份 TERM_ENTRY 必須協助防止對該術語最常發生的結構性誤讀。例如，像「語義」這類術語可能需要明確澄清，說明它並非僅指「在語言上看起來有意義」；而像 **Zero-Premise Ethics（暫譯：零預設前提倫理）**這類術語，則可能需要明確防護，以防被誤讀為「無倫理」。

### 3. Scope and boundary specification（暫譯：範圍與邊界規範）

一份 TERM_ENTRY 必須標明該術語在何處有效，尤其是當該術語在不同輪廓型態、章節或治理脈絡下表現不同時。若某術語對輪廓型態敏感、對版本敏感，或僅限於特定論述域，該條件必須完整保存於條目之中。

### 4. Reusability across contexts（暫譯：跨脈絡可重用性）

一份 TERM_ENTRY 必須足夠穩定，方能跨越 **windows（暫譯：對話視窗）**、**drafts（暫譯：草稿）**、遷移狀態、審查階段，以及雙語或比較寫作脈絡而運作。它不是暫時性的局部筆記，而是可重用的治理產出物件。

這些約束將 TERM_ENTRY 與數種表面看似相近的物件區分開來。

它不是單純的詞彙表單行條目，因為它所承擔的遠超過提供簡短的面向讀者定義。

它不是 **machine-side semantic unit（暫譯：機器端語義單元）**，因為它並未在 AI 架構內部實例化意義，而是記錄一項由人類治理的詞彙決策。

它不是自由格式的說明段落，因為其目的不僅在於協助理解單一段落，而在於跨越多個段落維持術語穩定性。

它並不等同於附錄 B，因為附錄 B 是貫穿全論文、較大尺度的正規化術語與不變項層，而 TERM_ENTRY 則是 **human-side governance infrastructure（暫譯：人類端治理基礎設施）**內針對單一受治理術語的產出物件層級紀錄。

因此，它的固有身分極為明確：TERM_ENTRY 是 OAIF 中 **unit artifact of terminological governance（暫譯：術語治理的單元產出物件）**。

這項產出物件尤其重要，因為 OAIF 的術語往往承受 **hostile external lexical pressure（暫譯：敵對的外部詞彙壓力）**。某個術語對外部讀者而言可能顯得耳熟能詳，但在 OAIF 內部卻具有更受限、更具結構性或更 **profile-dependent（暫譯：依輪廓型態而定）**的意義。若此類術語缺乏明確條目，反覆暴露於周邊學術語言之中便會逐漸將其拉回日常用法。TERM_ENTRY 有助於抵抗這種重力般的漂移。

它在雙語工作中同樣扮演關鍵角色。由於您的工作流程明確包含最終的 ZH-TW／EN 雙語審查，若干術語無法僅憑隨意對應加以翻譯。一份 TERM_ENTRY 不僅協助保存英文正典意義，也保存使該術語在跨語言環境下維持穩定所需的 **bilingual translation discipline（暫譯：雙語翻譯紀律）**。例如：

- 語義（semantic）不得漂移至在 OAIF 未授權之處暗示意圖或主體性的譯法；
- 連續性（continuity）不得喪失觀測連續性與理解連續性之間的區分；
- 邊界中繼資料（boundary metadata）在翻譯中不得淪為 **concept-labeling（暫譯：概念標籤化）**；
- 而 **Zero-Premise Ethics（暫譯：零預設前提倫理）**則不得被改寫成聽起來如同倫理空無的說法。

從這個意義上說，TERM_ENTRY 不僅是 **terminology artifact（暫譯：術語產出物件）**，也是 **cross-linguistic governance anchor（暫譯：跨語言治理錨點）**。

TERM_ENTRY 亦與其他數項人類端及治理層物件緊密互動。

它獲得 AST_CONFIG 的支持，因為已配置的 AST 角色往往治理著術語決策如何被維護與詮釋。

它直接關聯至 ABBREV_LOCK，因為許多條目不僅必須保存術語本身，也必須保存其縮寫的穩定性。

它在概念上連結於附錄 B，該附錄提供論文層級的術語鎖與非語義不變項。

當語義一致性審查需要驗證某術語是否已發生漂移時，SSCI_REPORT 可對其進行引用或檢核。

它可與 LIT_R0_ENTRY 及文獻工作流程產生互動，尤其是當外部文獻使用表面相似、但與 OAIF 用法不等價的術語時。

與此同時，對 TERM_ENTRY **must not be overread（暫譯：不得過度解讀）**。這並不意味著 OAIF 中使用的每一個詞都需要各自的治理產出物件。此產出物件專門保留給一旦遭誤用便會威脅結構清晰度、輪廓型態分離、邊界邏輯或長期詮釋穩定性的術語。一般正文詞彙並不會自動需要條目層級的治理。TERM_ENTRY 是為結構上的 **load-bearing terminology（暫譯：承重術語）**而設。

在 OAIF 工作流程中，TERM_ENTRY 對下列工作尤其具價值：

- 在理論成長過程中穩定正典術語；
- 跨英文與繁體中文保存翻譯精準度；
- 支持面向審查者的術語說明；
- 抵抗由文獻驅動的 **terminological hijacking（暫譯：術語劫持）**；
- 使未來的庫存正規化工作得以進行；
- 以及確保 **semantic purification（暫譯：語義淨化）**能對照明確目標執行，而非單憑記憶進行。

供審查者使用的關鍵詮釋規則是：

TERM_ENTRY 是人類端產出物件，用以記錄特定 OAIF 術語的正典定義、範圍與 **interpretive constraints（暫譯：詮釋約束）**；它將術語作為受治理的框架資產加以保存，而非視作隨意詞彙。

讀者若能清楚區辨以下三點，即表示已正確理解這項產出物件：

- 一份 TERM_ENTRY 保存的不只是定義，而是 **governed usage conditions（暫譯：受治理的使用條件）**；
- 其目的在於跨越時間、文件與語言穩定 **load-bearing terminology（暫譯：承重術語）**；
- 它屬於 **human-side governance layer（暫譯：人類端治理層）**，而非 **machine-side semantic architecture（暫譯：機器端語義架構）**。

一旦喪失此一區分，**OAIF terminology（暫譯：OAIF 術語）**便會在精確性最關鍵之處逐漸變得不穩定，框架也將因詞彙熟悉感而非明確的理論分歧開始遭到侵蝕。因此，TERM_ENTRY 必須始終被詮釋為 OAIF 的正規化 **terminology-governance artifact（暫譯：術語治理產出物件）**，而非隨意的詞彙表筆記，亦非機器端語義物件。
