# OAIF Appendix K (§K.2) — Experiment Suite A (`v2` Symmetric Physics) Execution & Audit Report

- **Report Date (UTC)**: `2026-12-14`
- **Channel / Governance Scope**: `PIPELINE_A_VERIFICATION_GOVERNANCE_ONLY` (`non_pipeline_b_disclaimer: true`)
- **Execution Environment (`Env A` Only)**: `C:\OAIF_Project\.venv` (`Python 3.14.5`, pure standard library, zero neural inference, zero GPU/PyTorch, zero network access)
- **Empirical Claim Scope Disclaimer**: 本報告記錄 **附錄 K §K.2 Experiment Suite A（跨代有限算力瓶頸與四臂成對確定性模擬）** 之實測結果。本套件係於受控合成有向無環公理圖（`24` 節點、`6` 深度層、模數 $\mathbb{Z}_{97}$）與 `4` 組有限合規解碼器 $\widehat{\mathcal{V}}_R$ 上執行之確定性驗證實驗，**並非**神經語言模型推論實驗（神經模型實測屬 `§K.3` Experiment Suite B，將於本機硬體盤點與 `Gemma` 開源模型預鎖完成後獨立執行）。

---

## 1. Cryptographic Provenance & Reproducibility Manifest

所有核心腳本、預鎖清單與輸出產物皆已完成完整 64 碼 SHA-256 雜湊鎖定；先前探索性 `v1` 檔案亦完整原樣保留未覆寫，以供第三方審計節點（含 Astra 盲審）完整追溯。

