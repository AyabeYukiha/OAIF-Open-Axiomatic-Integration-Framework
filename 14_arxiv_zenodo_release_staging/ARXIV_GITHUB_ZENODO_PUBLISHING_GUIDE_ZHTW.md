# OAIF 主論文 v2.1 — GitHub ＋ Zenodo ＋ arXiv 預印本上架實戰指南（繁體中文版）

本指南以低譯理資訊熵（低 `IIE`）步驟編排，協助您在完成雙節點最終簽收與本機 Git 提交後，依最穩妥順序將整套 OAIF `v2.1` 研究成果與可再現實證封包公開發表至 **GitHub → Zenodo（永久 DOI）→ arXiv 預印本**。

---

## 零、上架前核對清單（全部檔案均已就緒）

| 交付資產 | 本機路徑 | 關鍵指紋／狀態 |
| :--- | :--- | :--- |
| **主論文 v2.1 正典雙語包（49 檔）** | `13_thesis_v2_1_empirical/` | 封包根 **`71A63AA90F0E`**（10/10 確定性稽核 PASS） |
| **英文 Word 2016 ＋ EndNote X9 稿** | `11_reading_exports/OAIF_Thesis_v2_1_EN_Reading_Copy_20261214.docx` | `302` 標題無損階層，可直接掛載 `.ris` |
| **繁中 Word 2016 閱讀版 ＋ 純文字檔** | `11_reading_exports/OAIF_Thesis_v2_1_ZHTW_Reading_Copy_20261214.docx` 與 `PlainSearch.md` | 供人類全篇最後覆核 |
| **EndNote X9 書目（14 筆）** | `14_arxiv_zenodo_release_staging/arxiv_bundle/oaif_thesis_v2_1_endnote_x9.ris` | SHA12 **`A32F3E9D030B`**（14:14 雙向覆蓋，10 篇外文實證核驗完畢） |
| **arXiv LaTeX 用 BibTeX（14 筆）** | `14_arxiv_zenodo_release_staging/arxiv_bundle/oaif_thesis_v2_1_bibtex.bib` | 與 `.ris` 100% 同步 |
| **Visio 2016 向量邏輯圖（7 張）** | `14_arxiv_zenodo_release_staging/arxiv_bundle/figures/FIG_01..FIG_07.svg` | 嚴格 SVG 1.1（Visio 2016 相容） |
| **四套件實證再現包（55 成員）** | `10_experiments_c4/` ＋ `06_scripts/` ＋ `12_github_release_staging/` | Git `e2e23e3`／根 **`9EECF80C37C8`** |

---

## 步驟一：建立公開 GitHub Repository 並發行 `v2.1.0-preprint` Release

1. 登入 GitHub，點右上角 **`+ → New repository`**：
   - 名稱建議：`OAIF-Open-Axiomatic-Integration-Framework`
   - 權限：**`Public`**（Zenodo 需公開倉庫才能自動歸檔並核發永久 DOI）
   - 授權條款：文稿與資料建議 **`CC-BY-4.0`**、程式碼建議 **`MIT`**（已在 `CITATION_V2_1.cff` 標註）
2. **嚴格檢查不該上傳的檔案（零私密資訊檢查）**：
   - 絕不上傳任何個資、API Key、LM Studio 數 GB 模型權重檔，或 `C:\OAIF_History_and_Manuals\_pii_quarantine_*`！
   - 上傳清單僅包含公開研究資產：`08_inventory_v1_1/`、`09_thesis_v2_draft/`、`10_experiments_c4/`、`06_scripts/`（實證與稽核腳本）、`12_github_release_staging/`、`13_thesis_v2_1_empirical/`，以及將 `14_arxiv_zenodo_release_staging/README_RELEASE_V2_1.md` 複製為倉庫根目錄之 `README.md`、`CITATION_V2_1.cff` 複製為 `CITATION.cff`。
3. 推送後，在 GitHub 頁面右側點 **`Releases → Draft a new release`**：
   - Tag：`v2.1.0-preprint`
   - Title：`OAIF v2.1 Preprint & Consumer-Hardware Four-Suite Empirical Verification Archive`
   - 附上 `SHA256SUMS.txt`（實證 55 成員）與 `SHA256SUMS_V2_1_THESIS.txt`（論文 49 檔）。

---

## 步驟二：串接 Zenodo 取得永久學術 DOI（強烈建議在投 arXiv 前先做！）

1. 前往 `https://zenodo.org/`，使用您的 GitHub 帳號登入。
2. 點右上角頭像 → **`GitHub`**，在列表找到 `OAIF-Open-Axiomatic-Integration-Framework` 並把開關切為 **`ON`**。
3. 回到 GitHub 發布上述 `v2.1.0-preprint` Release（若已發布可改發 `v2.1.1-preprint` 觸發），約 1–3 分鐘後 Zenodo 會自動打包永久歸檔並發給您一組**永久不失效的 DOI**（例如 `10.5281/zenodo.xxxxxxx`）。
4. 把這組 **Zenodo DOI** 與 **GitHub 網址**填回論文 `§K.7.5` 與 arXiv 摘要（Comments 欄），往後全世界學界與未來的 AI 系統都能永久追溯到您的原始 CSV、JSONL 與確定性腳本！

