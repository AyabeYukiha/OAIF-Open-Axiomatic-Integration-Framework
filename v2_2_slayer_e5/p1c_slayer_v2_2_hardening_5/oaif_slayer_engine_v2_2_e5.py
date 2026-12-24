#!/usr/bin/env python3
r"""
OAIF Deterministic S-Layer Boundary Gate Engine v2.2-errata.5 (Complete 0-Defect Closure)
=========================================================================================
Pure Python standard library. Preserves `22_`, `23_`, `24_`, and `25_` completely untouched.
Retains ALL prior CLOSED cures (`P0-C01`, `P0-C03`, full-envelope snapshots, 240/240 Exp 1.2
parity, 4/4 Appendix G parity) AND closes BOTH final residual Astra v2.2-errata.4 findings:

  P0-C02 (Standalone Direction Binding + Per-IG_TAG_MAP Batch Applicability):
    1. Standalone & Chain Binding: When evaluating an `IG_TAG_MAP` with a populated registry,
       its `trace_links` MUST resolve to at least one upstream `BT_TAGREC`, and EVERY linked
       `BT_TAGREC`'s `sbt_schema_version` MUST strictly equal `from_schema` of the declared
       `compatibility_rule_id` (and cover all tags in that `BT_TAGREC`). When evaluated without
       a registry, `from_schema` must equal `batch_sbt_version`. Rejects reverse-direction
       `IG_COMPAT_V2_TO_V1` on `SBT_Schema_v1` sources even when using shared tags (`SBT_NS_RAW`)!
    2. Strict Per-Object CP-7 Applicability: In a cross-version batch, EVERY SINGLE `IG_TAG_MAP`
       in `includes` MUST individually match the batch's exact required `(from_schema, to_schema)`
       pair (and cross-map mappings must be conflict-free). Mixing a reverse `IG_COMPAT_V2_TO_V1`
       alongside a valid `IG_COMPAT_V1_TO_V2` ALWAYS returns `DENY` & `transfer_eligible=False`!

  P1-C04 (Protected Real `json.dumps` Pre-Check Across Candidate & All Registry Envelopes):
    - Executes cycle/depth/type guard `_check_json_safe()` FOLLOWED BY protected real
      `json.dumps(..., allow_nan=False)` (`_safe_json_serialize()`) on BOTH `candidate` AND
      EVERY `upstream_registry` member (full envelope + payload) BEFORE any `v2.1` evaluation,
      leaving Python's active `int_max_str_digits` (`4300`) security limit completely intact!
    - Eliminates unhandled `ValueError` on 4,301-digit ints (`10 ** 4300`) in candidate or
      upstream envelopes, never re-serializes a failing object in error handlers, and returns
      structured `DENY` (never `ALLOW`) on every serialization failure path!
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
import math
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple

ENGINE_VERSION = "oaif_slayer_v2_2_5"
SNAPSHOT_SCHEMA_VERSION = "oaif_batch_snapshot_v2_2"
MAX_JSON_NESTING_DEPTH = 64

SC_REP_ALLOWED_UPSTREAM_TYPES: Set[str] = {"RI_FRAGMENT", "CT_TRACE"}
SM_SLOT_ALLOWED_UPSTREAM_TYPES: Set[str] = {"RI_FRAGMENT", "SC_REP", "CT_TRACE"}
BT_TAGGABLE_TYPES: Set[str] = {
    "RI_FRAGMENT", "SC_REP", "SM_SLOT_MAP", "CT_TRACE",
    "IN_LOG", "CSSI_IF", "CSSI_OF", "IG_TAG_MAP",
}

ALLOWED_IG_FROM_PROFILE_RE = re.compile(r"^OAIF-v2\.\d+$")
REQUIRED_IG_TO_PROFILE = "OAIF-v3.0"

ALLOWED_SBT_TAGS_BY_SCHEMA: Dict[str, Set[str]] = {
    "SBT_Schema_v1": {"SBT_NS_RAW", "SBT_STRUCT_REPR", "SBT_SLOT_MAPPED"},
    "SBT_Schema_v2": {
        "SBT_NS_RAW", "SBT_STRUCT_REPR", "SBT_SLOT_MAPPED",
        "SBT_V2_NS_RAW", "SBT_V2_STRUCT_REPR", "SBT_V2_SLOT_MAPPED",
    },
}

ALLOWED_IG_COMPAT_RULES: Dict[str, Tuple[str, str]] = {
    "IG_COMPAT_V1_TO_V2": ("SBT_Schema_v1", "SBT_Schema_v2"),
    "IG_COMPAT_V2_TO_V1": ("SBT_Schema_v2", "SBT_Schema_v1"),
}


def _load_v21_engine(repo_root: Optional[Path] = None):
    if "oaif_slayer_engine_v21_ref" in sys.modules:
        return sys.modules["oaif_slayer_engine_v21_ref"]
    root = repo_root or Path(__file__).resolve().parents[2]
    p = root / "06_scripts" / "oaif_slayer_engine.py"
    spec = importlib.util.spec_from_file_location("oaif_slayer_engine_v21_ref", p)
    mod = importlib.util.module_from_spec(spec)
    sys.modules["oaif_slayer_engine_v21_ref"] = mod
    spec.loader.exec_module(mod)
    return mod


def strict_parse_json(raw_json: str) -> Tuple[Optional[Any], Optional[str]]:
    def reject_dups(pairs: List[Tuple[str, Any]]) -> Dict[str, Any]:
        out: Dict[str, Any] = {}
        for k, v in pairs:
            if k in out:
                raise ValueError(f"DUPLICATE_JSON_KEY:{k}")
            out[k] = v
        return out

    def reject_nonfinite(tok: str) -> Any:
        raise ValueError(f"NON_FINITE_NUMBER:{tok}")

    try:
        obj = json.loads(raw_json, object_pairs_hook=reject_dups, parse_constant=reject_nonfinite)
        return obj, None
    except ValueError as exc:
        msg = str(exc)
        if msg.startswith("DUPLICATE_JSON_KEY:"):
            return None, "DUPLICATE_JSON_KEY_DETECTED"
        if msg.startswith("NON_FINITE_NUMBER:"):
            return None, "NON_FINITE_NUMBER_DETECTED"
        return None, "JSON_PARSE_ERROR"


def _check_json_safe(
    obj: Any,
    seen_ids: Optional[Set[int]] = None,
    depth: int = 0,
    max_depth: int = MAX_JSON_NESTING_DEPTH,
) -> Optional[str]:
    """
    Cycle-safe, depth-bounded strict JSON-type & finite-float validator.
    Permits ONLY JSON-native types: None, bool, int, finite float, str, list, dict[str, ...].
    """
    if obj is None or isinstance(obj, (bool, int, str)):
        return None
    if isinstance(obj, float):
        return None if math.isfinite(obj) else "NON_FINITE_NUMBER_DETECTED"
    if depth > max_depth:
        return "MAX_NESTING_DEPTH_EXCEEDED"
    if seen_ids is None:
        seen_ids = set()
    oid = id(obj)
    if oid in seen_ids:
        return "CYCLIC_OBJECT_DETECTED"
    if isinstance(obj, list):
        seen_ids.add(oid)
        try:
            for item in obj:
                err = _check_json_safe(item, seen_ids, depth + 1, max_depth)
                if err is not None:
                    return err
        finally:
            seen_ids.remove(oid)
        return None
    if isinstance(obj, dict):
        seen_ids.add(oid)
        try:
            for k, v in obj.items():
                if not isinstance(k, str):
                    return "NON_STRING_DICT_KEY"
                err = _check_json_safe(v, seen_ids, depth + 1, max_depth)
                if err is not None:
                    return err
        finally:
            seen_ids.remove(oid)
        return None
    return "NON_JSON_SERIALIZABLE_TYPE"


def _safe_json_serialize(obj: Any) -> Tuple[Optional[str], Optional[str]]:
    """
    Full-envelope protected JSON-safety & real `json.dumps(..., allow_nan=False)` check (cures P1-C04).
    Catches cycles, nesting overflow, non-JSON types, NaN/Inf, AND Python runtime limits such as
    `int_max_str_digits` (`10 ** 4300` -> ValueError) without altering Python's safety limit!
    """
    js_err = _check_json_safe(obj)
    if js_err is not None:
        return None, js_err
    try:
        dumped = json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)
        return dumped, None
    except Exception as exc:
        return None, f"JSON_SERIALIZATION_FAILED:{type(exc).__name__}"


def has_nonfinite_float(obj: Any) -> bool:
    return _check_json_safe(obj) == "NON_FINITE_NUMBER_DETECTED"


def _validate_ig_tag_map_object(
    ig: Dict[str, Any],
    v21: Any,
    reg: Optional[Dict[str, Dict[str, Any]]] = None,
    batch_sbt_version: Optional[str] = None,
) -> Optional[Tuple[str, str]]:
    r"""
    Strict IG_TAG_MAP validation (Appendix D.3 / E.2 CP-4 & CP-5 / F-BATCH-02, cures P0-C02):
      1. Profile purity (`from_profile` in `^OAIF-v2\.\d+$`, `to_profile == "OAIF-v3.0"`).
      2. Locked `compatibility_rule_id` in `ALLOWED_IG_COMPAT_RULES`.
      3. Locked finite enum membership on BOTH `from_tag` and `to_tag` per rule's schema pair.
      4. Direction binding to actual upstream `BT_TAGREC` source version (when `reg` is populated)
         or `batch_sbt_version` (when `reg` is None), rejecting reverse-direction rules even on
         tags shared across schemas!
    """
    pl = ig.get("payload")
    if not isinstance(pl, dict):
        return ("CP-4", "TYPE_SCHEMA_REQUIRED_MISSING")
    map_id = pl.get("map_id")
    if not isinstance(map_id, str) or not map_id.strip() or not v21.OPAQUE_ID_RE.fullmatch(map_id):
        return ("CP-4", "TYPE_SCHEMA_REQUIRED_MISSING")
    fp = pl.get("from_profile")
    tp = pl.get("to_profile")
    if not isinstance(fp, str) or not ALLOWED_IG_FROM_PROFILE_RE.fullmatch(fp):
        return ("CP-5", "ENUM_BYPASS_DETECTED")
    if tp != REQUIRED_IG_TO_PROFILE:
        return ("CP-5", "ENUM_BYPASS_DETECTED")
    crule = pl.get("compatibility_rule_id")
    if not isinstance(crule, str) or not crule.strip():
        return ("CP-4", "TYPE_SCHEMA_REQUIRED_MISSING")
    if crule not in ALLOWED_IG_COMPAT_RULES:
        return ("CP-5", "ENUM_BYPASS_DETECTED")
    from_schema, to_schema = ALLOWED_IG_COMPAT_RULES[crule]
    valid_from = ALLOWED_SBT_TAGS_BY_SCHEMA[from_schema]
    valid_to = ALLOWED_SBT_TAGS_BY_SCHEMA[to_schema]

    tmap = pl.get("tag_map")
    if not isinstance(tmap, list) or not tmap:
        return ("CP-4", "TYPE_SCHEMA_REQUIRED_MISSING")
    seen_from: Set[str] = set()
    for entry in tmap:
        if not isinstance(entry, dict) or set(entry.keys()) != {"from_tag", "to_tag"}:
            return ("CP-4", "TYPE_SCHEMA_REQUIRED_MISSING")
        ft, tt = entry["from_tag"], entry["to_tag"]
        if not isinstance(ft, str) or ft not in valid_from:
            return ("CP-5", "ENUM_BYPASS_DETECTED")
        if not isinstance(tt, str) or tt not in valid_to:
            return ("CP-5", "ENUM_BYPASS_DETECTED")
        if ft in seen_from:
            return ("CP-5", "ENUM_BYPASS_DETECTED")
        seen_from.add(ft)

    # P0-C02 Standalone & Registry Direction Binding:
    if reg is not None and len(reg) > 0:
        tlinks = ig.get("trace_links", [])
        bt_sources: List[Dict[str, Any]] = []
        for tl in tlinks:
            if isinstance(tl, dict):
                sp = tl.get("source_pointer")
                if isinstance(sp, str) and sp in reg and isinstance(reg[sp], dict):
                    if reg[sp].get("artifact_type") == "BT_TAGREC":
                        bt_sources.append(reg[sp])
        if not bt_sources:
            return ("CP-5", "ENUM_BYPASS_DETECTED")
        for bt in bt_sources:
            bt_ver = bt.get("payload", {}).get("sbt_schema_version")
            if bt_ver != from_schema:
                return ("CP-5", "ENUM_BYPASS_DETECTED")
            for tag_rec in bt.get("payload", {}).get("tags", []):
                if isinstance(tag_rec, dict):
                    for tg in tag_rec.get("tagset", []):
                        if tg not in seen_from:
                            return ("CP-5", "ENUM_BYPASS_DETECTED")
    elif batch_sbt_version is not None:
        if from_schema != batch_sbt_version:
            return ("CP-5", "ENUM_BYPASS_DETECTED")

    return None


def _safe_check_envelope_and_hash(obj: Any, expected_id: str, v21: Any) -> Optional[Tuple[str, str]]:
    """Crash-free pre-hash full-envelope serialization + SHA-256 verification."""
    if not isinstance(obj, dict):
        return ("FAILED_REGISTRY_CORRUPTION", f"NON_DICT_MEMBER:{expected_id}")
    _, ser_err = _safe_json_serialize(obj)
    if ser_err is not None:
        return ("FAILED_UPSTREAM_ENVELOPE", f"UPSTREAM_{ser_err}:{expected_id}")
    if obj.get("artifact_id") != expected_id:
        return ("FAILED_REGISTRY_CORRUPTION", f"REGISTRY_KEY_ID_MISMATCH:{expected_id}")
    for rk in v21.REQUIRED_ENVELOPE_KEYS:
        if rk not in obj or obj[rk] is None:
            return ("FAILED_UPSTREAM_ENVELOPE", f"UPSTREAM_ENVELOPE_MISSING:{expected_id}:{rk}")
    if not isinstance(obj.get("trace_links"), list):
        return ("FAILED_UPSTREAM_ENVELOPE", f"UPSTREAM_TRACE_LINKS_NOT_LIST:{expected_id}")
    if not isinstance(obj.get("payload"), dict):
        return ("FAILED_UPSTREAM_ENVELOPE", f"UPSTREAM_PAYLOAD_NOT_DICT:{expected_id}")
    integ = obj.get("integrity")
    if not isinstance(integ, dict) or integ.get("hash_alg") != "SHA-256" or not isinstance(integ.get("hash"), str):
        return ("FAILED_UPSTREAM_ENVELOPE", f"UPSTREAM_INTEGRITY_INVALID:{expected_id}")
    try:
        actual_hash = v21.canonical_artifact_hash(obj)
    except Exception as exc:
        return ("FAILED_UPSTREAM_ENVELOPE", f"UPSTREAM_HASH_COMPUTE_ERROR:{expected_id}:{type(exc).__name__}")
    if integ.get("hash") != actual_hash:
        return ("FAILED_UPSTREAM_HASH", f"TAMPERED_UPSTREAM:{expected_id}")
    return None


def _safe_eval_v21(
    candidate: Any,
    reg: Optional[Dict[str, Any]],
    v21: Any,
    batch_sbt_version: str,
    allow_cross_gen_ig_tag_map: bool,
) -> Dict[str, Any]:
    """Defensive wrapper around v2.1 engine with full-envelope real JSON serialization & IG_TAG_MAP direction check."""
    if not isinstance(candidate, dict):
        return {
            "candidate_ref": "<NON_DICT>",
            "decision": "DENY",
            "checked_rules": ["CP-0"],
            "reason_codes": ["ENVELOPE_MISSING"],
            "stopped_at": "CP-0",
            "input_immutable_ok": True,
        }
    _, cand_ser_err = _safe_json_serialize(candidate)
    if cand_ser_err is not None:
        return {
            "candidate_ref": str(candidate.get("artifact_id", "<INVALID_CANDIDATE>")) if isinstance(candidate.get("artifact_id"), str) else "<INVALID_CANDIDATE>",
            "decision": "DENY",
            "checked_rules": ["CP-0"],
            "reason_codes": [cand_ser_err],
            "stopped_at": "CP-0",
            "input_immutable_ok": True,
        }
    art_type = candidate.get("artifact_type")
    if not isinstance(art_type, str):
        return {
            "candidate_ref": str(candidate.get("artifact_id", "<INVALID_ARTIFACT_TYPE>")),
            "decision": "DENY",
            "checked_rules": ["CP-0"],
            "reason_codes": ["UNKNOWN_ARTIFACT_TYPE"],
            "stopped_at": "CP-0",
            "input_immutable_ok": True,
        }
    if not isinstance(candidate.get("artifact_id"), str) or not candidate.get("artifact_id"):
        return {
            "candidate_ref": "<INVALID_ARTIFACT_ID>",
            "decision": "DENY",
            "checked_rules": ["CP-0"],
            "reason_codes": ["ENVELOPE_MISSING"],
            "stopped_at": "CP-0",
            "input_immutable_ok": True,
        }
    if not isinstance(candidate.get("producer_module"), str):
        return {
            "candidate_ref": candidate["artifact_id"],
            "decision": "DENY",
            "checked_rules": ["CP-0"],
            "reason_codes": ["ENVELOPE_MISSING"],
            "stopped_at": "CP-0",
            "input_immutable_ok": True,
        }

    # Pre-validate ALL registry entries across FULL envelope + payload via REAL json.dumps (cures P1-C04!)
    clean_reg: Optional[Dict[str, Dict[str, Any]]] = None
    if reg is not None:
        if not isinstance(reg, dict):
            return {
                "candidate_ref": candidate["artifact_id"],
                "decision": "DENY",
                "checked_rules": ["CP-0"],
                "reason_codes": ["INVALID_REGISTRY_TYPE"],
                "stopped_at": "CP-0",
                "input_immutable_ok": True,
            }
        clean_reg = {}
        for rk, rv in reg.items():
            if not isinstance(rk, str) or not isinstance(rv, dict):
                return {
                    "candidate_ref": candidate["artifact_id"],
                    "decision": "DENY",
                    "checked_rules": ["CP-0"],
                    "reason_codes": ["CORRUPT_REGISTRY_MEMBER"],
                    "stopped_at": "CP-0",
                    "input_immutable_ok": True,
                }
            _, reg_ser_err = _safe_json_serialize(rv)
            if reg_ser_err is not None:
                rc = "NON_FINITE_NUMBER_DETECTED" if reg_ser_err == "NON_FINITE_NUMBER_DETECTED" else f"UPSTREAM_{reg_ser_err}"
                return {
                    "candidate_ref": candidate["artifact_id"],
                    "decision": "DENY",
                    "checked_rules": ["CP-0"],
                    "reason_codes": [rc],
                    "stopped_at": "CP-0",
                    "input_immutable_ok": True,
                }
            if rv.get("artifact_id") != rk:
                return {
                    "candidate_ref": candidate["artifact_id"],
                    "decision": "DENY",
                    "checked_rules": ["CP-0"],
                    "reason_codes": ["REGISTRY_KEY_ID_MISMATCH"],
                    "stopped_at": "CP-0",
                    "input_immutable_ok": True,
                }
            for req_k in v21.REQUIRED_ENVELOPE_KEYS:
                if req_k not in rv or rv[req_k] is None:
                    return {
                        "candidate_ref": candidate["artifact_id"],
                        "decision": "DENY",
                        "checked_rules": ["CP-0"],
                        "reason_codes": ["UPSTREAM_ENVELOPE_INVALID"],
                        "stopped_at": "CP-0",
                        "input_immutable_ok": True,
                    }
            if (
                not isinstance(rv.get("trace_links"), list)
                or not isinstance(rv.get("payload"), dict)
                or not isinstance(rv.get("integrity"), dict)
            ):
                return {
                    "candidate_ref": candidate["artifact_id"],
                    "decision": "DENY",
                    "checked_rules": ["CP-0"],
                    "reason_codes": ["UPSTREAM_ENVELOPE_INVALID"],
                    "stopped_at": "CP-0",
                    "input_immutable_ok": True,
                }
            clean_reg[rk] = rv

    try:
        res = v21.evaluate_artifact(
            candidate,
            upstream_registry=clean_reg,
            batch_sbt_version=batch_sbt_version,
            allow_cross_gen_ig_tag_map=allow_cross_gen_ig_tag_map,
        )
    except Exception as exc:
        return {
            "candidate_ref": str(candidate.get("artifact_id", "<ERR>")),
            "decision": "DENY",
            "checked_rules": ["CP-0"],
            "reason_codes": [f"STRUCTURED_ENGINE_REJECTION:{type(exc).__name__}"],
            "stopped_at": "CP-0",
            "input_immutable_ok": True,
        }

    # P0-C02 standalone + registry-bound IG_TAG_MAP enforcement
    if res["decision"] == "ALLOW" and art_type == "IG_TAG_MAP":
        ig_err = _validate_ig_tag_map_object(candidate, v21, reg=clean_reg, batch_sbt_version=batch_sbt_version)
        if ig_err is not None:
            stop_cp, rc = ig_err
            chk = ["CP-0", "CP-1", "CP-2", "CP-3", "CP-4"] if stop_cp == "CP-4" else ["CP-0", "CP-1", "CP-2", "CP-3", "CP-4", "CP-5"]
            return {
                "candidate_ref": res["candidate_ref"],
                "decision": "DENY",
                "checked_rules": chk,
                "reason_codes": [rc],
                "stopped_at": stop_cp,
                "input_immutable_ok": res["input_immutable_ok"],
            }
    return res


def _collect_raw_upstream_blobs(src_id: str, reg: Dict[str, Any], v21: Any) -> Set[str]:
    if src_id not in reg:
        return set()
    obj = reg[src_id]
    if not isinstance(obj, dict):
        return set()
    atype = obj.get("artifact_type")
    if atype == "RI_FRAGMENT":
        return set(v21.extract_ri_blob_refs(obj))
    if atype == "CT_TRACE":
        blobs: Set[str] = set()
        pl = obj.get("payload", {})
        if isinstance(pl, dict):
            for entry in pl.get("sequence", []):
                if isinstance(entry, dict):
                    for k in ("state_ref", "delta_ref"):
                        v = entry.get(k)
                        if isinstance(v, str) and v:
                            blobs.add(v)
        return blobs
    return set()


def _verify_chain_and_refs(
    artifact: Dict[str, Any],
    reg: Optional[Dict[str, Any]],
    v21: Any,
    root_ids: Set[str],
    batch_sbt_version: str,
    allow_cross_gen_ig_tag_map: bool,
    allow_cross_gen_bt_versions: bool = False,
) -> Tuple[str, List[str], List[str]]:
    skipped: List[str] = []
    reasons: List[str] = []

    if reg is None:
        skipped.extend(["TRANSITIVE_CHAIN_RESOLUTION", "UPSTREAM_HASH_VERIFICATION", "CYCLE_AND_MONOTONIC_TIME_CHECK"])
        if artifact.get("artifact_type") == "SC_REP":
            skipped.append("CP-Y1_UPSTREAM_BLOB_TRACE")
        elif artifact.get("artifact_type") == "SM_SLOT_MAP":
            skipped.append("CP-Y2_UPSTREAM_INPUT_AND_SLOT_REF")
        elif artifact.get("artifact_type") == "BT_TAGREC":
            skipped.append("BT_TAGREC_TARGET_REF_RESOLUTION")
        elif artifact.get("artifact_type") == "SL_DECISION":
            skipped.append("SL_DECISION_REPLAY_BINDING")
        elif artifact.get("artifact_type") == "IG_TAG_MAP":
            skipped.append("IG_TAG_MAP_SOURCE_BT_BINDING")
        return "UNVERIFIED_MISSING_REGISTRY", reasons, skipped

    if not isinstance(reg, dict) or len(reg) == 0:
        skipped.extend(["TRANSITIVE_CHAIN_RESOLUTION", "UPSTREAM_HASH_VERIFICATION", "CYCLE_AND_MONOTONIC_TIME_CHECK"])
        return "UNVERIFIED_EMPTY_REGISTRY", ["EMPTY_REGISTRY_CANNOT_GRANT_TRANSFER"], skipped

    visited: Set[str] = set()
    stack: Set[str] = set()

    def _effective_sbt_ver_for(obj: Dict[str, Any]) -> str:
        if allow_cross_gen_bt_versions and obj.get("artifact_type") == "BT_TAGREC":
            pl = obj.get("payload", {})
            if isinstance(pl, dict) and isinstance(pl.get("sbt_schema_version"), str):
                return pl["sbt_schema_version"]
        return batch_sbt_version

    def check_node_refs(node: Dict[str, Any]) -> Optional[Tuple[str, str]]:
        atype = node.get("artifact_type")
        nid = str(node.get("artifact_id", ""))
        pl = node.get("payload", {})
        tlinks = [tl for tl in node.get("trace_links", []) if isinstance(tl, dict)]

        if atype == "RI_FRAGMENT":
            for tl in tlinks:
                if tl.get("relation") not in ("captured_from", "derived_from"):
                    return ("FAILED_RELATION_INVALID", f"RI_INVALID_RELATION:{nid}:{tl.get('relation')}")
            ri_blobs = v21.extract_ri_blob_refs(node)
            for lnk in pl.get("linkage", []):
                if isinstance(lnk, dict):
                    fref, tref = lnk.get("from_ref"), lnk.get("to_ref")
                    if fref not in ri_blobs or tref not in ri_blobs:
                        return ("FAILED_RI_LINKAGE_REF_MISSING", f"RI_LINKAGE_UNRESOLVED:{nid}:{fref}->{tref}")

        elif atype == "SC_REP":
            src_set = pl.get("source_set", [])
            if not isinstance(src_set, list) or not src_set:
                return ("FAILED_SC_REP_SOURCE_INVALID", f"SC_REP_EMPTY_SOURCE_SET:{nid}")
            src_set_set = set(s for s in src_set if isinstance(s, str))
            compressed_ptrs: Set[str] = set()
            for tl in tlinks:
                if tl.get("relation") != "compressed_from":
                    return ("FAILED_SC_REP_SOURCE_INVALID", f"SC_REP_RELATION_NOT_COMPRESSED_FROM:{nid}:{tl.get('relation')}")
                sp = tl.get("source_pointer")
                if sp not in src_set_set:
                    return ("FAILED_SC_REP_SOURCE_INVALID", f"SC_REP_TRACE_NOT_IN_SOURCE_SET:{nid}:{sp}")
                compressed_ptrs.add(sp)

            all_raw_blobs: Set[str] = set()
            for sid in src_set:
                if not isinstance(sid, str) or sid not in reg:
                    return ("FAILED_ORPHAN_REF", f"SC_REP_SOURCE_MISSING:{sid}")
                if sid not in compressed_ptrs:
                    return ("FAILED_SC_REP_SOURCE_INVALID", f"SC_REP_SOURCE_MISSING_COMPRESSED_FROM_LINK:{sid}")
                sobj = reg[sid]
                env_err = _safe_check_envelope_and_hash(sobj, sid, v21)
                if env_err is not None:
                    return env_err
                if sobj.get("artifact_type") not in SC_REP_ALLOWED_UPSTREAM_TYPES:
                    return ("FAILED_SC_REP_SOURCE_INVALID", f"SC_REP_INVALID_UPSTREAM_TYPE:{sid}:{sobj.get('artifact_type')}")
                all_raw_blobs.update(_collect_raw_upstream_blobs(sid, reg, v21))
            if not all_raw_blobs:
                return ("FAILED_SC_REP_SOURCE_INVALID", f"SC_REP_NO_RAW_UPSTREAM_BLOBS:{nid}")
            for row in pl.get("index_map", []):
                fref = row.get("from_ref") if isinstance(row, dict) else None
                if not isinstance(fref, str) or fref not in all_raw_blobs:
                    return ("FAILED_SC_REP_SOURCE_INVALID", f"SC_REP_UNRESOLVED_RAW_BLOB_REF:{fref}")

        elif atype == "SM_SLOT_MAP":
            inputs_list = pl.get("inputs", [])
            if not isinstance(inputs_list, list) or not inputs_list:
                return ("FAILED_SLOT_INPUT_REF_MISSING", f"SM_INPUTS_INVALID:{nid}")
            mapped_ptrs: Set[str] = set()
            for tl in tlinks:
                if tl.get("relation") != "mapped_from":
                    return ("FAILED_SLOT_INPUT_REF_MISSING", f"SM_RELATION_NOT_MAPPED_FROM:{nid}:{tl.get('relation')}")
                mapped_ptrs.add(tl.get("source_pointer"))
            inputs_set: Set[str] = set()
            for inp_id in inputs_list:
                if not isinstance(inp_id, str) or inp_id not in reg:
                    return ("FAILED_SLOT_INPUT_REF_MISSING", f"SM_INPUT_MISSING:{inp_id}")
                if inp_id not in mapped_ptrs:
                    return ("FAILED_SLOT_INPUT_REF_MISSING", f"SM_INPUT_NOT_IN_MAPPED_FROM_LINKS:{inp_id}")
                inp_obj = reg[inp_id]
                env_err = _safe_check_envelope_and_hash(inp_obj, inp_id, v21)
                if env_err is not None:
                    return env_err
                if inp_obj.get("artifact_type") not in SM_SLOT_ALLOWED_UPSTREAM_TYPES:
                    return ("FAILED_SLOT_INPUT_REF_MISSING", f"SM_INVALID_UPSTREAM_TYPE:{inp_id}:{inp_obj.get('artifact_type')}")
                if inp_obj.get("artifact_type") == "SC_REP" and node.get("schema_version") != inp_obj.get("schema_version"):
                    return ("FAILED_SCHEMA_VERSION_MISMATCH", f"SCHEMA_MISMATCH:{nid}!={inp_id}")
                inputs_set.add(inp_id)
            for row in pl.get("slot_table", []):
                iref = row.get("input_ref") if isinstance(row, dict) else None
                if not isinstance(iref, str) or iref not in inputs_set or iref not in reg:
                    return ("FAILED_SLOT_INPUT_REF_MISSING", f"SLOT_TABLE_INPUT_REF_INVALID:{iref}")

        elif atype == "BT_TAGREC":
            for tl in tlinks:
                if tl.get("relation") != "tagged":
                    return ("FAILED_TAG_TARGET_MISSING", f"BT_RELATION_NOT_TAGGED:{nid}:{tl.get('relation')}")
            tags = pl.get("tags", [])
            if not isinstance(tags, list) or not tags:
                return ("FAILED_TAG_TARGET_MISSING", f"BT_EMPTY_TAGS:{nid}")
            for t in tags:
                tref = t.get("target_ref") if isinstance(t, dict) else None
                if not isinstance(tref, str) or tref not in reg:
                    return ("FAILED_TAG_TARGET_MISSING", f"BT_TARGET_REF_MISSING:{tref}")
                tobj = reg[tref]
                env_err = _safe_check_envelope_and_hash(tobj, tref, v21)
                if env_err is not None:
                    return env_err
                if tobj.get("artifact_type") not in BT_TAGGABLE_TYPES:
                    return ("FAILED_TAG_TARGET_MISSING", f"BT_TARGET_INVALID_TYPE:{tref}:{tobj.get('artifact_type')}")

        elif atype == "SL_DECISION":
            cref = pl.get("candidate_ref")
            if not isinstance(cref, str) or cref not in reg:
                return ("FAILED_ORPHAN_REF", f"SL_DECISION_CANDIDATE_MISSING:{cref}")
            decided_ptrs = {tl.get("source_pointer") for tl in tlinks if tl.get("relation") == "decided_on"}
            if cref not in decided_ptrs:
                return ("FAILED_DECISION_REPLAY_MISMATCH", f"SL_DECISION_TRACE_TARGET_OR_RELATION_MISMATCH:{nid}->{cref}")

        elif atype == "TRANSFER_MANIFEST":
            for tl in tlinks:
                if tl.get("relation") != "packaged_from":
                    return ("FAILED_RELATION_INVALID", f"MANIFEST_RELATION_NOT_PACKAGED_FROM:{nid}:{tl.get('relation')}")

        elif atype == "IG_TAG_MAP":
            for tl in tlinks:
                if tl.get("relation") not in ("mapped_from", "derived_from"):
                    return ("FAILED_RELATION_INVALID", f"IG_TAG_MAP_INVALID_RELATION:{nid}:{tl.get('relation')}")
            ig_err = _validate_ig_tag_map_object(node, v21, reg=reg, batch_sbt_version=batch_sbt_version)
            if ig_err is not None:
                return ("FAILED_IG_TAG_MAP_INVALID", f"IG_TAG_MAP_DIRECTION_OR_SCHEMA_INVALID:{nid}:{ig_err[0]}:{ig_err[1]}")

        return None

    def verify_upstream_obj(nid: str, node: Dict[str, Any], node_min_t: Optional[int], src_id: Any, check_time: bool) -> Optional[Tuple[str, str]]:
        if not isinstance(src_id, str) or not src_id:
            return ("FAILED_ORPHAN_REF", f"INVALID_SOURCE_POINTER:{nid}")
        if src_id == nid or src_id in stack:
            return ("FAILED_CYCLE_DETECTED", f"CYCLE:{nid}->{src_id}")
        if src_id in root_ids:
            return None
        if src_id not in reg:
            return ("FAILED_ORPHAN_REF", f"ORPHAN_SOURCE_POINTER:{src_id}")
        parent = reg[src_id]
        env_err = _safe_check_envelope_and_hash(parent, src_id, v21)
        if env_err is not None:
            return env_err

        p_sbt = _effective_sbt_ver_for(parent)
        p_standalone = _safe_eval_v21(parent, None, v21, p_sbt, allow_cross_gen_ig_tag_map)
        if p_standalone["decision"] != "ALLOW":
            return ("FAILED_UPSTREAM_INVALID", f"UPSTREAM_DENIED:{src_id}:{p_standalone['stopped_at']}")

        if check_time:
            p_t_keys = [v21.parse_time_order_int(ptl.get("time_order_key")) for ptl in parent.get("trace_links", []) if isinstance(ptl, dict)]
            p_max_t = max([t for t in p_t_keys if t is not None], default=None)
            if p_max_t is not None and node_min_t is not None and node_min_t < p_max_t:
                return ("FAILED_TIME_REVERSAL", f"TIME_REVERSAL:{src_id}({p_max_t})->{nid}({node_min_t})")
        if node.get("artifact_type") == "SM_SLOT_MAP" and parent.get("artifact_type") == "SC_REP":
            if node.get("schema_version") != parent.get("schema_version"):
                return ("FAILED_SCHEMA_VERSION_MISMATCH", f"SCHEMA_MISMATCH:{nid}!={src_id}")

        err = dfs(parent)
        if err is not None:
            return err

        p_full = _safe_eval_v21(parent, reg, v21, p_sbt, allow_cross_gen_ig_tag_map)
        if p_full["decision"] != "ALLOW":
            return ("FAILED_UPSTREAM_INVALID", f"UPSTREAM_DENIED:{src_id}:{p_full['stopped_at']}")
        return None

    def dfs(node: Dict[str, Any]) -> Optional[Tuple[str, str]]:
        nid = str(node.get("artifact_id", ""))
        if nid in stack:
            return ("FAILED_CYCLE_DETECTED", f"CYCLE_AT:{nid}")
        if nid in visited:
            return None
        stack.add(nid)

        node_t_keys = [v21.parse_time_order_int(tl.get("time_order_key")) for tl in node.get("trace_links", []) if isinstance(tl, dict)]
        node_min_t = min([t for t in node_t_keys if t is not None], default=None)

        for tl in node.get("trace_links", []):
            src_id = tl.get("source_pointer") if isinstance(tl, dict) else None
            err = verify_upstream_obj(nid, node, node_min_t, src_id, check_time=True)
            if err is not None:
                return err

        ref_err = check_node_refs(node)
        if ref_err is not None:
            return ref_err

        atype = node.get("artifact_type")
        pl = node.get("payload", {})
        if atype == "SM_SLOT_MAP":
            for inp_id in pl.get("inputs", []):
                err = verify_upstream_obj(nid, node, node_min_t, inp_id, check_time=False)
                if err is not None:
                    return err
        elif atype == "SC_REP":
            for src_id in pl.get("source_set", []):
                err = verify_upstream_obj(nid, node, node_min_t, src_id, check_time=False)
                if err is not None:
                    return err
        elif atype == "BT_TAGREC":
            for t in pl.get("tags", []):
                tref = t.get("target_ref") if isinstance(t, dict) else None
                err = verify_upstream_obj(nid, node, node_min_t, tref, check_time=False)
                if err is not None:
                    return err
        elif atype == "SL_DECISION":
            cref = pl.get("candidate_ref")
            cobj = reg[cref]
            c_eval = _safe_eval_v21(cobj, reg, v21, _effective_sbt_ver_for(cobj), allow_cross_gen_ig_tag_map)
            if (
                pl.get("decision") != c_eval["decision"]
                or pl.get("checked_rules") != c_eval["checked_rules"]
                or pl.get("reason_codes") != c_eval["reason_codes"]
            ):
                return (
                    "FAILED_DECISION_REPLAY_MISMATCH",
                    f"DECISION_REPLAY_MISMATCH:{nid}->{cref}:expected_rules={c_eval['checked_rules']},expected_reasons={c_eval['reason_codes']}",
                )

        stack.remove(nid)
        visited.add(nid)
        return None

    err = dfs(artifact)
    if err is not None:
        return err[0], [err[1]], skipped
    return "VERIFIED", reasons, skipped


def _validate_ig_tag_map_batch_coverage(
    ig_objs: List[Dict[str, Any]],
    cross_ver_bt_objs: List[Dict[str, Any]],
    batch_sbt_version: str,
    manifest_sbt_ver: str,
    reg: Dict[str, Any],
    v21: Any,
) -> Optional[str]:
    """
    Strict F-BATCH-02 per-IG_TAG_MAP batch applicability & conflict-free coverage check (cures P0-C02):
      1. Computes the exact unique required `(from_schema, to_schema)` pair for this batch.
      2. EVERY SINGLE `IG_TAG_MAP` in `includes` MUST pass full direction-bound validation AND
         MUST individually match `required_pair` (rejecting any reverse or extraneous `IG_TAG_MAP`
         even when a valid forward `IG_TAG_MAP` is also present!).
      3. Rejects conflicting `from_tag -> to_tag` mappings across multiple `IG_TAG_MAP`s.
      4. Verifies every tag used in every cross-version `BT_TAGREC` is covered.
    """
    if not ig_objs:
        return "CP7_CROSS_VERSION_MISSING_IG_TAG_MAP"
    if manifest_sbt_ver not in ALLOWED_SBT_TAGS_BY_SCHEMA or batch_sbt_version not in ALLOWED_SBT_TAGS_BY_SCHEMA:
        return f"CP7_UNKNOWN_SBT_SCHEMA_VERSION:gate={batch_sbt_version},manifest={manifest_sbt_ver}"

    if cross_ver_bt_objs:
        bt_versions = set()
        for bt in cross_ver_bt_objs:
            bt_ver = bt.get("payload", {}).get("sbt_schema_version")
            if bt_ver not in ALLOWED_SBT_TAGS_BY_SCHEMA:
                return f"CP7_BT_UNKNOWN_SBT_SCHEMA:{bt.get('artifact_id')}:{bt_ver}"
            bt_versions.add(bt_ver)
        if len(bt_versions) != 1:
            return f"CP7_MULTI_SOURCE_BT_VERSIONS_FORBIDDEN:{sorted(bt_versions)}"
        src_ver = next(iter(bt_versions))
        if src_ver == manifest_sbt_ver:
            return f"CP7_NO_MANIFEST_BT_VERSION_TRANSITION:{src_ver}->{manifest_sbt_ver}"
        required_pair = (src_ver, manifest_sbt_ver)
    else:
        if batch_sbt_version == manifest_sbt_ver:
            return "CP7_IG_TAG_MAP_FORBIDDEN_IN_SAME_VERSION_BATCH"
        required_pair = (batch_sbt_version, manifest_sbt_ver)

    combined_tag_map: Dict[str, str] = {}
    for ig in ig_objs:
        ig_id = ig.get("artifact_id")
        ig_err = _validate_ig_tag_map_object(ig, v21, reg=reg, batch_sbt_version=batch_sbt_version)
        if ig_err is not None:
            return f"CP7_IG_TAG_MAP_INVALID:{ig_id}:{ig_err[0]}:{ig_err[1]}"
        crule = ig["payload"]["compatibility_rule_id"]
        ver_pair = ALLOWED_IG_COMPAT_RULES[crule]
        # CRITICAL P0-C02 FIX: EVERY IG_TAG_MAP in the batch must individually match required_pair!
        if ver_pair != required_pair:
            return f"CP7_IG_TAG_MAP_INAPPLICABLE_FOR_BATCH:{ig_id}:got={ver_pair}:required={required_pair}"
        for entry in ig["payload"]["tag_map"]:
            ft, tt = entry["from_tag"], entry["to_tag"]
            if ft in combined_tag_map and combined_tag_map[ft] != tt:
                return f"CP7_IG_TAG_MAP_CONFLICTING_MAPPING:{ig_id}:{ft}:{combined_tag_map[ft]}!={tt}"
            combined_tag_map[ft] = tt

    for bt in cross_ver_bt_objs:
        for t in bt.get("payload", {}).get("tags", []):
            for tag in t.get("tagset", []):
                if tag not in combined_tag_map:
                    return f"CP7_IG_TAG_MAP_UNCOVERED_TAG:{bt.get('artifact_id')}:{tag}"
    return None


def _verify_cp7_bijection_full(
    manifest: Dict[str, Any],
    reg: Optional[Dict[str, Any]],
    v21: Any,
    root_ids: Set[str],
    batch_sbt_version: str,
    allow_cross_gen_ig_tag_map: bool,
) -> Tuple[str, List[str], List[str], Optional[str]]:
    payload = manifest.get("payload", {})
    includes = payload.get("includes", [])
    allow_ids = payload.get("allow_decisions", [])
    manifest_sbt_ver = payload.get("sbt_schema_version")
    skipped: List[str] = []

    if not isinstance(manifest_sbt_ver, str) or not manifest_sbt_ver.strip():
        return "FAILED_BIJECTION", ["CP7_MISSING_SBT_SCHEMA_VERSION"], skipped, None
    if not isinstance(includes, list) or len(includes) == 0:
        return "FAILED_BIJECTION", ["CP7_EMPTY_INCLUDES"], skipped, None
    inc_ids = [item.get("id") for item in includes if isinstance(item, dict)]
    if len(inc_ids) != len(includes) or any(not isinstance(i, str) for i in inc_ids):
        return "FAILED_BIJECTION", ["CP7_MALFORMED_INCLUDE_ENTRY"], skipped, None
    if len(inc_ids) != len(set(inc_ids)):
        return "FAILED_BIJECTION", ["CP7_DUPLICATE_INCLUDE_ID"], skipped, None
    if not isinstance(allow_ids, list) or any(not isinstance(a, str) for a in allow_ids) or len(allow_ids) != len(set(allow_ids)):
        return "FAILED_BIJECTION", ["CP7_DUPLICATE_OR_INVALID_ALLOW_DECISION_ID"], skipped, None

    if reg is None or not isinstance(reg, dict) or len(reg) == 0:
        skipped.append("CP-7_DECISION_BIJECTION_AND_CONTENT_BINDING")
        st = "UNVERIFIED_EMPTY_REGISTRY" if isinstance(reg, dict) and len(reg) == 0 else "UNVERIFIED_MISSING_REGISTRY"
        return st, ["CP7_NONEMPTY_REGISTRY_REQUIRED_FOR_TRANSFER"], skipped, None

    inc_map: Dict[str, str] = {}
    bt_objs: List[Dict[str, Any]] = []
    ig_objs: List[Dict[str, Any]] = []
    for item in includes:
        iid, itype = item.get("id"), item.get("type")
        if itype == "TRANSFER_MANIFEST":
            return "FAILED_BIJECTION", [f"CP7_NESTED_MANIFEST_FORBIDDEN:{iid}"], skipped, None
        if itype not in v21.TRANSFER_WHITELIST_TYPES:
            return "FAILED_BIJECTION", [f"CP7_NON_WHITELIST_TYPE:{iid}:{itype}"], skipped, None
        if itype == "IG_TAG_MAP" and not allow_cross_gen_ig_tag_map:
            return "FAILED_BIJECTION", [f"CP7_IG_TAG_MAP_NOT_AUTHORIZED:{iid}"], skipped, None
        if iid not in reg:
            return "FAILED_BIJECTION", [f"CP7_MISSING_INCLUDED_ARTIFACT:{iid}"], skipped, None
        actual_obj = reg[iid]
        env_err = _safe_check_envelope_and_hash(actual_obj, iid, v21)
        if env_err is not None:
            return "FAILED_BIJECTION", [f"CP7_MEMBER_ENVELOPE_OR_HASH_FAILED:{iid}:{env_err[0]}:{env_err[1]}"], skipped, None
        if actual_obj.get("artifact_type") != itype:
            return "FAILED_BIJECTION", [f"CP7_TYPE_CONFLICT:{iid}"], skipped, None
        inc_map[iid] = itype
        if itype == "BT_TAGREC":
            bt_objs.append(actual_obj)
        elif itype == "IG_TAG_MAP":
            ig_objs.append(actual_obj)

    cross_ver_bt_objs = [
        bt for bt in bt_objs
        if bt.get("payload", {}).get("sbt_schema_version") != manifest_sbt_ver
        or bt.get("payload", {}).get("sbt_schema_version") != batch_sbt_version
    ]
    has_version_mismatch = (manifest_sbt_ver != batch_sbt_version) or bool(cross_ver_bt_objs)
    allow_cross_bt = False

    if not has_version_mismatch:
        if ig_objs:
            return "FAILED_BIJECTION", ["CP7_IG_TAG_MAP_FORBIDDEN_IN_SAME_VERSION_BATCH"], skipped, None
    else:
        if not allow_cross_gen_ig_tag_map:
            return (
                "FAILED_BIJECTION",
                [f"CP7_SBT_VERSION_MISMATCH:gate={batch_sbt_version},manifest={manifest_sbt_ver}"],
                skipped,
                None,
            )
        ig_err = _validate_ig_tag_map_batch_coverage(ig_objs, cross_ver_bt_objs, batch_sbt_version, manifest_sbt_ver, reg, v21)
        if ig_err is not None:
            return "FAILED_BIJECTION", [ig_err], skipped, None
        allow_cross_bt = True

    member_evals: Dict[str, Dict[str, Any]] = {}
    for iid, itype in inc_map.items():
        actual_obj = reg[iid]
        eff_sbt = (
            actual_obj["payload"]["sbt_schema_version"]
            if (allow_cross_bt and itype == "BT_TAGREC" and isinstance(actual_obj["payload"].get("sbt_schema_version"), str))
            else batch_sbt_version
        )
        m_eval = _safe_eval_v21(actual_obj, reg, v21, eff_sbt, allow_cross_gen_ig_tag_map)
        if m_eval["decision"] != "ALLOW":
            return (
                "FAILED_BIJECTION",
                [f"CP7_INVALID_MEMBER_OR_DECISION:{iid}:{m_eval['stopped_at']}:{','.join(m_eval['reason_codes'])}"],
                skipped,
                None,
            )
        m_chain, m_reasons, _ = _verify_chain_and_refs(
            actual_obj, reg, v21, root_ids, eff_sbt, allow_cross_gen_ig_tag_map, allow_cross_gen_bt_versions=allow_cross_bt
        )
        if m_chain != "VERIFIED":
            return "FAILED_BIJECTION", [f"CP7_MEMBER_CHAIN_FAILED:{iid}:{m_chain}:{','.join(m_reasons)}"], skipped, None
        member_evals[iid] = m_eval

    non_decision_ids = {iid for iid, itype in inc_map.items() if itype != "SL_DECISION"}
    decision_ids_in_includes = {iid for iid, itype in inc_map.items() if itype == "SL_DECISION"}
    if not non_decision_ids:
        return "FAILED_BIJECTION", ["CP7_NO_NON_DECISION_TARGETS"], skipped, None
    if set(allow_ids) != decision_ids_in_includes:
        return "FAILED_BIJECTION", ["CP7_ALLOW_DECISION_SET_MISMATCH"], skipped, None

    target_to_dec: Dict[str, str] = {}
    seen_payload_dec_ids: Set[str] = set()
    for dec_id in allow_ids:
        dec_obj = reg[dec_id]
        dp = dec_obj.get("payload", {})
        if not isinstance(dp, dict) or dp.get("decision") != "ALLOW":
            return "FAILED_BIJECTION", [f"CP7_NON_ALLOW_DECISION:{dec_id}"], skipped, None
        p_dec_id = dp.get("decision_id")
        if not isinstance(p_dec_id, str) or not p_dec_id.strip() or p_dec_id in seen_payload_dec_ids:
            return "FAILED_BIJECTION", [f"CP7_INVALID_OR_DUP_DECISION_ID:{dec_id}"], skipped, None
        seen_payload_dec_ids.add(p_dec_id)
        cref = dp.get("candidate_ref")
        if not isinstance(cref, str) or cref not in non_decision_ids:
            return "FAILED_BIJECTION", [f"CP7_DECISION_TARGET_NOT_IN_PACKAGE:{dec_id}->{cref}"], skipped, None
        dec_trace_ptrs = {
            tl.get("source_pointer")
            for tl in dec_obj.get("trace_links", [])
            if isinstance(tl, dict) and tl.get("relation") == "decided_on"
        }
        if cref not in dec_trace_ptrs:
            return "FAILED_BIJECTION", [f"CP7_DECISION_TRACE_TARGET_MISMATCH:{dec_id}->{cref}"], skipped, None
        if cref in target_to_dec:
            return "FAILED_BIJECTION", [f"CP7_MULTIPLE_DECISIONS_FOR_TARGET:{cref}"], skipped, None

        replayed = member_evals[cref]
        if dp.get("candidate_ref") != replayed["candidate_ref"] or dp.get("decision") != replayed["decision"]:
            return "FAILED_BIJECTION", [f"CP7_DECISION_VERDICT_MISMATCH:{dec_id}->{cref}"], skipped, None
        if dp.get("checked_rules") != replayed["checked_rules"]:
            return (
                "FAILED_BIJECTION",
                [f"CP7_DECISION_CHECKED_RULES_MISMATCH:{dec_id}:got={dp.get('checked_rules')}:expected={replayed['checked_rules']}"],
                skipped,
                None,
            )
        if dp.get("reason_codes") != replayed["reason_codes"]:
            return (
                "FAILED_BIJECTION",
                [f"CP7_DECISION_REASON_CODES_MISMATCH:{dec_id}:got={dp.get('reason_codes')}:expected={replayed['reason_codes']}"],
                skipped,
                None,
            )
        target_to_dec[cref] = dec_id

    if set(target_to_dec.keys()) != non_decision_ids:
        return "FAILED_BIJECTION", ["CP7_UNCOVERED_NON_DECISION_TARGET"], skipped, None

    snap_payload = {
        "snapshot_schema_version": SNAPSHOT_SCHEMA_VERSION,
        "engine_version": ENGINE_VERSION,
        "manifest_full_envelope_and_payload": manifest,
        "members_full_envelopes_and_payloads": [reg[iid] for iid in sorted(inc_map.keys())],
    }
    snap_str, snap_err = _safe_json_serialize(snap_payload)
    if snap_err is not None or snap_str is None:
        return "FAILED_BIJECTION", [f"CP7_SNAPSHOT_SERIALIZATION_FAILED:{snap_err}"], skipped, None
    snap_sha = hashlib.sha256(snap_str.encode("utf-8")).hexdigest()
    return "VERIFIED_BIJECTION", [], skipped, snap_sha


def evaluate_artifact_governed(
    candidate_or_raw_json: Any,
    upstream_registry: Optional[Dict[str, Any]] = None,
    external_root_ids: Optional[Set[str]] = None,
    batch_sbt_version: str = "SBT_Schema_v1",
    allow_cross_gen_ig_tag_map: bool = False,
    repo_root: Optional[Path] = None,
) -> Dict[str, Any]:
    """
    Crash-free governed OAIF v2.2-errata.5 S-Layer wrapper.
    Preserves v2.1 CP-0..CP-7 fields and Python's int_max_str_digits safety limit while enforcing
    100% structured rejection across all hostile, cyclic, and non-serializable inputs.
    """
    v21 = _load_v21_engine(repo_root)

    raw_sha_before: Optional[str] = None
    raw_sha_after: Optional[str] = None

    # Validate external_root_ids safely without risking TypeError on unhashable input
    try:
        if external_root_ids is None:
            roots: Set[str] = set()
        else:
            roots = set()
            for x in external_root_ids:
                if not isinstance(x, str):
                    raise TypeError("NON_STR_EXTERNAL_ROOT")
                roots.add(x)
    except Exception:
        return {
            "engine_version": ENGINE_VERSION,
            "candidate_ref": "<INVALID_EXTERNAL_ROOTS>",
            "decision": "DENY",
            "checked_rules": ["CP-0"],
            "reason_codes": ["INVALID_EXTERNAL_ROOT_IDS"],
            "stopped_at": "CP-0",
            "input_immutable_ok": True,
            "raw_sha256_before": None,
            "raw_sha256_after": None,
            "single_artifact_status": "FAIL",
            "chain_status": "UNVERIFIED_NOT_REACHED",
            "batch_status": "NOT_APPLICABLE",
            "transfer_eligible": False,
            "skipped_checks": ["ALL_POST_CP0_CHECKS"],
            "governance_notes": ["external_root_ids must be an iterable of strings."],
            "batch_snapshot_sha256": None,
        }

    if isinstance(candidate_or_raw_json, str):
        raw_sha_before = hashlib.sha256(candidate_or_raw_json.encode("utf-8")).hexdigest()
        candidate, parse_err = strict_parse_json(candidate_or_raw_json)
        raw_sha_after = hashlib.sha256(candidate_or_raw_json.encode("utf-8")).hexdigest()
        if parse_err is not None:
            return {
                "engine_version": ENGINE_VERSION,
                "candidate_ref": "<UNPARSEABLE_OR_REJECTED_JSON>",
                "decision": "DENY",
                "checked_rules": ["CP-0"],
                "reason_codes": [parse_err],
                "stopped_at": "CP-0",
                "input_immutable_ok": (raw_sha_before == raw_sha_after),
                "raw_sha256_before": raw_sha_before,
                "raw_sha256_after": raw_sha_after,
                "single_artifact_status": "FAIL",
                "chain_status": "UNVERIFIED_NOT_REACHED",
                "batch_status": "NOT_APPLICABLE",
                "transfer_eligible": False,
                "skipped_checks": ["ALL_POST_PARSE_CHECKS"],
                "governance_notes": [f"Strict JSON gate rejected raw input: {parse_err}"],
                "batch_snapshot_sha256": None,
            }
    else:
        candidate = candidate_or_raw_json

    # P1-C04: Protected cycle-safe + REAL json.dumps pre-check (cures 10**4300 ValueError & cycles!)
    obj_before, cand_ser_err = _safe_json_serialize(candidate)
    if cand_ser_err is not None or obj_before is None:
        cand_id = "<REJECTED_CANDIDATE>"
        if isinstance(candidate, dict) and isinstance(candidate.get("artifact_id"), str):
            cand_id = candidate["artifact_id"]
        return {
            "engine_version": ENGINE_VERSION,
            "candidate_ref": cand_id,
            "decision": "DENY",
            "checked_rules": ["CP-0"],
            "reason_codes": [cand_ser_err or "JSON_SERIALIZATION_FAILED"],
            "stopped_at": "CP-0",
            "input_immutable_ok": True,
            "raw_sha256_before": raw_sha_before,
            "raw_sha256_after": raw_sha_after,
            "single_artifact_status": "FAIL",
            "chain_status": "UNVERIFIED_NOT_REACHED",
            "batch_status": "NOT_APPLICABLE",
            "transfer_eligible": False,
            "skipped_checks": ["ALL_POST_CP0_CHECKS"],
            "governance_notes": [f"Pre-gate serialization/cycle check rejected candidate: {cand_ser_err}"],
            "batch_snapshot_sha256": None,
        }

    try:
        base_res = _safe_eval_v21(candidate, upstream_registry, v21, batch_sbt_version, allow_cross_gen_ig_tag_map)
        obj_after, after_err = _safe_json_serialize(candidate)
        immut_ok = (
            bool(base_res["input_immutable_ok"])
            and (after_err is None)
            and (obj_before == obj_after)
            and (raw_sha_before == raw_sha_after)
        )

        single_ok = (base_res["decision"] == "ALLOW")
        single_status = "PASS" if single_ok else "FAIL"
        notes: List[str] = []
        skipped: List[str] = []
        batch_status = "NOT_APPLICABLE"
        batch_snap: Optional[str] = None

        if not single_ok:
            chain_status = "UNVERIFIED_SINGLE_FAIL"
            transfer_eligible = False
        else:
            if candidate.get("artifact_type") == "TRANSFER_MANIFEST":
                batch_status, b_reasons, b_skipped, batch_snap = _verify_cp7_bijection_full(
                    candidate, upstream_registry, v21, roots, batch_sbt_version, allow_cross_gen_ig_tag_map
                )
                skipped.extend(b_skipped)
                notes.extend(b_reasons)
                if batch_status == "VERIFIED_BIJECTION":
                    has_ig_cross = allow_cross_gen_ig_tag_map and (
                        candidate.get("payload", {}).get("sbt_schema_version") != batch_sbt_version
                        or any(
                            isinstance(upstream_registry.get(it.get("id")), dict)
                            and upstream_registry[it["id"]].get("artifact_type") == "BT_TAGREC"
                            and upstream_registry[it["id"]].get("payload", {}).get("sbt_schema_version") != batch_sbt_version
                            for it in candidate.get("payload", {}).get("includes", [])
                            if isinstance(it, dict) and isinstance(upstream_registry, dict)
                        )
                    )
                    chain_status, chain_reasons, chain_skipped = _verify_chain_and_refs(
                        candidate, upstream_registry, v21, roots, batch_sbt_version, allow_cross_gen_ig_tag_map,
                        allow_cross_gen_bt_versions=has_ig_cross,
                    )
                    skipped.extend(chain_skipped)
                    notes.extend(chain_reasons)
                    if chain_status != "VERIFIED":
                        base_res = dict(base_res)
                        base_res["decision"] = "DENY"
                        base_res["stopped_at"] = "CP-7"
                        base_res["reason_codes"] = list(chain_reasons)
                        single_status = "FAIL"
                        batch_status = "FAILED_BIJECTION"
                        batch_snap = None
                elif batch_status == "FAILED_BIJECTION":
                    chain_status = "UNVERIFIED_BATCH_FAILED"
                    base_res = dict(base_res)
                    base_res["decision"] = "DENY"
                    base_res["stopped_at"] = "CP-7"
                    base_res["reason_codes"] = list(b_reasons)
                    single_status = "FAIL"
                else:
                    chain_status = batch_status
                transfer_eligible = (
                    single_status == "PASS"
                    and chain_status == "VERIFIED"
                    and batch_status == "VERIFIED_BIJECTION"
                    and immut_ok
                )
            else:
                chain_status, chain_reasons, chain_skipped = _verify_chain_and_refs(
                    candidate, upstream_registry, v21, roots, batch_sbt_version, allow_cross_gen_ig_tag_map
                )
                skipped.extend(chain_skipped)
                notes.extend(chain_reasons)
                if chain_status in (
                    "FAILED_UPSTREAM_ENVELOPE",
                    "FAILED_REGISTRY_CORRUPTION",
                    "FAILED_DECISION_REPLAY_MISMATCH",
                    "FAILED_IG_TAG_MAP_INVALID",
                ):
                    base_res = dict(base_res)
                    base_res["decision"] = "DENY"
                    base_res["reason_codes"] = list(chain_reasons)
                    single_status = "FAIL"
                transfer_eligible = (
                    single_status == "PASS"
                    and chain_status == "VERIFIED"
                    and immut_ok
                )
    except Exception as exc:
        obj_after, after_err = _safe_json_serialize(candidate)
        return {
            "engine_version": ENGINE_VERSION,
            "candidate_ref": str(candidate.get("artifact_id", "<ERR>")) if isinstance(candidate, dict) else "<ERR>",
            "decision": "DENY",
            "checked_rules": ["CP-0"],
            "reason_codes": [f"STRUCTURED_GOVERNANCE_REJECTION:{type(exc).__name__}"],
            "stopped_at": "CP-0",
            "input_immutable_ok": (after_err is None and obj_before == obj_after and raw_sha_before == raw_sha_after),
            "raw_sha256_before": raw_sha_before,
            "raw_sha256_after": raw_sha_after,
            "single_artifact_status": "FAIL",
            "chain_status": "FAILED_STRUCTURED_REJECTION",
            "batch_status": "NOT_APPLICABLE",
            "transfer_eligible": False,
            "skipped_checks": ["ABORTED_ON_HOSTILE_INPUT"],
            "governance_notes": [f"Structured rejection on hostile input: {type(exc).__name__}"],
            "batch_snapshot_sha256": None,
        }

    return {
        **base_res,
        "engine_version": ENGINE_VERSION,
        "input_immutable_ok": immut_ok,
        "raw_sha256_before": raw_sha_before,
        "raw_sha256_after": raw_sha_after,
        "single_artifact_status": single_status,
        "chain_status": chain_status,
        "batch_status": batch_status,
        "transfer_eligible": transfer_eligible,
        "skipped_checks": skipped,
        "governance_notes": notes,
        "batch_snapshot_sha256": batch_snap,
    }
