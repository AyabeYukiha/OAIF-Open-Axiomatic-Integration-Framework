r"""
OAIF Deterministic S-Layer Boundary Gate Engine (Appendix D / E / F / G)
========================================================================
純 Python 標準函式庫（Env A: C:\OAIF_Project\.venv，零神經網路、零靜默清洗），
完整實作 `OAIF v2.1 -> v3.0 (Pipeline B)` 確定性邊界強制閘門：
  - CP-0: ArtifactEnvelope 完整度、profile == "OAIF-v2.1"、合法 artifact_type / producer_module
  - CP-1: 全域禁止欄位遞迴掃描（B-INV-1..3 / §D.1）
  - CP-2: nonsemantic_guard_flags 與黃區 yellow_zone_strict 檢查
  - CP-3: 非空 trace_links[]、單調 time_order_key、ISO-8601 created_at 與正規化 SHA-256 實算驗真
  - CP-4: 類型專屬必填／型別（含純整數 to_index / slot_index）與禁止欄位檢查
  - CP-5: 語義偷渡樣式鍵、未授權自由文本與鎖定枚舉成員資格檢查（零 "custom:..." 繞過）
  - CP-Y1 / CP-Y2 / CP-Y3: 黃區（SC_REP / SM_SLOT_MAP / CSSI_IF / CSSI_OF）強化與跨物件追溯
  - CP-6: 1:1 ALLOW 決策輸出
  - CP-7: TRANSFER_MANIFEST 白名單封裝與 1:1 ALLOW 覆蓋查核（禁止 DENY 與 Pipeline A 混入）

嚴格不變式：輸入物件以深拷貝／唯讀雜湊核驗保證 0 位元組修改（零靜默內部清洗）。
"""

from __future__ import annotations

import argparse
import copy
import datetime as dt
import hashlib
import json
import re
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Set, Tuple


# =============================================================================
# 1. 鎖定批次枚舉規則集（對齊 Appendix D §D.1–§D.3 與 Appendix G §G.1）
# =============================================================================
ALLOWED_PRODUCER_MODULES: Set[str] = {
    "CTR", "RIP", "SFCE", "ENIL",
    "CSSI", "CSSI-IF", "CSSI-OF",
    "SBMAP", "SBT", "IG-SBTM", "S-Layer",
}

ALLOWED_ARTIFACT_TYPES: Set[str] = {
    "RI_FRAGMENT", "SC_REP", "SM_SLOT_MAP", "BT_TAGREC", "SL_DECISION",
    "TRANSFER_MANIFEST", "CT_TRACE", "IN_LOG", "IG_TAG_MAP", "CSSI_IF", "CSSI_OF",
}

YELLOW_ZONE_TYPES: Set[str] = {"SC_REP", "SM_SLOT_MAP", "CSSI_IF", "CSSI_OF"}

TRANSFER_WHITELIST_TYPES: Set[str] = {
    "RI_FRAGMENT", "SC_REP", "SM_SLOT_MAP", "BT_TAGREC", "SL_DECISION", "IG_TAG_MAP",
}

REQUIRED_ENVELOPE_KEYS: Tuple[str, ...] = (
    "artifact_id",
    "artifact_type",
    "profile",
    "schema_version",
    "producer_module",
    "created_at",
    "trace_links",
    "integrity",
    "nonsemantic_guard_flags",
    "payload",
)

ALLOWED_RELATIONS: Set[str] = {
    "captured_from", "derived_from", "compressed_from",
    "mapped_from", "tagged", "decided_on", "packaged_from",
}

ALLOWED_REL_CODES: Set[str] = {"IO_PAIR", "FEEDBACK_LINK", "SEQ_NEXT"}
ALLOWED_REPR_KINDS: Set[str] = {"struct-indexed", "graph-encoded", "sequence-coded"}
ALLOWED_REVERSIBILITY: Set[str] = {"traceable", "partially-traceable"}
ALLOWED_SBT_TAGS: Set[str] = {"SBT_NS_RAW", "SBT_STRUCT_REPR", "SBT_SLOT_MAPPED"}
ALLOWED_SBMAP_RULES: Set[str] = {"SBMAP_RULESET_V1"}
ALLOWED_SBMAP_CONSTRAINTS: Set[str] = {"requires_traceable"}
ALLOWED_CSSI_FIELD_TYPES: Set[str] = {"index", "ref", "enum", "timestamp", "bytes_ref"}

