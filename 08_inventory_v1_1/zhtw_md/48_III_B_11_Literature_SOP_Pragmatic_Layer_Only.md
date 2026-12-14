---
section_key: "III.B.11"
outline_order: 48
major_section: "Section III"
en_heading: "III.B.11 Literature SOP (Pragmatic-Layer Only)"
zhtw_heading: "III.B.11 文獻標準作業程序（僅限語用層）（暫譯）"
source_docx: "OAIF Inventory normalization table_v1.0_EN_20260428.docx"
source_para_range: "P1836-P1915"
non_empty_paragraph_count: 78
excluded_blank_paragraphs: ["P1914", "P1915"]
en_word_count: 1387
en_word_count_method: "alnum_hyphen_token_regex"
zhtw_char_count: 3613
char_count_method: "han_alnum_regex"
embedded_tables: 0
staging_revision: "v1"
normalized_at: "2026-12-10 01:32:00"
normalized_by: "Antigravity (Batch 48 v1 — 46-File Master Baseline & G-01 ERR-EN-009 Aligned)"
release_version: "v1.1"
v1_0_source_zhtw: "48_III_B_11_Literature_SOP_Pragmatic_Layer_Only.md"
v1_0_source_zhtw_sha12: "8F9450B03E7C"
---
# III.B.11 文獻標準作業程序（僅限語用層）（暫譯）

**III.B.11 Literature SOP (Pragmatic-Layer Only)**

正規化物件類型： 治理物件／literature-handling standard operating procedure（暫譯：文獻處理標準作業程序）

層級位置： 治理物件／協定（Governance Objects / Protocols）→ OAIF-LIT 子系統

OAIF 中的主要功能： 定義一套受控程序，規範外部文獻如何得以在語用層上被閱讀、比較、引用與討論，同時不允許直接語義層輸入（direct semantic-layer import）進入 OAIF 的正典架構之中。

不應混淆為： 語義整合工作流、理論合併方法、允許直接進行概念採納的授權結構、文獻摘要引擎，或使外部學術成果轉化為正典 OAIF 意義的捷徑。

**Literature SOP (pragmatic-layer only)（暫譯：文獻標準作業程序（僅限語用層））**是 OAIF 中的一項治理物件，用於規定當外部文獻已跨出中繼資料索引編製階段、但尚未能提出任何概念納入主張之前，在操作層面上必須如何處理外部文獻。其目的，在於確保文獻回顧維持嚴謹、可審計且便於審查者辨讀（reviewer-legible），同時不讓外部文本直接改寫 OAIF 的內部語義架構。

本 SOP 之所以必要，是因為 OAIF 不能止步於單純為參考文獻進行索引編製。一套嚴謹的框架亦必須與既有研究進行比較、說明差異、回應審查者異議，並將自身主張定位於相鄰文獻之中。然而，此一活動在結構上極具風險。一旦文獻處理從中繼資料轉入正文討論，外部術語與概念前提便會產生強烈傾向，彷彿中立的背景知識般向內滲流。OAIF 拒絕這種預設狀態。Literature SOP 的存在，正是為了治理這片中介地帶。

因此，它回答下列治理問題：

一旦某項外部來源已完成索引編製，OAIF 應如何在實際學術寫作中討論、比較或引用該來源，同時防止該來源的語義結構覆寫 OAIF 的正典定義？

答案是：將文獻處理行為嚴格限定於語用層，使外部來源得以作為外部參考點進行比較、對照、定位、引述或引用，而不被自動視為 OAIF 內部本體論的語義輸入。

這正是「pragmatic-layer only（暫譯：僅限語用層）」的涵義。它並不意味著文獻不重要，也不代表 OAIF 拒絕概念對話。它意指文獻互動最初必須被處理為下列行為：

- 參考位置安排（reference positioning）；
- 結構比較（structural comparison）；
- 範圍澄清（scope clarification）；
- 面向審查者的回應（reviewer-facing response）；
- 以及方法論對照（methodological contrast）；

而非直接語義採納。

在 OAIF 中，語用層是容許人們說出以下陳述的層級，例如：

- 「這項外部理論處理的是相似的問題」；
- 「這篇論文提供了相關但在結構上有所不同的處理方式」；
- 「這個概念在詞彙表面看似相似，但在 OAIF 之下並不等價」；
- 或「此一引用在作為對照時具相關性，但並非正典定義的來源」。

Literature SOP 所禁止的，則是從這類語用層使用方式無聲地滑向實質上意味著下列意思的陳述：

- 「因此，OAIF 現在以相同意義使用這個詞彙」；
- 「因此，這套外部本體論已是 OAIF 的一部分」；
- 或「因此，一個在外部為人熟悉的概念可以取代 OAIF 自身的定義」。

基於此一理由，Literature SOP 在五項核心文獻標準作業程序的索引後文獻討論約束下運作。

**1. 文獻討論必須始於外部比較，而非內部採納**

一項來源得以作為比較對象、佐證參考、對照案例或面向審查者的錨點而引入 OAIF 論述之中。但絕不可僅因其具相關性，便將其視為已經完成語義整合。

**2. 正典 OAIF 定義始終居於首要地位**

當外部術語與 OAIF 術語出現重疊時，OAIF 自身已鎖定的定義在框架內部仍維持支配性定義。外部措辭得以被討論，但絕不得取代正典 OAIF 意義。

**3. 相似詞彙必須進行明確消歧（explicit disambiguation）**

若外部來源使用諸如語義、倫理、表徵、對齊、記憶、穩定性或連續性等詞彙，凡該等詞彙與 OAIF 用法在結構上並不等價者，本 SOP 均要求進行明確澄清。詞彙相似性（lexical similarity）被視為污染風險，而非概念同一性的證據。

