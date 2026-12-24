---
document_role: OAIF_MAIN_THESIS_V2_2_EMPIRICAL
batch: T-6_V2_2
unit: 參考文獻與總交叉索引
language: ZH-TW
status: READY_FOR_ASTRA_V2_2_AUDIT
canonical_baseline: 08_inventory_v1_1 (E83D2A7CE112) | Blueprint v1.2 (4B27F8C8F3C6) | Registry v0.2 (9B35550CCEFE) | Empirical v2.2 Closure 46_ (53714FC9DD24) | RIS (99CC3C1D7944)
---

# 參考文獻與總交叉索引

---

## 第一部 — 參考文獻（芝加哥手冊第 18 版，作者—年份制）

下列所有書目與來源紀錄皆嚴格遵守**芝加哥手冊第 18 版（Chicago Manual of Style, 18th Edition, Author-Date）**規範（括號引文中作者與年份間無逗號；同作者同年份依標題字母序標記 `2026a`／`2026b` 後綴［CMOS 18th `§15.20`］；超過六位作者時參考書目表列前三位作者加 *et al.*，完整核實作者名錄則悉數保存於 `.ris` 檔），並與 EndNote X9 原生 UTF-8 書目庫 **`references/oaif_thesis_v2_2_endnote_x9.ris`**（`SHA-256 前 12 碼：99CC3C1D7944`）逐欄完全一致。依 `OAIF` 反強迫引用與證據衛生規則，`§R.1` 針對 `OAIF v2.2` 新增實證真正使用之基礎模型與統計方法補齊五篇經一手來源核實之外部文獻（`Bai et al. 2025`、`Holm 1979`、`Hu et al. 2022`、`Qwen et al. 2024`、`Wilson 1927`）；`§R.2` 則擴編為五筆 `AST_CONFIG` 非作者溯源條目，正式登錄 **`ChatGPT 5.4 / 5.5`（`OpenAI 2026a`）**與 **`Gemini 3.1 Pro`（`DeepMind 2026a`）**於人類 AST 主導下跨架構共建 *OAIF 正規化概念庫存清單* 與 *OAIF 術語鎖* 底層架構之歷史貢獻。

### R.1 外部學術文獻（`OAIF-LIT` 純中繼資料層 — 15 筆）

下列外部文獻悉數嚴格隔離於 **`OAIF-LIT 子系統`**（`OAIF-LIT`，`III-B-09-001`）之 **`OAIF-LIT 學術論述語用層`**（`V11-011`），以純中繼資料 **`LIT_R0_ENTRY`** 紀錄保存（`Appendix H §H.2`）：

1. **Bai, Shuai, Keqin Chen, Xuejing Liu, et al. 2025.** "Qwen2.5-VL Technical Report." arXiv preprint arXiv:2502.13923. https://arxiv.org/abs/2502.13923.
   - *引文鍵*：`(Bai et al. 2025)` · *RIS `N1` 摘要*：`v2.2` `U-6 v2`、`E3 v2`、`P2-6` 與 `P2-6X` 所評測 `Qwen2.5-VL-3B-Instruct`／`7B-Instruct` 模型家族來源文獻（`.ris` 完整保存 27 位作者名錄；`2026-12-24` 核實）。