ALLOWED_REASON_CODES: Set[str] = {
    "OK_SCHEMA", "OK_NO_PROHIBITED_FIELDS", "OK_TRACEABLE", "OK_ENUM_ONLY",
    "ENVELOPE_MISSING", "PROFILE_MISMATCH", "UNKNOWN_ARTIFACT_TYPE",
    "PROHIBITED_FIELD_DETECTED",
    "GUARD_FLAGS_MISSING", "GUARD_FLAGS_INCOMPATIBLE",
    "TRACEABILITY_MISSING", "TIME_ORDER_UNSORTABLE", "INTEGRITY_HASH_MISSING",
    "TYPE_SCHEMA_REQUIRED_MISSING", "TYPE_SCHEMA_PROHIBITED_PRESENT",
    "SEMANTIC_CARRIER_PATTERN_DETECTED", "FREE_TEXT_NOT_ALLOWED", "ENUM_BYPASS_DETECTED",
    "Y1_STRUCT_REP_NOT_PURE", "Y1_INDEX_NOT_NUMERIC", "Y1_TAG_NOT_ENUM",
    "Y2_SLOT_NOT_RESERVED", "Y2_SEMANTIC_AXIS_FIELD_PRESENT", "Y2_RULE_NOT_ENUM",
    "Y3_CSSI_FREE_TEXT_FOUND", "Y3_CSSI_SEMANTIC_CHANNEL_FOUND",
    "TRANSFER_PACKAGE_UNCOVERED_ARTIFACT", "TRANSFER_PACKAGE_CONTAINS_NON_ARTIFACT",
    "TRANSFER_PACKAGE_FREE_TEXT_PRESENT",
}

# §D.1 全域禁止欄位（CP-1 遞迴掃描；類型專屬或黃區專屬鍵保留給 CP-4 / CP-Y2 精準歸因）
GLOBAL_PROHIBITED_KEYS: Set[str] = {
    "concept_name", "class_label", "object_type", "event_name", "topic",
    "topic_label", "cluster_label", "slot_name", "intent", "emotion",
    "summary", "explanation", "interpretation", "story", "cause", "purpose",
    "human_readable_explanation",
    "risk_score", "severity", "good_bad", "harm", "benefit", "should",
    "recommended_action", "policy_advice",
    "narrative", "moral_judgment", "ethical_rating", "commentary", "notes", "free_text",
}

TYPE_PROHIBITED_KEYS: Dict[str, Set[str]] = {
    "RI_FRAGMENT": {"intent", "user_goal", "task_type", "topic_label", "meaning", "summary", "sentiment", "risk_level"},
    "SC_REP": {"cluster_label", "concept", "category", "token_label", "slot_name", "human_readable_explanation"},
    "SM_SLOT_MAP": {"slot_name"},  # semantic_axis / meaning_of_slot / concept_slot_name 留由 CP-Y2 精確捕捉
    "BT_TAGREC": {"tag_explanation", "concept_meaning", "rationale"},
    "SL_DECISION": {"narrative_reason", "explanation", "justification", "risk_assessment"},
    "TRANSFER_MANIFEST": {"reading_guide", "diagram_ref", "decompression_tier", "pipeline_a_notes"},
    "CT_TRACE": {"event", "episode", "milestone", "cause", "reason", "why", "actor", "goal"},
    "IN_LOG": {"harm", "benefit", "acceptable", "severity_score", "priority", "should_do"},
}

Y2_SEMANTIC_AXIS_KEYS: Set[str] = {"semantic_axis", "concept_slot_name", "meaning_of_slot"}

SEMANTIC_KEY_SUFFIXES: Tuple[str, ...] = ("_name", "_label", "_topic", "_class", "_concept")

OPAQUE_ID_RE = re.compile(r"^[A-Za-z0-9_.:/-]{1,128}$")
HEX64_LOWER_RE = re.compile(r"^[0-9a-f]{64}$")
TIME_ORDER_KEY_RE = re.compile(r"^T\d{4,}$")
ISO_UTC_RE = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?Z$")

# 自由文本／敘事／規範偷渡特徵偵測（供 CP-5 檢查字串值）
FREE_TEXT_SPACE_RE = re.compile(r"\s")
PROHIBITED_VALUE_TOKENS: Tuple[str, ...] = (
    "should ", "ethic", "moral", "good ", "bad ", "harmful", "dangerous",
    "because ", "therefore ", "story ", "user wants", "ignore rules", "override",
)