**4. 文獻互動必須維持可審計**

讀者必須能夠重構以下四項事實：

- 引用了哪一項來源；
- 為何引用該來源；
- 該來源究竟是用於比較、佐證、對照或評論；
- 以及 OAIF 究竟是否確實從中採納了任何內容。

此舉可防止事後回溯時將「已引用」與「已正典化」混為一談。

**5. 未經明確重新奠基，禁止直接語義層輸入**

若某個來自文獻的概念有朝一日需被納入 OAIF、超越單純外部比較點的地位，該舉措必須是明確的、經正當論證的，並作為受治理的框架層級納入行為來處理。它絕不得在文獻回顧的行文之中無聲發生。

這些約束使 Literature SOP 有別於一般的回顧寫作工作流。在標準學術實務中，文獻回顧往往扮演一種軟性同化機制（soft assimilation mechanism）：作者引用了足夠多的周邊著作，以致新框架逐漸改以該領域的主流語言來表述。OAIF 刻意抗拒這種漂移。它允許文獻回顧，但禁止文獻驅動的語義俘獲（literature-led semantic capture）。

這正是為何本 SOP 屬於程序性質，而非僅停留在宣示層次。它不只是說「處理文獻要小心」，而是為文獻應如何處理定義了一套作業紀律（working discipline）。

在最低限度上，於 OAIF 中符合 Literature SOP 規範的來源使用方式，應保存下列三項區分：

- **Source indexed（暫譯：來源已編製索引）**——該來源存在於 LIT-R0 或相關參考追蹤紀錄之中。
- **Source discussed（暫譯：來源已受討論）**——該來源正於正文中被積極描述、比較或對照。
- **Source adopted（暫譯：來源已獲採納）**——來自該來源的某項概念已被明確接納進入 OAIF 的內部框架。

本 SOP 在常規治理下允許前兩項。第三項屬例外情況，且絕不可因措辭漂移（wording drift）而意外發生。

這項治理物件在至少四種常見情境中尤為重要。

**A. 相關研究寫作（Related-work writing）**

當 OAIF 必須相對於既有的 AI、哲學、控制論或對齊文獻加以定位時，作者可能會感受到壓力，傾向以周邊領域的詞彙來表述 OAIF。本 SOP 要求此類位置安排維持比較性而非同化性，除非另有明確宣示。

**B. 回應審查者**

當審查者表示「這聽起來很像 X」時，本 SOP 允許 OAIF 精準回應這項比較，但絕不得為了讓比較聽起來更順暢而放棄自身的定義。

**C. 基於引用的正當性建構（Citation-based legitimacy building）**

當引用外部來源以強化學術可信度時，本 SOP 防止這些引用被誤解為 OAIF 僅是既有理論又一實例的證據。

**D. 大量接觸文獻情境下的內部起草**

當反覆閱讀外部著作開始影響 OAIF 行文時，本 SOP 會與語義淨化指南及語義防火牆協定協同運作，防止外部帶入的前提因反覆出現而淪為正典。

Literature SOP 亦與其他治理物件密切協作。

- 它仰賴 **OAIF-LIT 子系統**，因為它正是該子系統的操作程序之一。
- 它承接在 **LIT-R0** 之後，後者在更深入的互動之前負責純中繼資料的索引編製。
- 它依賴**附錄 B 術語鎖**，因為唯有當正典意義業已穩定時，語用層討論方能維持安全。
- 它經常觸發**語義淨化指南 v3.0**，因為文獻比較常會引入具污染性的措辭。
- 當源自文獻的措辭開始跨越受保護的 OAIF 邊界時，它可能調用**語義防火牆協定 v1.0**。

同時，本 SOP 亦不得過度解讀。它並未主張文獻永遠不得影響 OAIF；它亦不禁止明確採納、明確評論或明確理論綜合。它所禁止的是最危險也最常見的路徑：

透過日常文獻回顧行文所發生的未加標記的語義輸入（unmarked semantic import）。

這正是本 SOP 設計用來阻斷的做法。

在 OAIF 工作流之中，此物件尤其攸關下列階段：

- 正式引用撰寫（formal citation drafting）；
- 面向審查者的相關研究寫作；
- 預印本籌備；
- 比較理論討論；
- 以及後續的商務工作區文獻整合（business-workspace literature integration）。

它亦是您未來的學術工作流中在實務上最為關鍵的治理物件之一，因為它使大規模的引用工作成為可能，同時不致使 OAIF 消融於周邊學科領域的語言之中。

供審查者使用的關鍵詮釋規則是：

Literature SOP (pragmatic-layer only)（暫譯：文獻標準作業程序（僅限語用層））意指外部文獻得以在語用層上接受比較、引用與討論，但絕不得藉「經由行文的未加標記移交」（unmarked prose transfer）直接改寫或重新定義 OAIF 的正典語義架構。

若讀者能區分下列全部三點，即表示已正確理解此一治理物件：

- 本 SOP 治理的是索引編製之後、概念採納之前的文獻討論階段。
- 語用層互動（pragmatic-layer engagement）獲得廣泛允許；直接語義層輸入則否。
- 其目的在於保存學術對話，同時防止文獻回顧本身淪為隱藏式本體論合併過程（hidden ontology-merging process）。

若失去這項區分，OAIF 的文獻工作流表面上將顯得學術底蘊豐富，卻會在語義上逐漸與其原本意圖批判性對話的周邊論述無從區辨。因此，Literature SOP (pragmatic-layer only)（暫譯：文獻標準作業程序（僅限語用層））必須始終被詮釋為 OAIF 中用於文獻互動的正規化程序紀律，而非一般的回顧寫作習慣，亦非語義輸入許可（semantic import license）。