---

## 步驟三：編排 arXiv 預印本 PDF（兩條路徑擇一）

### 路徑 A（最推薦給熟悉 Word 2016 ＋ Visio 2016 ＋ EndNote X9 的您）
1. 用 **Office Word 2016** 開啟 `11_reading_exports/OAIF_Thesis_v2_1_EN_Reading_Copy_20261214.docx`。
2. 在 **EndNote X9** 中點 `File → Import → File`，選擇 `14_arxiv_zenodo_release_staging/arxiv_bundle/oaif_thesis_v2_1_endnote_x9.ris`，Import Option 選 **`Reference Manager (RIS)`**，即可一次匯入全部 14 筆文獻，並於 Word 套用 Chicago 18th Author-Date 樣式。
3. 用 **Office Visio 2016 專業版**開啟 `FIG_01..FIG_07.svg` 確認版面後，另存高解析度 `.png`（300 DPI）或 `.emf` 插入 Word 對應章節（Ch. 1/3 → `FIG_01`、Ch. 4 → `FIG_02`、Ch. 5/6 → `FIG_03`、Ch. 7/8 → `FIG_04`、Ch. 9 → `FIG_05`、Ch. 10 → `FIG_06`、App. K §K.7 → `FIG_07`）。
4. 全部 `10` 篇外部學術文獻（含 `Yan et al. 2025` 全體 6 位作者與 `14427–14452` 頁碼、`Odrzywołek 2026` `v2` 官方標題等）均已由您與公開資料庫核驗完畢；確認 Word 排版無誤後匯出 PDF（勾選「使用標題建立書籤」與「ISO 19005-1 PDF/A」）。

### 路徑 B（進階 LaTeX 路徑，arXiv 最偏好原生 TeX 原始碼）
- 若希望直接向 arXiv 繳交 `.tex` 原始碼，可使用本機安裝之 `Pandoc` ＋ `XeLaTeX`／`pdfLaTeX`，直接以 `14_arxiv_zenodo_release_staging/arxiv_bundle/OAIF_Thesis_v2_1_EN_Complete.md` 與 `oaif_thesis_v2_1_bibtex.bib` 轉檔生成 `.tex` 與 `.pdf`（屆時我也可以於新工作階段幫您撰寫全自動轉檔腳本並將 7 張 SVG 轉為向量 PDF 圖檔）。

---

## 步驟四：投稿 arXiv 預印本實務建議

1. **推薦分類**：
   - **主分類（Primary）**：`cs.AI`（Artificial Intelligence）
   - **交叉分類（Cross-list）**：`cs.CY`（Computers and Society）、`cs.CL`（Computation and Language）、`cs.LG`（Machine Learning）
2. **論文摘要下方腳註與 `Appendix K` 開頭四行永久座標範本（整合自舊版指南，供直接複製填入）**：
   ```text
   Reproducibility Package (Frozen Tag): https://github.com/<YourID>/OAIF-Open-Axiomatic-Integration-Framework/tree/v2.1.0-preprint
   Permanent Archive DOI (Zenodo):       https://doi.org/10.5281/zenodo.<MINTED_ID>
   Main Thesis v2.1 49-File Root:        71A63AA90F0E (SHA256SUMS_V2_1_THESIS.txt)
   4-Suite Empirical 55-Member Root:     9EECF80C37C8 (ARTIFACT_MANIFEST.json | SHA256SUMS.txt)
   ```
3. **arXiv Comments 欄範本（英文，建議直接沿用）**：
   > `Bilingual (EN/ZH-TW) specifications, 4,585-term normalized lock inventory (v1.1), 7 vector logic diagrams, and full consumer-hardware 4-suite empirical reproducibility archive (SHA-256 verified) available at https://github.com/<your-username>/OAIF-Open-Axiomatic-Integration-Framework (Zenodo DOI: 10.5281/zenodo.xxxxxxx).`
4. **關於 arXiv 獨立研究者背書（Endorsement）**：
   - 首次以非大學機構電子郵件投稿 `cs.AI` 時，arXiv 會產生一組 6 碼背書邀請碼（Endorsement Code）。您可先將 **GitHub ＋ Zenodo DOI 連結**與本份**雙語完整 PDF** 寄送給任一位過去五年內曾於 `cs.AI` 發表過論文的研究者請求背書——您的完整 SHA-256 再現包與誠實 `§K.5` 負面結果揭露，是獨立研究者爭取背書時最具說服力的專業名片。