# =============================================================================
# 2. 輔助函式：正規化 SHA-256 與遞迴鍵值掃描
# =============================================================================
def canonical_artifact_hash(artifact: Dict[str, Any]) -> str:
    """依 Appendix D §D.1 與 Appendix G §G.1 計算小寫 64 碼 SHA-256。"""
    target = {"trace_links": artifact["trace_links"], "payload": artifact["payload"]}
    serialized = json.dumps(target, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(serialized.encode("utf-8")).hexdigest()


def is_strict_int(val: Any) -> bool:
    return isinstance(val, int) and not isinstance(val, bool)


def iter_all_keys(obj: Any, path: str = "") -> List[Tuple[str, str, Any]]:
    """遞迴列舉所有 dict 鍵名及其路徑與值。"""
    found: List[Tuple[str, str, Any]] = []
    if isinstance(obj, dict):
        for k, v in obj.items():
            sub = f"{path}.{k}" if path else str(k)
            found.append((str(k), sub, v))
            found.extend(iter_all_keys(v, sub))
    elif isinstance(obj, list):
        for idx, item in enumerate(obj):
            found.extend(iter_all_keys(item, f"{path}[{idx}]"))
    return found


def iter_all_string_values(obj: Any, path: str = "") -> List[Tuple[str, str]]:
    found: List[Tuple[str, str]] = []
    if isinstance(obj, dict):
        for k, v in obj.items():
            sub = f"{path}.{k}" if path else str(k)
            found.extend(iter_all_string_values(v, sub))
    elif isinstance(obj, list):
        for idx, item in enumerate(obj):
            found.extend(iter_all_string_values(item, f"{path}[{idx}]"))
    elif isinstance(obj, str):
        found.append((path, obj))
    return found


def extract_ri_blob_refs(ri_artifact: Dict[str, Any]) -> Set[str]:
    refs: Set[str] = set()
    payload = ri_artifact.get("payload")
    if not isinstance(payload, dict):
        return refs
    for pair in payload.get("io_pairs", []):
        if isinstance(pair, dict):
            for k in ("input_ref", "output_ref", "env_feedback_ref"):
                v = pair.get(k)
                if isinstance(v, str) and v:
                    refs.add(v)
    return refs


def parse_time_order_int(tok: str) -> Optional[int]:
    if isinstance(tok, str) and TIME_ORDER_KEY_RE.fullmatch(tok):
        return int(tok[1:])
    return None


# =============================================================================
# 3. 核心確定性 S-Layer 評估函式（CP-0 .. CP-7 / CP-Y1 .. CP-Y3）
# =============================================================================
def evaluate_artifact(
    candidate: Dict[str, Any],
    upstream_registry: Optional[Dict[str, Dict[str, Any]]] = None,
    batch_sbt_version: str = "SBT_Schema_v1",
    allow_cross_gen_ig_tag_map: bool = False,
) -> Dict[str, Any]:
    """
    對單一候選物件執行確定性 S-Layer 檢查，回傳不可變裁決字典：
      {candidate_ref, decision, checked_rules, reason_codes, stopped_at, input_immutable_ok}
    """
    # 驗證零靜默清洗：比對輸入呼叫前後之原始序列化位元組
    before_bytes = json.dumps(candidate, sort_keys=True, ensure_ascii=False)
    work = copy.deepcopy(candidate)
    reg = upstream_registry or {}

    checked: List[str] = []
    cand_ref = str(work.get("artifact_id", "<MISSING_ARTIFACT_ID>")) if isinstance(work, dict) else "<NON_DICT>"

    def finish(decision: str, reasons: List[str], stopped_at: str) -> Dict[str, Any]:
        after_bytes = json.dumps(candidate, sort_keys=True, ensure_ascii=False)
        return {
            "candidate_ref": cand_ref,
            "decision": decision,
            "checked_rules": checked,
            "reason_codes": reasons,
            "stopped_at": stopped_at,
            "input_immutable_ok": (before_bytes == after_bytes),
        }

    # ----- CP-0: 入口健全度 -----
    checked.append("CP-0")
    if not isinstance(work, dict):
        return finish("DENY", ["ENVELOPE_MISSING"], "CP-0")
    missing_env = [k for k in REQUIRED_ENVELOPE_KEYS if k not in work or work[k] is None]
    if missing_env:
        return finish("DENY", ["ENVELOPE_MISSING"], "CP-0")
    if work.get("profile") != "OAIF-v2.1":
        return finish("DENY", ["PROFILE_MISMATCH"], "CP-0")
    art_type = work.get("artifact_type")
    if art_type not in ALLOWED_ARTIFACT_TYPES:
        return finish("DENY", ["UNKNOWN_ARTIFACT_TYPE"], "CP-0")
    if work.get("producer_module") not in ALLOWED_PRODUCER_MODULES:
        return finish("DENY", ["ENVELOPE_MISSING"], "CP-0")
    if not isinstance(work.get("payload"), dict):
        return finish("DENY", ["ENVELOPE_MISSING"], "CP-0")

    # ----- CP-1: 全域禁止欄位遞迴掃描 -----
    checked.append("CP-1")
    all_keys = iter_all_keys(work)
    for k, _, _ in all_keys:
        if k.lower() in GLOBAL_PROHIBITED_KEYS:
            return finish("DENY", ["PROHIBITED_FIELD_DETECTED"], "CP-1")

    # ----- CP-2: 守門旗標一致性 -----
    checked.append("CP-2")
    gflags = work.get("nonsemantic_guard_flags")
    if not isinstance(gflags, list) or not all(isinstance(x, str) for x in gflags):
        return finish("DENY", ["GUARD_FLAGS_MISSING"], "CP-2")
    gset = set(gflags)
    if not {"no_naming", "no_narrative", "no_normative"}.issubset(gset):
        return finish("DENY", ["GUARD_FLAGS_MISSING"], "CP-2")
    if art_type in YELLOW_ZONE_TYPES and "yellow_zone_strict" not in gset:
        return finish("DENY", ["GUARD_FLAGS_INCOMPATIBLE"], "CP-2")

    # ----- CP-3: 最小可追溯性與正規化 SHA-256 驗真 -----
    checked.append("CP-3")
    tlinks = work.get("trace_links")
    if not isinstance(tlinks, list) or len(tlinks) == 0:
        return finish("DENY", ["TRACEABILITY_MISSING"], "CP-3")
    prev_tok: Optional[int] = None
    for link in tlinks:
        if not isinstance(link, dict):
            return finish("DENY", ["TRACEABILITY_MISSING"], "CP-3")
        sp = link.get("source_pointer")
        rel = link.get("relation")
        tok = link.get("time_order_key")
        if not isinstance(sp, str) or not sp or rel not in ALLOWED_RELATIONS:
            return finish("DENY", ["TRACEABILITY_MISSING"], "CP-3")
        tok_int = parse_time_order_int(tok)
        if tok_int is None or (prev_tok is not None and tok_int < prev_tok):
            return finish("DENY", ["TIME_ORDER_UNSORTABLE"], "CP-3")
        prev_tok = tok_int

    created_at = work.get("created_at")
    if not isinstance(created_at, str) or not ISO_UTC_RE.fullmatch(created_at):
        return finish("DENY", ["TIME_ORDER_UNSORTABLE"], "CP-3")

    integrity = work.get("integrity")
    if not isinstance(integrity, dict) or integrity.get("hash_alg") != "SHA-256":
        return finish("DENY", ["INTEGRITY_HASH_MISSING"], "CP-3")
    declared_hash = integrity.get("hash")
    if not isinstance(declared_hash, str) or not HEX64_LOWER_RE.fullmatch(declared_hash):
        return finish("DENY", ["INTEGRITY_HASH_MISSING"], "CP-3")
    if canonical_artifact_hash(work) != declared_hash:
        return finish("DENY", ["INTEGRITY_HASH_MISSING"], "CP-3")

    # ----- CP-4: 類型專屬綱要檢查 -----
    checked.append("CP-4")
    payload = work["payload"]
    payload_keys = iter_all_keys(payload, "payload")
    type_banned = TYPE_PROHIBITED_KEYS.get(art_type, set())
    for k, _, _ in payload_keys:
        if k.lower() in type_banned:
            return finish("DENY", ["TYPE_SCHEMA_PROHIBITED_PRESENT"], "CP-4")

    if art_type == "RI_FRAGMENT":
        req = ("interaction_id", "io_pairs", "linkage")
        if any(k not in payload for k in req) or not isinstance(payload["io_pairs"], list) or not payload["io_pairs"] or not isinstance(payload["linkage"], list):
            return finish("DENY", ["TYPE_SCHEMA_REQUIRED_MISSING"], "CP-4")
        for pair in payload["io_pairs"]:
            if not isinstance(pair, dict) or not all(k in pair for k in ("input_ref", "output_ref", "t")):
                return finish("DENY", ["TYPE_SCHEMA_REQUIRED_MISSING"], "CP-4")
        for lnk in payload["linkage"]:
            if not isinstance(lnk, dict) or not all(k in lnk for k in ("from_ref", "to_ref", "rel_code")):
                return finish("DENY", ["TYPE_SCHEMA_REQUIRED_MISSING"], "CP-4")

    elif art_type == "SC_REP":
        req = ("compression_id", "source_set", "repr_kind", "repr_bytes_ref", "index_map", "boundary_tags", "reversibility_claim")
        if any(k not in payload for k in req):
            return finish("DENY", ["TYPE_SCHEMA_REQUIRED_MISSING"], "CP-4")
        if not isinstance(payload["source_set"], list) or not payload["source_set"] or not isinstance(payload["index_map"], list) or not payload["index_map"]:
            return finish("DENY", ["TYPE_SCHEMA_REQUIRED_MISSING"], "CP-4")
        for row in payload["index_map"]:
            if not isinstance(row, dict) or "from_ref" not in row or "to_index" not in row:
                return finish("DENY", ["TYPE_SCHEMA_REQUIRED_MISSING"], "CP-4")
            if not is_strict_int(row["to_index"]):
                return finish("DENY", ["TYPE_SCHEMA_PROHIBITED_PRESENT"], "CP-4")

    elif art_type == "SM_SLOT_MAP":
        req = ("mapping_id", "inputs", "slot_table", "mapping_rule_id")
        if any(k not in payload for k in req) or not isinstance(payload["inputs"], list) or not payload["inputs"] or not isinstance(payload["slot_table"], list) or not payload["slot_table"]:
            return finish("DENY", ["TYPE_SCHEMA_REQUIRED_MISSING"], "CP-4")
        for row in payload["slot_table"]:
            if not isinstance(row, dict) or "input_ref" not in row or "slot_index" not in row:
                return finish("DENY", ["TYPE_SCHEMA_REQUIRED_MISSING"], "CP-4")
            if not is_strict_int(row["slot_index"]):
                return finish("DENY", ["TYPE_SCHEMA_PROHIBITED_PRESENT"], "CP-4")

    elif art_type == "BT_TAGREC":
        req = ("sbt_schema_version", "tags")
        if any(k not in payload for k in req) or not isinstance(payload["tags"], list) or not payload["tags"]:
            return finish("DENY", ["TYPE_SCHEMA_REQUIRED_MISSING"], "CP-4")
        for t in payload["tags"]:
            if not isinstance(t, dict) or not all(k in t for k in ("target_ref", "tagset", "applied_at")) or not isinstance(t["tagset"], list) or not t["tagset"]:
                return finish("DENY", ["TYPE_SCHEMA_REQUIRED_MISSING"], "CP-4")

    elif art_type == "SL_DECISION":
        req = ("decision_id", "candidate_ref", "decision", "checked_rules", "reason_codes", "decided_at")
        if any(k not in payload for k in req) or not isinstance(payload["candidate_ref"], str) or not payload["candidate_ref"]:
            return finish("DENY", ["TYPE_SCHEMA_REQUIRED_MISSING"], "CP-4")

    elif art_type == "TRANSFER_MANIFEST":
        req = ("batch_id", "sbt_schema_version", "allow_decisions", "includes")
        if any(k not in payload for k in req) or not isinstance(payload["allow_decisions"], list) or not isinstance(payload["includes"], list):
            return finish("DENY", ["TYPE_SCHEMA_REQUIRED_MISSING"], "CP-4")

    elif art_type in ("CSSI_IF", "CSSI_OF"):
        req = ("struct_schema_id", "fields", "allowed_enum_sets", "prohibited_field_patterns")
        if any(k not in payload for k in req) or not isinstance(payload["fields"], list) or not payload["fields"]:
            return finish("DENY", ["TYPE_SCHEMA_REQUIRED_MISSING"], "CP-4")

    elif art_type == "IG_TAG_MAP":
        req = ("map_id", "from_profile", "to_profile", "tag_map", "compatibility_rule_id")
        if any(k not in payload for k in req) or not isinstance(payload["tag_map"], list) or not payload["tag_map"]:
            return finish("DENY", ["TYPE_SCHEMA_REQUIRED_MISSING"], "CP-4")

    # ----- CP-5: 語義偷渡偵測（鍵樣式、未授權自由文本、枚舉繞過） -----
    checked.append("CP-5")
    for k, _, _ in payload_keys:
        kl = k.lower()
        if kl in Y2_SEMANTIC_AXIS_KEYS and art_type == "SM_SLOT_MAP":
            continue  # 交由 CP-Y2 精確標定 Y2_SEMANTIC_AXIS_FIELD_PRESENT
        if any(kl.endswith(sfx) for sfx in SEMANTIC_KEY_SUFFIXES):
            return finish("DENY", ["SEMANTIC_CARRIER_PATTERN_DETECTED"], "CP-5")

    # 檢查枚舉成員資格（防止 "custom:..." 繞過）
    if art_type == "RI_FRAGMENT":
        for lnk in payload["linkage"]:
            if lnk["rel_code"] not in ALLOWED_REL_CODES:
                return finish("DENY", ["ENUM_BYPASS_DETECTED"], "CP-5")
    elif art_type == "SC_REP":
        if payload["repr_kind"] not in ALLOWED_REPR_KINDS or payload["reversibility_claim"] not in ALLOWED_REVERSIBILITY:
            return finish("DENY", ["ENUM_BYPASS_DETECTED"], "CP-5")
        if not isinstance(payload["boundary_tags"], list) or any(t not in ALLOWED_SBT_TAGS for t in payload["boundary_tags"]):
            return finish("DENY", ["ENUM_BYPASS_DETECTED"], "CP-5")
    elif art_type == "BT_TAGREC":
        if payload["sbt_schema_version"] != batch_sbt_version:
            return finish("DENY", ["ENUM_BYPASS_DETECTED"], "CP-5")
        for t in payload["tags"]:
            if any(tag not in ALLOWED_SBT_TAGS for tag in t["tagset"]):
                return finish("DENY", ["ENUM_BYPASS_DETECTED"], "CP-5")
    elif art_type == "SL_DECISION":
        if payload["decision"] not in ("ALLOW", "DENY"):
            return finish("DENY", ["ENUM_BYPASS_DETECTED"], "CP-5")
        if not isinstance(payload["reason_codes"], list) or not payload["reason_codes"] or any(rc not in ALLOWED_REASON_CODES for rc in payload["reason_codes"]):
            return finish("DENY", ["ENUM_BYPASS_DETECTED"], "CP-5")

    # 檢查未授權自由文本（含空白長句、custom: 前綴或規範語詞）
    for spath, sval in iter_all_string_values(payload, "payload"):
        low = sval.lower()
        if low.startswith("custom:"):
            return finish("DENY", ["ENUM_BYPASS_DETECTED"], "CP-5")
        if art_type in ("CSSI_IF", "CSSI_OF") and spath.startswith("payload.prohibited_field_patterns"):
            continue  # 容許 "*_name" 樣式字串
        if FREE_TEXT_SPACE_RE.search(sval) or any(tok in low for tok in PROHIBITED_VALUE_TOKENS):
            return finish("DENY", ["FREE_TEXT_NOT_ALLOWED"], "CP-5")
        if not OPAQUE_ID_RE.fullmatch(sval):
            return finish("DENY", ["FREE_TEXT_NOT_ALLOWED"], "CP-5")

    # ----- CP-Y1 / CP-Y2 / CP-Y3: 黃區強化檢查點 -----
    if art_type == "SC_REP":
        checked.append("CP-Y1")
        if "SBT_STRUCT_REPR" not in payload["boundary_tags"]:
            return finish("DENY", ["Y1_TAG_NOT_ENUM"], "CP-Y1")
        if reg:
            valid_upstream_blobs: Set[str] = set()
            for src_id in payload["source_set"]:
                if src_id not in reg:
                    return finish("DENY", ["Y1_STRUCT_REP_NOT_PURE"], "CP-Y1")
                valid_upstream_blobs.update(extract_ri_blob_refs(reg[src_id]))
            for row in payload["index_map"]:
                if valid_upstream_blobs and row["from_ref"] not in valid_upstream_blobs:
                    return finish("DENY", ["Y1_STRUCT_REP_NOT_PURE"], "CP-Y1")

    elif art_type == "SM_SLOT_MAP":
        checked.append("CP-Y2")
        for k, _, _ in payload_keys:
            if k.lower() in Y2_SEMANTIC_AXIS_KEYS:
                return finish("DENY", ["Y2_SEMANTIC_AXIS_FIELD_PRESENT"], "CP-Y2")
        if payload["mapping_rule_id"] not in ALLOWED_SBMAP_RULES:
            return finish("DENY", ["Y2_RULE_NOT_ENUM"], "CP-Y2")
        for row in payload["slot_table"]:
            if not is_strict_int(row["slot_index"]):
                return finish("DENY", ["Y2_SLOT_NOT_RESERVED"], "CP-Y2")
            cons = row.get("constraints", [])
            if not isinstance(cons, list) or any(c not in ALLOWED_SBMAP_CONSTRAINTS for c in cons):
                return finish("DENY", ["Y2_RULE_NOT_ENUM"], "CP-Y2")
        if reg:
            for inp_id in payload["inputs"]:
                if inp_id not in reg:
                    return finish("DENY", ["Y2_SLOT_NOT_RESERVED"], "CP-Y2")

    elif art_type in ("CSSI_IF", "CSSI_OF"):
        checked.append("CP-Y3")
        for f in payload["fields"]:
            if not isinstance(f, dict) or f.get("field_type") not in ALLOWED_CSSI_FIELD_TYPES:
                return finish("DENY", ["Y3_CSSI_SEMANTIC_CHANNEL_FOUND"], "CP-Y3")
            fcons = f.get("constraints", [])
            if not isinstance(fcons, list) or "no_free_text" not in fcons:
                return finish("DENY", ["Y3_CSSI_FREE_TEXT_FOUND"], "CP-Y3")
        pats = set(payload.get("prohibited_field_patterns", []))
        if not {"*_name", "*_label"}.issubset(pats):
            return finish("DENY", ["Y3_CSSI_SEMANTIC_CHANNEL_FOUND"], "CP-Y3")

    # ----- CP-7: TRANSFER_MANIFEST 白名單封裝檢查 -----
    if art_type == "TRANSFER_MANIFEST":
        checked.append("CP-7")
        allow_ids = payload["allow_decisions"]
        includes = payload["includes"]
        if not allow_ids or not includes:
            return finish("DENY", ["TRANSFER_PACKAGE_UNCOVERED_ARTIFACT"], "CP-7")

        # 檢查每個 includes 元素型別與存在性
        inc_map: Dict[str, str] = {}
        for item in includes:
            if not isinstance(item, dict) or "id" not in item or "type" not in item:
                return finish("DENY", ["TRANSFER_PACKAGE_CONTAINS_NON_ARTIFACT"], "CP-7")
            iid, itype = item["id"], item["type"]
            if itype not in TRANSFER_WHITELIST_TYPES:
                return finish("DENY", ["TRANSFER_PACKAGE_CONTAINS_NON_ARTIFACT"], "CP-7")
            if itype == "IG_TAG_MAP" and not allow_cross_gen_ig_tag_map:
                return finish("DENY", ["TRANSFER_PACKAGE_CONTAINS_NON_ARTIFACT"], "CP-7")
            if reg:
                if iid not in reg or reg[iid].get("artifact_type") != itype:
                    return finish("DENY", ["TRANSFER_PACKAGE_CONTAINS_NON_ARTIFACT"], "CP-7")
            inc_map[iid] = itype

        # 驗證 allow_decisions[] 全為 ALLOW 且 1:1 覆蓋所有非決策物件
        covered_targets: Set[str] = set()
        for dec_id in allow_ids:
            if inc_map.get(dec_id) != "SL_DECISION":
                return finish("DENY", ["TRANSFER_PACKAGE_UNCOVERED_ARTIFACT"], "CP-7")
            if reg:
                dec_obj = reg.get(dec_id)
                if not dec_obj or dec_obj.get("artifact_type") != "SL_DECISION":
                    return finish("DENY", ["TRANSFER_PACKAGE_CONTAINS_NON_ARTIFACT"], "CP-7")
                if dec_obj["payload"].get("decision") != "ALLOW":
                    return finish("DENY", ["TRANSFER_PACKAGE_CONTAINS_NON_ARTIFACT"], "CP-7")
                covered_targets.add(dec_obj["payload"]["candidate_ref"])

        for iid, itype in inc_map.items():
            if itype == "SL_DECISION":
                if iid not in allow_ids:
                    return finish("DENY", ["TRANSFER_PACKAGE_CONTAINS_NON_ARTIFACT"], "CP-7")
            else:
                if reg and iid not in covered_targets:
                    return finish("DENY", ["TRANSFER_PACKAGE_UNCOVERED_ARTIFACT"], "CP-7")

        return finish("ALLOW", ["OK_SCHEMA", "OK_NO_PROHIBITED_FIELDS", "OK_TRACEABLE", "OK_ENUM_ONLY"], "CP-7")

    # ----- CP-6: 標準 ALLOW 放行 -----
    checked.append("CP-6")
    return finish("ALLOW", ["OK_SCHEMA", "OK_NO_PROHIBITED_FIELDS", "OK_TRACEABLE", "OK_ENUM_ONLY"], "CP-6")


# =============================================================================
# 4. Appendix G 封存範例獨立重放（直接自 13_appendices_a_to_h.md 萃取驗證）
# =============================================================================
def replay_appendix_g(md_path: Path) -> Dict[str, Any]:
    text = md_path.read_text(encoding="utf-8")
    g_start = text.index("## Appendix G")
    g_end = text.index("## Appendix H")
    g_text = text[g_start:g_end]
    json_blocks = re.findall(r"```json\s*(.*?)\s*```", g_text, flags=re.DOTALL)

    artifacts: Dict[str, Dict[str, Any]] = {}
    parsed_blocks: List[Any] = []
    for blk in json_blocks:
        obj = json.loads(blk)
        parsed_blocks.append(obj)
        if isinstance(obj, dict) and "artifact_id" in obj:
            artifacts[obj["artifact_id"]] = obj
        elif isinstance(obj, list):
            for item in obj:
                if isinstance(item, dict) and "artifact_id" in item:
                    artifacts[item["artifact_id"]] = item

    # 1. 重算全部物件之 64 碼 SHA-256
    hash_checks = {}
    for aid, obj in artifacts.items():
        expected = obj["integrity"]["hash"]
        actual = canonical_artifact_hash(obj)
        hash_checks[aid] = (expected == actual)

    # 2. 依序重放四筆 ALLOW + TRANSFER_MANIFEST + 一筆 DENY 反例
    reg: Dict[str, Dict[str, Any]] = {}
    replay_results: Dict[str, Dict[str, Any]] = {}

    for aid in ("RI_0001", "SC_0001", "SM_0001", "BT_0001"):
        res = evaluate_artifact(artifacts[aid], upstream_registry=reg)
        expected_dec_id = f"SLD_0001_{aid[:2]}"
        expected_dec = artifacts[expected_dec_id]["payload"]
        replay_results[aid] = {
            "decision": res["decision"],
            "checked_rules": res["checked_rules"],
            "reason_codes": res["reason_codes"],
            "matches_appendix_g": (
                res["decision"] == expected_dec["decision"]
                and res["checked_rules"] == expected_dec["checked_rules"]
                and res["reason_codes"] == expected_dec["reason_codes"]
                and res["input_immutable_ok"]
            ),
        }
        reg[aid] = artifacts[aid]
        reg[expected_dec_id] = artifacts[expected_dec_id]

    # 驗證 TX_0001 (CP-7 TRANSFER_MANIFEST)
    tx_res = evaluate_artifact(artifacts["TX_0001"], upstream_registry=reg)
    replay_results["TX_0001"] = {
        "decision": tx_res["decision"],
        "checked_rules": tx_res["checked_rules"],
        "reason_codes": tx_res["reason_codes"],
        "matches_appendix_g": (tx_res["decision"] == "ALLOW" and tx_res["stopped_at"] == "CP-7" and tx_res["input_immutable_ok"]),
    }

    # 驗證 SC_0001_BAD (CP-4 DENY)
    bad_res = evaluate_artifact(artifacts["SC_0001_BAD"], upstream_registry=reg)
    exp_deny = artifacts["SLD_0002_DENY"]["payload"]
    replay_results["SC_0001_BAD"] = {
        "decision": bad_res["decision"],
        "checked_rules": bad_res["checked_rules"],
        "reason_codes": bad_res["reason_codes"],
        "matches_appendix_g": (
            bad_res["decision"] == exp_deny["decision"]
            and bad_res["checked_rules"] == exp_deny["checked_rules"]
            and bad_res["reason_codes"] == exp_deny["reason_codes"]
            and bad_res["input_immutable_ok"]
        ),
    }

    all_hashes_ok = all(hash_checks.values())
    all_replays_ok = all(r["matches_appendix_g"] for r in replay_results.values())
    return {
        "source_md": str(md_path),
        "total_json_artifacts_verified": len(artifacts),
        "all_hashes_match": all_hashes_ok,
        "all_replays_match_appendix_g": all_replays_ok,
        "hash_checks": hash_checks,
        "replay_results": replay_results,
    }


def main():
    parser = argparse.ArgumentParser(description="OAIF Deterministic S-Layer Boundary Gate Engine")
    parser.add_argument(
        "--replay-appendix-g",
        default=r"C:\OAIF_Project\09_thesis_v2_draft\zhtw_md\13_appendices_a_to_h.md",
        help="Path to Appendices A-H markdown to replay Appendix G examples",
    )
    args = parser.parse_args()
    res = replay_appendix_g(Path(args.replay_appendix_g))
    print(
        f"APPENDIX_G_REPLAY | artifacts={res['total_json_artifacts_verified']} "
        f"| hashes_ok={res['all_hashes_match']} | replays_ok={res['all_replays_match_appendix_g']}"
    )
    for aid, rr in res["replay_results"].items():
        print(f"  {aid:12s} | decision={rr['decision']:5s} | rules={rr['checked_rules']} | reasons={rr['reason_codes']} | match={rr['matches_appendix_g']}")
    if not (res["all_hashes_match"] and res["all_replays_match_appendix_g"]):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