| Artifact Role | Relative Path (`C:\OAIF_Project\`) | Size (Bytes) | Full SHA-256 |
|---|---|---:|---|
| Deterministic Simulator (`v2`) | `06_scripts/run_suite_a_intergenerational_sim.py` | 31,130 | `82a87b29d68be2ae12fe80dfb8d3b0176aab1db33d63ca7ede65996e1e309dc2` |
| Pre-Execution Lock (`v2`, Sealed) | `10_experiments_c4/suite_a_intergenerational/SUITE_A_PRE_EXECUTION_LOCK_v2_20261214.json` | 6,529 | `85370c74d2fccf7155343ffc64f75f50c5a0408062e43ab8c86b158c66f7585d` |
| Raw Replicates CSV (`v2`, `3,200` rows) | `10_experiments_c4/suite_a_intergenerational/suite_a_v2_raw_replicates_20261214.csv` | 440,040 | `c681067b40c86dc77b3c021f2698536ab6913c4de71cb2808c84d80e4e96fe79` |
| Execution Summary JSON (`v2`) | `10_experiments_c4/suite_a_intergenerational/suite_a_v2_execution_summary_20261214.json` | 32,821 | `710c077020191d1f6cdceb2d00b67d7ffe94550165fc3c8c204c05cfbac5ecf0` |
| Preserved Exploratory Lock (`v1`, Diagnostic) | `10_experiments_c4/suite_a_intergenerational/SUITE_A_PRE_EXECUTION_LOCK_v1_20261214.json` | 4,841 | `3f93971f0d92f001e3b47b5a1d496008bd018976d5df94c616245d7c8ef3e7a1` |
| Preserved Exploratory CSV (`v1`, `2,400` rows) | `10_experiments_c4/suite_a_intergenerational/suite_a_raw_replicates_20261214.csv` | 322,446 | `262baf6cb2f3792d6eccef7979847ef7ac2d5bcc29680e0a8cc8d4c45bc8a641` |
| Preserved Exploratory Summary (`v1`) | `10_experiments_c4/suite_a_intergenerational/suite_a_execution_summary_20261214.json` | 24,513 | `fc9c64356cef67b6b7338ccd7335897598524749fbc22a4f03065c142b98482f` |

- **Exact Reproduction Command (`Env A`)**:
  ```powershell
  .\.venv\Scripts\python.exe 06_scripts\run_suite_a_intergenerational_sim.py --lock 10_experiments_c4\suite_a_intergenerational\SUITE_A_PRE_EXECUTION_LOCK_v2_20261214.json --out-dir 10_experiments_c4\suite_a_intergenerational
  ```
- **Execution Window (UTC)**: `2026-12-14T02:29:10Z` → `2026-12-14T02:29:14Z` (`3,200` full 50-generation runs; `0` warnings; `0` storage-cap violations out of `3,200` runs).
- **Baseline Integrity Verification**: `git status --short` returned clean (`0` mutations to tracked `08_inventory_v1_1/` or sealed `09_thesis_v2_draft/` commit `1bd2303`).

---

## 2. Transparent Protocol Deviation & `v1 → v2` Null-Control Confounder Disclosure

在正式鎖定 `v2` 之前，初版探索執行 `v1`（`lock SHA12 = 3F93971F0D92`、`summary SHA12 = FC9C64356CEF`，完整保留於同資料夾供稽核）之 `R3_abundant_compute_null`（零算力瓶頸對照組）主動揭露了一項物理不對稱混淆因子：

1. `v1` 原設定 `storage_cap_bytes = 2,400` 且全域開啟物理位元翻轉雜訊 `p_storage_corruption = 0.005`。因單份 Tier 0 檔案平均約 `859 B`，`Arm 1b` 僅能容納 `2` 份副本（`2,400 // 859 = 2 < 3`），無法啟動多數決錯誤更正碼（ECC）；反之 `Arm 3` 單副本檢核碼卻在程式碼中誤被賦予自動修復能力。
2. 該不對稱導致 `v1` 在零算力瓶頸的 `R3` 中，`Arm 3` 竟以 `1.0000` 異常高於 `Arm 1b`（`0.1664`）——這正是附錄 K 設置 `R3` 零瓶頸陰性對照組的核心科學價值所在。
3. **`v2` 對稱物理修正（於執行前完成預鎖 `85370C74D2FC`）**：
   - `Arm 3` 檢核碼嚴格限縮為 **僅偵測、不自動修復（detection-only）**，杜絕虛構糾錯能力；
   - `storage_cap_bytes` 調升為 `2,800 B`，使 `Arm 1b` 確實完整存儲 **3 份 Tier 0 副本**（實測 `2,544–2,628 B`，平均 `2,590 B`），可執行真實多數決 ECC；
   - `R1`、`R2`、`R3` 設 `p_storage_corruption = 0.0`，純粹隔離「算力瓶頸與跨代改寫漂移」效應；
   - 新增第四體制 **`R4_noisy_storage_abundant_compute`**（算力充裕 `C = 150`、儲存位元雜訊 `p_storage_corruption = 0.003`/節點/代），正面檢驗當主要瓶頸為「儲存媒體位元雜訊」而非「推論算力」時，`Arm 1b` 3 副本 ECC 是否反超 `Arm 3` 單副本索引。

---

## 3. Experimental Design Parameters (Locked in `85370C74D2FC`)

- **Replicates & Queries**: `N = 200` 個獨立隨機種子生成之 24 節點、6 深度層合成公理有向無環圖（$\mathbb{Z}_{97}$）；每圖 `40` 題多跳推論查詢，嚴格切分為 `15` 題校準集（Calibration，用於在 `4` 組有限合規解碼器 $\widehat{\mathcal{V}}_R$ 中擇優）與 `25` 題留出測試集（Held-out，總計每臂每體制 `5,000` 題獨立留出查詢）。
- **Four Paired Arms (All Strictly $\le 2,800\text{ B}$ Cap)**:
  - `Arm 1a (Tier 0 MDL Baseline)`: `844–872 B`（平均 `859 B`），1 份最小描述長度壓縮基線；深度 $d$ 解碼成本 $4 + 3 \cdot 2^d$（$d=2..5 \rightarrow 16, 28, 52, 100$）。
  - `Arm 1b (Equal-Storage Control)`: `2,544–2,628 B`（平均 `2,590 B`），同空間上限下保存 **3 份完整 Tier 0 副本**（可執行多數決 ECC），但仍須承擔 Tier 0 指數展開算力成本 $4 + 3 \cdot 2^d$。
  - `Arm 2 (Uncontrolled Free-Paraphrase)`: `1,785–1,816 B`（平均 `1,801 B`），無驗證自然語言改寫，線性語法開銷 $14 + 5d$，每代邊漂移率 `p_paraphrase_drift = 0.015`。
  - `Arm 3 (IIE Three-Tier Controlled Decompression)`: `1,344–1,373 B`（平均 `1,359 B`，**體積嚴格小於 `Arm 1b` 與 `Arm 2`**），Tier 1 邏輯圖索引查詢 $5 + 3d$，並將 Tier 2 往返驗證成本 `t2_verify_overhead = 6` **誠實計入同一算力預算 $C_{R,t}$ 內**；單副本檢核碼僅偵測不修復。
- **Pre-Locked §K.5 Adjudication Thresholds**:
  - Class I（越高越好）：存活率成對增益 $\Delta_{\text{surv}} \ge +0.10$（`95% CI` 全落於門檻以上方判 `PASS / SUPPORTED`；全落於門檻以下判 `NEGATIVE / FALSIFIED`）。
  - Class II（越低越好）：留出集 `IIE` 估計上界成對差值 $\Delta_{\text{IIE}} \le -0.50\text{ bits}$；`Arm 3` 虛構邊率 $\le 0.01$。
- **Statistical Note**: 所有 `95% CI` 皆採重複層級雙尾 Student-$t$ 信賴區間（$n = 200$，$df = 199$，$t_{0.975,199} = 1.9719565$）；極端低存活率情境（如 `R2` `2/5000`）之對稱區間下界微幅低於 `0` 屬標準 $t$ 近似性質，故同步並列精確計數 `k/N`。

---

## 4. Per-Regime Primary Metrics & Separated Proxies (§K.4 Compliant)

### 4.1 `R1_moderate_bottleneck`（主要假說檢驗：算力瓶頸低谷 `C = 32, 28` → 復原 `C = 115`，零位元雜訊）

| Arm | Held-out `k/N` | Survival Rate (`95% CI`) | Held-out `IIE` UB (`bits`, `95% CI`) | Omitted Edge Rate | Spurious Edge Rate | Proxy: Mean Bytes | Proxy: Mean Decode Steps | Proxy: Over-Budget Rate |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `Arm 1a` (Tier 0 MDL) | `1450/5000` | `0.2900` `[0.2774, 0.3026]` | `4.703` `[4.620, 4.786]` | `0.3880` | `0.0000` | `859` | `66.48` | `0.0000` |
| `Arm 1b` (Equal-Storage 3×) | `1461/5000` | `0.2922` `[0.2796, 0.3048]` | `4.689` `[4.606, 4.771]` | `0.3888` | `0.0000` | `2,590` | `66.48` | `0.0000` |
| `Arm 2` (Free-Paraphrase) | `25/5000` | `0.0050` `[0.0026, 0.0074]` | `6.812` `[6.778, 6.846]` | `0.5508` | `0.2193` | `1,801` | `36.38` | `0.0000` |
| **`Arm 3` (IIE Controlled)** | **`5000/5000`** | **`1.0000` `[1.0000, 1.0000]`** | **`0.059` `[0.059, 0.059]`** | **`0.0000`** | **`0.0000`** | **`1,359`** | **`19.23`** | **`0.0000`** |

### 4.2 `R2_extreme_starvation`（失敗邊界壓力測試：瓶頸低谷 `C = 12, 10` 低於 `Arm 3` Tier-1+驗證門檻）

| Arm | Held-out `k/N` | Survival Rate (`95% CI`) | Held-out `IIE` UB (`bits`, `95% CI`) | Omitted Edge Rate | Spurious Edge Rate | Proxy: Mean Bytes | Proxy: Mean Decode Steps | Proxy: Over-Budget Rate |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `Arm 1a` (Tier 0 MDL) | `2/5000` | `0.0004` `[-0.0002, 0.0010]` | `6.597` `[6.594, 6.601]` | `0.7888` | `0.0000` | `859` | `66.48` | `0.0000` |
| `Arm 1b` (Equal-Storage 3×) | `1/5000` | `0.0002` `[-0.0002, 0.0006]` | `6.599` `[6.596, 6.601]` | `0.7880` | `0.0000` | `2,590` | `66.48` | `0.0000` |
| `Arm 2` (Free-Paraphrase) | `0/5000` | `0.0000` `[0.0000, 0.0000]` | `6.600` `[6.600, 6.600]` | `0.9870` | `0.0060` | `1,801` | `36.38` | `0.0000` |
| **`Arm 3` (IIE Controlled)** | **`0/5000`** | **`0.0000` `[0.0000, 0.0000]`** | **`6.600` `[6.600, 6.600]`** | **`0.9885`** | **`0.0000`** | **`1,359`** | **`66.48`** | **`0.0000`** |

### 4.3 `R3_abundant_compute_null`（零瓶頸陰性對照組：恆定充裕算力 `C = 150`，零位元雜訊）

| Arm | Held-out `k/N` | Survival Rate (`95% CI`) | Held-out `IIE` UB (`bits`, `95% CI`) | Omitted Edge Rate | Spurious Edge Rate | Proxy: Mean Bytes | Proxy: Mean Decode Steps | Proxy: Over-Budget Rate |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `Arm 1a` (Tier 0 MDL) | `5000/5000` | `1.0000` `[1.0000, 1.0000]` | `0.059` `[0.059, 0.059]` | `0.0000` | `0.0000` | `859` | `66.48` | `0.0000` |
| `Arm 1b` (Equal-Storage 3×) | `5000/5000` | `1.0000` `[1.0000, 1.0000]` | `0.059` `[0.059, 0.059]` | `0.0000` | `0.0000` | `2,590` | `66.48` | `0.0000` |
| `Arm 2` (Free-Paraphrase) | `88/5000` | `0.0176` `[0.0112, 0.0240]` | `7.398` `[7.342, 7.453]` | `0.0000` | `0.4753` | `1,801` | `36.38` | `0.0000` |
| **`Arm 3` (IIE Controlled)** | **`5000/5000`** | **`1.0000` `[1.0000, 1.0000]`** | **`0.059` `[0.059, 0.059]`** | **`0.0000`** | **`0.0000`** | **`1,359`** | **`19.23`** | **`0.0000`** |

### 4.4 `R4_noisy_storage_abundant_compute`（儲存雜訊權衡壓力測試：充裕算力 `C = 150`，位元雜訊 `p = 0.003`/節點/代）

| Arm | Held-out `k/N` | Survival Rate (`95% CI`) | Held-out `IIE` UB (`bits`, `95% CI`) | Omitted Edge Rate | Spurious Edge Rate | Proxy: Mean Bytes | Proxy: Mean Decode Steps | Proxy: Over-Budget Rate |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `Arm 1a` (Tier 0 MDL) | `1683/5000` | `0.3366` `[0.2923, 0.3809]` | `4.398` `[4.109, 4.688]` | `0.4303` | `0.0000` | `859` | `66.48` | `0.0000` |
| **`Arm 1b` (Equal-Storage 3× ECC)** | **`5000/5000`** | **`1.0000` `[1.0000, 1.0000]`** | **`0.059` `[0.059, 0.059]`** | **`0.0000`** | **`0.0000`** | **`2,590`** | **`66.48`** | **`0.0000`** |
| `Arm 2` (Free-Paraphrase) | `35/5000` | `0.0070` `[0.0036, 0.0104]` | `6.953` `[6.892, 7.013]` | `0.4645` | `0.2530` | `1,801` | `36.38` | `0.0000` |
| `Arm 3` (IIE Controlled, 1×) | `1633/5000` | `0.3266` `[0.2810, 0.3722]` | `4.464` `[4.166, 4.762]` | `0.4443` | `0.0000` | `1,359` | `51.12` | `0.0000` |

---

## 5. Paired Contrasts & §K.5 Directional Three-Way Adjudication Matrix

| Regime | Paired Contrast | Survival Gain $\Delta_{\text{surv}}$ (`95% CI`) | §K.5 Survival Verdict ($\ge +0.10$) | `IIE` UB Diff $\Delta_{\text{IIE}}$ (`bits`, `95% CI`) | §K.5 `IIE` Verdict ($\le -0.50\text{ b}$) | `Arm 3` Spurious Gate ($\le 0.01$) |
|---|---|---:|---|---:|---|---|
| **`R1` Moderate Bottleneck** | `Arm 3 vs Arm 1a` | `+0.7100` `[+0.6974, +0.7226]` | **`PASS / SUPPORTED`** | `-4.644` `[-4.727, -4.561]` | **`PASS / SUPPORTED`** | `PASS` (`0.0000`) |
| **`R1` Moderate Bottleneck** | `Arm 3 vs Arm 1b` | `+0.7078` `[+0.6952, +0.7204]` | **`PASS / SUPPORTED`** | `-4.630` `[-4.712, -4.547]` | **`PASS / SUPPORTED`** | `PASS` (`0.0000`) |
| **`R1` Moderate Bottleneck** | `Arm 3 vs Arm 2` | `+0.9950` `[+0.9926, +0.9974]` | **`PASS / SUPPORTED`** | `-6.753` `[-6.787, -6.720]` | **`PASS / SUPPORTED`** | `PASS` (`0.0000`) |
| **`R2` Extreme Starvation** | `Arm 3 vs Arm 1a` | `-0.0004` `[-0.0010, +0.0002]` | `NEGATIVE / FALSIFIED` | `+0.003` `[-0.001, +0.006]` | `NEGATIVE / FALSIFIED` | `PASS` (`0.0000`) |
| **`R2` Extreme Starvation** | `Arm 3 vs Arm 1b` | `-0.0002` `[-0.0006, +0.0002]` | `NEGATIVE / FALSIFIED` | `+0.001` `[-0.001, +0.004]` | `NEGATIVE / FALSIFIED` | `PASS` (`0.0000`) |
| **`R2` Extreme Starvation** | `Arm 3 vs Arm 2` | `+0.0000` `[+0.0000, +0.0000]` | `NEGATIVE / FALSIFIED` | `+0.000` `[+0.000, +0.000]` | `NEGATIVE / FALSIFIED` | `PASS` (`0.0000`) |
| **`R3` Abundant Null** | `Arm 3 vs Arm 1a` | `+0.0000` `[+0.0000, +0.0000]` | `NEGATIVE / FALSIFIED` | `+0.000` `[+0.000, +0.000]` | `NEGATIVE / FALSIFIED` | `PASS` (`0.0000`) |
| **`R3` Abundant Null** | `Arm 3 vs Arm 1b` | `+0.0000` `[+0.0000, +0.0000]` | `NEGATIVE / FALSIFIED` | `+0.000` `[+0.000, +0.000]` | `NEGATIVE / FALSIFIED` | `PASS` (`0.0000`) |
| **`R3` Abundant Null** | `Arm 3 vs Arm 2` | `+0.9824` `[+0.9760, +0.9888]` | **`PASS / SUPPORTED`** | `-7.339` `[-7.394, -7.283]` | **`PASS / SUPPORTED`** | `PASS` (`0.0000`) |
| **`R4` Noisy Storage** | `Arm 3 vs Arm 1a` | `-0.0100` `[-0.0737, +0.0537]` | `NEGATIVE / FALSIFIED` | `+0.065` `[-0.351, +0.482]` | `NEGATIVE / FALSIFIED` | `PASS` (`0.0000`) |
| **`R4` Noisy Storage** | `Arm 3 vs Arm 1b` | `-0.6734` `[-0.7190, -0.6278]` | `NEGATIVE / FALSIFIED` | `+4.405` `[+4.107, +4.703]` | `NEGATIVE / FALSIFIED` | `PASS` (`0.0000`) |
| **`R4` Noisy Storage** | `Arm 3 vs Arm 2` | `+0.3196` `[+0.2737, +0.3655]` | **`PASS / SUPPORTED`** | `-2.489` `[-2.798, -2.180]` | **`PASS / SUPPORTED`** | `PASS` (`0.0000`) |

---

## 6. Scientific Conclusions, Physical Trade-Off Boundaries & Next Stage

1. **主要假說成立條件（`R1` 全數 `PASS / SUPPORTED`）**：當跨代傳遞存在有限算力瓶頸低谷（`C = 32, 28`）時，即便給予 `Arm 1b` 近三倍原始儲存空間（`2,590 B`），仍無法克服 Tier 0 指數展開瓶頸（存活率僅 `0.2922`）；未控改寫 `Arm 2` 更在漂移與虛構邊污染下崩潰（存活率 `0.0050`、虛構邊率 `0.2193`）。反之 `Arm 3` 以較少空間（`1,359 B`）並將 Tier 2 驗證成本誠實計入同一算力預算，仍達成 `1.0000` 存活率、`0.059 bits`（貼齊合規解碼器 `D1` 理論下限 $-\log_2(0.96)$）與 `0.0000` 虛構邊率，且平均解碼步數由 `66.48` 降至 `19.23` 步（降幅 `71.1%`）。
2. **誠實失敗邊界與零幻覺原則（`R2`）**：當算力低谷跌破 `Arm 3` 本身之 Tier 1 索引加 Tier 2 驗證最低門檻（`C = 12, 10`）時，四臂皆全面失守（`Arm 3 = 0/5000`），證明受控解壓並非無視物理底線的萬靈丹；但 `Arm 3` 仍守住 `0.0000` 虛構邊率，呈現「寧可拒答遺漏、絕不偽造公理（fail-closed）」之設計性質。
3. **無免費午餐陰性驗證（`R3`）**：算力充裕且無物理雜訊時，`Arm 1a`（`859 B`）、`Arm 1b`、`Arm 3`（`1,359 B`）三者保真度完全一致（`1.0000`、`0.059 bits`），證實 `v2` 已完全清除混淆因子；此時純 Tier 0 MDL 以更低儲存開銷即可達成同等精度，而 `Arm 2` 仍因跨代改寫漂移崩解（`0.0176`，虛構邊率 `0.4753`）。
4. **儲存雜訊 vs. 算力瓶頸之正交權衡（`R4`）**：當主要限制因子為「物理媒體位元翻轉（`p = 0.003`）」而非推論算力時，`Arm 1b` 憑藉 3 副本多數決 ECC 取得 `1.0000` 完勝，單副本 `Arm 3` 僅 `0.3266`（與單副本 `Arm 1a` `0.3366` 統計無異）。這清晰界定出架構工程分工：**`IIE` 三層受控解壓解決的是「有限算力解碼瓶頸」，而非「實體媒體位元腐蝕」**；若現實長期歸檔同時面對兩種約束，應於下層儲存媒體正交疊加多副本 ECC，而非將兩者混為一談。
5. **邁向 Suite B（本機開源 `Gemma` 神經模型實驗）**：本報告完成 `§K.2` 確定性模擬驗證後，暫不更動已封存之 `09_thesis_v2_draft/`（commit `1bd2303`）。待 Human AST 回報本機硬體規格與 LM Studio 現況，再依 `oaif_experimental_resumption_protocol_v2_0.md §5` 四階段交握程序規劃並預鎖 `Suite B`（`Gemma` 本機量化模型 + `Env A` 確定性評分與 S-Layer 閘門解耦架構），並於實驗結果經雙節點（或第三方）覆核後，再統一整合進論文預印本。
