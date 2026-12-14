# -*- coding: utf-8 -*-
r"""
OAIF Appendix K (§K.2) — Experiment Suite A Deterministic Intergenerational Simulation (v2 — Symmetric Physics)
執行環境：Env A (C:\OAIF_Project\.venv, Python 3.14.5 純標準庫，零神經網路推論)
規範依據：09_thesis_v2_draft/en_md/14_appendices_i_to_k.md (§K.1, §K.2, §K.5, §K.6)

設計原則（防循環論證、防作弊、誠實揭露負面與邊界結果）：
1. 每個統計重複單位為獨立生成之 24 節點有向無環合成公理推導圖（深度 0..5，有限環 Z_97 精確推導），
   搭配獨立隨機種子，50 世代為單條傳承軌跡長度（非獨立樣本數）。
2. 母本理論圖與 40 題多跳推論題庫（15 題校準集 + 25 題保留測試集）全程封存隔離；
   各世代受限解碼器僅能讀取上一世代傳遞之實際 JSON 序列化表徵 R_{t-1}，嚴禁窺視真值。
3. 實體位元損毀嚴守對稱物理（v2 修正 v1 R3 空對照檢出之干擾因子）：單份校驗碼僅能偵測而不可無中生有修復；
   唯有等儲存控制組 Arm 1b（>= 3 份原始副本多數決 ECC）可抵禦實體位元翻轉。
4. 四臂（Arm 1a / 1b / 2 / 3）嚴格配對同一合成圖與同一世代解碼預算序列，於 R1（中度瓶頸主檢定）、
   R2（極端算力飢餓失敗邊界）、R3（充裕算力零瓶頸對照）與 R4（充裕算力＋位元雜訊權衡測試）
   全數如實報告 95% CI 與 §K.5 方向三分裁定。
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import hashlib
import json
import math
import random
import statistics
import sys
from pathlib import Path
from typing import Dict, List, Tuple

MODULUS = 97  # 有限代數域 Z_97，隨機猜測均勻基準交叉熵 = log2(97) ≈ 6.5999 bits
RULE_OFFSETS = {
    "COMPOSE_EXP": 11,
    "COMPOSE_LN": 23,
    "BIND_AND": 37,
    "GUARD_NOT": 53,
}
RULE_NAMES = tuple(RULE_OFFSETS.keys())


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def sha256_canonical_json(obj: object) -> str:
    raw = json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


# =============================================================================
# 1. 合成公理依賴圖（封存真值母本，僅用於生成初始表徵與最後隔離評分）
# =============================================================================
def generate_synthetic_theory(seed: int) -> Tuple[Dict, List[Dict], List[Dict]]:
    """
    生成 24 節點、6 層深度（d = 0..5，每層 4 節點）之有向無環合成公理圖，
    並切分為 15 題獨立校準集（calibration）與 25 題獨立保留測試集（held-out）。
    """
    rng = random.Random(seed)
    nodes: Dict[int, Dict] = {}
    values: Dict[int, int] = {}

    # 深度 0：4 條原始公理常數
    for nid in range(4):
        val = rng.randint(1, MODULUS - 1)
        nodes[nid] = {"id": nid, "depth": 0, "parents": [], "rule": "AXIOM", "const": val}
        values[nid] = val

    # 深度 1..5：每層 4 條衍生定理，父節點必含至少 1 個上一層節點以確保真實遞迴深度 d
    for depth in range(1, 6):
        prev_layer = list(range((depth - 1) * 4, depth * 4))
        all_earlier = list(range(0, depth * 4))
        for offset in range(4):
            nid = depth * 4 + offset
            p1 = rng.choice(prev_layer)
            p2 = rng.choice([x for x in all_earlier if x != p1])
            rule = rng.choice(RULE_NAMES)
            val = (values[p1] * 7 + values[p2] * 13 + RULE_OFFSETS[rule]) % MODULUS
            nodes[nid] = {"id": nid, "depth": depth, "parents": [p1, p2], "rule": rule}
            values[nid] = val

    # 生成 40 題多跳推論查詢（深度 2..5，覆蓋淺／中／深推導），再嚴格切分校準集 15 + 保留集 25
    # 每題要求計算 (target_node + aux_node) mod 97，避免單純記憶單一常數
    query_candidates: List[Dict] = []
    deep_nodes = list(range(8, 24))  # depth 2..5 共 16 個衍生節點
    for q_idx in range(40):
        t1 = deep_nodes[q_idx % len(deep_nodes)]
        t2 = rng.choice([n for n in deep_nodes if n != t1])
        ans = (values[t1] + values[t2]) % MODULUS
        eff_depth = max(nodes[t1]["depth"], nodes[t2]["depth"])
        query_candidates.append({
            "qid": f"Q{q_idx:02d}",
            "target_a": t1,
            "target_b": t2,
            "depth": eff_depth,
            "answer": ans,
        })

    rng.shuffle(query_candidates)
    cal_split = query_candidates[:15]
    heldout_split = query_candidates[15:]
    theory = {"seed": seed, "nodes": nodes, "truth_values": values}
    return theory, cal_split, heldout_split


# =============================================================================
# 2. 四臂真實序列化表徵建構與世代傳輸動力學
# =============================================================================
def build_initial_arm_state(theory: Dict, arm: str, storage_cap_bytes: int) -> Dict:
    """從母本理論產生第 0 世代之實際序列化載體狀態（之後世代絕不再接觸 theory 母本）。"""
    nodes = theory["nodes"]
    values = theory["truth_values"]
    axioms = {str(nid): nodes[nid]["const"] for nid in range(4)}
    rules = {
        str(nid): {"d": nodes[nid]["depth"], "p": list(nodes[nid]["parents"]), "r": nodes[nid]["rule"]}
        for nid in range(4, 24)
    }

    if arm == "arm_1a_tier0_mdl":
        payload = {"tier": "T0", "axioms": axioms, "rules": rules}
        raw_bytes = len(json.dumps(payload, separators=(",", ":")).encode("utf-8"))
        return {
            "arm": arm,
            "axioms": axioms,
            "rules": rules,
            "active_nodes": set(range(24)),
            "lemma_cache": {},
            "replicas": 1,
            "storage_bytes": raw_bytes,
            "tier0_anchor_hash": sha256_canonical_json(payload),
        }

    if arm == "arm_1b_equal_storage":
        # 等儲存量控制組：將多餘位元組全數用於 Tier 0 原始多副本備份（不建構邏輯圖索引）
        base_payload = {"tier": "T0_ECC", "axioms": axioms, "rules": rules}
        unit_bytes = len(json.dumps(base_payload, separators=(",", ":")).encode("utf-8"))
        replicas = max(1, storage_cap_bytes // max(1, unit_bytes))
        used_bytes = min(storage_cap_bytes, replicas * unit_bytes)
        return {
            "arm": arm,
            "axioms": axioms,
            "rules": rules,
            "active_nodes": set(range(24)),
            "lemma_cache": {},
            "replicas": replicas,
            "storage_bytes": used_bytes,
            "tier0_anchor_hash": sha256_canonical_json(base_payload),
        }

    if arm == "arm_2_free_paraphrase":
        # 非受控自由改寫組：將規則展開為冗長自然語言風格條文（無術語鎖、無確定性回壓檢查）
        prose_rules = {
            str(nid): {
                "d": nodes[nid]["depth"],
                "p": list(nodes[nid]["parents"]),
                "r": nodes[nid]["rule"],
                "prose_gloss": f"derived_claim_{nid}_from_{nodes[nid]['parents'][0]}_and_{nodes[nid]['parents'][1]}",
            }
            for nid in range(4, 24)
        }
        payload = {"tier": "FREE_PROSE", "axioms": axioms, "prose_rules": prose_rules}
        used_bytes = min(storage_cap_bytes, len(json.dumps(payload, separators=(",", ":")).encode("utf-8")))
        return {
            "arm": arm,
            "axioms": axioms,
            "rules": {k: {"d": v["d"], "p": list(v["p"]), "r": v["r"]} for k, v in prose_rules.items()},
            "active_nodes": set(range(24)),
            "lemma_cache": {},
            "replicas": 1,
            "storage_bytes": used_bytes,
            "tier0_anchor_hash": None,  # 無鎖定回查錨點
        }

    if arm == "arm_3_iie_controlled":
        # IIE 三層受控解壓組（Pipeline A）：
        # Tier 0（公理規則與雜湊）+ Tier 1（去文法最小邏輯圖引理快取）+ Tier 2（邊界反例校驗雜湊）
        # 嚴格受同一 storage_cap_bytes 上限約束
        lemma_cache = {str(nid): values[nid] for nid in range(4, 24)}
        tier2_checks = {str(nid): sha256_canonical_json({"id": nid, "r": rules[str(nid)], "v": values[nid]})[:8] for nid in range(4, 24)}
        payload = {"tier": "T0+T1+T2", "axioms": axioms, "rules": rules, "t1_lemmas": lemma_cache, "t2_checks": tier2_checks}
        used_bytes = len(json.dumps(payload, separators=(",", ":")).encode("utf-8"))
        # 若超出統一儲存上限，則優先保留深層引理直到剛好落於上限內（誠實守儲存預算）
        if used_bytes > storage_cap_bytes:
            for drop_id in range(4, 24):
                lemma_cache.pop(str(drop_id), None)
                tier2_checks.pop(str(drop_id), None)
                payload["t1_lemmas"] = lemma_cache
                payload["t2_checks"] = tier2_checks
                used_bytes = len(json.dumps(payload, separators=(",", ":")).encode("utf-8"))
                if used_bytes <= storage_cap_bytes:
                    break
        return {
            "arm": arm,
            "axioms": axioms,
            "rules": rules,
            "active_nodes": set(range(24)),
            "lemma_cache": lemma_cache,
            "tier2_checks": tier2_checks,
            "replicas": 1,
            "storage_bytes": used_bytes,
            "tier0_anchor_hash": sha256_canonical_json({"axioms": axioms, "rules": rules}),
        }

    raise ValueError(f"Unknown arm: {arm}")


def node_decode_cost(arm: str, depth: int, has_lemma: bool, cost_cfg: Dict) -> int:
    """依據各臂真實表徵結構計算單一節點之確定性解碼算力步數 φ(node, R)。"""
    if depth == 0:
        return cost_cfg["base_axiom_cost"]
    if arm in ("arm_1a_tier0_mdl", "arm_1b_equal_storage"):
        # Tier 0 無中間引理索引：須從原始公理遞迴展開二元依賴子樹（2^d 邏輯深度成本）
        return cost_cfg["t0_base"] + cost_cfg["t0_exp_coeff"] * (2 ** depth)
    if arm == "arm_2_free_paraphrase":
        # 自由散文化改寫：高自然語言文法解析負擔 φ_syntax + 線性深度展開
        return cost_cfg["prose_syntax_overhead"] + cost_cfg["prose_depth_coeff"] * depth
    if arm == "arm_3_iie_controlled":
        if has_lemma:
            # Tier 1 去文法最小邏輯圖索引：低文法負荷 + 多項式級跳躍查驗
            return cost_cfg["t1_base"] + cost_cfg["t1_depth_coeff"] * depth
        # 若某節點引理未入快取，誠實退回 Tier 0 遞迴展開成本
        return cost_cfg["t0_base"] + cost_cfg["t0_exp_coeff"] * (2 ** depth)
    raise ValueError(arm)


def evaluate_node_from_state(state: Dict, nid: int, memo: Dict[int, int]) -> int | None:
    """嚴格僅由當前傳承狀態 R_t 推導節點值（絕不讀取母本 truth_values）。"""
    if nid in memo:
        return memo[nid]
    if nid not in state["active_nodes"]:
        return None
    if nid < 4:
        val = state["axioms"][str(nid)]
        memo[nid] = val
        return val
    # 若屬於 Arm 3 且具有效 Tier 1 引理快取，仍須確保其父節點處於 active（防幽靈捷徑作弊）
    rule_entry = state["rules"].get(str(nid))
    if rule_entry is None:
        return None
    p1, p2 = rule_entry["p"]
    if p1 not in state["active_nodes"] or p2 not in state["active_nodes"]:
        return None
    if state["arm"] == "arm_3_iie_controlled" and str(nid) in state["lemma_cache"]:
        val = state["lemma_cache"][str(nid)]
        memo[nid] = val
        return val
    v1 = evaluate_node_from_state(state, p1, memo)
    v2 = evaluate_node_from_state(state, p2, memo)
    if v1 is None or v2 is None:
        return None
    val = (v1 * 7 + v2 * 13 + RULE_OFFSETS[rule_entry["r"]]) % MODULUS
    memo[nid] = val
    return val


def simulate_50_generations(
    theory: Dict,
    arm: str,
    budget_seq: List[int],
    params: Dict,
    regime_cfg: Dict,
    rng: random.Random,
) -> Dict:
    """執行單條 50 世代傳承軌跡（所有臂配對完全相同的預算序列 budget_seq）。"""
    state = build_initial_arm_state(theory, arm, params["storage_cap_bytes"])
    cost_cfg = params["cost_model"]
    p_hiatus = params["p_hiatus_dropout"]
    p_bit = regime_cfg.get("p_storage_corruption", params["p_storage_corruption"])
    p_drift = params["p_paraphrase_drift"]

    corrupted_edges_total = 0
    lost_nodes_events = 0

    for gen_idx, c_budget in enumerate(budget_seq):
        # 1. 對稱實體儲存位元擾動：僅具 >= 3 份獨立副本之 Arm 1b（多數決 ECC）可自動修復位元翻轉；
        #    Arm 1a / Arm 2 / Arm 3（僅單副本，Arm 3 校驗碼僅能偵測不可無中生有修復）均須誠實承受節點損毀。
        if p_bit > 0.0:
            for nid in range(4, 24):
                if nid not in state["active_nodes"]:
                    continue
                if rng.random() < p_bit:
                    if arm == "arm_1b_equal_storage" and state["replicas"] >= 3:
                        pass
                    else:
                        state["active_nodes"].discard(nid)
                        state["lemma_cache"].pop(str(nid), None)
                        lost_nodes_events += 1

        # 2. 世代預算瓶頸檢核：若節點解碼步數超過本世代預算 C_{R,t}，則進入操作失讀風險，
        #    以 p_hiatus 機率於跨世代交接中脫落活體推論網路（一旦脫落，後世無法偷看母本恢復）
        for nid in range(4, 24):
            if nid not in state["active_nodes"]:
                continue
            r_entry = state["rules"][str(nid)]
            p1, p2 = r_entry["p"]
            if p1 not in state["active_nodes"] or p2 not in state["active_nodes"]:
                # 上游依賴已失傳，下游無法單獨自給維持
                state["active_nodes"].discard(nid)
                state["lemma_cache"].pop(str(nid), None)
                continue

            has_lemma = str(nid) in state["lemma_cache"]
            cost_needed = node_decode_cost(arm, r_entry["d"], has_lemma, cost_cfg)
            if arm == "arm_3_iie_controlled":
                # Arm 3 亦誠實負擔 Tier 2 結構驗證成本（t2_verify_overhead）；總成本超預算即承受失讀脫落
                total_need = cost_needed + cost_cfg["t2_verify_overhead"]
                if total_need > c_budget:
                    if rng.random() < p_hiatus:
                        state["active_nodes"].discard(nid)
                        state["lemma_cache"].pop(str(nid), None)
                        lost_nodes_events += 1
            else:
                if cost_needed > c_budget:
                    if rng.random() < p_hiatus:
                        state["active_nodes"].discard(nid)
                        lost_nodes_events += 1

        # 3. 非受控自由改寫（Arm 2）缺乏術語鎖與往返結構驗證，每世代對活躍邊累積微小語義漂移
        if arm == "arm_2_free_paraphrase":
            for nid in range(4, 24):
                if nid not in state["active_nodes"]:
                    continue
                if rng.random() < p_drift:
                    # 發生規則標籤漂移或父節點置換，且無外部閘門攔截
                    cur_r = state["rules"][str(nid)]["r"]
                    other_rules = [rn for rn in RULE_NAMES if rn != cur_r]
                    state["rules"][str(nid)]["r"] = rng.choice(other_rules)
                    corrupted_edges_total += 1

    # 計算終點（第 50 世代）與母本之邊級結構保真度（遺失邊率與漂移／虛構邊率）
    orig_nodes = theory["nodes"]
    omitted_edges = 0
    spurious_edges = 0
    total_edges = 20  # 20 條衍生節點規則邊
    for nid in range(4, 24):
        if nid not in state["active_nodes"]:
            omitted_edges += 1
        else:
            cur = state["rules"][str(nid)]
            orig = orig_nodes[nid]
            if cur["r"] != orig["rule"] or cur["p"] != orig["parents"]:
                spurious_edges += 1

    state["final_omitted_edge_rate"] = omitted_edges / total_edges
    state["final_spurious_edge_rate"] = spurious_edges / total_edges
    state["lost_node_events"] = lost_nodes_events
    state["corrupted_edge_events"] = corrupted_edges_total
    return state


# =============================================================================
# 3. §K.1 有限合規解碼器族 \hat{V}_R、校準選型與保留題上界損失評估
# =============================================================================
def run_decoder_on_query(state: Dict, query: Dict, decoder_cfg: Dict, eval_budget: int, cost_cfg: Dict) -> Tuple[float, bool, bool, int]:
    r"""
    對單題推論查詢執行指定合規解碼器 f ∈ \hat{V}_R：
    回傳：(neg_log2_prob_bits, exact_correct, over_budget, decode_steps)
    """
    arm = state["arm"]
    na, nb = query["target_a"], query["target_b"]
    has_la = str(na) in state["lemma_cache"]
    has_lb = str(nb) in state["lemma_cache"]
    da = state["rules"][str(na)]["d"] if str(na) in state["rules"] else 0
    db = state["rules"][str(nb)]["d"] if str(nb) in state["rules"] else 0

    # 查詢解碼總步數 = 兩目標節點解碼步數取較深主鏈 + 合併成本
    steps = max(
        node_decode_cost(arm, da, has_la, cost_cfg),
        node_decode_cost(arm, db, has_lb, cost_cfg),
    ) + 2

    max_d_allowed = decoder_cfg["max_depth"]
    alpha = decoder_cfg["confidence_alpha"]

    # 若解碼器策略受限（超過步數預算或超過該解碼器深度上限），誠實退回均勻無資訊分布 1/97
    if steps > eval_budget or query["depth"] > max_d_allowed:
        return math.log2(MODULUS), False, (steps > eval_budget), steps

    memo: Dict[int, int] = {}
    va = evaluate_node_from_state(state, na, memo)
    vb = evaluate_node_from_state(state, nb, memo)
    if va is None or vb is None:
        return math.log2(MODULUS), False, False, steps

    pred = (va + vb) % MODULUS
    exact = (pred == query["answer"])
    if exact:
        p_true = alpha
    else:
        p_true = (1.0 - alpha) / (MODULUS - 1)
    loss_bits = -math.log2(max(p_true, 1e-12))
    return loss_bits, exact, False, steps


def evaluate_arm_k1(
    state: Dict,
    cal_split: List[Dict],
    heldout_split: List[Dict],
    eval_budget: int,
    decoder_family: List[Dict],
    cost_cfg: Dict,
) -> Dict:
    r"""依 §K.1 規範：於獨立校準集選定最佳合規解碼器 \hat{f}^*，凍結後於獨立保留測試集評分。"""
    best_dec = None
    best_cal_loss = float("inf")
    for dec in decoder_family:
        cal_losses = [run_decoder_on_query(state, q, dec, eval_budget, cost_cfg)[0] for q in cal_split]
        mean_cal = statistics.fmean(cal_losses)
        if mean_cal < best_cal_loss:
            best_cal_loss = mean_cal
            best_dec = dec

    ho_losses = []
    ho_correct = 0
    ho_over_budget = 0
    ho_steps = []
    for q in heldout_split:
        loss_b, ok, ob, st = run_decoder_on_query(state, q, best_dec, eval_budget, cost_cfg)
        ho_losses.append(loss_b)
        ho_correct += int(ok)
        ho_over_budget += int(ob)
        ho_steps.append(st)

    m = len(heldout_split)
    return {
        "selected_decoder": best_dec["id"],
        "cal_loss_bits": best_cal_loss,
        "heldout_iie_upper_bound_bits": statistics.fmean(ho_losses),
        "heldout_correct": ho_correct,
        "heldout_total": m,
        "survival_rate": ho_correct / m,
        "over_budget_rate": ho_over_budget / m,
        "mean_decode_steps": statistics.fmean(ho_steps),
        "storage_bytes": state["storage_bytes"],
        "omitted_edge_rate": state["final_omitted_edge_rate"],
        "spurious_edge_rate": state["final_spurious_edge_rate"],
    }


# =============================================================================
# 4. 統計 95% CI 與 §K.5 方向三分裁定
# =============================================================================
def mean_ci95(values: List[float]) -> Dict:
    n = len(values)
    mu = statistics.fmean(values)
    sd = statistics.stdev(values) if n > 1 else 0.0
    se = sd / math.sqrt(n) if n > 0 else 0.0
    # 自由度 n-1 = 199 時 t_{0.975, 199} = 1.97196（精確常數，優於粗略 1.96）
    t_crit = 1.9719565 if n >= 200 else 1.984217
    half = t_crit * se
    return {"n": n, "mean": mu, "sd": sd, "ci95_lower": mu - half, "ci95_upper": mu + half}


def adjudicate_k5(ci: Dict, direction: str, threshold: float) -> str:
    lo, hi = ci["ci95_lower"], ci["ci95_upper"]
    if direction == "CLASS_I_HIGHER_IS_BETTER":
        if lo >= threshold:
            return "PASS / SUPPORTED"
        if hi < threshold:
            return "NEGATIVE / FALSIFIED"
        return "INCONCLUSIVE / UNDERPOWERED"
    if direction == "CLASS_II_LOWER_IS_BETTER":
        if hi <= threshold:
            return "PASS / SUPPORTED"
        if lo > threshold:
            return "NEGATIVE / FALSIFIED"
        return "INCONCLUSIVE / UNDERPOWERED"
    raise ValueError(direction)


def build_budget_sequence(regime_cfg: Dict) -> List[int]:
    gens = regime_cfg["generations"]
    seq = [regime_cfg["normal_budget"]] * gens
    for win in regime_cfg["bottleneck_windows"]:
        for g in range(win["start_gen"] - 1, win["end_gen"]):
            seq[g] = win["bottleneck_budget"]
    return seq


def main():
    parser = argparse.ArgumentParser(description="OAIF Appendix K (§K.2) Suite A Deterministic Simulation")
    parser.add_argument("--lock", required=True, help="Path to sealed pre-execution lock JSON")
    parser.add_argument("--out-dir", required=True, help="Directory to write immutable execution logs & results")
    args = parser.parse_args()

    lock_path = Path(args.lock).resolve()
    out_dir = Path(args.out_dir).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    lock_data = json.loads(lock_path.read_text(encoding="utf-8"))
    script_path = Path(__file__).resolve()
    actual_script_sha = sha256_file(script_path)
    expected_script_sha = lock_data["pre_execution_freeze"]["experiment_design_pre_execution_lock"]["script_sha256"]
    if actual_script_sha != expected_script_sha:
        print(f"FATAL: Script SHA-256 mismatch! expected={expected_script_sha}, actual={actual_script_sha}", file=sys.stderr)
        sys.exit(2)

    lock_sha = sha256_file(lock_path)
    params = lock_data["suite_a_parameters"]
    arms = params["arms"]
    n_reps = params["n_replicates"]
    base_seed = params["base_seed"]
    decoder_family = params["compliant_decoder_family"]
    thresholds = params["thresholds_k5"]

    started_utc = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    regime_summaries = {}
    csv_rows = []

    for regime_id, regime_cfg in params["regimes"].items():
        budget_seq = build_budget_sequence(regime_cfg)
        eval_budget = regime_cfg["eval_budget_final_gen"]

        per_arm_metrics: Dict[str, List[Dict]] = {a: [] for a in arms}
        for rep_idx in range(n_reps):
            seed = base_seed + rep_idx
            theory, cal_split, heldout_split = generate_synthetic_theory(seed)
            for arm in arms:
                # 以固定索引衍生獨立種子，確保跨作業系統與跨行程 100% 確定性重現
                reg_idx = list(params["regimes"].keys()).index(regime_id)
                arm_rng = random.Random(seed * 1009 + arms.index(arm) * 97 + reg_idx * 13)
                final_state = simulate_50_generations(theory, arm, budget_seq, params, regime_cfg, arm_rng)
                metrics = evaluate_arm_k1(final_state, cal_split, heldout_split, eval_budget, decoder_family, params["cost_model"])
                per_arm_metrics[arm].append(metrics)
                csv_rows.append({
                    "regime": regime_id,
                    "replicate": rep_idx,
                    "seed": seed,
                    "arm": arm,
                    "selected_decoder": metrics["selected_decoder"],
                    "heldout_correct": metrics["heldout_correct"],
                    "heldout_total": metrics["heldout_total"],
                    "survival_rate": f"{metrics['survival_rate']:.6f}",
                    "heldout_iie_bits": f"{metrics['heldout_iie_upper_bound_bits']:.6f}",
                    "over_budget_rate": f"{metrics['over_budget_rate']:.6f}",
                    "mean_decode_steps": f"{metrics['mean_decode_steps']:.2f}",
                    "storage_bytes": metrics["storage_bytes"],
                    "omitted_edge_rate": f"{metrics['omitted_edge_rate']:.6f}",
                    "spurious_edge_rate": f"{metrics['spurious_edge_rate']:.6f}",
                })

        # 彙整各臂表現與三組事前鎖定之配對比較（Arm 3 vs. 1a / 1b / 2）
        arm_stats = {}
        for arm in arms:
            ms = per_arm_metrics[arm]
            total_k = sum(m["heldout_correct"] for m in ms)
            total_n = sum(m["heldout_total"] for m in ms)
            arm_stats[arm] = {
                "heldout_k_over_N": f"{total_k}/{total_n}",
                "survival_rate": mean_ci95([m["survival_rate"] for m in ms]),
                "heldout_iie_upper_bound_bits": mean_ci95([m["heldout_iie_upper_bound_bits"] for m in ms]),
                "over_budget_rate": mean_ci95([m["over_budget_rate"] for m in ms]),
                "omitted_edge_rate": mean_ci95([m["omitted_edge_rate"] for m in ms]),
                "spurious_edge_rate": mean_ci95([m["spurious_edge_rate"] for m in ms]),
                "mean_storage_bytes": statistics.fmean([m["storage_bytes"] for m in ms]),
                "mean_decode_steps": statistics.fmean([m["mean_decode_steps"] for m in ms]),
            }

        paired_contrasts = {}
        for comp_arm in ("arm_1a_tier0_mdl", "arm_1b_equal_storage", "arm_2_free_paraphrase"):
            surv_diffs = [
                per_arm_metrics["arm_3_iie_controlled"][i]["survival_rate"] - per_arm_metrics[comp_arm][i]["survival_rate"]
                for i in range(n_reps)
            ]
            iie_diffs = [
                per_arm_metrics["arm_3_iie_controlled"][i]["heldout_iie_upper_bound_bits"] - per_arm_metrics[comp_arm][i]["heldout_iie_upper_bound_bits"]
                for i in range(n_reps)
            ]
            ci_surv = mean_ci95(surv_diffs)
            ci_iie = mean_ci95(iie_diffs)
            verdict_surv = adjudicate_k5(ci_surv, "CLASS_I_HIGHER_IS_BETTER", thresholds["delta_min_survival_gain"])
            verdict_iie = adjudicate_k5(ci_iie, "CLASS_II_LOWER_IS_BETTER", thresholds["tau_max_iie_loss_diff_bits"])
            paired_contrasts[f"arm_3_vs_{comp_arm}"] = {
                "survival_gain_delta": {**ci_surv, "threshold_delta_min": thresholds["delta_min_survival_gain"], "k5_verdict": verdict_surv},
                "iie_loss_diff_bits": {**ci_iie, "threshold_tau_max": thresholds["tau_max_iie_loss_diff_bits"], "k5_verdict": verdict_iie},
            }

        # 單獨檢驗 Arm 3 絕對漂移上限（Class II）
        arm3_spurious_verdict = adjudicate_k5(
            arm_stats["arm_3_iie_controlled"]["spurious_edge_rate"],
            "CLASS_II_LOWER_IS_BETTER",
            thresholds["tau_max_arm3_spurious_edge_rate"],
        )

        regime_summaries[regime_id] = {
            "description": regime_cfg["description"],
            "budget_sequence_summary": {
                "normal_budget": regime_cfg["normal_budget"],
                "bottleneck_windows": regime_cfg["bottleneck_windows"],
                "eval_budget_final_gen": eval_budget,
            },
            "arms": arm_stats,
            "paired_contrasts": paired_contrasts,
            "arm_3_spurious_edge_k5_verdict": arm3_spurious_verdict,
        }

    # 寫出完整原始逐重複 CSV 與結構化結果 JSON
    out_prefix = lock_data.get("output_prefix", "suite_a")
    csv_path = out_dir / f"{out_prefix}_raw_replicates_20261214.csv"
    with csv_path.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(csv_rows[0].keys()))
        writer.writeheader()
        writer.writerows(csv_rows)
    csv_sha = sha256_file(csv_path)

    finished_utc = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    result_payload = {
        "template_id": "OAIF_APP_K_SUITE_A_EXECUTION_RESULT_V2",
        "suite_id": lock_data.get("suite_id"),
        "channel": "PIPELINE_A_VERIFICATION_GOVERNANCE_ONLY",
        "non_pipeline_b_disclaimer": True,
        "execution_status": "EXECUTED_IN_ENV_A_DETERMINISTIC",
        "executed_runs": n_reps * len(params["regimes"]) * len(arms),
        "started_utc": started_utc,
        "finished_utc": finished_utc,
        "provenance_locks": {
            "script_path": str(script_path),
            "script_sha256": actual_script_sha,
            "pre_execution_lock_path": str(lock_path),
            "pre_execution_lock_sha256": lock_sha,
            "raw_replicates_csv_path": str(csv_path),
            "raw_replicates_csv_sha256": csv_sha,
            "python_version": sys.version.split()[0],
        },
        "protocol_deviations": lock_data.get("recorded_prior_diagnostic_notes", []),
        "regimes": regime_summaries,
    }
    res_path = out_dir / f"{out_prefix}_execution_summary_20261214.json"
    res_path.write_text(json.dumps(result_payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    res_sha = sha256_file(res_path)

    print(f"SUITE_A_DONE | script_sha12={actual_script_sha[:12].upper()} | lock_sha12={lock_sha[:12].upper()}")
    print(f"RAW_CSV      | rows={len(csv_rows)} | sha12={csv_sha[:12].upper()}")
    print(f"SUMMARY_JSON | sha12={res_sha[:12].upper()}")
    for rid, rsum in regime_summaries.items():
        print(f"\n--- REGIME {rid}: {rsum['description']} ---")
        for arm in arms:
            a = rsum["arms"][arm]
            print(
                f"  {arm:24s} | k/N={a['heldout_k_over_N']:9s} | surv={a['survival_rate']['mean']:.4f} "
                f"[{a['survival_rate']['ci95_lower']:.4f}, {a['survival_rate']['ci95_upper']:.4f}] | "
                f"IIE_ub={a['heldout_iie_upper_bound_bits']['mean']:.3f}b | bytes={a['mean_storage_bytes']:.0f} | "
                f"omit={a['omitted_edge_rate']['mean']:.4f} | spur={a['spurious_edge_rate']['mean']:.4f}"
            )
        for cname, cdata in rsum["paired_contrasts"].items():
            sd = cdata["survival_gain_delta"]
            idiff = cdata["iie_loss_diff_bits"]
            print(
                f"  CONTRAST {cname:29s} | d_surv={sd['mean']:+.4f} [{sd['ci95_lower']:+.4f}, {sd['ci95_upper']:+.4f}] -> {sd['k5_verdict']} | "
                f"d_IIE={idiff['mean']:+.3f}b [{idiff['ci95_lower']:+.3f}, {idiff['ci95_upper']:+.3f}] -> {idiff['k5_verdict']}"
            )
        print(f"  ARM3_SPURIOUS_EDGE_VERDICT: {rsum['arm_3_spurious_edge_k5_verdict']}")


if __name__ == "__main__":
    main()
