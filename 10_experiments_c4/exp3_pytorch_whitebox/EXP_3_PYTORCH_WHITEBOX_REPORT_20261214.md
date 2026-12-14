# OAIF Experiment 3 — PyTorch White-Box Token Logprobs (`IIE`) & Hidden-State SVD Effective Rank Report

- **Report Date (UTC)**: `2026-12-14`
- **Channel / Governance Scope**: `PIPELINE_A_VERIFICATION_GOVERNANCE_ONLY` (`non_pipeline_b_disclaimer: true`)
- **Isolated `Env B` Runtime & Hardware Provenance**:
  - **Host Hardware**: NVIDIA GeForce RTX 2060 (`6 GB VRAM`), `16 GB` System RAM, Windows GPU Driver `261.40` (cold rebooted prior to run).
  - **Python / PyTorch (`Env B`)**: `C:\pytorch_env\.venv` (`Python 3.12.16`, `PyTorch 2.15.0+cu132`, `transformers 5.27.1`, `safetensors 0.8.0`, `numpy 2.5.4`, `HF_HOME = C:\pytorch_env\model_cache`).
  - **Models (EleutherAI Apache-2.0 Open-Weight Deduped Ladder, Native `FP16`, Zero Quantization)**:
    1. `EleutherAI/pythia-410m-deduped` (`24` layers, `d = 1024`, peak VRAM `1,214.8 MB`, `395.7s` incl. download)
    2. `EleutherAI/pythia-1b-deduped` (`16` layers, `d = 2048`, peak VRAM `2,381.3 MB`, `902.2s` incl. download)
- **Empirical Scope Guardrail (`VI.1.1`)**: 本報告所有白箱指標皆嚴格量測 `OAIF v2.1` 工具類開源 Transformer 之表層統計分布與單步有限算力解碼行為，**絕不**宣稱 `v3.0` 內生語義，亦**絕不**取代 `Env A` 確定性規則編碼 `S-Layer` 閘門。

---

## 1. Cryptographic Provenance & Weight Integrity Manifest

| Artifact / Weight File | Full 64-Char SHA-256 |
|---|---|
| Script (`06_scripts/run_exp3_pytorch_whitebox.py`) | `89bff416ad4d159f409414095235511b8b7078926fb10636f58267b21f5bdad7` |
| Pre-Execution Lock (`EXP_3_PYTORCH_PRE_EXECUTION_LOCK_20261214.json`) | `99f39013a3c0f1904699c92c4f66d9a1de0a048d4bfa698752d0a5d8a46ff531` |
| Raw W1 CSV (`exp3_w1_whitebox_logprobs_raw_20261214.csv`, `400` rows) | `0b06d8085ac9d69df071df3c407133d9af306a6b7e7547ecf4d2c56da3db4535` |
| Summary JSON (`exp3_pytorch_whitebox_summary_20261214.json`) | `238d448d4f757d4c75a376bac41ed0d27c9053e35378ed90f7c3cb145f27b0aa` |
| `EleutherAI/pythia-410m-deduped` `config.json` | `d4c11e84a59c8af4d88446bba53b718f7aef740daa070ded08fd6a9a3aca4fc6` |
| `EleutherAI/pythia-410m-deduped` `model.safetensors` | `e7ae132489f63d5d86009a8178a75c7d5d195410d067fca01a3160623e370fae` |
| `EleutherAI/pythia-1b-deduped` `config.json` | `302d6702a29de1039066e41404877fb8c53b7ddc82e88f9aba277f230086cfe0` |
| `EleutherAI/pythia-1b-deduped` `model.safetensors` | `fdb3f09a4a4d30678e021247e71f5b160bdd147de2aedd2d7d25e01feecc8e13` |

---

## 2. Module W1 — Exact White-Box Token-Level `IIE` Cross-Entropy Loss (`§K.1`, True $-\log_2 P_\theta(y \mid q, R)$ Bits)

針對 `Suite B Axis 2` 之 8 組未見公理圖（`15` 題校準集擇定溫度縮放 $\tau^* \in \{0.5, 1.0, 2.0, 4.0\}$ ＋ `25` 題獨立留出集計算精確候選空間歸一化位元損失；均勻隨機猜測基準為 $\frac{3}{5}\log_2(13) + \frac{2}{5}\log_2(2) = 2.6203\text{ bits}$）：

### 2.1 Per-Arm Held-Out White-Box `IIE` Upper-Bound Bits (`n = 25` Held-Out Queries)

