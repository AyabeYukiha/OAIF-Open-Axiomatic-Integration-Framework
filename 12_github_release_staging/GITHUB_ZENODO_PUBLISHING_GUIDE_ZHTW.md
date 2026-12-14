# GitHub ＋ Zenodo 永久 DOI ＋ arXiv 雙向串連發布指南（低 IIE 繁體中文版）

> **適用時機**：待下一階段將四套實驗結果正式寫入論文正文／附錄並通過 Astra 盲審後，即可照本清單 4 個簡單步驟，將您的論文與再現程式碼同步對全世界公開，讓一般讀者、審稿人與未來 LLM 代理皆能無障礙讀取與重跑驗證。

---

## 一、四步驟全景流程（不用背任何 Git 複雜指令！）

```text
[步驟 1] 建立公開 GitHub 倉庫並上傳凍結封包（總體積不到 5 MB！）
           │
           ▼
[步驟 2] 在 Zenodo 免費綁定該 GitHub 倉庫（開關點一下即可）
           │
           ▼
[步驟 3] 於 GitHub 建立一個凍結版本標籤 Release（例如 v2.1-preprint）
           │  ──► Zenodo 自動封存並核發「永久學術 DOI」（10.5281/zenodo.xxxxxxx）
           ▼
[步驟 4] 把三組永久座標寫進 arXiv 論文首頁與附錄 K，正式上傳 arXiv！
```

---

## 二、哪些資料夾要放進公開 GitHub 倉庫？（清晰白名單）

| 放入公開 GitHub | 內容說明 | 為什麼對人類與未來 LLM 重要？ |
|---|---|---|
| 根目錄 5 檔（自 `12_github_release_staging/` 複製到倉庫根目錄） | `README.md`、`REPRODUCIBILITY.md`、`ARTIFACT_MANIFEST.json`、`SHA256SUMS.txt`、`CITATION.cff` | 讓任何訪客與 LLM 代理一進門就知道全部檔案座標、重跑指令與 SHA-256。 |
| `06_scripts/`（精選確定性與實驗腳本） | `run_suite_a_intergenerational_sim.py`、`oaif_slayer_engine.py`、`run_slayer_benchmark_1_2.py`、`build_suite_b_prelock_package.py`、`run_suite_b_lmstudio.py`、`run_exp3_pytorch_whitebox.py` 等 | 第三方 10 秒內就能在本機重跑 `Suite A` 與 `Exp 1-2`，並重現 `Suite B` 計分。 |
| `08_inventory_v1_1/`（正典術語鎖） | 雙語 `4,585` 筆正典鎖（`.json` ＋ `.xlsx`）與雙語正文 `.md` | 避免未來引用者或 LLM 產生術語漂移（`語義`、`輪廓型態`、`工具類` 等）。 |
| `09_thesis_v2_draft/`（升級 `v2.1` 實證定稿版） | 全本英／繁純文字 Markdown ＋ Visio SVG 1.1 邏輯圖 ＋ EndNote `.ris` | 純文字 `.md` 零 PDF 破字，大幅降低未來 LLM 讀取論文的 `IIE`！ |
| `10_experiments_c4/`（全套四實驗，僅 `1.44 MB`） | 全部預鎖 JSON、原始 CSV / JSONL、12 張視覺圖卡、四份審計報告（含保留之 `v1` 對照） | 100% 原始數據零刪除、零挑選，經得起最嚴格同儕審查。 |

> **絕對不要放進公開 GitHub 的檔案**：
> 1. `C:\pytorch_env\model_cache\`（2.8 GB 公開模型權重，用腳本自動抓取即可）；
> 2. `C:\OAIF_History_and_Manuals\`（個人歷史對話與 `_pii_quarantine_*` 隔離區，永久留在您本機與私有備份）；
> 3. 任何 API Key、本機備份 `.bat` 檔或個人隱私筆記。

---

## 三、如何將 GitHub 免費綁定 Zenodo 取得永久學術 DOI？

1. 用您的 GitHub 帳號免費登入 **[zenodo.org](https://zenodo.org/)**。
2. 點右上角帳號選單 → **GitHub** → 找到您的公開 `OAIF` 倉庫 → 把右側開關撥到 **ON（開啟）**。
3. 回到 GitHub 倉庫頁面 → 點右側 **Releases** → **Draft a new release** → 標籤填 `v2.1-preprint` → 按 **Publish release**。
4. 等待約 1–2 分鐘，回到 Zenodo 就會看到系統自動為這個凍結快照核發一組永久不變的 DOI（例如 `10.5281/zenodo.12345678`），就算未來網址變動，這組 DOI 永遠指向同一份不可竄改的封包！

---

## 四、arXiv 論文首頁與附錄 K 必放之三組永久座標

在最終上傳 arXiv 之前，只要把以下三行填入 **摘要（Abstract）下方腳註** 與 **Appendix K 開頭**：

```text
Reproducibility Package (Frozen Tag): https://github.com/<YourID>/OAIF/tree/v2.1-preprint
Permanent Archive DOI (Zenodo):       https://doi.org/10.5281/zenodo.<MINTED_ID>
Machine-Readable Entry & Integrity:   ARTIFACT_MANIFEST.json | SHA256SUMS.txt
                                      (Empirical Package Root SHA-256: <AUTO_FILLED_BY_MANIFEST>)
```

這樣無論是期刊審稿人、一般讀者，或是未來的 AI 研究代理，只要讀到 arXiv 論文就能精確跳轉到同一份凍結版本並逐檔驗證 SHA-256！
