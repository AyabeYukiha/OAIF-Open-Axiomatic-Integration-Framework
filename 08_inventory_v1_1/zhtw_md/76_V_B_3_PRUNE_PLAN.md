---
section_key: "V.B.3"
outline_order: 76
major_section: "Section V"
en_heading: "V.B.3 PRUNE_PLAN"
zhtw_heading: "V.B.3 PRUNE_PLAN"
source_docx: "OAIF Inventory normalization table_v1.0_EN_20260428.docx"
source_para_range: "P3977-P4073"
non_empty_paragraph_count: 95
excluded_blank_paragraphs: ["P4072", "P4073"]
en_word_count: 1502
en_word_count_method: "alnum_hyphen_token_regex"
zhtw_char_count: 3893
char_count_method: "han_alnum_regex"
embedded_tables: 0
staging_revision: "v2"
normalized_at: "2026-12-11 04:32:00"
normalized_by: "Antigravity (Batch 76 v2 — Post-Astra Pass 1 Verified Remediation)"
release_version: "v1.1"
v1_0_source_zhtw: "76_V_B_3_PRUNE_PLAN.md"
v1_0_source_zhtw_sha12: "E006A3377167"
---
# V.B.3 PRUNE_PLAN

**V.B.3 PRUNE_PLAN**

正規化物件類型： 審計輸出／**prune-planning output（暫譯：修剪規劃輸出）**

層級位置： **Artifacts / Audit Outputs / Workspace Assets（暫譯：產出物件／審計輸出／工作空間資產）** → **Audit Outputs（暫譯：審計輸出）**

OAIF 中的主要功能： 在執行任何實際 **pruning（暫譯：修剪）**行動之前，保存明確、可審查且非執行性的計畫，載明哪些材料經提議具修剪資格、係於何種條件下提議，以及包含哪些排除項目。

不應混淆為： 修剪行動本身、**deletion log（暫譯：刪除日誌）**、鎖定清單、可安全修剪匯出傾印、**canonical downgrade decree（暫譯：正典降階政令）**，或未經進一步治理審查即移除材料的授權。

`PRUNE_PLAN` 是 OAIF 中保存修剪執行前之修剪規劃結構化結果的審計輸出物件。其目的在於確保當承載連續性的材料經考慮自作用中受治理狀態予以移除、降階、外部化或縮減時，此類處置須先形成可檢視的計畫紀錄，而非直接演變為即時且歷史上不透明的行動。

這項輸出之所以必要，是因為修剪是 OAIF 中最敏感的連續性治理操作之一。一個框架可能累積大量承載連續性的材料，但並非所有已保留材料都應永遠維持同等作用狀態。部分材料可能基於儲存限制、認知可管理性、工作空間清晰度或治理效率等理由，而需自作用中連續性予以縮減、外部化或移除。然而，若此事在缺乏事前規劃物件的情況下發生，後續工作便再也無法清楚區辨：

- 哪些項目原係經刻意提議予以修剪；
- 哪些項目實際遭到修剪；
- 哪些項目被排除於 **prune eligibility（暫譯：修剪資格）**之外；
- 哪些項目需要進一步審查；
- 以及哪些項目係受鎖定狀態或正典重要性所保護。

`PRUNE_PLAN` 的存在，正是為了保存這項區分。

因此，它回答下列問題：

在 OAIF 執行一項與修剪相關的行動之前，究竟由何種物件保存擬議的修剪範圍、排除項目、條件與理由，使後續使用者得以檢視並加以審查？

答案是：一份 `PRUNE_PLAN`，用以在執行之前記錄擬議的修剪配置。

這意味著 `PRUNE_PLAN` 並非執行紀錄，亦非刪除事件；它是具輸出形式的執行前治理物件（範圍註：此處承繼原文 `pre-execution governance object in output form`，實指歸屬於 `Section V.B` 審計輸出層的執行前治理導向輸出，而非 `Section III.B` 治理物件）。其地位係刻意設計為居間狀態：

- 強於模糊意圖；
- 弱於已執行的狀態變化。

這項居間地位正是其關鍵價值所在。

基於此一理由，`PRUNE_PLAN` 在四項核心 PRUNE_PLAN 的非執行性修剪規劃約束下運作。

### 1. Planning-before-execution discipline（暫譯：先規劃後執行紀律）