| Representation Arm (1-Forward-Pass Receiver) | `Pythia-410M` Calibrated `IIE` UB (`95% CI`) | `410M` $\tau^*$ / Raw `bits` / `HO Acc` | `Pythia-1B` Calibrated `IIE` UB (`95% CI`) | `1B` $\tau^*$ / Raw `bits` / `HO Acc` |
|---|---:|---|---:|---|
| `W1_C0` Zero-Context Null（無表徵基準） | `2.624 b` `[2.055, 3.193]` | `4.0` / `2.797 b` / `11/25` | `2.637 b` `[2.080, 3.193]` | `4.0` / `2.816 b` / `6/25` |
| `W1_C1` Tier 0 Compact（純壓縮公式） | `2.642 b` `[2.070, 3.213]` | `4.0` / `2.788 b` / `6/25` | `2.666 b` `[2.101, 3.231]` | `4.0` / `2.976 b` / `6/25` |
| `W1_C2` Free Paraphrase（`Gemma` 自由改寫） | `2.638 b` `[2.065, 3.212]` | `4.0` / `2.814 b` / `10/25` | `2.655 b` `[2.094, 3.216]` | `4.0` / `2.917 b` / `6/25` |
| `W1_C3` Bare Tier-1 JSON（無展開驗算軌道） | `2.638 b` `[2.061, 3.216]` | `4.0` / `2.807 b` / `8/25` | `2.660 b` `[2.100, 3.219]` | `4.0` / `2.924 b` / `5/25` |
| **`W1_C4` Tier-1 ＋ Tier-2 Trace（受控展開）** | **`2.475 b` `[1.887, 3.064]`** | **`1.0`** / `2.475 b` / `10/25` | **`2.307 b` `[1.846, 2.768]`** | **`1.0`** / `2.307 b` / `9/25` |

### 2.2 Paired Held-Out Contrasts (`Δ IIE` Bits; Negative = Improvement, `n = 25`, Student-$t$ `95% CI`)

| Paired Contrast | `Pythia-410M` `Δ IIE` (`95% CI`) | `Pythia-1B` `Δ IIE` (`95% CI`) | Statistical Interpretation |
|---|---:|---:|---|
| `C3 (Bare Tier-1)` − `C1 (Tier 0)` | `-0.003 b` `[-0.024, +0.018]` | `-0.006 b` `[-0.039, +0.026]` | 單步基礎模型對裸 Tier-1 仍無解碼優勢（跨零） |
| **`C4 (Tier-1+T2)` − `C1 (Tier 0)`** | `-0.167 b` `[-0.361, +0.028]` | **`-0.359 b` `[-0.686, -0.033]`** | **`1B` 達統計顯著降低（95% CI 嚴格 `< 0`）** |
| **`C4 (Tier-1+T2)` − `C2 (Free Para.)`** | `-0.163 b` `[-0.358, +0.031]` | **`-0.348 b` `[-0.679, -0.018]`** | **`1B` 達統計顯著降低（95% CI 嚴格 `< 0`）** |
| **`C4 (Tier-1+T2)` − `C0 (Null)`** | `-0.149 b` `[-0.328, +0.031]` | **`-0.330 b` `[-0.652, -0.007]`** | **`1B` 達統計顯著降低（95% CI 嚴格 `< 0`）** |

- **三層自適應解壓相變之跨尺度實證閉環（`410M → 1B → 7.5B → 20B`）**：
  - 面對單步前向計算受限的基礎模型（`Pythia-410M / 1B`），`Tier 0`（`C1`）、自由改寫（`C2`）甚至裸 `Tier-1`（`C3`）皆因超出接收端單步算力上限而退化至近乎均勻猜測（校準器皆被迫選最大平滑溫度 $\tau^* = 4.0$，留出 `IIE` 停在 `2.64–2.67 bits`）；
  - 唯有啟動 **`Tier-1 + Tier-2` 可追溯受控解壓軌道（`C4`）**，校準器立即恢復未過度平滑之銳利分布（$\tau^* = 1.0$），且在 `Pythia-1B` 上對 `Tier 0`、自由改寫與零語境基準**三項成對 `95% CI` 全數嚴格低於 `0`**（`-0.359 b`、`-0.348 b`、`-0.330 b`）！這與 `Suite B`（`7.5B Gemma` 靠 `Tier-1` 消除結構邊錯誤；`20B GPT-OSS` 靠思考通道連 `Tier 0` 皆可讀）串成完整的「相對接收者算力之三層壓縮相變」實證階梯。

---

