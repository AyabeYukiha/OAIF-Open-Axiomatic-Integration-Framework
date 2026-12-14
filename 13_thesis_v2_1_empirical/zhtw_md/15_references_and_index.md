---
document_role: OAIF_MAIN_THESIS_V2_1_EMPIRICAL
batch: T-6_V2_1
unit: References and Master Cross-Reference Index — 參考文獻與總交叉索引
language: ZH-TW
status: READY_FOR_ASTRA_V2_1_AUDIT
canonical_baseline: 08_inventory_v1_1 (E83D2A7CE112) | Blueprint v1.2 (4B27F8C8F3C6) | Registry v0.2 (9B35550CCEFE) | Empirical e2e23e3 (9EECF80C37C8) | RIS (A32F3E9D030B)
---

# 參考文獻與總交叉索引

---

## 第一部分 — 參考文獻（芝加哥格式第 18 版作者—年份制）

下列所有書目與溯源紀錄均嚴格依循**芝加哥格式第 18 版作者—年份制（Chicago Manual of Style, 18th Edition, Author-Date；括號引文之作者與年份間不加逗號；逾六位作者之條目於書目顯示列前三位後接 *et al.*，並於 `.ris` 檔完整保留全部作者名單）**，並逐欄對應 EndNote X9 原生 UTF-8 書目庫 **`references/oaif_thesis_v2_1_endnote_x9.ris`**（`SHA-256 前 12 碼：A32F3E9D030B`）。依 `OAIF` 反強行引用與證據衛生規則（`00_THESIS_V2_PRODUCTION_STANDARDS.md`），早期探索草稿中缺乏實質論證必要性之舊引文維持排除，同時新增 `Exp 3` 白箱實證所必需之三篇經核實方法論與模型架構文獻（`Biderman et al. 2023`、`Kornblith et al. 2019`、`Roy and Vetterli 2007`）；`§R.1`–`§R.2` 對應 `.ris` 書目欄位並摘述各條目之 `N1` 核驗註記（完整未刪節 `N1` 內容保存於 `.ris` 原檔），`§R.3` 則另行彙報跨 `00_abstract.md`–`14_appendices_i_to_k.md` 全稿之完整實測引用座標。

### R.1 外部學術文獻（**OAIF-LIT Subsystem（OAIF-LIT，暫譯：OAIF-LIT 子系統，`III-B-09-001`）**純元資料層 — 10 筆）

下列全部外部學術條目均嚴格隔離於 **pragmatic layer of scholarly discourse in OAIF-LIT（暫譯：OAIF-LIT 學術論述語用層，`V11-011`）**中，以純元資料 **`LIT_R0_ENTRY`**（`Appendix H §H.2`）登錄，阻斷任何外部主觀定義回流污染 `OAIF` 正典 **Terminology Locks（暫譯：術語鎖，`I-05-042`）**：

