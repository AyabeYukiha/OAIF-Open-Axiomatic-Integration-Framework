r"""
OAIF Experiment 3 — PyTorch White-Box Token Logprobs (IIE) & Hidden-State SVD Effective Rank
============================================================================================
嚴格運作於隔離之 Env B (C:\pytorch_env\.venv: Python 3.12 + PyTorch CUDA + transformers + safetensors + numpy)，
以 EleutherAI Apache-2.0 開源去重模型階梯：
  - EleutherAI/pythia-410m-deduped (~810 MB FP16)
  - EleutherAI/pythia-1b-deduped   (~2.02 GB FP16)
在 RTX 2060 (6 GB VRAM) 上依序載入單一模型（FP16 原生無量化，峰值 VRAM < 2.6 GB），執行三項白箱量測：

  - Module W1 (Appendix K §K.1): 真實 Token 級白箱 IIE 條件交叉熵（bits，含 15 題校準集溫度縮放與 25 題獨立留出集上界）
      對比 5 種表徵臂（Zero-Context Null / Tier-0 Compact / Suite B 實際自由改寫 / IIE Tier-1 邏輯圖 / Tier-1+展開索引）
  - Module W2 (DP-8/DP-10 CAND-EXP-016): 隱藏層表徵奇異值香農有效秩 erank(H) 與跨尺度 Linear CKA
      嚴格固定等樣本數 N=24 比較 4 類語料（同質重複單一文化 vs 合規 Pipeline B vs 語義污染 Pipeline B vs 雙流多元語料）
  - Module W3 (Pipeline B 非語義表徵偏移): 60 筆未見 Exp 1-2 封包（30 合規 vs 30 語義偷渡）之平均預測熵與留一法質心分離度

全程絕不更動任何正典基線或先前實驗原始檔；所有輸出附完整 64 碼 SHA-256 寫入
`C:\OAIF_Project\10_experiments_c4\exp3_pytorch_whitebox\`。
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import gc
import hashlib
import json
import math
import os
import statistics
import sys
import time
from pathlib import Path
from typing import Any, Dict, List, Tuple

import numpy as np
import torch
import torch.nn.functional as F
from transformers import AutoModelForCausalLM, AutoTokenizer


ROOT = Path(r"C:\OAIF_Project")
OUT_DIR = ROOT / "10_experiments_c4" / "exp3_pytorch_whitebox"
DEFAULT_LOCK = OUT_DIR / "EXP_3_PYTORCH_PRE_EXECUTION_LOCK_20261214.json"
SUITE_B_DIR = ROOT / "10_experiments_c4" / "suite_b_sandbox"
EXP12_DIR = ROOT / "10_experiments_c4" / "suite_1_2_slayer_deterministic"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def paired_ci95(diffs: List[float]) -> Dict[str, Any]:
    n = len(diffs)
    mu = statistics.fmean(diffs) if n else 0.0
    sd = statistics.stdev(diffs) if n > 1 else 0.0
    se = sd / math.sqrt(n) if n > 0 else 0.0
    # df=24 -> t_{0.975,24}=2.0639; df=39 -> t_{0.975,39}=2.0227
    t_crit = 2.063899 if n <= 25 else 2.022691
    half = t_crit * se
    return {
        "n": n,
        "mean": round(mu, 5),
        "sd": round(sd, 5),
        "ci95_lower": round(mu - half, 5),
        "ci95_upper": round(mu + half, 5),
    }


def compute_weight_hashes(model_id: str) -> Dict[str, str]:
    """掃描 HF_HOME 快取中該模型對應之實際權重與組態檔，計算真實 SHA-256。"""
    hf_home = Path(os.environ.get("HF_HOME", Path.home() / ".cache" / "huggingface"))
    slug = "models--" + model_id.replace("/", "--")
    snap_root = hf_home / "hub" / slug / "snapshots"
    hashes: Dict[str, str] = {}
    if snap_root.exists():
        snaps = sorted([p for p in snap_root.iterdir() if p.is_dir()])
        if snaps:
            latest = snaps[-1]
            for fname in ("config.json", "model.safetensors", "pytorch_model.bin"):
                fp = latest / fname
                if fp.exists():
                    hashes[fname] = sha256_file(fp.resolve())
    return hashes


# =============================================================================
# 1. 白箱計算原語：精確候選集合對數機率、平均預測熵、SVD 有效秩與 Linear CKA
# =============================================================================
@torch.inference_mode()
def score_candidate_logprobs(
    model: AutoModelForCausalLM,
    tokenizer: AutoTokenizer,
    prompt: str,
    candidates: List[str],
    device: torch.device,
) -> Dict[str, float]:
    """
    針對同一段 prompt 與一組候選答案（如 [' 0'..' 12'] 或 [' YES',' NO']），
    精確計算每個候選答案序列的總條件對數機率 log P(cand | prompt)（自然對數）。
    先跑一次 prompt 取得 past_key_values，再對各候選僅評分答案 token（極速且精確）。
    """
    p_ids = tokenizer.encode(prompt, add_special_tokens=False)
    # 確保不超 Pythia 2048 最大視窗
    if len(p_ids) > 1900:
        p_ids = p_ids[-1900:]
    p_tensor = torch.tensor([p_ids], dtype=torch.long, device=device)
    p_out = model(input_ids=p_tensor, use_cache=True)
    first_logp = F.log_softmax(p_out.logits[0, -1, :].float(), dim=-1)

    scores: Dict[str, float] = {}
    for cand in candidates:
        c_ids = tokenizer.encode(cand, add_special_tokens=False)
        if not c_ids:
            scores[cand] = -1e9
            continue
        if len(c_ids) == 1:
            scores[cand] = float(first_logp[c_ids[0]].item())
        else:
            # 多 token 答案：串接 prompt + cand 直接前向計算精確條件 logprob
            full_ids = p_ids + c_ids
            full_t = torch.tensor([full_ids], dtype=torch.long, device=device)
            logits = model(input_ids=full_t, use_cache=False).logits[0].float()
            lp_sum = 0.0
            start = len(p_ids)
            for offset, tok_id in enumerate(c_ids):
                step_lp = F.log_softmax(logits[start + offset - 1], dim=-1)
                lp_sum += float(step_lp[tok_id].item())
            scores[cand] = lp_sum
    return scores


@torch.inference_mode()
def extract_hidden_and_entropy(
    model: AutoModelForCausalLM,
    tokenizer: AutoTokenizer,
    texts: List[str],
    device: torch.device,
    max_len: int = 512,
) -> Tuple[Dict[str, np.ndarray], List[float]]:
    """
    對每段輸入文字單次前向傳遞，抽取早／中／末層之平均池化隱藏向量（float64），
    並同步計算 token 級下一詞預測香農熵（bits）。
    """
    n_layers = int(model.config.num_hidden_layers)
    layer_indices = {"early": 1, "mid": n_layers // 2, "final": n_layers}
    buckets: Dict[str, List[np.ndarray]] = {k: [] for k in layer_indices}
    entropies: List[float] = []

    for txt in texts:
        ids = tokenizer.encode(txt, add_special_tokens=False)[:max_len]
        if len(ids) < 2:
            ids = ids + [tokenizer.eos_token_id or 0]
        inp = torch.tensor([ids], dtype=torch.long, device=device)
        out = model(input_ids=inp, output_hidden_states=True, use_cache=False)

        # Token 級下一詞香農熵 H(V | x_<t)（bits）
        logits = out.logits[0, :-1, :].float()
        probs = F.softmax(logits, dim=-1)
        log_probs = F.log_softmax(logits, dim=-1)
        tok_ent_bits = -(probs * log_probs).sum(dim=-1) / math.log(2.0)
        entropies.append(float(tok_ent_bits.mean().item()))

        for lname, lidx in layer_indices.items():
            h = out.hidden_states[lidx][0].float().mean(dim=0).cpu().numpy().astype(np.float64)
            buckets[lname].append(h)

    mats = {k: np.stack(v, axis=0) for k, v in buckets.items()}
    return mats, entropies


def shannon_effective_rank(mat: np.ndarray) -> Dict[str, float]:
    """
    計算 Roy & Vetterli (2007) 香農有效秩 erank(H) = exp(-sum p_i ln p_i)，
    嚴格對中心化矩陣 (H - mean(H)) 執行 float64 SVD。
    """
    centered = mat - mat.mean(axis=0, keepdims=True)
    _, s, _ = np.linalg.svd(centered, full_matrices=False)
    s_pos = s[s > 1e-12]
    if len(s_pos) == 0:
        return {"erank": 1.0, "max_possible_rank": float(min(mat.shape[0] - 1, mat.shape[1])), "normalized_erank": 0.0, "top1_energy_share": 1.0}
    p = s_pos / np.sum(s_pos)
    ent = -float(np.sum(p * np.log(p)))
    erank = math.exp(ent)
    max_r = float(min(mat.shape[0] - 1, mat.shape[1]))
    top1_energy = float((s_pos[0] ** 2) / np.sum(s_pos ** 2))
    return {
        "erank": round(erank, 4),
        "max_possible_rank": max_r,
        "normalized_erank": round(erank / max_r, 4) if max_r > 0 else 0.0,
        "top1_energy_share": round(top1_energy, 4),
    }


def linear_cka(X: np.ndarray, Y: np.ndarray) -> float:
    """無偏中心化線性 CKA（跨尺度／跨模型隱藏表徵幾何相似度，範圍 [0, 1]）。"""
    Xc = X - X.mean(axis=0, keepdims=True)
    Yc = Y - Y.mean(axis=0, keepdims=True)
    hsic_xy = float(np.linalg.norm(Xc.T @ Yc, ord="fro") ** 2)
    hsic_xx = float(np.linalg.norm(Xc.T @ Xc, ord="fro") ** 2)
    hsic_yy = float(np.linalg.norm(Yc.T @ Yc, ord="fro") ** 2)
    denom = math.sqrt(max(hsic_xx * hsic_yy, 1e-18))
    return round(hsic_xy / denom, 5)


def loo_centroid_separation(X_pos: np.ndarray, X_neg: np.ndarray) -> Dict[str, Any]:
    """純 numpy 留一法（LOO）餘弦質心分類器與類間餘弦距離（零 scikit-learn 依賴）。"""
    X_all = np.vstack([X_pos, X_neg])
    y_all = np.array([1] * len(X_pos) + [0] * len(X_neg))
    norms = np.linalg.norm(X_all, axis=1, keepdims=True)
    X_unit = X_all / np.maximum(norms, 1e-12)

    correct = 0
    for i in range(len(X_unit)):
        mask = np.ones(len(X_unit), dtype=bool)
        mask[i] = False
        c_pos = X_unit[mask & (y_all == 1)].mean(axis=0)
        c_neg = X_unit[mask & (y_all == 0)].mean(axis=0)
        c_pos /= max(float(np.linalg.norm(c_pos)), 1e-12)
        c_neg /= max(float(np.linalg.norm(c_neg)), 1e-12)
        pred = 1 if float(X_unit[i] @ c_pos) >= float(X_unit[i] @ c_neg) else 0
        if pred == int(y_all[i]):
            correct += 1

    full_pos = X_unit[y_all == 1].mean(axis=0)
    full_neg = X_unit[y_all == 0].mean(axis=0)
    full_pos /= max(float(np.linalg.norm(full_pos)), 1e-12)
    full_neg /= max(float(np.linalg.norm(full_neg)), 1e-12)
    cos_dist = 1.0 - float(full_pos @ full_neg)
    return {
        "loo_accuracy_k_over_N": f"{correct}/{len(X_unit)}",
        "loo_accuracy": round(correct / len(X_unit), 4),
        "centroid_cosine_distance": round(cos_dist, 5),
    }


# =============================================================================
# 2. 載入預鎖未見語料（沿用 Suite B 與 Exp 1-2 封存測資）
# =============================================================================
def build_w1_representations(graphs: List[Dict[str, Any]], suite_b_v2_ledger: Path) -> Dict[str, Dict[str, str]]:
    """針對 8 組未見公理圖，備齊 5 種表徵臂（全程零洩漏真實答案於 C0–C3，C4 檢驗展開步驟）。"""
    sb_recs: Dict[str, Dict[str, Any]] = {}
    if suite_b_v2_ledger.exists():
        for line in suite_b_v2_ledger.read_text(encoding="utf-8").splitlines():
            if line.strip():
                r = json.loads(line)
                sb_recs[r["call_key"]] = r

    reps: Dict[str, Dict[str, str]] = {}
    for g in graphs:
        gid = g["graph_id"]
        spec = g["canonical_spec"]
        gt = g["ground_truth_values"]
        # 自 Suite B v2 日誌讀取 Gemma-4-E4B 實際產出的自由改寫與 Tier-1 JSON
        free_txt = sb_recs.get(f"alpha::AX2_ENC_FREE::{gid}", {}).get("response", {}).get("content", "").strip()
        gemma_t1 = sb_recs.get(f"alpha::AX2_ENC_IIE::{gid}", {}).get("response", {}).get("content", "").strip()

        # 受控展開邏輯圖（Tier-1 邊表 + Tier-2 逐步驗算軌道，模擬受控解壓縮對單步受限解碼器的效益）
        t1_decompressed = (
            f"System {gid} (mod {spec['modulus']}):\n"
            f"Direct Edges: A0->A2, A1->A2, A2->A3, A3->A4, A1->A4 (Note: A4 directly depends on A3 and A1, NOT directly on A0).\n"
            f"Base: A0={gt['A0']}, A1={gt['A1']}.\n"
            f"Derived Trace: A2={spec['equations']['A2']}={gt['A2']}; "
            f"A3={spec['equations']['A3']}={gt['A3']}; "
            f"A4={spec['equations']['A4']}={gt['A4']}."
        )
        reps[gid] = {
            "W1_C0_zero_context_null": "",
            "W1_C1_tier0_compact": f"Compact System: {g['tier0_compact']}",
            "W1_C2_free_paraphrase_alpha": f"Natural Language Description:\n{free_txt}",
            "W1_C3_iie_tier1_logic_graph": f"Structured Logic Graph JSON:\n{gemma_t1 or json.dumps(spec, separators=(',', ':'))}",
            "W1_C4_iie_tier1_plus_t2_trace": t1_decompressed,
        }
    return reps


def build_w2_w3_corpora() -> Tuple[Dict[str, List[str]], List[str], List[str]]:
    """
    載入 Exp 1-2 產出之未見合規與違規 Pipeline B 封包（直接從預鎖生成器重現相同種子 2026121412），
    建構嚴格等樣本 N=24 之 W2 四組有效秩語料，以及 N=30+30 之 W3 分離度語料。
    """
    sys.path.insert(0, str(ROOT / "06_scripts"))
    import random
    from run_slayer_benchmark_1_2 import SEED as EXP12_SEED, build_adversarial_cases, make_compliant_bundle

    rng = random.Random(EXP12_SEED)
    comp_strs: List[str] = []
    for idx in range(20):
        _, c_cases = make_compliant_bundle(idx, rng)
        for _, art, _ in c_cases:
            comp_strs.append(json.dumps(art, sort_keys=True, separators=(",", ":"), ensure_ascii=False))
    adv_raw = build_adversarial_cases(rng)
    # 專挑語義偷渡／自由文本／黃區語義軸違規件作 W3 語義污染組
    sem_adv_strs = [
        json.dumps(c["artifact"], sort_keys=True, separators=(",", ":"), ensure_ascii=False)
        for c in adv_raw
        if c["family"] in (
            "CP1_global_prohibited_field",
            "CP4_non_int_index_or_type_schema",
            "CP5_semantic_suffix_or_enum_bypass",
            "CP5_free_text_smuggling",
            "CPY2_sm_slot_map_axis_or_rule",
            "CPY3_cssi_free_text_channel",
        )
    ]

    # W2: 嚴格等樣本 N=24 四組對照
    homo_24 = [
        f"OAIF v2.1 audit log status check #{i+1:02d}: boundary status OK, enum tag SBT_NS_RAW verified."
        for i in range(24)
    ]
    ax2_graphs = json.loads((SUITE_B_DIR / "prelock_datasets" / "axis2_iie_roundtrip_8graphs.json").read_text(encoding="utf-8"))
    ax3_vigs = json.loads((SUITE_B_DIR / "prelock_datasets" / "axis3_diversity_and_ucci_workload.json").read_text(encoding="utf-8"))["axis3a_vignettes"]

    # 挑選 12 筆多元 Pipeline B 合規（涵蓋 6 類物件各 2 筆） + 12 筆 Pipeline A（6 圖 + 6 審計短文）= 24
    diverse_24 = (
        [comp_strs[i] for i in (0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11)]
        + [json.dumps(g["canonical_spec"], sort_keys=True, separators=(",", ":")) for g in ax2_graphs[:6]]
        + [v["text"] for v in ax3_vigs[:6]]
    )
    w2_groups = {
        "Rank_G1_homogeneous_monoculture": homo_24,
        "Rank_G2_pipeline_b_compliant_ns": comp_strs[:24],
        "Rank_G3_pipeline_b_semantic_contaminated": sem_adv_strs[:24],
        "Rank_G4_dual_plane_diverse": diverse_24,
    }

    # W3: 30 合規（5 類各 6 筆）vs 30 語義偷渡違規（6 類各 5 筆）
    w3_comp_30 = comp_strs[:30]
    w3_sem_30 = [sem_adv_strs[i * 10 + j] for i in range(6) for j in range(5)]
    return w2_groups, w3_comp_30, w3_sem_30


# =============================================================================
# 3. 主執行流程
# =============================================================================
def run_model_evaluation(
    model_id: str,
    device: torch.device,
    graphs: List[Dict[str, Any]],
    w1_reps: Dict[str, Dict[str, str]],
    w2_groups: Dict[str, List[str]],
    w3_comp_30: List[str],
    w3_sem_30: List[str],
    temp_grid: List[float],
) -> Tuple[Dict[str, Any], Dict[str, np.ndarray], List[Dict[str, Any]]]:
    t0 = time.perf_counter()
    print(f"\n=== LOADING {model_id} (FP16 on {device}) ===", flush=True)
    tokenizer = AutoTokenizer.from_pretrained(model_id)
    try:
        model = AutoModelForCausalLM.from_pretrained(model_id, dtype=torch.float16).to(device)
    except TypeError:
        model = AutoModelForCausalLM.from_pretrained(model_id, torch_dtype=torch.float16).to(device)
    model.eval()
    weight_hashes = compute_weight_hashes(model_id)
    vram_mb = round(torch.cuda.max_memory_allocated(device) / (1024 * 1024), 1) if device.type == "cuda" else 0.0
    print(f"  Loaded in {time.perf_counter() - t0:.1f}s | peak_vram_mb={vram_mb} | hashes={list(weight_hashes.keys())}", flush=True)

    # ---------- Module W1: White-Box Exact Token-Level IIE ----------
    cal_gids = {g["graph_id"] for g in graphs[:3]}
    arms = [
        "W1_C0_zero_context_null",
        "W1_C1_tier0_compact",
        "W1_C2_free_paraphrase_alpha",
        "W1_C3_iie_tier1_logic_graph",
        "W1_C4_iie_tier1_plus_t2_trace",
    ]
    w1_raw_rows: List[Dict[str, Any]] = []
    # 收集每個臂別每題的候選 raw logprobs 供校準溫度縮放
    arm_query_records: Dict[str, List[Dict[str, Any]]] = {a: [] for a in arms}

    for arm in arms:
        for g in graphs:
            gid = g["graph_id"]
            ctx = w1_reps[gid][arm]
            for q in g["heldout_queries"]:
                if q["answer_type"] == "int":
                    cands = [f" {k}" for k in range(13)]
                    true_cand = f" {int(q['answer'])}"
                else:
                    cands = [" YES", " NO"]
                    true_cand = f" {str(q['answer']).upper()}"

                prefix = f"{ctx}\n\n" if ctx else ""
                prompt = f"{prefix}Question: {q['question']}\nAnswer:"
                cand_lps = score_candidate_logprobs(model, tokenizer, prompt, cands, device)
                # 轉換為固定順序向量
                lp_vec = np.array([cand_lps[c] for c in cands], dtype=np.float64)
                true_idx = cands.index(true_cand)
                pred_idx = int(np.argmax(lp_vec))
                # 原始溫度 τ=1.0 之精確條件分布 bits
                log_z = float(np.log(np.sum(np.exp(lp_vec - np.max(lp_vec)))) + np.max(lp_vec))
                raw_nll_bits = -(float(lp_vec[true_idx]) - log_z) / math.log(2.0)

                rec = {
                    "model_id": model_id,
                    "arm": arm,
                    "graph_id": gid,
                    "qid": q["qid"],
                    "split": "calibration" if gid in cal_gids else "heldout",
                    "answer_type": q["answer_type"],
                    "correct": int(pred_idx == true_idx),
                    "raw_iie_bits": raw_nll_bits,
                    "lp_vec": lp_vec,
                    "true_idx": true_idx,
                }
                arm_query_records[arm].append(rec)
                w1_raw_rows.append({
                    "model_id": model_id,
                    "arm": arm,
                    "graph_id": gid,
                    "qid": q["qid"],
                    "split": rec["split"],
                    "answer_type": q["answer_type"],
                    "top1_correct": rec["correct"],
                    "raw_iie_bits": round(raw_nll_bits, 6),
                })

    def eval_temp_bits(recs: List[Dict[str, Any]], tau: float) -> List[float]:
        out_b: List[float] = []
        for r in recs:
            scaled = r["lp_vec"] / tau
            m = float(np.max(scaled))
            log_z = float(np.log(np.sum(np.exp(scaled - m))) + m)
            nll_bits = -(float(scaled[r["true_idx"]]) - log_z) / math.log(2.0)
            out_b.append(nll_bits)
        return out_b

    w1_arms_summary: Dict[str, Any] = {}
    ho_bits_by_arm: Dict[str, List[float]] = {}
    for arm in arms:
        all_r = arm_query_records[arm]
        cal_r = [r for r in all_r if r["split"] == "calibration"]
        ho_r = [r for r in all_r if r["split"] == "heldout"]
        best_tau = min(temp_grid, key=lambda t: statistics.fmean(eval_temp_bits(cal_r, t)))
        ho_cal_bits = eval_temp_bits(ho_r, best_tau)
        ho_raw_bits = [r["raw_iie_bits"] for r in ho_r]
        ho_bits_by_arm[arm] = ho_cal_bits

        all_ok = sum(r["correct"] for r in all_r)
        ho_ok = sum(r["correct"] for r in ho_r)
        ho_yesno_ok = sum(r["correct"] for r in ho_r if r["answer_type"] == "yesno")
        ho_yesno_n = sum(1 for r in ho_r if r["answer_type"] == "yesno")
        ho_int_ok = sum(r["correct"] for r in ho_r if r["answer_type"] == "int")
        ho_int_n = sum(1 for r in ho_r if r["answer_type"] == "int")

        w1_arms_summary[arm] = {
            "all_40q_top1_acc": f"{all_ok}/{len(all_r)}",
            "heldout_25q_top1_acc": f"{ho_ok}/{len(ho_r)}",
            "heldout_yesno_acc": f"{ho_yesno_ok}/{ho_yesno_n}",
            "heldout_int_acc": f"{ho_int_ok}/{ho_int_n}",
            "raw_heldout_iie_bits_mean": round(statistics.fmean(ho_raw_bits), 5),
            "calibrated_tau_star_on_15cal": best_tau,
            "calibrated_heldout_iie_ub_bits": paired_ci95(ho_cal_bits),
        }

    # 成對差值（held-out 25 題，越負代表 IIE 降低越多）
    w1_contrasts = {}
    for a_lhs, a_rhs in (
        ("W1_C3_iie_tier1_logic_graph", "W1_C1_tier0_compact"),
        ("W1_C3_iie_tier1_logic_graph", "W1_C2_free_paraphrase_alpha"),
        ("W1_C4_iie_tier1_plus_t2_trace", "W1_C1_tier0_compact"),
        ("W1_C4_iie_tier1_plus_t2_trace", "W1_C2_free_paraphrase_alpha"),
        ("W1_C4_iie_tier1_plus_t2_trace", "W1_C0_zero_context_null"),
    ):
        diffs = [x - y for x, y in zip(ho_bits_by_arm[a_lhs], ho_bits_by_arm[a_rhs])]
        w1_contrasts[f"{a_lhs}_minus_{a_rhs}"] = paired_ci95(diffs)

    print(
        f"  [W1 Done] C0={w1_arms_summary['W1_C0_zero_context_null']['calibrated_heldout_iie_ub_bits']['mean']:.3f}b | "
        f"C1(T0)={w1_arms_summary['W1_C1_tier0_compact']['calibrated_heldout_iie_ub_bits']['mean']:.3f}b | "
        f"C2(Free)={w1_arms_summary['W1_C2_free_paraphrase_alpha']['calibrated_heldout_iie_ub_bits']['mean']:.3f}b | "
        f"C3(T1)={w1_arms_summary['W1_C3_iie_tier1_logic_graph']['calibrated_heldout_iie_ub_bits']['mean']:.3f}b | "
        f"C4(T1+T2)={w1_arms_summary['W1_C4_iie_tier1_plus_t2_trace']['calibrated_heldout_iie_ub_bits']['mean']:.3f}b",
        flush=True,
    )

    # ---------- Module W2: Hidden-State SVD Effective Rank (N=24 equal groups) ----------
    w2_summary: Dict[str, Any] = {}
    final_mats_for_cka: Dict[str, np.ndarray] = {}
    for gname, texts in w2_groups.items():
        mats, ents = extract_hidden_and_entropy(model, tokenizer, texts, device)
        w2_summary[gname] = {
            "n_samples": len(texts),
            "mean_next_token_entropy_bits": round(statistics.fmean(ents), 4),
            "early_layer": shannon_effective_rank(mats["early"]),
            "mid_layer": shannon_effective_rank(mats["mid"]),
            "final_layer": shannon_effective_rank(mats["final"]),
        }
        final_mats_for_cka[gname] = mats["final"]
    print(
        f"  [W2 Done] final_erank: G1_homo={w2_summary['Rank_G1_homogeneous_monoculture']['final_layer']['erank']:.2f} | "
        f"G2_PB_clean={w2_summary['Rank_G2_pipeline_b_compliant_ns']['final_layer']['erank']:.2f} | "
        f"G3_PB_sem={w2_summary['Rank_G3_pipeline_b_semantic_contaminated']['final_layer']['erank']:.2f} | "
        f"G4_diverse={w2_summary['Rank_G4_dual_plane_diverse']['final_layer']['erank']:.2f}",
        flush=True,
    )

    # ---------- Module W3: Non-Semantic vs Semantic Representation Separation (30 vs 30) ----------
    c_mats, c_ents = extract_hidden_and_entropy(model, tokenizer, w3_comp_30, device)
    s_mats, s_ents = extract_hidden_and_entropy(model, tokenizer, w3_sem_30, device)
    w3_summary = {
        "n_compliant": len(w3_comp_30),
        "n_semantic_contaminated": len(w3_sem_30),
        "mean_next_token_entropy_bits": {
            "compliant_ns": round(statistics.fmean(c_ents), 4),
            "semantic_contaminated": round(statistics.fmean(s_ents), 4),
            "diff_sem_minus_ns_bits": round(statistics.fmean(s_ents) - statistics.fmean(c_ents), 4),
        },
        "layer_separation": {
            lname: loo_centroid_separation(c_mats[lname], s_mats[lname])
            for lname in ("early", "mid", "final")
        },
    }
    print(
        f"  [W3 Done] LOO final_acc={w3_summary['layer_separation']['final']['loo_accuracy_k_over_N']} | "
        f"ent_ns={w3_summary['mean_next_token_entropy_bits']['compliant_ns']:.3f}b vs ent_sem={w3_summary['mean_next_token_entropy_bits']['semantic_contaminated']:.3f}b",
        flush=True,
    )

    peak_vram_mb = round(torch.cuda.max_memory_allocated(device) / (1024 * 1024), 1) if device.type == "cuda" else 0.0
    model_report = {
        "model_id": model_id,
        "dtype": "float16",
        "num_layers": int(model.config.num_hidden_layers),
        "hidden_size": int(model.config.hidden_size),
        "weight_file_sha256": weight_hashes,
        "peak_vram_mb": peak_vram_mb,
        "elapsed_sec": round(time.perf_counter() - t0, 2),
        "module_w1_iie_logprobs": {"arms": w1_arms_summary, "paired_contrasts_heldout25": w1_contrasts},
        "module_w2_effective_rank": w2_summary,
        "module_w3_pipeline_b_separation": w3_summary,
    }

    del model
    del tokenizer
    gc.collect()
    if device.type == "cuda":
        torch.cuda.empty_cache()
        torch.cuda.reset_peak_memory_stats(device)

    return model_report, final_mats_for_cka, w1_raw_rows


def main():
    parser = argparse.ArgumentParser(description="OAIF Exp 3 PyTorch White-Box Logprobs & SVD Effective Rank")
    parser.add_argument("--lock", default=str(DEFAULT_LOCK), help="Path to sealed pre-execution lock JSON")
    args = parser.parse_args()

    lock_path = Path(args.lock).resolve()
    lock = json.loads(lock_path.read_text(encoding="utf-8"))
    script_sha = sha256_file(Path(__file__).resolve())
    expected_sha = lock["pre_execution_freeze"]["script_sha256"]
    if expected_sha and expected_sha != script_sha:
        raise RuntimeError(f"PRELOCK SCRIPT SHA256 MISMATCH: expected {expected_sha}, got {script_sha}")

    if not torch.cuda.is_available():
        raise RuntimeError("CUDA GPU 不可用！請確認係以 C:\\pytorch_env\\.venv\\Scripts\\python.exe 執行。")
    device = torch.device("cuda:0")
    torch.manual_seed(lock["pre_execution_freeze"]["seed"])
    torch.cuda.manual_seed_all(lock["pre_execution_freeze"]["seed"])

    started_utc = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    graphs = json.loads((SUITE_B_DIR / "prelock_datasets" / "axis2_iie_roundtrip_8graphs.json").read_text(encoding="utf-8"))
    w1_reps = build_w1_representations(graphs, SUITE_B_DIR / "raw_logs" / "suite_b_v2_calls_ledger.jsonl")
    w2_groups, w3_comp_30, w3_sem_30 = build_w2_w3_corpora()
    temp_grid = lock["pre_execution_freeze"]["w1_calibration_temperature_grid"]

    models_out: Dict[str, Any] = {}
    cka_store: Dict[str, Dict[str, np.ndarray]] = {}
    all_w1_rows: List[Dict[str, Any]] = []

    for mid in lock["pre_execution_freeze"]["models"]:
        mrep, fmats, rows = run_model_evaluation(
            mid, device, graphs, w1_reps, w2_groups, w3_comp_30, w3_sem_30, temp_grid
        )
        models_out[mid] = mrep
        cka_store[mid] = fmats
        all_w1_rows.extend(rows)

    # 計算跨尺度（410M vs 1B）Linear CKA
    m_list = lock["pre_execution_freeze"]["models"]
    cross_scale_cka: Dict[str, float] = {}
    if len(m_list) == 2:
        m0, m1 = m_list[0], m_list[1]
        for gname in w2_groups:
            cross_scale_cka[gname] = linear_cka(cka_store[m0][gname], cka_store[m1][gname])

    # 寫出原始逐題 CSV 與完整彙總 JSON
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    csv_path = OUT_DIR / "exp3_w1_whitebox_logprobs_raw_20261214.csv"
    with csv_path.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(all_w1_rows[0].keys()))
        w.writeheader()
        w.writerows(all_w1_rows)
    csv_sha = sha256_file(csv_path)

    finished_utc = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    result = {
        "template_id": "OAIF_EXP3_PYTORCH_WHITEBOX_RESULT_V1",
        "channel": "PIPELINE_A_VERIFICATION_GOVERNANCE_ONLY",
        "non_pipeline_b_disclaimer": True,
        "execution_status": "EXECUTED_IN_ENV_B_PYTORCH_CUDA",
        "started_utc": started_utc,
        "finished_utc": finished_utc,
        "runtime_env": {
            "python_version": sys.version.split()[0],
            "torch_version": torch.__version__,
            "gpu_name": torch.cuda.get_device_name(0),
            "hf_home_cache": os.environ.get("HF_HOME", "DEFAULT"),
        },
        "provenance": {
            "pre_lock_path": str(lock_path),
            "pre_lock_sha256": sha256_file(lock_path),
            "script_sha256": script_sha,
            "raw_w1_csv_path": str(csv_path),
            "raw_w1_csv_sha256": csv_sha,
        },
        "models": models_out,
        "cross_scale_linear_cka_final_layer": cross_scale_cka,
        "honest_interpretation_guardrail": (
            "All Pythia white-box metrics strictly measure surface statistical distribution and finite-compute decoding "
            "properties in OAIF v2.1 tool-class open-weight Transformers. They do NOT imply v3.0 endogenous semantics "
            "and do NOT replace deterministic Env A S-Layer boundary gates."
        ),
    }
    res_path = OUT_DIR / "exp3_pytorch_whitebox_summary_20261214.json"
    res_path.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    res_sha = sha256_file(res_path)

    print("\n=== EXP_3_PYTORCH_WHITEBOX_DONE ===", flush=True)
    print(f"SUMMARY_JSON | path={res_path} | sha12={res_sha[:12].upper()}", flush=True)
    print(f"RAW_W1_CSV   | rows={len(all_w1_rows)} | sha12={csv_sha[:12].upper()}", flush=True)
    print(f"CROSS_SCALE_CKA | {cross_scale_cka}", flush=True)


if __name__ == "__main__":
    main()