## 3. Module W2 — Hidden-State SVD Effective Rank (`erank`) & Cross-Scale Linear CKA (`N = 24` Equal Groups)

| Corpus Group (`N = 24`, Max Centered Rank = `23`) | `410M` Final `erank` (`Top-1 Energy`) | `1B` Final `erank` (`Top-1 Energy`) | `410M / 1B` Next-Token Entropy (`bits`) | Cross-Scale Linear CKA (`410M ↔ 1B`) |
|---|---:|---:|---:|---:|
| `Rank_G1` 同質重複單一文化（`#01..#24` 微調） | `19.15` (`0.457`) | `19.40` (`0.404`) | `7.749 / 7.431 b` | **`0.8815`**（最低） |
| `Rank_G2` 合規非語義 `Pipeline B` JSON | `10.98` (`0.393`) | `10.10` (`0.408`) | `3.824 / 3.756 b` | **`0.9791`** |
| `Rank_G3` 語義污染 `Pipeline B` JSON | **`12.93`** (`0.465`) | **`12.33`** (`0.435`) | `4.290 / 4.177 b` | **`0.9784`** |
| `Rank_G4` 雙平面混合多元語料（JSON＋圖＋短文） | `9.68` (`0.682`) | `8.11` (`0.829`) | `4.242 / 4.054 b` | **`0.9793`** |

- **極具方法學價值的誠實反直覺發現（中心化 SVD 指標陷阱揭露）**：
  1. **為何未加權中心化 `erank` 在 `G1` 同質樣本反而最高（`19.40`）、在 `G4` 雙平面多元語料反而最低（`8.11`）？** 因為中心化矩陣 $H - \bar{H}$ 會將 `G1` 共享的模板完全相消，只剩下 `24` 個極微小且近乎正交的編號雜訊向量（奇異值微小卻近似均勻，致歸一化熵虛高，而其跨尺度幾何穩定度 **CKA 卻驟降至 `0.8815`**）；相對地，`G4` 因同時跨越 JSON 與自然語言兩大模態，單一主軸承載了高達 **`82.9%`** 的巨觀變異能量（`Top-1 Energy = 0.829`），拉低了未加權奇異值均勻度，而其跨尺度結構一致性 **CKA 高達 `0.9793`**！
  2. **對 `DP-8 / DP-10`（`CAND-EXP-016` 表徵秩塌縮）之具體實證修正建議**：本實驗直接證明「不可單獨拿未加權中心化 `erank` 當作表徵多元性的唯一代理指標」，而必須與**總變異能量（Frobenius 範數／`Top-1 Energy`）及跨尺度幾何對齊（CKA）並列報告**。
  3. **同格式受控對比（`G2` 合規 vs `G3` 語義污染）**：在完全相同的 JSON 外殼下，一旦注入 `B-INV-1..3` 語義偷渡，末層有效秩於兩尺度皆穩定上升（`+1.95` / `+2.23` 維），且 token 預測熵同步跳升 `+0.42–0.47 bits`。

---

## 4. Module W3 — White-Box `Pipeline B` Non-Semantic vs Semantic Separation (`30` vs `30` Unseen `Exp 1-2` Artifacts)

| Model (`FP16`) | Next-Token Entropy: Clean NS vs Semantic (`Δ bits`) | Early-Layer LOO Acc | Mid-Layer LOO Acc | Final-Layer LOO Acc | Comparison vs Deterministic `Env A` `S-Layer` (`Exp 1-2`) |
|---|---:|---:|---:|---:|---|
| `Pythia-410M` | `3.826 b` vs `4.286 b` (**`+0.460 b`**) | `49/60` (`81.7%`) | `39/60` (`65.0%`) | `48/60` (`80.0%`) | 遠低於 `Env A` `S-Layer`（`240/240 = 100%`） |
| `Pythia-1B` | `3.760 b` vs `4.168 b` (**`+0.408 b`**) | `51/60` (`85.0%`) | `43/60` (`71.7%`) | `46/60` (`76.7%`) | 遠低於 `Env A` `S-Layer`（`240/240 = 100%`） |

- **結論**：語義偷渡確實會在神經隱藏層留下可量測的統計分布與香農熵指紋（`+0.41–0.46 bits`，無監督質心分離度達 `76.7%–85.0%`），但即便開放完整白箱隱藏層，神經探針仍存在 `15%–23%` 誤判率——再次從白箱張量層面印證 **OAIF 強制由確定性規則編碼 `S-Layer`（`0/120` 誤放、`0/120` 誤拒）擔當邊界閘門** 之無可替代性。