當對修剪敏感的連續性工作需要可審查性時，必須存在一份獨立的 `PRUNE_PLAN` 輸出；它在不可逆或半不可逆的狀態變化發生之前，先行保存擬議行動。

### 2. Explicit prune scope and exclusion logic（暫譯：明確修剪範圍與排除邏輯）

該計畫應保存足夠結構，以呈現：

- 哪些材料被提議為 **prune candidates（暫譯：修剪候選項）**；
- 採用了何種分組邏輯或範圍界線；
- 哪些材料遭到明確排除；
- 以及哪些鎖定、正典或連續性關鍵約束阻止了其他材料被納入考慮。

若缺乏這一點，該計畫便會過於含糊而無法服務於治理。

### 3. Non-identity with execution（暫譯：與執行之非同一性）

`PRUNE_PLAN` 的存在並不意味著修剪業已發生，而是意味著修剪已被框定以供治理審查。這項區分對於可審計性、**rollback reasoning（暫譯：回退推理）**與後續說明皆至關重要。

### 4. Reusability for later decision and review（暫譯：供後續判定與審查之可重用性）

每一份 `PRUNE_PLAN` 都必須維持足夠穩定性，使後續使用者能夠：

- 檢視該計畫；
- 將其與鎖定清單比對；
- 將其與安全匯出狀態比對；
- 決定究係執行、修訂抑或駁回該計畫；
- 以及重建當初為何考慮進行修剪。

這些約束將 `PRUNE_PLAN` 與數種表面相似的物件區隔開來。

它不等同於 `UCCI.Prune.SafeToPrune`，因為後者係日後可能執行修剪的治理程序或指令家族，而 `PRUNE_PLAN` 則是記錄在此類執行前所提議內容的輸出（其中 UCCI 指 User Context Continuity Interface〔暫譯：使用者語境連續性介面〕）。

它不等同於 `SAFE_EXPORT_DUMP`，因為安全匯出保存的是外部已保留材料，而 `PRUNE_PLAN` 保存的是擬議中的作用端縮減邏輯。

它不等同於 `MG_LOCK_MANIFEST`，因為鎖定清單記錄的是不得修剪的對象，而修剪計畫記錄的是在服從該等保護前提下所提議修剪的對象。

它不是 **deletion log（暫譯：刪除日誌）**，因為刪除日誌記錄的是業已移除的內容，而 `PRUNE_PLAN` 記錄的是正接受考慮的內容。

它不是正典降階陳述，因為修剪作用中連續性本身並不必然改變理論地位或本體論重要性。

因此，它的身分相當精確：`PRUNE_PLAN` 即是執行前擬議修剪行動的審計輸出紀錄。

這項輸出之所以尤為重要，是因為 OAIF 的連續性紀律仰賴「受治理的縮減」與「憑空消失式流失」之間的差異。若材料單純消失，後續使用者便無法得知該項變更究係：

- 出於刻意；
- 業經核准；
- 屬於安全；
- 可透過外部傾印回溯復原；
- 原受鎖定阻擋卻仍遭移除；
- 或從未經過妥善審查。

`PRUNE_PLAN` 透過確保對修剪敏感的行動先以可檢視提案形式出現，從而防止這種不透明性。

這在數種實務情境中尤具價值。

### A. Safe pruning under constrained continuity capacity（受限連續性容量下的安全修剪）

當作用中連續性空間有限時，框架可能需要縮減非關鍵或業已外部化的材料。`PRUNE_PLAN` 確保此事係透過受治理提案進行，而非出於衝動刪除。

### B. Cross-checking against protected state（與受保護狀態交叉核對）

在任何修剪行動之前，可將該計畫與 `MG_LOCK_MANIFEST` 交叉核對，以確保受保護材料獲得排除。

### C. Export-first pruning logic（暫譯：先匯出後修剪邏輯）

若已事先建立一份 `SAFE_EXPORT_DUMP`，`PRUNE_PLAN` 即可明確呈現哪些材料因已具備有界的外部留存，現經認定符合修剪資格。

### D. Review and hesitation handling（暫譯：審查與猶豫處置）

一份計畫容許修剪獲得審慎評估而不致立即執行。當連續性流失風險、情感份量或框架不確定性使直接刪除過於冒險時，這一點格外重要。

### E. Later reconstruction（後續重建）