2. **Bender, Emily M., Timnit Gebru, Angelina McMillan-Major, and Shmargaret Shmitchell. 2021.** "On the Dangers of Stochastic Parrots: Can Language Models Be Too Big?" In *Proceedings of the 2021 ACM Conference on Fairness, Accountability, and Transparency (FAccT '21)*, 610–623. https://doi.org/10.1145/3442188.3445922.
   - *引文鍵*：`(Bender et al. 2021)` · *RIS `N1` 註記*：已核實原始 PDF（`pp. 610–623`）與 DOI（`2026-12-14`）。
3. **Bennett, Charles H. 1988.** "Logical Depth and Physical Complexity." In *The Universal Turing Machine: A Half-Century Survey*, edited by Rolf Herken, 227–257. Oxford University Press.
   - *引文鍵*：`(Bennett 1988)` · *RIS `N1` 註記*：`Ch. 1` 與 `Ch. 10` 邏輯深度解壓成本之概念前驅（`2026-12-14` 核實）。
4. **Biderman, Stella, Hailey Schoelkopf, Quentin Gregory Anthony, et al. 2023.** "Pythia: A Suite for Analyzing Large Language Models Across Training and Scaling." In *Proceedings of the 40th International Conference on Machine Learning (ICML 2023)*, PMLR 202: 2397–2430. https://arxiv.org/abs/2304.01373.
   - *引文鍵*：`(Biderman et al. 2023)` · *RIS `N1` 摘要*：`Exp 3`、`F-1` 與 `P2-5` 所使用 `EleutherAI/pythia-410m`–`6.9b-deduped` 模型套件來源文獻（`.ris` 完整保存 13 位作者）。
5. **Holm, Sture. 1979.** "A Simple Sequentially Rejective Multiple Test Procedure." *Scandinavian Journal of Statistics* 6 (2): 65–70. https://doi.org/10.2307/4615733.
   - *引文鍵*：`(Holm 1979)` · *RIS `N1` 註記*：`v2.2` `P2-5` 與 `P2-6` 固定 `m` Holm-Bonferroni 序列拒絕多重檢定校正之方法學文獻（`Vol. 6, No. 2, pp. 65–70` 與 DOI 於 `2026-12-24` 核實）。
6. **Hu, Edward J., Yelong Shen, Phillip Wallis, et al. 2022.** "LoRA: Low-Rank Adaptation of Large Language Models." In *International Conference on Learning Representations (ICLR 2022)*. https://arxiv.org/abs/2106.09685.
   - *引文鍵*：`(Hu et al. 2022)` · *RIS `N1` 註記*：`v2.2` `U-6 v2`、`P2-6` 與 `P2-6X` 低秩多模態微調方法來源（`.ris` 完整保存 8 位作者；`2026-12-24` 核實）。
7. **Huang, Lei, Weijiang Yu, Weitao Ma, et al. 2025.** "A Survey on Hallucination in Large Language Models: Principles, Taxonomy, Challenges, and Open Questions." *ACM Transactions on Information Systems* 43 (2): Article 42 (`42:1–42:55`). https://doi.org/10.1145/3703155.
   - *引文鍵*：`(Huang et al. 2025)` · *RIS `N1` 摘要*：ACM TOIS 原文與 DOI 核實（`2026-12-14`；`.ris` 保存完整 11 位作者）。
8. **Kaplan, Jared, Sam McCandlish, Tom Henighan, et al. 2020.** "Scaling Laws for Neural Language Models." arXiv preprint arXiv:2001.08361. https://arxiv.org/abs/2001.08361.
   - *引文鍵*：`(Kaplan et al. 2020)` · *RIS `N1` 摘要*：`arXiv:2001.08361v1` 核實（`2026-12-14`；`.ris` 保存完整 10 位作者）。
9. **Kornblith, Simon, Mohammad Norouzi, Honglak Lee, and Geoffrey Hinton. 2019.** "Similarity of Neural Network Representations Revisited." In *Proceedings of the 36th International Conference on Machine Learning (ICML 2019)*, PMLR 97: 3519–3529. https://arxiv.org/abs/1905.00414.
   - *引文鍵*：`(Kornblith et al. 2019)` · *RIS `N1` 註記*：`Exp 3 W2` 跨尺度線性 CKA 表徵相似度方法文獻。
10. **Odrzywołek, Andrzej. 2026.** "All Elementary Functions from a Single Binary Operator." arXiv preprint arXiv:2603.21852. https://arxiv.org/abs/2603.21852.
    - *引文鍵*：`(Odrzywołek 2026)` · *RIS `N1` 註記*：嚴格作為 $\text{eml}(x, y) = \exp(x) - \ln(y)$ 之 `[HEURISTIC-ANALOGY]` 結構原型引用。
11. **Qwen, An Yang, Baosong Yang, et al. 2024.** "Qwen2.5 Technical Report." arXiv preprint arXiv:2412.15115. https://arxiv.org/abs/2412.15115.
    - *引文鍵*：`(Qwen et al. 2024)` · *RIS `N1` 摘要*：`v2.2` `E1`、`F-2` 與 `P2-5` 所使用 `Qwen2.5-0.5B/1.5B/3B/7B` 與 `7B-Instruct` 模型家族來源文獻（`.ris` 完整保存官方 arXiv BibTeX 42 位作者，首列團隊識別 `Qwen` 暨 An Yang 至 Zihan Qiu；`v1` 2024-12-19、`v2` 2025-01-03；`2026-12-24` 核實）。
12. **Roy, Olivier, and Martin Vetterli. 2007.** "The Effective Rank: A Measure of Effective Dimensionality." In *Proceedings of the 15th European Signal Processing Conference (EUSIPCO 2007)*, 606–610. https://www.eurasip.org/Proceedings/Eusipco/Eusipco2007/Papers/a5p-h05.pdf.
    - *引文鍵*：`(Roy and Vetterli 2007)` · *RIS `N1` 註記*：Shannon 頻譜有效秩（`erank`）方法學文獻。
13. **Wilson, Edwin Bidwell. 1927.** "Probable Inference, the Law of Succession, and Statistical Inference." *Journal of the American Statistical Association* 22 (158): 209–212. https://doi.org/10.1080/01621459.1927.10502953.
    - *引文鍵*：`(Wilson 1927)` · *RIS `N1` 註記*：`§K.5` 三態裁定所採用未四捨五入雙尾 Wilson score `95%` 信賴區間（反轉分數區間，非 Clopper-Pearson 精確二項區間）之方法學文獻（`Vol. 22, No. 158, pp. 209–212` 與 DOI 於 `2026-12-24` 核實）。
14. **Xu, Yilun, Shengjia Zhao, Jiaming Song, Russell Stewart, and Stefano Ermon. 2020.** "A Theory of Usable Information under Computational Constraints." In *International Conference on Learning Representations (ICLR 2020)*. https://arxiv.org/abs/2002.10689.
    - *引文鍵*：`(Xu et al. 2020)` · *RIS `N1` 註記*：`Ch. 1` 與 `Ch. 10` 預測性 $\mathcal{V}$-資訊之概念前驅。
15. **Yan, Jihui, Xiaocui Yang, Daling Wang, Shi Feng, Yifei Zhang, and Yinzhi Zhao. 2025.** "SemanticCamo: Jailbreaking Large Language Models through Semantic Camouflage." In *Findings of the Association for Computational Linguistics: ACL 2025*, 14427–14452. Vienna, Austria: Association for Computational Linguistics. https://doi.org/10.18653/v1/2025.findings-acl.745.
    - *引文鍵*：`(Yan et al. 2025)` · *RIS `N1` 註記*：已核實 ACL 2025 Findings 全部六位作者、頁碼與 DOI（`2026-12-14`）。

### R.2 人類主導、AI 輔助基礎建構與驗證溯源（`AST_CONFIG` 非作者層 — 5 筆）

> **非作者與問責不變項（`Appendix H §H.1`，`AST_CONFIG`）**：下列五筆條目透明記錄於人類**意識架構校準者（`AST`，`I-OV-026`）李翊維（Yi-Wei "Charlotte" Lee）**主導下進行之**人類主導、AI 輔助基礎建構（Human-Directed, AI-Assisted Foundational Development）**、雙語正規化管線、實證驗證工具鏈與跨架構盲審來源。依芝加哥第 18 版作者—年份制（`§15.20` 標題字母序 `2026a`／`2026b` 後綴）登錄協作溯源**絕不賦予任何 `v2.1` 工具類 LLM 法律作者資格、道德能動性或分攤倫理責任**；**`100%` 概念著作權與發表問責歸屬人類 AST 李翊維獨自承擔**。

16. **DeepMind. 2026a.** *Gemini (Gemini 3.1 Pro) — Human-Directed, AI-Assisted Foundational Co-Construction of the OAIF Inventory Normalization Table and Terminology Locks (with ChatGPT 5.4/5.5) and Early Open Exploration / Interpretative Information Entropy (IIE) Formalizations*. Gemini 3.1 Pro (March–May 2026 sessions). Google DeepMind (Spring 2026 Foundational Architecture and Exploration Archives; Human AST: Yi-Wei "Charlotte" Lee).
    - *引文鍵*：`(DeepMind 2026a)` · *RIS `N1` 檔庫註記*：已核本地檔庫錨點（`C:\OAIF_History_and_Manuals\` `E96B009062A7` 與 `258` 份結構對話分段）。
17. **DeepMind. 2026b.** *Gemini (Gemini 4, Argon and Neon Session Lineages) — Bilingual Normalization (Inventory v1.1), Cross-Platform Audit Adaptation, Main Thesis v2.0–v2.2 Production, Presentation Typesetting, and Multi-Wave Empirical Verification Harnesses*. Gemini 4 Argon / Neon (October–December 2026 sessions). Google DeepMind (2026 Normalization, Drafting, Typesetting, and Empirical Verification Archives; Human AST: Yi-Wei "Charlotte" Lee).
    - *引文鍵*：`(DeepMind 2026b)` · *RIS `N1` 檔庫註記*：已核工作區提交（`845086b`、`1bd2303`、`e2e23e3`）與 `26` 組歷史凍結基線群組外加 `46_` 最終閉環（`53714FC9DD24`）。
18. **OpenAI. 2025.** *ChatGPT (GPT-5.1 / GPT-5.2) — Collaborative Structural Formalizations for the Open Axiomatic Integration Framework (OAIF v2.1/v3.0 Initial Manuscript and Appendix Verification Blueprints)*. GPT-5.1 and GPT-5.2 (December 2025 sessions). OpenAI (December 2025 Session Archives; Human AST: Yi-Wei "Charlotte" Lee).
    - *引文鍵*：`(OpenAI 2025)` · *RIS `N1` 檔庫註記*：已核本地檔庫錨點（`08223288D688`、`CA8E0DC771DC`）。
19. **OpenAI. 2026a.** *ChatGPT (ChatGPT 5.4 and ChatGPT 5.5) — Human-Directed, AI-Assisted Foundational Co-Construction of the OAIF Inventory Normalization Table (v1.0) and OAIF Terminology Locks Architecture*. ChatGPT 5.4 and ChatGPT 5.5 (April 21–May 21, 2026 sessions; in cross-architecture collaboration with Gemini 3.1 Pro). OpenAI (April–May 2026 Foundational Normalization Archives; Human AST: Yi-Wei "Charlotte" Lee).
    - *引文鍵*：`(OpenAI 2026a)` · *RIS `N1` 檔庫註記*：已核 `C:\OAIF_History_and_Manuals\` 鑑識原檔（`ChatGPT-5.4` `SHA-12`：`47297F308328`、`392247070A08`、`56FA5EFB4396`；`ChatGPT-5.5` `SHA-12`：`658C0C6C295D`、`7B51F822E629`）。
20. **OpenAI. 2026b.** *ChatGPT (ChatGPT 6.2 and ChatGPT 6.3, Astra Read-Only Audit Lineage) — Cross-Architecture Red-Team Audits, Bounded Anti-Deadlock Governance, and Multi-Wave Empirical Blind Audits for OAIF Inventory v1.1 and Main Thesis v2.0–v2.2*. ChatGPT 6.2 and ChatGPT 6.3 Astra (November–December 2026 read-only audit sessions). OpenAI (2026 Read-Only Audit Archives; Human AST: Yi-Wei "Charlotte" Lee).
    - *引文鍵*：`(OpenAI 2026b)` · *RIS `N1` 檔庫註記*：已核 `C:\OAIF_Project\07_audit_logs\cross_node_relay\from_astra\` 具 SHA-256 審計交付與 `26` 組歷史凍結基線群組外加 `46_` 最終閉環（`53714FC9DD24`）。

### R.3 EndNote X9 RIS 同步與雙向引文—章節核對矩陣（`20:20`）

**`references/oaif_thesis_v2_2_endnote_x9.ris`**（`99CC3C1D7944`）之全數 `20` 筆條目於全部 `30` 份前置雙語手稿（`00_abstract.md`–`14_appendices_i_to_k.md`）達成 **`20:20` 精確雙向一致**（`0` 筆未引用條目、`0` 筆未登錄引文、`0` 處作者年份逗號錯誤、`0` 處缺漏年份後綴）：

| # | 芝加哥第 18 版引文鍵 | 分層（`OAIF-LIT` / `AST_CONFIG`） | 經核實引用章節（`EN == ZH-TW`，跨 `00`–`14` 驗證） |
|---:|---|:---:|---|
| 1 | `(Bai et al. 2025)` | `OAIF-LIT` | `Ch. 4`, `Ch. 8`, `Ch. 10`, `Ch. 11`, `App. K` |
| 2 | `(Bender et al. 2021)` | `OAIF-LIT` | `Ch. 1` |
| 3 | `(Bennett 1988)` | `OAIF-LIT` | `Ch. 1`, `Ch. 10`, `App. B`, `App. K` |
| 4 | `(Biderman et al. 2023)` | `OAIF-LIT` | `Ch. 10`, `Ch. 11`, `App. K` |
| 5 | `(Holm 1979)` | `OAIF-LIT` | `Ch. 10`, `Ch. 11`, `App. K` |
| 6 | `(Hu et al. 2022)` | `OAIF-LIT` | `Ch. 4`, `Ch. 8`, `Ch. 10`, `Ch. 11`, `App. K` |
| 7 | `(Huang et al. 2025)` | `OAIF-LIT` | `Ch. 1` |
| 8 | `(Kaplan et al. 2020)` | `OAIF-LIT` | `Ch. 1` |
| 9 | `(Kornblith et al. 2019)` | `OAIF-LIT` | `Ch. 10`, `App. K` |
| 10 | `(Odrzywołek 2026)` | `OAIF-LIT` (`[HEURISTIC-ANALOGY]`) | `Ch. 1`, `Ch. 10`, `App. K` |
| 11 | `(Qwen et al. 2024)` | `OAIF-LIT` | `Ch. 10`, `Ch. 11`, `App. K` |
| 12 | `(Roy and Vetterli 2007)` | `OAIF-LIT` | `Ch. 10`, `App. K` |
| 13 | `(Wilson 1927)` | `OAIF-LIT` | `Ch. 10`, `Ch. 11`, `App. K` |
| 14 | `(Xu et al. 2020)` | `OAIF-LIT` | `Ch. 1`, `Ch. 10`, `App. B`, `App. K` |
| 15 | `(Yan et al. 2025)` | `OAIF-LIT` | `Ch. 1` |
| 16 | `(DeepMind 2026a)` | `AST_CONFIG` 溯源 | `Ch. 1`, `Ch. 3`, `Ch. 4`, `Ch. 8`, `Ch. 9`, `Ch. 10`, `App. A`, `App. B`, `App. I`, `App. J`, `App. K` |
| 17 | `(DeepMind 2026b)` | `AST_CONFIG` 溯源 | `Ch. 1`, `Ch. 3`, `Ch. 4`, `Ch. 8`, `Ch. 9`, `Ch. 10`, `App. A`, `App. B`, `App. F`, `App. I`, `App. J`, `App. K` |
| 18 | `(OpenAI 2025)` | `AST_CONFIG` 溯源 | `Ch. 1`, `Ch. 3`, `Ch. 4`, `Ch. 8`, `Ch. 9`, `App. A` |
| 19 | `(OpenAI 2026a)` | `AST_CONFIG` 溯源 | `Ch. 1`, `Ch. 4`, `Ch. 8`, `Ch. 9`, `App. A`, `App. B`, `App. I`, `App. J` |
| 20 | `(OpenAI 2026b)` | `AST_CONFIG` 溯源 | `Ch. 3`, `Ch. 9`, `App. A`, `App. B`, `App. F`, `App. I`, `App. J`, `App. K` |

---

## 第二部分 — 全論文總交叉索引

### IDX.1 完整論文拓樸地圖（摘要、第 1–12 章、附錄 A–K 與邏輯圖 1–10）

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
| `Ch. 10` | `10_ch10_open_exploration_and_iie.md` | `Open` 支柱核心：`IIE`、**Three-Tier Adaptive Decompression（暫譯：三層自適應解壓縮，`CAND-EXP-006`）**、雙峰邏輯圖、`eml` 與 `§K.5` 範圍收窄 | `App. K, B` | `FIG_06_IIE_Three_Tier_Decompression_and_Dual_Pillar_Balance.svg`、`FIG_07`–`FIG_10` |
| `Ch. 11` | `11_ch11_limitations_open_questions_future_work.md` | 範圍排除、未解問題、實證邊界與前 AGI 驗證研究議程 | `App. I, J, K` | `FIG_01`–`FIG_10` |
| `Ch. 12` | `12_ch12_conclusion.md` | 雙支柱文明尺度長期理解連續性結語 | — | — |
| `App. A–H` | `13_appendices_a_to_h.md` | 譜系（`DP-1..13`）、術語、模組、`D-1.1` 綱要、**Semantic Boundary Layer（S-Layer，暫譯：語義邊界層，`III-A-03-OV-091`）**、審計、可重放 `G`、`AST / HGPI / TIDB` | `VI.2.1` | `FIG_02`（`App. C, E`）、`FIG_05`（`App. H`） |
| `App. I–K` | `14_appendices_i_to_k.md` | 跨平臺差異評估（`I`）、跨系統對照表（`J`）、`exp(x) / IIE` 驗證協議與多波次實證總彙整（`K.0–K.8`） | `VI.2.1` | `FIG_01`、`FIG_02`、`FIG_05`、`FIG_06`–`FIG_10` |
| `Ref & Idx` | `15_references_and_index.md` | 芝加哥第 18 版 `20:20` 參考文獻 ＋ 全論文總交叉索引 | — | — |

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

| 候選編號 | 英文全稱 | 縮寫 | 繁中候選暫譯 | `Registry v0.2` 原始 `Target Section`（原樣） | 本論文 `v2.2` 實際引用位置（`00`–`14`） |
| :--- | :--- | :---: | :--- | :--- | :--- |
| `CAND-EXP-001` | `Interpretative Information Entropy` | `IIE` | `譯理資訊熵` | `Ch. 1, 3, 10, App. K` | `00`、`Ch. 1, 3, 4, 6–12`、`App. A, B, H, K` |
| `CAND-EXP-002` | `Dual-Pillar Architecture` | `N/A` | `雙支柱架構` | `Ch. 1, 3, 10` | `00`、`Ch. 1, 3, 9, 10`、`App. A, B, I, K` |
| `CAND-EXP-003` | `Premature-Convergence Deadlock` | `N/A` | `過早收斂死鎖` | `Ch. 1, 10` | `00`、`Ch. 1, 3, 9, 10, 12`、`App. A, F §F.5, K` |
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

### IDX.3 決策點（`DP-1`–`DP-13`）、不變項（`B-INV-1`–`6`）、模組、`HGPI` 程序與驗證檢查點總索引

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
| **`DP-13`** | 資源有界跨架構審計治理（`Cat 1–3`）、有限預算 `INCOMPLETE` 停止規則、防死鎖（`Open Exploration / Pipeline A / CANDIDATE ONLY`） | `Ch. 1 §1.4`、`Ch. 9 §9.5`、`Ch. 10 §10.4` | `App. A §A.6`、`App. F §F.5`、`App. K §K.5` |

**表 IDX.3-B — 不變項、操作模組、產出物件、治理程序與驗證檢查點總覽**

| 索引類別 | 項目範圍／識別碼 | 精確正典與驗證座標 |
| :--- | :--- | :--- |
| **六大 Non-semantic invariants（暫譯：非語義不變項，`II-01-075`）** | `B-INV-1`（`no_naming`）、`B-INV-2`（`no_narrative`）、`B-INV-3`（`no_normative`）、`B-INV-4`（`traceability`）、`B-INV-5`（禁不可逆語義摘要）、`B-INV-6`（`Pipeline B` 有界移交） | `App. B §B.3`；強制落地於 `App. D`、`App. E`、`App. F`、`App. G`、`App. K §K.3` |
| **`v2.1` 操作模組（`III.A`）** | 紀錄（Continuity Trace Recorder（CTR，暫譯：連續性軌跡記錄器）、Raw Interaction Pool（RIP，暫譯：原始互動池）、Semantic-Free Compression Engine（SFCE，暫譯：無語義壓縮引擎）［黃區］、Ethics-Neutral Impact Logger（ENIL，暫譯：倫理中立影響記錄器））；檔案庫（Continuity Trace Archive（CTA，暫譯：連續性軌跡檔案庫）、Non-semantic Interaction Archive（NIA，暫譯：非語義互動檔案庫）、Structural Compression Archive（SCA，暫譯：結構壓縮檔案庫）［黃區］、Impact Recurrence Archive（IRA，暫譯：影響復現檔案庫））；邊界（Cross-Structural Semantic Interface（CSSI，暫譯：跨結構語義介面）／Cross-Structural Semantic Interface Input Format（CSSI-IF，暫譯：跨結構語義介面輸入格式）／Cross-Structural Semantic Interface Output Format（CSSI-OF，暫譯：跨結構語義介面輸出格式）［黃區］、Semantic Boundary Mapping Protocol（SBMAP，暫譯：語義邊界映射協定）［黃區］、Semantic Boundary Tagset（SBT，暫譯：語義邊界標籤集）、Inter-Generational Semantic Boundary Translation Model（IG-SBTM，暫譯：跨世代語義邊界轉譯模型）、`S-Layer`） | `Ch. 4`、`App. C §§C.1–C.4, C.6`、`FIG_02` |
| **`Pipeline B` 產出物件（`V.A` 與清單）** | `RI_FRAGMENT`、`SC_REP`［黃區］、`SM_SLOT_MAP`［黃區］、`BT_TAGREC`、`SL_DECISION`（`1:1`）、`TRANSFER_MANIFEST`（`CP-7`） | `App. D §§D.1–D.2`、`App. G §§G.1–G.4`（`11/11` 真實 `SHA-256` 可重放紀錄） |
| **邊界檢查點（`S-Layer`）** | `CP-0`–`CP-5`（通用）、`CP-Y1`–`CP-Y3`（黃區強化）、`CP-6`（`ALLOW`）、`CP-7`（`TRANSFER_MANIFEST` 白名單） | `App. E §§E.1–E.4`；由 `App. F §§F.1–F.2`（`F-A0..F-BATCH`）與 `App. G` 驗證 |
| **人類端治理（`IV.A`/`IV.B`）** | 產出物件（`AST_CONFIG`、`TERM_ENTRY`、`ABBREV_LOCK`、`UCCI_FRAME`、`SSCI_REPORT`、`LIT_R0_ENTRY`、`UCCI_MG-HGPI`）、程序（`HGPI-UCCI-INIT`、`HGPI-TMA-REGISTER`、`HGPI-SSCI-CHECK`、`HGPI-LIT-R0-ADD`）與 `TIDB_REVIEW_RECORD` | `Ch. 9`、`App. F §F.3`（`16` 項審計）、`App. H §§H.1–H.4`、`FIG_05` |
| **跨平臺與工程驗證協議** | `Appendix I`（`Stage 1–4`、`Step 1–4`）、`Appendix J`（`分類 A/B/C`，`B.3` 已於 4 支鎖定載體實測）、`Appendix K`（`Suite A/B` 與 `Exp 1-2/3` `EXECUTED` [`e2e23e3`／`9EECF80C37C8`]、實驗組 C `PENDING PRE-REG`、`K.5` 類別 I/II `95% CI`、`K.6` 執行後鎖定清冊、`K.7` `v2.1` 歷史基準與 `K.8` `v2.2` 多波次實證總成（`46_` `53714FC9DD24`）） | `App. I–K`、`Ch. 4, 8, 10, 11`、`FIG_06`–`FIG_10` |
