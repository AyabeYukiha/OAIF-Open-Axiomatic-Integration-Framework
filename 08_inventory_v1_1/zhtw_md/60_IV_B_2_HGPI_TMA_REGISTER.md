---
section_key: "IV.B.2"
outline_order: 60
major_section: "Section IV"
en_heading: "IV.B.2 HGPI-TMA-REGISTER"
zhtw_heading: "IV.B.2 HGPI-TMA-REGISTER"
source_docx: "OAIF Inventory normalization table_v1.0_EN_20260428.docx"
source_para_range: "P2648-P2712"
non_empty_paragraph_count: 64
excluded_blank_paragraphs: ["P2712"]
en_word_count: 1272
en_word_count_method: "alnum_hyphen_token_regex"
zhtw_char_count: 3721
char_count_method: "han_alnum_regex"
embedded_tables: 0
staging_revision: "v2"
normalized_at: "2026-12-10 21:20:00"
normalized_by: "Antigravity (Batch 60 v2 — Astra Pass 1 F60-01..05 Applied)"
release_version: "v1.1"
v1_0_source_zhtw: "60_IV_B_2_API_TMA_REGISTER.md"
v1_0_source_zhtw_sha12: "E5F097BACDB2"
---
# IV.B.2 HGPI-TMA-REGISTER

**IV.B.2 HGPI-TMA-REGISTER**

正規化物件類型： 人類端治理程序／**terminology-registration HGPI（暫譯：術語登錄程序性介面）**

層級位置： **Human-side Governance Infrastructure（暫譯：人類端治理基礎設施）** → 人類端治理程序／HGPI

OAIF 中的主要功能： 將一項候選術語登錄至 OAIF 的 **governed terminology layer（暫譯：受治理的術語層）**之中，使該術語在被視為穩定的框架詞彙之前，先行取得明確的定義、範圍、縮寫地位以及審計軌跡。

不應混淆為： 起草期間的隨意造詞、**machine-side semantic-binding process（暫譯：機器端語義綁定過程）**、自由格式的詞彙表編輯、自動化的本體論建構方法，或將一個頻繁出現的詞語無聲溯及既往地認定為「向來即是」正典的決策。

**HGPI-TMA-REGISTER** 是 OAIF 中的人類端治理程序，用以規定一項術語如何正式引入框架的 **terminology-governance system（暫譯：術語治理系統）**。其目的在於確保重要詞彙不會僅因在行文中反覆出現便成為正典，而是唯有在治理條件下完成明確登錄之後，方能取得正典地位。

這項程序之所以必要，是因為 OAIF 屬於一類術語絕非裝飾性的框架。OAIF 中的術語往往承載結構重量：它們區分輪廓型態、界定可准入的繼承、防範語義污染，並保存 **structural metadata（暫譯：結構中繼資料）**與 **meaning-bearing（暫譯：承載意義）**之權威之間的差異。若容許此類術語以非正式方式進入框架，數項風險便會立刻浮現：

- 某項術語可能在其範圍穩定之前便遭到重用；
- 不同段落可能對同一術語賦予不同意義；
- 某個縮寫可能過早或過於鬆散地遭到綁定；
- 一項翻譯選擇可能偷渡未獲授權的意涵；
- 以及後續讀者可能無從判定該術語究竟是在何時由單純探索性用法轉為受治理術語。

HGPI-TMA-REGISTER 的存在，正是藉由使術語引入本身成為受治理的程序作為來防止上述不穩定性。

因此，它回答下列 **governance question（暫譯：治理問題）**：

OAIF 究竟如何將一項術語從非正式或暫定用法轉移至明確治理之下，使後續工作得以仰賴該術語，而不必依附於不穩定的局部起草記憶？

答案是：透過調用一項 **terminology-registration procedure（暫譯：術語登錄程序）**，在該術語被視為框架穩定詞彙之前，先行將其記錄為受治理物件。

這意味著 HGPI-TMA-REGISTER 不只是命名的便利性，而是 **entry procedure into terminology governance（暫譯：進入術語治理的入口程序）**。尚未通過此類登錄邏輯的術語，固然仍可存在於探索性討論之中，但尚未取得受治理 OAIF 術語的地位。

基於此一理由，HGPI-TMA-REGISTER 在四項核心 HGPI-TMA-REGISTER 的術語登錄約束下運作。

### 1. Registration before canonical reuse（暫譯：正典重用前的登錄）

在結構上具承重性的術語，絕不應僅因其於起草期間反覆出現而被視為在正典上已告穩定。登錄標誌著暫定提及與受治理術語之間的差異。

### 2. Definition-and-scope explicitness（暫譯：定義與範圍明確性）

這項程序不僅必須保存術語的表層形式，也必須保存足夠的治理結構，以供判定下列事項：

- 該術語在 OAIF 中所指為何；
- 該術語不指為何；
- 該術語隸屬哪一種輪廓型態或層級；
- 以及該術語是否附帶 **cross-version（暫譯：跨版本）**、翻譯或 **boundary-sensitive（暫譯：對邊界敏感）**的約束。

### 3. Separation between registration and silent promotion（暫譯：登錄與無聲晉升之分離）

一項術語在登錄之前固然可出現於討論之中，但賦予其 **governed standing（暫譯：受治理地位）**的作為乃是 HGPI-TMA-REGISTER。這可防止一種常見的失效模式——亦即頻繁使用的草稿語言日後被誤以為向來皆屬正典。

### 4. Human-side governance status（暫譯：人類端治理地位）

本程序屬於 **human-side governance plane（暫譯：人類端治理平面）**。它並不「教導」機器端語義模組該術語的意思，而是記錄人類參與者如何在框架內部治理該術語的地位。