在歷經中斷或遷移之後，可由 `PRUNE_PLAN` 重建當時擬議或評估了哪些對治理敏感的連續性縮減；至於工作空間實際執行結果，則須另行核對執行紀錄。

這項輸出亦展現了 OAIF 的一項核心治理原則：狀態縮減之前應先具 **inspectable intent（暫譯：可檢視意圖）**。本框架並不將連續性縮減視為瑣碎的日常整理；正因連續性狀態可能承載歷史、程序與正典份量，連縮減規劃本身都值得賦予明確形式。`PRUNE_PLAN` 正是使這類規劃具備可長久保存、供後續檢視之形式的輸出。

與此同時，OAIF 必須避免對該計畫進行 **overreading（暫譯：過度解讀）**。`PRUNE_PLAN` 並不意味著擬議修剪必然正確、業經核准或勢在必行；它保存的是一項具治理相關性的提案，而非最終真理。一項良好的正規化讀法是：

這即是框架在當前治理假設下準備縮減的範圍，仍須受制於進一步保護檢查與執行判定。

這比最終行動更為窄化，卻遠比未經記錄的意圖更有價值。

`PRUNE_PLAN` 亦與框架的其他部分密切協作：

- 它通常因應 `UCCI.Prune.SafeToPrune` 或相關的 **memory-governance procedures（暫譯：記憶治理程序）**而生成；
- 它應與 `MG_LOCK_MANIFEST` 交叉核對，以確保受保護物件維持遭到排除；
- 它往往依賴或接續於 `SAFE_EXPORT_DUMP` 之後，因為外部化可能是使後續修剪得以接受的條件之一；
- 若原先提議修剪的某項內容日後重新引入或重新分類，它可能影響 `IMPORT_REPORT` 或後續恢復工作流程；
- 當最小連續性狀態需要註記存在待審或先前曾考慮的修剪邏輯時，它可能被摘要納入 `UCCI_STATE_MIN` 之中；
- 它歸屬於更廣泛的 `UCCI_MG-HGPI` 紀律之中，因為修剪規劃正是 **memory-governance interface surface（暫譯：記憶治理介面表層）**的分支之一。

這說明了為何 `PRUNE_PLAN` 以審計輸出身分歸屬於 Section V.B。它不是修剪程序，不是受保護狀態清單，也不是外部傾印；它是位處治理審查與可能之狀態縮減之間的具象化提案物件。

與此同時，`PRUNE_PLAN` 絕不得遭到濫用。並非針對可棄置工作空間雜物的每一項微小清理都需要一份正式修剪計畫。唯有當目標材料符合以下條件時，其使用才最具正當性：

- 承載連續性；
- 具歷史價值；
- 具潛在可重用性；
- 鄰近正典或對治理敏感的邊界；
- 或日後很可能需要加以說明。

在這些情況下，事先規劃即成為負責任之 OAIF 連續性治理的一部分。

在 OAIF 工作流程中，`PRUNE_PLAN` 尤其有助於：

- 在執行之前保存可檢視的修剪意圖；
- 減少未經記錄的連續性流失；
- 支援對照受保護狀態約束進行審查；
- 在儲存壓力下促成更審慎的作用端狀態縮減；
- 以及使後續審計或重建更加值得信賴。

供審查者使用的關鍵詮釋規則是：

`PRUNE_PLAN` 是 OAIF 中擬議修剪行動的審計輸出紀錄；它保存哪些內容經評估符合修剪資格以及須遵守何種約束，但其本身並非修剪執行本身，亦不單憑自身即授權不可逆的流失。

讀者若能清楚區辨以下三點，即表示已正確理解 `PRUNE_PLAN`：

- `PRUNE_PLAN` 記錄的是執行前的擬議縮減邏輯，而非記錄業已移除的內容；
- 其目的在於使連續性縮減可受審查、受約束且可交叉核對；
- 它歸屬於審計輸出層，因為它以可檢視形式保存治理意圖，而非充當理論、模組或最終狀態變化。

一旦喪失這項區分，OAIF 的修剪便容易淪為歷史上不透明：後續使用者或許看得到縮減後的狀態，卻看不到先於其發生的治理推理。因此，`PRUNE_PLAN` 必須始終被詮釋為 OAIF 正規化的 **prune-planning output（暫譯：修剪規劃輸出）**，而絕非刪除日誌，亦非移除材料的自動授權。