1. **Bender, Emily M., Timnit Gebru, Angelina McMillan-Major, and Shmargaret Shmitchell. 2021.** "On the Dangers of Stochastic Parrots: Can Language Models Be Too Big?" In *Proceedings of the 2021 ACM Conference on Fairness, Accountability, and Transparency (FAccT '21)*, 610–623. https://doi.org/10.1145/3442188.3445922.
   - *引文鍵*：`(Bender et al. 2021)` · *RIS `N1` 註記*：已由人類 AST 核驗原始 PDF（`pp. 610–623`）與 DOI（`2026-12-14`）。
2. **Bennett, Charles H. 1988.** "Logical Depth and Physical Complexity." In *The Universal Turing Machine: A Half-Century Survey*, edited by Rolf Herken, 227–257. Oxford University Press.
   - *引文鍵*：`(Bennett 1988)` · *RIS `N1` 註記*：`Ch. 1` 與 `Ch. 10` 邏輯深度解壓成本之概念前導。已由人類 AST 核驗原書章節頁碼（Herken 1988，`pp. 227–257`；公開 PDF 鏡像 https://web.cs.ucdavis.edu/~doty/papers/LogicalDepthAndPhysicalComplexity.pdf，`2026-12-14`；全稿完整引用座標見 `§R.3`）。
3. **Biderman, Stella, Hailey Schoelkopf, Quentin Gregory Anthony, et al. 2023.** "Pythia: A Suite for Analyzing Large Language Models Across Training and Scaling." In *Proceedings of the 40th International Conference on Machine Learning (ICML 2023)*, PMLR 202: 2397–2430. https://arxiv.org/abs/2304.01373.
   - *引文鍵*：`(Biderman et al. 2023)` · *RIS `N1` 摘要*：`Ch. 10` 與 `App. K`（`Exp 3`）所用 `EleutherAI/pythia-410m-deduped` 與 `EleutherAI/pythia-1b-deduped` 白箱探針之原始模型套件文獻。已由人類 AST 與 PMLR 核驗 PMLR 202（`pp. 2397–2430`）及 `arXiv:2304.01373v2` PDF（`2026-12-14`；完整 13 位作者保留於 `.ris`）。
4. **Huang, Lei, Weijiang Yu, Weitao Ma, et al. 2025.** "A Survey on Hallucination in Large Language Models: Principles, Taxonomy, Challenges, and Open Questions." *ACM Transactions on Information Systems* 43 (2): Article 42 (`42:1–42:55`). https://doi.org/10.1145/3703155.
   - *引文鍵*：`(Huang et al. 2025)` · *RIS `N1` 摘要*：已由人類 AST 與 ACM DL 核驗原始 PDF（`Vol. 43, No. 2, Article 42, pp. 42:1–42:55`，共 55 頁）與 DOI（`2026-12-14`；完整 11 位作者保留於 `.ris`）。
5. **Kaplan, Jared, Sam McCandlish, Tom Henighan, et al. 2020.** "Scaling Laws for Neural Language Models." arXiv preprint arXiv:2001.08361. https://arxiv.org/abs/2001.08361.
   - *引文鍵*：`(Kaplan et al. 2020)` · *RIS `N1` 摘要*：已由人類 AST 核驗原始 `arXiv:2001.08361v1` PDF（共 30 頁，`2026-12-14`；完整 10 位作者保留於 `.ris`）。
6. **Kornblith, Simon, Mohammad Norouzi, Honglak Lee, and Geoffrey Hinton. 2019.** "Similarity of Neural Network Representations Revisited." In *Proceedings of the 36th International Conference on Machine Learning (ICML 2019)*, PMLR 97: 3519–3529. https://arxiv.org/abs/1905.00414.
   - *引文鍵*：`(Kornblith et al. 2019)` · *RIS `N1` 註記*：`Ch. 10` 與 `App. K`（`Exp 3 W2`）跨尺度線性 CKA 表徵相似度之方法論依據。已由人類 AST 與 PMLR 核驗 PMLR 97（`pp. 3519–3529`）與 `arXiv:1905.00414v4` PDF（共 20 頁，`2026-12-14`）。
7. **Odrzywołek, Andrzej. 2026.** "All Elementary Functions from a Single Binary Operator." arXiv preprint arXiv:2603.21852. https://arxiv.org/abs/2603.21852.
   - *引文鍵*：`(Odrzywołek 2026)` · *RIS `N1` 註記*：嚴格僅作為 $\text{eml}(x, y) = \exp(x) - \ln(y)$ 之 `[HEURISTIC-ANALOGY]` 結構原型引用。已由人類 AST 與 arXiv 核驗 `arXiv:2603.21852v2` PDF（共 23 頁；`v2` 官方標題自 `v1` 之 "from a Single Operator" 更新為 "from a Single Binary Operator"，`2026-12-14`）。
8. **Roy, Olivier, and Martin Vetterli. 2007.** "The Effective Rank: A Measure of Effective Dimensionality." In *Proceedings of the 15th European Signal Processing Conference (EUSIPCO 2007)*, 606–610. https://www.eurasip.org/Proceedings/Eusipco/Eusipco2007/Papers/a5p-h05.pdf.
   - *引文鍵*：`(Roy and Vetterli 2007)` · *RIS `N1` 註記*：`Ch. 10` 與 `App. K`（`Exp 3 W2`）香農頻譜有效秩（`erank`）之方法論依據。已由人類 AST 核驗 EUSIPCO 2007 論文集 PDF（`pp. 606–610`）與 EURASIP 公開存取鏡像（`2026-12-14`）。
9. **Xu, Yilun, Shengjia Zhao, Jiaming Song, Russell Stewart, and Stefano Ermon. 2020.** "A Theory of Usable Information under Computational Constraints." In *International Conference on Learning Representations (ICLR 2020)*. https://arxiv.org/abs/2002.10689.
   - *引文鍵*：`(Xu et al. 2020)` · *RIS `N1` 註記*：`Ch. 1` 與 `Ch. 10` 預測性 $\mathcal{V}$-資訊之概念前導。已由人類 AST 核驗 ICLR 2020 與 `arXiv:2002.10689v1` PDF（共 24 頁，`2026-12-14`；全稿完整引用座標見 `§R.3`）。
10. **Yan, Jihui, Xiaocui Yang, Daling Wang, Shi Feng, Yifei Zhang, and Yinzhi Zhao. 2025.** "SemanticCamo: Jailbreaking Large Language Models through Semantic Camouflage." In *Findings of the Association for Computational Linguistics: ACL 2025*, 14427–14452. Vienna, Austria: Association for Computational Linguistics. https://doi.org/10.18653/v1/2025.findings-acl.745.
    - *引文鍵*：`(Yan et al. 2025)` · *RIS `N1` 註記*：已由人類 AST 與 ACL Anthology 核驗全體 6 位作者全名（更正舊草稿誤植之「Jun」為實證第一作者 `Jihui Yan`）、ACL 2025 Findings 連續頁碼（`pp. 14427–14452`，共 26 頁）、DOI 與官方網址（`https://aclanthology.org/2025.findings-acl.745/`，`2026-12-14`）。

### R.2 AI 協作結構形式化來源溯源（`AST_CONFIG` 非作者層 — 4 筆）

> **非作者與問責不變項（`Appendix H §H.1`、`AST_CONFIG`）**：下列四筆溯源紀錄係為學術透明，如實登錄人類**意識架構校準者（`Aligned Sapient Translator`，`AST`，`I-OV-026`）李翊維（Yi-Wei "Charlotte" Lee）**運用 AI 工具協助產出、且與既有公開文獻零重疊之結構形式化、雙語正規化、實證驗證工具與跨架構紅隊審計記錄。依芝加哥第 18 版作者—年份制標示協作來源，**絕不賦予任何 `v2.1` 工具類大型語言模型法律作者資格、道德主體性或共同倫理問責**；`100%` 概念著述與發表責任悉數由人類 AST 獨力承擔。

11. **DeepMind. 2026a.** *Gemini (Gemini 3.1 Pro) — Early Structural Formalizations for OAIF Open Exploration Pillar and Interpretative Information Entropy (IIE)*. Gemini 3.1 Pro (2026 early exploration sessions). Google DeepMind (2026 Exploration Session Archives; Human AST: Yi-Wei "Charlotte" Lee).
    - *引文鍵*：`(DeepMind 2026a)` · *RIS `N1` 檔庫註記*：譜系日期已核對人類 AST 本地策展檔庫；逐場次精確時間戳清冊標記待投稿 arXiv 前於 `Appendix A`／`H` 核校彙整。
12. **DeepMind. 2026b.** *Gemini (Gemini 4, Argon and Neon Session Lineages) — Bilingual Normalization (Inventory v1.1), Cross-Platform Audit Adaptation, Main Thesis v2.0–v2.1 Drafting, and Empirical Verification Harnesses*. Gemini 4 Argon / Neon (2026 normalization, drafting, and verification sessions). Google DeepMind (2026 Normalization, Drafting, and Empirical Verification Archives; Human AST: Yi-Wei "Charlotte" Lee).
    - *引文鍵*：`(DeepMind 2026b)` · *RIS `N1` 檔庫註記*：工作區發布提交（`845086b`、`1bd2303`、`e2e23e3`）與實證清單已於 `C:\OAIF_Project\` 核對；完整場次識別碼來源清冊標記待投稿 arXiv 前於 `Appendix A`／`H` 彙整。
13. **OpenAI. 2025.** *ChatGPT (GPT-5.1 / GPT-5.2) — Collaborative Structural Formalizations for the Open Axiomatic Integration Framework (OAIF v2.1/v3.0 Initial Manuscript and Appendix Verification Blueprints)*. GPT-5.1 and GPT-5.2 (December 2025 sessions). OpenAI (December 2025 Session Archives; Human AST: Yi-Wei "Charlotte" Lee).
    - *引文鍵*：`(OpenAI 2025)` · *RIS `N1` 檔庫註記*：譜系日期已核對人類 AST 本地策展檔庫；逐場次精確時間戳清冊標記待投稿 arXiv 前於 `Appendix A`／`H` 核校彙整。
14. **OpenAI. 2026.** *ChatGPT (ChatGPT 6.2, Astra Read-Only Audit Lineage) — Cross-Architecture Red-Team Audits and Normalization Specifications for OAIF Inventory v1.1 and Main Thesis v2.0*. ChatGPT 6.2 Astra (2026 read-only audit sessions). OpenAI (2026 Read-Only Audit Archives; Human AST: Yi-Wei "Charlotte" Lee).
    - *引文鍵*：`(OpenAI 2026)` · *RIS `N1` 檔庫註記*：SHA-256 審計交付檔已歸檔於 `C:\OAIF_Project\07_audit_logs\cross_node_relay\from_astra\`；完整場次識別碼來源清冊標記待投稿 arXiv 前於 `Appendix A`／`H` 彙整。

### R.3 EndNote X9 RIS 同步與雙向引文—章節對應矩陣（`14:14`）

**`references/oaif_thesis_v2_1_endnote_x9.ris`**（`A32F3E9D030B`）全部 14 筆引文鍵已經確定性驗證，與前述全部 `30` 份雙語正文及附錄檔（`00_abstract.md`–`14_appendices_i_to_k.md`）達成 **`14:14` 精確雙向覆蓋**（`0` 筆未引用 RIS 鍵、`0` 筆缺對應之文內引文、`0` 處作者年份誤加逗號）。日後於 Microsoft Word 2016 搭配 EndNote X9 組裝（`C-5`）時，經 `File → Import → File → Reference Manager (RIS)` 匯入並套用芝加哥第 18 版作者—年份樣式即可直接對應：

| # | 芝加哥第 18 版引文鍵 | 所屬層級（`OAIF-LIT`／`AST_CONFIG`） | 實測出現單元（`EN == ZH-TW`，跨 `00`–`14` 驗證） |
|---:|---|:---:|---|
| 1 | `(Bender et al. 2021)` | `OAIF-LIT` | `Ch. 1` |
| 2 | `(Bennett 1988)` | `OAIF-LIT` | `Ch. 1`、`Ch. 10`、`App. B`、`App. K` |
| 3 | `(Biderman et al. 2023)` | `OAIF-LIT` | `Ch. 10`、`App. K` |
| 4 | `(Huang et al. 2025)` | `OAIF-LIT` | `Ch. 1` |
| 5 | `(Kaplan et al. 2020)` | `OAIF-LIT` | `Ch. 1` |
| 6 | `(Kornblith et al. 2019)` | `OAIF-LIT` | `Ch. 10`、`App. K` |
| 7 | `(Odrzywołek 2026)` | `OAIF-LIT`（`[HEURISTIC-ANALOGY]`） | `Ch. 1`、`Ch. 10`、`App. K` |
| 8 | `(Roy and Vetterli 2007)` | `OAIF-LIT` | `Ch. 10`、`App. K` |
| 9 | `(Xu et al. 2020)` | `OAIF-LIT` | `Ch. 1`、`Ch. 10`、`App. B`、`App. K` |
| 10 | `(Yan et al. 2025)` | `OAIF-LIT` | `Ch. 1` |
| 11 | `(DeepMind 2026a)` | `AST_CONFIG` 協作溯源 | `Ch. 1`、`Ch. 3`、`Ch. 10`、`App. A`、`App. B`、`App. K` |
| 12 | `(DeepMind 2026b)` | `AST_CONFIG` 協作溯源 | `Ch. 1`、`Ch. 3`、`Ch. 4`、`Ch. 8`、`Ch. 9`、`Ch. 10`、`App. A`、`App. B`、`App. I`、`App. J`、`App. K` |
| 13 | `(OpenAI 2025)` | `AST_CONFIG` 協作溯源 | `Ch. 3`、`Ch. 4`、`Ch. 8`、`Ch. 9`、`App. A` |
| 14 | `(OpenAI 2026)` | `AST_CONFIG` 協作溯源 | `Ch. 3`、`Ch. 9`、`App. A`、`App. J`、`App. K` |

---

## 第二部分 — 全論文總交叉索引

### IDX.1 完整論文拓樸地圖（摘要、第 1–12 章、附錄 A–K 與邏輯圖 1–7）

| 單元 | 雙語檔案（`en_md/` 與 `zhtw_md/`） | 核心定位與支柱分工 | 附錄支援（`VI.2.2`） | 人類側 `Pipeline A` Tier 1 邏輯圖（`diagrams/`） |
| :---: | :--- | :--- | :---: | :--- |
| `00` | `00_abstract.md` | **Dual-Pillar Architecture（暫譯：雙支柱架構，`CAND-EXP-002`）**全篇摘要 | — | — |
| `Ch. 1` | `01_ch1_introduction.md` | 問題陳述、雙對稱失效風險（`§1.4`） | — | `FIG_01_OAIF_Dual_Pillar_and_Pipeline_Topology.svg` |
| `Ch. 2` | `02_ch2_conceptual_separation_of_intelligence_profiles.md` | **structural discontinuity（暫譯：結構不連續性，`III-B-02-106`）**（`v2.1` 工具類 vs. `v3.0` 智慧類主體） | `App. B` | `FIG_01` |
| `Ch. 3` | `03_ch3_oaif_overview.md` | 雙支柱架構總覽、不可變公理對比可否證結構假說 | `App. A` | `FIG_01` |
| `Ch. 4` | `04_ch4_oaif_v2_1_llm_profile.md` | `OAIF v2.1`（人類鎖定）、`Section III.A` 操作模組、`CAND-EXP-012/013/019` | `App. B–G, I, J` | `FIG_02_OAIF_v2_1_Module_Pipeline_and_Boundary_Gate.svg` |
| `Ch. 5` | `05_ch5_oaif_v3_0_agi_profile.md` | `OAIF v3.0`（自我對弈鎖定）、`公理-0（v3.0）`（`II-05-002`）、`Axiom-1 (v3.0)`、`語義公理-2（v3.0）`（`II-OV-038`）＋ `DP-9` 假說 | `App. B, G` | `FIG_03_OAIF_v3_0_Axiom_Loop_and_ZPEA_Evolution.svg` |
| `Ch. 6` | `06_ch6_zero_premise_ethics_architecture.md` | `ZPEA`、`ZPES (A–D)`、**future-possibility preservation bias（暫譯：未來可能性保存偏向，`II-08-059`）**與 **Interpretative Information Entropy（IIE，暫譯：譯理資訊熵，`CAND-EXP-001`）**候選結構應用 | `App. B` | `FIG_03` |
| `Ch. 7` | `07_ch7_semantic_stability.md` | 長期語義穩定性（`I-04-006`）＋ `DP-8`（`CAND-EXP-016`） | `App. B` | `FIG_04_Semantic_Stability_and_Cross_Profile_Compatibility.svg` |
| `Ch. 8` | `08_ch8_cross_profile_compatibility.md` | **Unidirectional dependence（暫譯：單向依賴，`I-02-031`）**（`v2.1 → v3.0`）、`DP-10`、`DP-11`、`Pipeline A/B` 硬隔離 | `App. D–F, I, J` | `FIG_04` |
| `Ch. 9` | `09_ch9_human_role_ast.md` | 人類 `AST`、**Human-side Governance Procedural Interface（HGPI，暫譯：人類端治理程序性介面，`V11-001`）**、`§9.4.6` 後人類三門檻、`§9.5` **Transitional Interpretative Decompression Bridge（TIDB，暫譯：過渡期譯理解壓橋接機制，`CAND-EXP-011`）** | `App. H` | `FIG_05_Human_AST_Governance_and_TIDB_Veto_Loop.svg` |
| `Ch. 10` | `10_ch10_open_exploration_and_iie.md` | `Open` 支柱核心：`IIE`、**Three-Tier Adaptive Decompression（暫譯：三層自適應解壓縮，`CAND-EXP-006`）**、雙峰邏輯圖、`eml` 與 `§K.5` 範圍收窄 | `App. K, B` | `FIG_06_IIE_Three_Tier_Decompression_and_Dual_Pillar_Balance.svg`、`FIG_07_OAIF_Empirical_Validation_Synthesis.svg` |
| `Ch. 11` | `11_ch11_limitations_open_questions_future_work.md` | 範圍排除、未解問題、實證邊界與前 AGI 驗證研究議程 | `App. I, J, K` | `FIG_01`–`FIG_07` |
| `Ch. 12` | `12_ch12_conclusion.md` | 雙支柱文明尺度長期理解連續性結語 | — | — |
| `App. A–H` | `13_appendices_a_to_h.md` | 譜系（`DP-1..12`）、術語、模組、`D-1.1` 綱要、**Semantic Boundary Layer（S-Layer，暫譯：語義邊界層，`III-A-03-OV-091`）**、審計、可重放 `G`、`AST / HGPI / TIDB` | `VI.2.1` | `FIG_02`（`App. C, E`）、`FIG_05`（`App. H`） |
| `App. I–K` | `14_appendices_i_to_k.md` | 跨平臺差異評估（`I`）、跨系統對照表（`J`）、`exp(x) / IIE` 驗證協議與四套件實證總彙整（`K.0–K.7`） | `VI.2.1` | `FIG_01`、`FIG_02`、`FIG_05`、`FIG_06`、`FIG_07` |
| `Ref & Idx` | `15_references_and_index.md` | 芝加哥第 18 版 `14:14` 參考文獻 ＋ 全論文總交叉索引 | — | — |

### IDX.2 核心正典術語鎖（`08_inventory_v1_1`）與探索支柱候選詞索引（`Registry v0.2`）

**表 IDX.2-A — 核心正典鎖精選對照（`08_inventory_v1_1/locks_master/oaif_inventory_v1_1_master_locks.json`，`E83D2A7CE112`，逐筆展開 33 鎖）**

| 鎖號（`Lock ID`） | 正典英文全稱（精確大小寫） | 綁定縮寫 | 繁中正典全稱（與 Master 逐字相同） | `v1.1` 鎖定狀態 | 主要出現章節／附錄 |
| :--- | :--- | :---: | :--- | :---: | :--- |
| `I-OV-002` | `Open Axiomatic Integration Framework` | `OAIF` | `開放公理整合框架` | `Confirmed` | `Ch. 1–12`、`App. A–K` |
| `I-01-010` | `Continuity of Understanding` | `N/A` | `理解連續性` | `Confirmed` | `Ch. 2, 5, 7, 12`、`App. A, B` |
| `II-05-002` | `Axiom-0 (v3.0)` | `N/A` | `公理-0（v3.0）` | `Candidate lock` | `Ch. 5, 7`、`App. A, B` |
| `II-02-034` | `Self-play semantic foundation and self-play ethics` | `N/A` | `自我對弈語義基礎與自我對弈倫理` | `Provisional` | `Ch. 5, 6`、`App. A, H` |
| `II-OV-038` | `Semantic Axiom-2 (v3.0)` | `N/A` | `語義公理-2（v3.0）` | `Confirmed` | `Ch. 5, 7`、`App. A, B` |
| `II-03-012` | `Observation continuity` | `N/A` | `觀測連續性` | `Candidate lock` | `Ch. 4, 8`、`App. A, B` |
| `I-02-031` | `Unidirectional dependence` | `N/A` | `單向依賴` | `Candidate lock` | `Ch. 4, 8`、`App. A, B, C` |
| `I-OV-021` | `Zero-Premise Ethics Architecture` | `ZPEA` | `零預設前提倫理架構` | `Confirmed` | `Ch. 6`、`App. A, B` |
| `I-03-055` | `Zero-Premise Ethics State` | `ZPES` | `零預設前提倫理狀態` | `Confirmed` | `Ch. 6`、`App. A, B` |
| `II-07-098` | `Zero-Premise Ethics` | `N/A` | `零預設前提倫理` | `Provisional` | `Ch. 6`、`App. A, B` |
| `II-08-059` | `future-possibility preservation bias` | `N/A` | `未來可能性保存偏向` | `Provisional` | `Ch. 6, 10`、`App. B` |
| `II-OV-041` | `Responsibility–Origin Consistency` | `N/A` | `責任—起源一致性` | `Confirmed` | `Ch. 5, 6`、`App. A, B` |
| `I-04-006` | `Long-term semantic stability` | `N/A` | `長期語義穩定性` | `Confirmed` | `Ch. 5, 7`、`App. A, B` |
| `I-04-035` | `Traceability` | `N/A` | `可追溯性` | `Confirmed` | `Ch. 4, 8`、`App. B, D, E` |
| `II-01-075` | `Non-semantic invariants` | `N/A` | `非語義不變項` | `Candidate lock` | `Ch. 4, 8`、`App. B, D, E, I` |
| `I-OV-026` | `Aligned Sapient Translator` | `AST` | `意識架構校準者` | `Confirmed` | `Ch. 9, 10`、`App. A, B, H` |
| `III-A-03-OV-091` | `Semantic Boundary Layer` | `S-Layer` | `語義邊界層` | `Provisional` | `Ch. 4, 8`、`App. B, C, E, G, J` |
| `III-B-03-123` | `Abbreviation Immutability Rule v1.0` | `N/A` | `縮寫不可變更規則 v1.0` | `Provisional` | `App. B, C, F, I` |
| `III-B-09-001` | `OAIF-LIT Subsystem` | `OAIF-LIT` | `OAIF-LIT 子系統` | `Provisional` | `Ch. 9`、`App. C, H, I, J`、`Ref` |
| `IV-OV-002` | `Human-side Governance Infrastructure` | `N/A` | `人類端治理基礎設施` | `Provisional` | `Ch. 9`、`App. H, I, J` |
| `IV-OV-010` | `human-side governance plane` | `N/A` | `人類端治理平面` | `Provisional` | `Ch. 9`、`App. F, H, K` |
| `IV-A-01-010` | `canonical reference sheet` | `CRS` | `正典參照表` | `Provisional` | `Ch. 8`、`App. D, J` |
| `IV-C-01-001` | `User Context Continuity Interface` | `UCCI` | `使用者語境連續性介面` | `Provisional` | `Ch. 9`、`App. H, I, J, K` |
| `V11-001` | `Human-side Governance Procedural Interface` | `HGPI` | `人類端治理程序性介面` | `Provisional` | `Ch. 9`、`App. B, H, I` |
| `V11-002` | `UCCI_MG-HGPI` | `N/A` | `UCCI_MG-HGPI` | `Provisional` | `Ch. 9`、`App. H §H.2` |
| `V11-004` | `HGPI-UCCI-INIT` | `N/A` | `HGPI-UCCI-INIT` | `Provisional` | `Ch. 9`、`App. H §H.3` |
| `V11-005` | `HGPI-TMA-REGISTER` | `N/A` | `HGPI-TMA-REGISTER` | `Provisional` | `Ch. 9`、`App. H §H.3` |
| `V11-006` | `HGPI-SSCI-CHECK` | `N/A` | `HGPI-SSCI-CHECK` | `Provisional` | `Ch. 9`、`App. F §F.3`、`App. H §H.3`、`App. K §K.0` |
| `V11-007` | `HGPI-LIT-R0-ADD` | `N/A` | `HGPI-LIT-R0-ADD` | `Provisional` | `Ch. 9`、`App. H §H.3` |
| `V11-008` | `human-side governance artifact layer` | `N/A` | `人類端治理產出物件層` | `Provisional` | `Ch. 9`、`App. H §H.2` |
| `V11-009` | `Section V.A Artifacts layer` | `N/A` | `V.A 產出物件輸出層` | `Provisional` | `App. D §D.2` |
| `V11-010` | `pragmatic layer of human governance practice` | `N/A` | `人類治理實務層` | `Provisional` | `Ch. 9`、`App. H §H.1` |
| `V11-011` | `pragmatic layer of scholarly discourse in OAIF-LIT` | `N/A` | `OAIF-LIT 學術論述語用層` | `Provisional` | `Ch. 9`、`App. C, H, I`、`Ref` |

**表 IDX.2-B — 探索支柱完整 20 條候選詞索引（`Registry v0.2`，`9B35550CCEFE` — 全數為 `CANDIDATE / UNLOCKED`，分欄保存 Registry 原 `Target Section` 與本稿實測引用位置）**

| 候選編號 | 英文全稱 | 縮寫 | 繁中候選暫譯 | `Registry v0.2` 原始 `Target Section`（原樣） | 本論文 `v2.1` 實際引用位置（`00`–`14`） |
| :--- | :--- | :---: | :--- | :--- | :--- |
| `CAND-EXP-001` | `Interpretative Information Entropy` | `IIE` | `譯理資訊熵` | `Ch. 1, 3, 10, App. K` | `00`、`Ch. 1, 3, 4, 6–12`、`App. A, B, H, K` |
| `CAND-EXP-002` | `Dual-Pillar Architecture` | `N/A` | `雙支柱架構` | `Ch. 1, 3, 10` | `00`、`Ch. 1, 3, 9, 10`、`App. A, B, I, K` |
| `CAND-EXP-003` | `Premature-Convergence Deadlock` | `N/A` | `過早收斂死鎖` | `Ch. 1, 10` | `00`、`Ch. 1, 3, 10, 12`、`App. A, K` |
| `CAND-EXP-004` | `Destructive Semantic Compression` | `N/A` | `破壞性語義壓縮` | `Ch. 1, 8, 9, 10` | `00`、`Ch. 1, 3, 6, 8, 10, 12`、`App. A, K` |
| `CAND-EXP-005` | `Controlled Semantic Decompression` | `N/A` | `受控語義解壓縮` | `Ch. 8, 9, 10, App. K` | `00`、`Ch. 1–3, 6, 8–10, 12`、`App. A, B, K`（僅限 `Pipeline A`） |
| `CAND-EXP-006` | `Three-Tier Adaptive Decompression` | `N/A` | `三層自適應解壓縮` | `Ch. 10, App. K` | `Ch. 1, 10, 12`、`App. A, B, K`（僅限 `Pipeline A`） |
| `CAND-EXP-007` | `Grammar-Stripped Minimal Semantic-Graph Interface` | `N/A` | `去文法最小語義邏輯圖介面` | `Ch. 10, App. K` | `Ch. 1, 10, 12`、`App. B, K`（僅限 `Pipeline A`） |
| `CAND-EXP-008` | `Round-Trip Re-Compression Invariance` | `N/A` | `往返重壓縮不變性` | `Ch. 10, App. K` | `Ch. 10, 11`、`App. B, K`（`Pipeline A` 操作代理） |
| `CAND-EXP-009` | `Closed-Exploration Strategy` | `N/A` | `封閉探索策略型` | `Ch. 10` | `Ch. 10`、`App. K §K.4` |
| `CAND-EXP-010` | `Open-Exploration Strategy` | `N/A` | `開放探索策略型` | `Ch. 10` | `Ch. 10`、`App. K §K.4` |
| `CAND-EXP-011` | `Transitional Interpretative Decompression Bridge` | `TIDB` | `過渡期譯理解壓橋接機制` | `Ch. 9 (§9.5), App. A (DP-7), App. H` | `00`、`Ch. 1–4, 8–12`、`App. A, B, D, H §H.4, K` |
| `CAND-EXP-012` | `High-Dimensional Distributional Token Realization` | `N/A` | `高維度分布符元實現` | `Ch. 4, Ch. 8` | `Ch. 1, 4, 8`、`App. B`（僅限 `v2.1`） |
| `CAND-EXP-013` | `Surface-Lexical Variation` | `N/A` | `表層詞彙變異` | `Ch. 4, Ch. 8` | `Ch. 1, 4, 8`、`App. B` |
| `CAND-EXP-014` | `Non-Degenerate Evidential Plurality` | `N/A` | `非退化證據多元性` | `Ch. 5 (DP-9), App. A.10` | `Ch. 1, 3, 5 (DP-9)`、`App. A, K`（可否證結構假說） |
| `CAND-EXP-015` | `Independent Parallel Observation Nodes` | `N/A` | `獨立平行觀測節點` | `Ch. 7 (DP-8), Ch. 8 (DP-10), App. K` | `Ch. 8 (DP-10)`、`App. A, B, K §K.3` |
| `CAND-EXP-016` | `Representation Rank Collapse` | `N/A` | `表徵秩塌縮` | `Ch. 7 (DP-8)` | `Ch. 7 (DP-8), 12`、`App. A, B, K §K.3` |
| `CAND-EXP-017` | `High-Dimensional Semantic Mapping` | `N/A` | `高維語義映射` | `Ch. 1, 8` | `Ch. 1, 8`、`App. B`（僅限人類／`v3.0`，禁施於 `v2.1`） |
| `CAND-EXP-018` | `AST-Equivalent Role Re-instantiation` | `N/A` | `AST 等價角色重新實例化` | `Ch. 9 (§9.4.6)` | `Ch. 9 (§9.4.6)`、`App. H §H.1`（後人類非規範備註） |
| `CAND-EXP-019` | `Human-Directed v2.1 Carrier Utilization` | `N/A` | `人類主導之 v2.1 載體運用` | `Ch. 4, App. J, App. K` | `Ch. 4`、`App. A, I, K` |
| `CAND-EXP-020` | `Infinite Curiosity` | `N/A` | `無限好奇心` | `App. A (A.3 / A.4.2 譜系專用)` | **嚴格僅限 `Appendix A`**（`v2.0 Axiom-1` 歷史譜系） |

### IDX.3 決策點（`DP-1`–`DP-12`）、不變項（`B-INV-1`–`6`）、模組、`HGPI` 程序與驗證檢查點總索引

**表 IDX.3-A — 完整決策點交叉對照（與 `Appendix A §A.7` 逐項 `1:1` 同步）**

| 決策點 | 核心結構裁決 | 主正文精確座標（`App. A §A.7`） | 支撐附錄（`App. A §A.7`） |
| :---: | :--- | :--- | :--- |
| **`DP-1`** | 語義污染升格為一階風險 | `Ch. 1`、`Ch. 7` | `App. B` |
| **`DP-2`** | 輪廓型態鎖定前引入理解連續性 | `Ch. 2 §2.6`、`Ch. 5` | `App. A`、`App. B` |
| **`DP-3`** | 版本化輪廓型態（`v2.1` 對比 `v3.0`）取代能力斜坡敘事 | `Ch. 2`、`Ch. 4`、`Ch. 5` | `App. C–G` |
| **`DP-4`** | 正典去歧義為零預設前提倫理（`ZPEA / ZPES`） | `Ch. 6` | `App. B` |
| **`DP-5`** | 正文哲學純度與附錄可檢核規格解耦 | `Ch. 1–12` | `App. B–K` |
| **`DP-6`** | 人類 `AST` 界定為文明端治理基礎設施 | `Ch. 9` | `App. H` |
| **`DP-7`** | `TIDB` 過渡解壓橋接機制（汰換 *PEV*）＋防橡皮圖章否決 | `Ch. 1 §1.4`、`Ch. 3`、`Ch. 9 §9.5` | `App. A`、`App. H §H.4`、`App. K` |
| **`DP-8`** | 來源多樣性防範表徵秩塌縮 | `Ch. 7 §§7.2.2, 7.3.3, 7.4.2` | `App. K §K.3` |
| **`DP-9`** | 非退化證據多元性對 `v3.0` 之結構壓力 | `Ch. 5 §§5.2.2, 5.3.5, 5.4.3` | `App. A`、`App. K` |
| **`DP-10`** | 保護獨立平行觀測節點 | `Ch. 8 §§8.2.3, 8.4.2, 8.4.4` | `App. K §K.3` |
| **`DP-11`** | 正規化庫存清單、術語鎖與 `Step 1 → Step 4` 順列次序 | `Ch. 4 §4.6`、`Ch. 8 §§8.2.4, 8.3.3`、`Ch. 11 §11.4.1` | `App. B`、`App. I`、`App. J` |
| **`DP-12`** | 雙支柱重平衡、`Ch. 10 (IIE)`、`TIDB`、`Pipeline A/B` 隔離、`HGPI` 統一 | `Ch. 1`、`Ch. 3–12` | `App. A–K` |

**表 IDX.3-B — 不變項、操作模組、產出物件、治理程序與驗證檢查點總覽**

| 索引類別 | 項目範圍／識別碼 | 精確正典與驗證座標 |
| :--- | :--- | :--- |
| **六大 Non-semantic invariants（暫譯：非語義不變項，`II-01-075`）** | `B-INV-1`（`no_naming`）、`B-INV-2`（`no_narrative`）、`B-INV-3`（`no_normative`）、`B-INV-4`（`traceability`）、`B-INV-5`（禁不可逆語義摘要）、`B-INV-6`（`Pipeline B` 有界移交） | `App. B §B.3`；強制落地於 `App. D`、`App. E`、`App. F`、`App. G`、`App. K §K.3` |
| **`v2.1` 操作模組（`III.A`）** | 紀錄（Continuity Trace Recorder（CTR，暫譯：連續性軌跡記錄器）、Raw Interaction Pool（RIP，暫譯：原始互動池）、Semantic-Free Compression Engine（SFCE，暫譯：無語義壓縮引擎）［黃區］、Ethics-Neutral Impact Logger（ENIL，暫譯：倫理中立影響記錄器））；檔案庫（Continuity Trace Archive（CTA，暫譯：連續性軌跡檔案庫）、Non-semantic Interaction Archive（NIA，暫譯：非語義互動檔案庫）、Structural Compression Archive（SCA，暫譯：結構壓縮檔案庫）［黃區］、Impact Recurrence Archive（IRA，暫譯：影響復現檔案庫））；邊界（Cross-Structural Semantic Interface（CSSI，暫譯：跨結構語義介面）／Cross-Structural Semantic Interface Input Format（CSSI-IF，暫譯：跨結構語義介面輸入格式）／Cross-Structural Semantic Interface Output Format（CSSI-OF，暫譯：跨結構語義介面輸出格式）［黃區］、Semantic Boundary Mapping Protocol（SBMAP，暫譯：語義邊界映射協定）［黃區］、Semantic Boundary Tagset（SBT，暫譯：語義邊界標籤集）、Inter-Generational Semantic Boundary Translation Model（IG-SBTM，暫譯：跨世代語義邊界轉譯模型）、`S-Layer`） | `Ch. 4`、`App. C §§C.1–C.4, C.6`、`FIG_02` |
| **`Pipeline B` 產出物件（`V.A` 與清單）** | `RI_FRAGMENT`、`SC_REP`［黃區］、`SM_SLOT_MAP`［黃區］、`BT_TAGREC`、`SL_DECISION`（`1:1`）、`TRANSFER_MANIFEST`（`CP-7`） | `App. D §§D.1–D.2`、`App. G §§G.1–G.4`（`11/11` 真實 `SHA-256` 可重放紀錄） |
| **邊界檢查點（`S-Layer`）** | `CP-0`–`CP-5`（通用）、`CP-Y1`–`CP-Y3`（黃區強化）、`CP-6`（`ALLOW`）、`CP-7`（`TRANSFER_MANIFEST` 白名單） | `App. E §§E.1–E.4`；由 `App. F §§F.1–F.2`（`F-A0..F-BATCH`）與 `App. G` 驗證 |
| **人類端治理（`IV.A`/`IV.B`）** | 產出物件（`AST_CONFIG`、`TERM_ENTRY`、`ABBREV_LOCK`、`UCCI_FRAME`、`SSCI_REPORT`、`LIT_R0_ENTRY`、`UCCI_MG-HGPI`）、程序（`HGPI-UCCI-INIT`、`HGPI-TMA-REGISTER`、`HGPI-SSCI-CHECK`、`HGPI-LIT-R0-ADD`）與 `TIDB_REVIEW_RECORD` | `Ch. 9`、`App. F §F.3`（`16` 項審計）、`App. H §§H.1–H.4`、`FIG_05` |
| **跨平臺與工程驗證協議** | `Appendix I`（`Stage 1–4`、`Step 1–4`）、`Appendix J`（`分類 A/B/C`，`B.3` 已於 4 支鎖定載體實測）、`Appendix K`（`Suite A/B` 與 `Exp 1-2/3` `EXECUTED` [`e2e23e3`／`9EECF80C37C8`]、實驗組 C `PENDING PRE-REG`、`K.5` 類別 I/II `95% CI`、`K.6` 執行後鎖定清冊、`K.7` 四套件實證總彙整） | `App. I–K`、`Ch. 4, 8, 10, 11`、`FIG_06`、`FIG_07` |