這些約束將 HGPI-TMA-REGISTER 與數種表面看似相近的作為區分開來。

它不是單純的造詞，因為在行文中創造一個短語，並不等同於在治理之下完成登錄。

它不是詞彙表編輯，因為詞彙表編輯可能是事後對術語加以描述，而登錄則是正式將該術語納入 **governed terminology layer（暫譯：受治理的術語層）**的作為。

它本身不是縮寫鎖，因為縮寫鎖定屬於另一項獨立的治理作為，儘管登錄日後可為其提供支持。

它不是 **machine-side semantic-binding process（暫譯：機器端語義綁定過程）**，因為這項程序記錄的是 **human-governed usage conditions（暫譯：由人類治理的使用條件）**，而非在模型內部實例化意義。

因此，它的固有身分極為具體：HGPI-TMA-REGISTER 是使一項術語進入 OAIF 術語治理的程序。

這項程序在 OAIF 中尤其重要，因為框架往往透過迭代精煉而發展。新的區分、經修復的翻譯、遭降級的過度解讀，以及 **boundary-safe（暫譯：邊界安全）**的改寫，皆可能需要新術語或重新正規化的術語。若缺乏登錄程序，框架便會以不受控的方式累積術語：有些完全正典、有些半正典、有些僅屬重複出現，還有些在無意間彼此衝突。HGPI-TMA-REGISTER 有助於防止此種 **gradient collapse（暫譯：梯度塌縮）**。

在實務 OAIF 工作流程中，HGPI-TMA-REGISTER 可支持諸如下列行動：

- 登錄一項新的理論域術語；
- 將一個治理物件名稱形式化；
- 記錄一項新近趨於穩定的翻譯選擇；
- 引入一個需要明確詮釋限度、且 **boundary-sensitive（暫譯：對邊界敏感）**的短語；
- 或於 **semantic purification（暫譯：語義淨化）**之後，將一個探索性短語轉化為受治理術語。

這並不表示每一個新提及的詞語都必須登錄。本程序係為 **load-bearing terminology（暫譯：承重術語）**而設——亦即一旦誤用便會損害輪廓型態分離、**semantic discipline（暫譯：語義紀律）**、連續性治理或審查者理解的術語。

HGPI-TMA-REGISTER 亦與其他產出物件及程序緊密協作。

它自然會建立或更新一份 TERM_ENTRY，因為登錄應產出一份明確的術語紀錄。

若已登錄的術語獲得必須受到保護的穩定縮寫，它日後便可銜接至 ABBREV_LOCK。

它可受 AST_CONFIG 約束，因為 AST 端治理往往形塑術語的處理方式。

當一次登錄作為解決或揭露語義不一致性時，它可在 SSCI_REPORT 中接受審查。

它獲得 **Appendix B terminology locks（暫譯：附錄 B 術語鎖）**的支持，因為登錄最終應與正典術語層保持對齊。

當某個外部相似術語必須以 OAIF 特有方式完成登錄、同時又不輸入該外部來源的完整 **semantic assumptions（暫譯：語義前提）**時，它可與文獻工作流程產生互動。

這最後一點對於雙語及面向審查者的工作尤其關鍵。一項術語在一種語言中或許看似穩定，在另一種語言中卻依然含糊不清。HGPI-TMA-REGISTER 有助於確保該術語不僅止於獲得命名，而是受到足夠精確的治理，使後續翻譯與審查能維持對框架的忠實性。

與此同時，對 HGPI-TMA-REGISTER **must not be overread（暫譯：不得過度解讀）**。這並不表示術語一旦完成登錄，所有概念精煉便就此終止。OAIF 允許後續澄清與受控精煉，但此類精煉必須作為 **governed update（暫譯：受治理的更新）**發生，而非作為無聲的 **drift（暫譯：漂移）**發生。因此，登錄穩定的是該術語的進入點，即便後續治理仍可精煉其說明性措辭。

在 OAIF 工作流程中，HGPI-TMA-REGISTER 對下列工作尤其有用：

- 防止草稿詞彙發生 **accidental canonization（暫譯：意外正典化）**；
- 使術語增長具備可審計性；
- 支持術語使用的 **cross-window（暫譯：跨對話視窗）**連續性；
- 保存 **bilingual translation discipline（暫譯：雙語翻譯紀律）**；
- 以及提供人類審查者更清晰的依據，以檢查某項術語究竟已獲定義、僅止於被使用，抑或已經鎖定。

供審查者使用的關鍵詮釋規則是：

HGPI-TMA-REGISTER 是將一項術語正式納入 OAIF 術語治理的人類端程序；它標誌著從暫定用法過渡至受治理詞彙的轉折，但其本身並非 **machine-side semantic-binding mechanism（暫譯：機器端語義綁定機制）**。

讀者若能清楚區辨以下三點，即表示已正確理解這項程序：

- 登錄是賦予術語明確地位的治理作為，而不只是該術語出現於行文之中的事實；
- 本程序旨在於該術語在結構上受到依賴之前，先行保存其定義、範圍與可審計性；
- 它屬於人類端治理程序層，因為 OAIF 要求術語增長必須保持明確，而非流於習慣。

一旦喪失此一區分，**OAIF terminology（暫譯：OAIF 術語）**便會傾向於憑藉重複而非憑藉治理成為正典，而這正是本框架旨在抗拒的 **drift（暫譯：漂移）**類型。因此，HGPI-TMA-REGISTER 必須始終被詮釋為 OAIF 之 **human-side governance layer（暫譯：人類端治理層）**內正規化的 **terminology-registration procedure（暫譯：術語登錄程序）**，而非隨意的命名作為，亦非 **machine-side semantic-learning routine（暫譯：機器端語義學習常式）**。
