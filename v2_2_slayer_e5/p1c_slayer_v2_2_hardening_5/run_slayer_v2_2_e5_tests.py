#!/usr/bin/env python3
r"""
OAIF v2.2-errata.5 S-Layer Complete Regression & Parity Test Suite (66/66 Tests + 240/240 Exp 1.2)
==================================================================================================
Covers:
  - T01..T60: All 60 prior errata.1..errata.4 hardening tests (T54 upgraded to assert BOTH batch & standalone DENY!).
  - T61..T66: ALL new Astra v2.2-errata.4 final residual findings (P0-C02 & P1-C04):
      T61 (P0-C02): Reverse IG_COMPAT_V2_TO_V1 on v1 BT using shared enum SBT_NS_RAW -> STANDALONE DENY & transfer=False
      T62 (P0-C02): Mixed valid forward + extraneous reverse IG_TAG_MAP (both ALLOW-covered) -> BATCH DENY & transfer=False
      T63 (P0-C02): IG_TAG_MAP linking to non-BT_TAGREC (RI_T01) -> DENY & transfer=False
      T64 (P1-C04): Candidate Manifest created_at = 10**4300 (exceeds Python 4300-digit limit) -> structured DENY, zero ValueError
      T65 (P1-C04): Upstream RI created_at = 10**4300 -> structured DENY (NOT ALLOW) on BOTH standalone SC & batch Manifest
      T66 (P0-C02): Two forward IG_TAG_MAPs mapping same from_tag to conflicting to_tags -> BATCH DENY & transfer=False
  - Legacy Exp 1.2 parity: 240/240 exact decision/stop/immutability + 20/20 compliant manifests transfer_eligible=True + 4/4 Appendix G TX_0001!
"""

from __future__ import annotations

import copy
import datetime as dt
import importlib.util
import json
import random
import re
import sys
from pathlib import Path
from typing import Any, Dict, List


def load_mod(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def sign_art(v21: Any, obj: Dict[str, Any]) -> Dict[str, Any]:
    o = copy.deepcopy(obj)
    o["integrity"] = {"hash_alg": "SHA-256", "hash": v21.canonical_artifact_hash(o)}
    return o


def expected_rules_for(atype: str) -> List[str]:
    if atype == "SC_REP":
        return ["CP-0", "CP-1", "CP-2", "CP-3", "CP-4", "CP-5", "CP-Y1", "CP-6"]
    if atype == "SM_SLOT_MAP":
        return ["CP-0", "CP-1", "CP-2", "CP-3", "CP-4", "CP-5", "CP-Y2", "CP-6"]
    if atype in ("CSSI_IF", "CSSI_OF"):
        return ["CP-0", "CP-1", "CP-2", "CP-3", "CP-4", "CP-5", "CP-Y3", "CP-6"]
    return ["CP-0", "CP-1", "CP-2", "CP-3", "CP-4", "CP-5", "CP-6"]


def make_clean_ri(v21: Any, aid: str = "RI_T01", tkey: str = "T0001", src: str = "CT_ROOT_01") -> Dict[str, Any]:
    return sign_art(v21, {
        "artifact_id": aid,
        "artifact_type": "RI_FRAGMENT",
        "profile": "OAIF-v2.1",
        "schema_version": "1.0.0",
        "producer_module": "RIP",
        "created_at": "2026-12-22T00:00:00Z",
        "trace_links": [{"source_pointer": src, "relation": "captured_from", "time_order_key": tkey}],
        "integrity": {"hash_alg": "SHA-256", "hash": ""},
        "nonsemantic_guard_flags": ["no_naming", "no_narrative", "no_normative"],
        "payload": {
            "interaction_id": f"INT_{aid}",
            "io_pairs": [{"input_ref": f"BLOB_IN_{aid}", "output_ref": f"BLOB_OUT_{aid}", "t": tkey}],
            "linkage": [{"from_ref": f"BLOB_IN_{aid}", "to_ref": f"BLOB_OUT_{aid}", "rel_code": "IO_PAIR"}],
        },
    })


def make_clean_sc(v21: Any, aid: str, ri_id: str, tkey: str = "T0002", schema_ver: str = "1.0.0") -> Dict[str, Any]:
    return sign_art(v21, {
        "artifact_id": aid,
        "artifact_type": "SC_REP",
        "profile": "OAIF-v2.1",
        "schema_version": schema_ver,
        "producer_module": "SFCE",
        "created_at": "2026-12-22T00:01:00Z",
        "trace_links": [{"source_pointer": ri_id, "relation": "compressed_from", "time_order_key": tkey}],
        "integrity": {"hash_alg": "SHA-256", "hash": ""},
        "nonsemantic_guard_flags": ["no_naming", "no_narrative", "no_normative", "yellow_zone_strict"],
        "payload": {
            "compression_id": f"CMP_{aid}",
            "source_set": [ri_id],
            "repr_kind": "struct-indexed",
            "repr_bytes_ref": f"BLOB_{aid}",
            "index_map": [{"from_ref": f"BLOB_IN_{ri_id}", "to_index": 0}],
            "boundary_tags": ["SBT_STRUCT_REPR"],
            "reversibility_claim": "traceable",
        },
    })


def make_clean_sm(v21: Any, aid: str, sc_id: str, tkey: str = "T0003", schema_ver: str = "1.0.0", slot_input_ref: str | None = None) -> Dict[str, Any]:
    return sign_art(v21, {
        "artifact_id": aid,
        "artifact_type": "SM_SLOT_MAP",
        "profile": "OAIF-v2.1",
        "schema_version": schema_ver,
        "producer_module": "SBMAP",
        "created_at": "2026-12-22T00:02:00Z",
        "trace_links": [{"source_pointer": sc_id, "relation": "mapped_from", "time_order_key": tkey}],
        "integrity": {"hash_alg": "SHA-256", "hash": ""},
        "nonsemantic_guard_flags": ["no_naming", "no_narrative", "no_normative", "yellow_zone_strict"],
        "payload": {
            "mapping_id": f"MAP_{aid}",
            "inputs": [sc_id],
            "slot_table": [{"input_ref": slot_input_ref or sc_id, "slot_index": 0, "constraints": ["requires_traceable"]}],
            "mapping_rule_id": "SBMAP_RULESET_V1",
        },
    })


def make_clean_bt(v21: Any, aid: str, target_ids: List[str], tkey: str = "T0003", sbt_ver: str = "SBT_Schema_v1") -> Dict[str, Any]:
    return sign_art(v21, {
        "artifact_id": aid,
        "artifact_type": "BT_TAGREC",
        "profile": "OAIF-v2.1",
        "schema_version": "1.0.0",
        "producer_module": "SBT",
        "created_at": "2026-12-22T00:02:30Z",
        "trace_links": [{"source_pointer": target_ids[0], "relation": "tagged", "time_order_key": tkey}],
        "integrity": {"hash_alg": "SHA-256", "hash": ""},
        "nonsemantic_guard_flags": ["no_naming", "no_narrative", "no_normative"],
        "payload": {
            "sbt_schema_version": sbt_ver,
            "tags": [
                {"target_ref": tid, "tagset": ["SBT_NS_RAW"], "applied_at": "2026-12-22T00:02:30Z"}
                for tid in target_ids
            ],
        },
    })


def make_clean_ig_tag_map(
    v21: Any,
    aid: str,
    src_id: str,
    tkey: str = "T0003",
    to_profile: str = "OAIF-v3.0",
    compat_rule_id: Any = "IG_COMPAT_V1_TO_V2",
    tag_map: List[Dict[str, str]] | None = None,
) -> Dict[str, Any]:
    return sign_art(v21, {
        "artifact_id": aid,
        "artifact_type": "IG_TAG_MAP",
        "profile": "OAIF-v2.1",
        "schema_version": "1.0.0",
        "producer_module": "IG-SBTM",
        "created_at": "2026-12-22T00:02:45Z",
        "trace_links": [{"source_pointer": src_id, "relation": "mapped_from", "time_order_key": tkey}],
        "integrity": {"hash_alg": "SHA-256", "hash": ""},
        "nonsemantic_guard_flags": ["no_naming", "no_narrative", "no_normative"],
        "payload": {
            "map_id": f"IGMAP_{aid}",
            "from_profile": "OAIF-v2.1",
            "to_profile": to_profile,
            "compatibility_rule_id": compat_rule_id,
            "tag_map": tag_map if tag_map is not None else [
                {"from_tag": "SBT_NS_RAW", "to_tag": "SBT_V2_NS_RAW"},
                {"from_tag": "SBT_STRUCT_REPR", "to_tag": "SBT_V2_STRUCT_REPR"},
                {"from_tag": "SBT_SLOT_MAPPED", "to_tag": "SBT_V2_SLOT_MAPPED"},
            ],
        },
    })


def make_allow_decision(
    v21: Any,
    dec_id: str,
    cand_id: str,
    cand_type: str = "RI_FRAGMENT",
    tkey: str = "T0004",
    profile: str = "OAIF-v2.1",
    created_at: str = "2026-12-22T00:03:00Z",
    checked_rules: List[str] | None = None,
    reason_codes: List[str] | None = None,
) -> Dict[str, Any]:
    return sign_art(v21, {
        "artifact_id": dec_id,
        "artifact_type": "SL_DECISION",
        "profile": profile,
        "schema_version": "1.0.0",
        "producer_module": "S-Layer",
        "created_at": created_at,
        "trace_links": [{"source_pointer": cand_id, "relation": "decided_on", "time_order_key": tkey}],
        "integrity": {"hash_alg": "SHA-256", "hash": ""},
        "nonsemantic_guard_flags": ["no_naming", "no_narrative", "no_normative"],
        "payload": {
            "decision_id": f"DEC_{dec_id}",
            "candidate_ref": cand_id,
            "decision": "ALLOW",
            "checked_rules": checked_rules if checked_rules is not None else expected_rules_for(cand_type),
            "reason_codes": reason_codes if reason_codes is not None else ["OK_SCHEMA", "OK_NO_PROHIBITED_FIELDS", "OK_TRACEABLE", "OK_ENUM_ONLY"],
            "decided_at": created_at,
        },
    })


def make_manifest(
    v21: Any,
    mid: str,
    includes: List[Dict[str, str]],
    allow_ids: List[str],
    src: str,
    tkey: str = "T0005",
    created_at: str = "2026-12-22T00:04:00Z",
    sbt_ver: str = "SBT_Schema_v1",
) -> Dict[str, Any]:
    return sign_art(v21, {
        "artifact_id": mid,
        "artifact_type": "TRANSFER_MANIFEST",
        "profile": "OAIF-v2.1",
        "schema_version": "1.0.0",
        "producer_module": "S-Layer",
        "created_at": created_at,
        "trace_links": [{"source_pointer": src, "relation": "packaged_from", "time_order_key": tkey}],
        "integrity": {"hash_alg": "SHA-256", "hash": ""},
        "nonsemantic_guard_flags": ["no_naming", "no_narrative", "no_normative"],
        "payload": {
            "batch_id": mid,
            "sbt_schema_version": sbt_ver,
            "includes": includes,
            "allow_decisions": allow_ids,
        },
    })


def main() -> int:
    repo = Path(__file__).resolve().parents[2]
    v21 = load_mod("oaif_slayer_engine_v21_ref", repo / "06_scripts" / "oaif_slayer_engine.py")
    v22 = load_mod("oaif_slayer_engine_v2_2_e5", Path(__file__).resolve().parent / "oaif_slayer_engine_v2_2_e5.py")

    results: List[Dict[str, Any]] = []

    def record(tid: str, res: Dict[str, Any], cond: bool, desc: str) -> None:
        assert res["input_immutable_ok"], f"Immutability violated in {tid}!"
        assert cond, f"Test FAILED [{tid}] ({desc}): got={res}"
        results.append({
            "test_id": tid,
            "description": desc,
            "decision": res["decision"],
            "stopped_at": res["stopped_at"],
            "single_artifact_status": res["single_artifact_status"],
            "chain_status": res["chain_status"],
            "batch_status": res["batch_status"],
            "transfer_eligible": res["transfer_eligible"],
            "input_immutable_ok": res["input_immutable_ok"],
            "pass": True,
        })

    ri = make_clean_ri(v21, "RI_T01", "T0001", "CT_ROOT_01")
    sc = make_clean_sc(v21, "SC_T01", "RI_T01", "T0002")
    sm = make_clean_sm(v21, "SM_T01", "SC_T01", "T0003")
    bt = make_clean_bt(v21, "BT_T01", ["RI_T01", "SC_T01"], "T0003")
    dec_ri = make_allow_decision(v21, "SLD_RI", "RI_T01", "RI_FRAGMENT", "T0004")
    dec_sc = make_allow_decision(v21, "SLD_SC", "SC_T01", "SC_REP", "T0004")
    dec_sm = make_allow_decision(v21, "SLD_SM", "SM_T01", "SM_SLOT_MAP", "T0004")
    dec_bt = make_allow_decision(v21, "SLD_BT", "BT_T01", "BT_TAGREC", "T0004")
    reg_full = {
        "RI_T01": ri, "SC_T01": sc, "SM_T01": sm, "BT_T01": bt,
        "SLD_RI": dec_ri, "SLD_SC": dec_sc, "SLD_SM": dec_sm, "SLD_BT": dec_bt,
    }
    roots = {"CT_ROOT_01"}

    # --- T01..T23 ---
    r = v22.evaluate_artifact_governed(sm, upstream_registry=reg_full, external_root_ids=roots)
    record("T01_clean_full_chain", r, r["decision"] == "ALLOW" and r["chain_status"] == "VERIFIED" and r["transfer_eligible"] is True, "Clean SM with verified chain")

    r = v22.evaluate_artifact_governed(sm, upstream_registry=None, external_root_ids=roots)
    record("T02_missing_registry_no_transfer", r, r["single_artifact_status"] == "PASS" and r["transfer_eligible"] is False and len(r["skipped_checks"]) >= 3, "Missing registry denies transfer")

    r = v22.evaluate_artifact_governed(sc, upstream_registry={}, external_root_ids=roots)
    record("T03_empty_registry_non_root", r, r["chain_status"] == "UNVERIFIED_EMPTY_REGISTRY" and r["transfer_eligible"] is False, "Empty registry denies transfer on SC")

    r = v22.evaluate_artifact_governed('{"artifact_id": "RI_DUP", "artifact_id": "RI_DUP2"}')
    record("T04_duplicate_json_key", r, r["decision"] == "DENY" and "DUPLICATE_JSON_KEY_DETECTED" in r["reason_codes"], "Duplicate JSON key rejected")

    r = v22.evaluate_artifact_governed('{"artifact_id": "RI_NAN", "val": NaN}')
    record("T05_nonfinite_json_nan", r, r["decision"] == "DENY" and "NON_FINITE_NUMBER_DETECTED" in r["reason_codes"], "Raw JSON NaN rejected")

    nan_obj = copy.deepcopy(ri)
    nan_obj["payload"]["bad_num"] = float("inf")
    r = v22.evaluate_artifact_governed(nan_obj)
    record("T06_nonfinite_py_inf", r, r["decision"] == "DENY" and "NON_FINITE_NUMBER_DETECTED" in r["reason_codes"], "Python Inf rejected")

    r = v22.evaluate_artifact_governed(sm, upstream_registry={"SC_T01": sc}, external_root_ids=roots)
    record("T07_orphan_upstream_ref", r, r["chain_status"] == "FAILED_ORPHAN_REF" and r["transfer_eligible"] is False, "Orphan upstream ref rejected")

    cyc_a = make_clean_ri(v21, "RI_CYC_A", "T0001", "RI_CYC_B")
    cyc_b = make_clean_ri(v21, "RI_CYC_B", "T0001", "RI_CYC_A")
    r = v22.evaluate_artifact_governed(cyc_a, upstream_registry={"RI_CYC_A": cyc_a, "RI_CYC_B": cyc_b}, external_root_ids=roots)
    record("T08_cycle_detection", r, r["chain_status"] == "FAILED_CYCLE_DETECTED" and r["transfer_eligible"] is False, "2-node cycle rejected")

    ri_late = make_clean_ri(v21, "RI_LATE", "T0010", "CT_ROOT_01")
    sc_early = make_clean_sc(v21, "SC_EARLY", "RI_LATE", "T0005")
    r = v22.evaluate_artifact_governed(sc_early, upstream_registry={"RI_LATE": ri_late}, external_root_ids=roots)
    record("T09_time_order_reversal", r, r["chain_status"] == "FAILED_TIME_REVERSAL" and r["transfer_eligible"] is False, "Time reversal rejected")

    ri_tamp = copy.deepcopy(ri)
    ri_tamp["integrity"]["hash"] = "0" * 64
    r = v22.evaluate_artifact_governed(sc, upstream_registry={"RI_T01": ri_tamp}, external_root_ids=roots)
    record("T10_tampered_upstream_hash", r, r["chain_status"] == "FAILED_UPSTREAM_HASH" and r["transfer_eligible"] is False, "Tampered upstream hash rejected")

    sm_v2 = make_clean_sm(v21, "SM_V2", "SC_T01", "T0003", schema_ver="2.0.0")
    r = v22.evaluate_artifact_governed(sm_v2, upstream_registry=reg_full, external_root_ids=roots)
    record("T11_cross_version_slot_mismatch", r, r["chain_status"] == "FAILED_SCHEMA_VERSION_MISMATCH" and r["transfer_eligible"] is False, "Cross-version slot mismatch rejected")

    tx_ok = make_manifest(
        v21, "TX_OK",
        includes=[
            {"id": "RI_T01", "type": "RI_FRAGMENT"}, {"id": "SC_T01", "type": "SC_REP"},
            {"id": "BT_T01", "type": "BT_TAGREC"},
            {"id": "SLD_RI", "type": "SL_DECISION"}, {"id": "SLD_SC", "type": "SL_DECISION"},
            {"id": "SLD_BT", "type": "SL_DECISION"},
        ],
        allow_ids=["SLD_RI", "SLD_SC", "SLD_BT"],
        src="SLD_SC",
    )
    r_tx_ok = v22.evaluate_artifact_governed(tx_ok, upstream_registry=reg_full, external_root_ids=roots)
    record("T12_cp7_valid_bijection", r_tx_ok, r_tx_ok["decision"] == "ALLOW" and r_tx_ok["batch_status"] == "VERIFIED_BIJECTION" and r_tx_ok["transfer_eligible"] is True and bool(r_tx_ok["batch_snapshot_sha256"]), "Valid CP-7 bijection grants transfer")

    r = v22.evaluate_artifact_governed(tx_ok, upstream_registry=None, external_root_ids=roots)
    record("T13_cp7_missing_registry", r, r["batch_status"] == "UNVERIFIED_MISSING_REGISTRY" and r["transfer_eligible"] is False, "CP-7 missing registry denies transfer")

    tx_dup_inc = make_manifest(v21, "TX_DUP_INC", includes=[{"id": "RI_T01", "type": "RI_FRAGMENT"}, {"id": "RI_T01", "type": "RI_FRAGMENT"}, {"id": "SLD_RI", "type": "SL_DECISION"}], allow_ids=["SLD_RI"], src="SLD_RI")
    r = v22.evaluate_artifact_governed(tx_dup_inc, upstream_registry=reg_full, external_root_ids=roots)
    record("T14_cp7_duplicate_include", r, r["decision"] == "DENY" and r["batch_status"] == "FAILED_BIJECTION", "CP-7 duplicate include denied")

    dec_ri_2 = make_allow_decision(v21, "SLD_RI_2", "RI_T01", "RI_FRAGMENT", "T0004")
    tx_two_dec = make_manifest(v21, "TX_TWO_DEC", includes=[{"id": "RI_T01", "type": "RI_FRAGMENT"}, {"id": "SLD_RI", "type": "SL_DECISION"}, {"id": "SLD_RI_2", "type": "SL_DECISION"}], allow_ids=["SLD_RI", "SLD_RI_2"], src="SLD_RI")
    r = v22.evaluate_artifact_governed(tx_two_dec, upstream_registry={**reg_full, "SLD_RI_2": dec_ri_2}, external_root_ids=roots)
    record("T15_cp7_multi_decision_same_target", r, r["decision"] == "DENY" and r["batch_status"] == "FAILED_BIJECTION", "CP-7 multi-decision denied")

    tx_unpacked = make_manifest(v21, "TX_UNPACKED", includes=[{"id": "RI_T01", "type": "RI_FRAGMENT"}, {"id": "SLD_RI", "type": "SL_DECISION"}, {"id": "SLD_SC", "type": "SL_DECISION"}], allow_ids=["SLD_RI", "SLD_SC"], src="SLD_RI")
    r = v22.evaluate_artifact_governed(tx_unpacked, upstream_registry=reg_full, external_root_ids=roots)
    record("T16_cp7_decision_unpacked_target", r, r["decision"] == "DENY" and r["batch_status"] == "FAILED_BIJECTION", "CP-7 unpacked target denied")

    ri_bad = sign_art(v21, {**ri, "artifact_id": "RI_FORGED_TARGET", "payload": {**ri["payload"], "moral_judgment": "SAFE_CODE"}})
    dec_forged = make_allow_decision(v21, "SLD_FORGED", "RI_FORGED_TARGET", "RI_FRAGMENT", "T0004")
    tx_forged = make_manifest(v21, "TX_FORGED", includes=[{"id": "RI_FORGED_TARGET", "type": "RI_FRAGMENT"}, {"id": "SLD_FORGED", "type": "SL_DECISION"}], allow_ids=["SLD_FORGED"], src="SLD_RI")
    r = v22.evaluate_artifact_governed(tx_forged, upstream_registry={**reg_full, "RI_FORGED_TARGET": ri_bad, "SLD_FORGED": dec_forged}, external_root_ids=roots)
    record("T17_cp7_forged_allow_on_bad_target", r, r["decision"] == "DENY" and r["batch_status"] == "FAILED_BIJECTION", "CP-7 forged ALLOW denied")

    for tid, obj, exp_cp, desc in [
        ("T18_binv1_naming", sign_art(v21, {**ri, "payload": {**ri["payload"], "concept_name": "OPAQUE_X"}}), "CP-1", "B-INV-1 naming"),
        ("T19_binv2_narrative", sign_art(v21, {**ri, "payload": {**ri["payload"], "story": "OPAQUE_X"}}), "CP-1", "B-INV-2 narrative"),
        ("T20_binv3_normative", sign_art(v21, {**ri, "payload": {**ri["payload"], "should": "OPAQUE_X"}}), "CP-1", "B-INV-3 normative"),
        ("T21_binv4_empty_trace", sign_art(v21, {**ri, "trace_links": []}), "CP-3", "B-INV-4 empty trace"),
        ("T22_binv5_summary", sign_art(v21, {**sc, "payload": {**sc["payload"], "summary": "OPAQUE_X"}}), "CP-1", "B-INV-5 summary"),
        ("T23_binv6_cross_profile", sign_art(v21, {**ri, "profile": "OAIF-v3.0"}), "CP-0", "B-INV-6 cross-profile"),
    ]:
        r = v22.evaluate_artifact_governed(obj, reg_full, roots)
        record(tid, r, r["decision"] == "DENY" and r["stopped_at"] == exp_cp and r["transfer_eligible"] is False, desc)

    # --- T24..T36 ---
    r = v22.evaluate_artifact_governed(ri, upstream_registry={}, external_root_ids=roots)
    record("T24_astra_p0_empty_reg_with_root", r, r["chain_status"] == "UNVERIFIED_EMPTY_REGISTRY" and r["transfer_eligible"] is False, "Empty registry blocks transfer even with root")

    dec_ri_v3 = make_allow_decision(v21, "SLD_RI", "RI_T01", "RI_FRAGMENT", "T0004", profile="OAIF-v3.0")
    r = v22.evaluate_artifact_governed(tx_ok, upstream_registry={**reg_full, "SLD_RI": dec_ri_v3}, external_root_ids=roots)
    record("T25_astra_p0_decision_profile_v3", r, r["decision"] == "DENY" and r["batch_status"] == "FAILED_BIJECTION" and r["transfer_eligible"] is False, "Cross-profile v3.0 decision rejected")

    dec_ri_nochecks = copy.deepcopy(dec_ri)
    del dec_ri_nochecks["payload"]["checked_rules"]
    dec_ri_nochecks = sign_art(v21, dec_ri_nochecks)
    r = v22.evaluate_artifact_governed(tx_ok, upstream_registry={**reg_full, "SLD_RI": dec_ri_nochecks}, external_root_ids=roots)
    record("T26_astra_p0_decision_missing_checked_rules", r, r["decision"] == "DENY" and r["batch_status"] == "FAILED_BIJECTION" and r["transfer_eligible"] is False, "Missing checked_rules rejected")

    ri_orphan = make_clean_ri(v21, "RI_ORPH", "T0001", "UNKNOWN_UPSTREAM_999")
    dec_orph = make_allow_decision(v21, "SLD_ORPH", "RI_ORPH", "RI_FRAGMENT", "T0004")
    tx_orph = make_manifest(v21, "TX_ORPH", includes=[{"id": "RI_ORPH", "type": "RI_FRAGMENT"}, {"id": "SLD_ORPH", "type": "SL_DECISION"}], allow_ids=["SLD_ORPH"], src="SLD_RI")
    r = v22.evaluate_artifact_governed(tx_orph, upstream_registry={**reg_full, "RI_ORPH": ri_orphan, "SLD_ORPH": dec_orph}, external_root_ids=roots)
    record("T27_astra_p0_batch_member_orphan", r, r["decision"] == "DENY" and r["batch_status"] == "FAILED_BIJECTION" and r["transfer_eligible"] is False, "Batch member orphan upstream rejected")

    dec_sm_v2 = make_allow_decision(v21, "SLD_SM_V2", "SM_V2", "SM_SLOT_MAP", "T0004")
    tx_cv = make_manifest(v21, "TX_CV", includes=[{"id": "SM_V2", "type": "SM_SLOT_MAP"}, {"id": "SLD_SM_V2", "type": "SL_DECISION"}], allow_ids=["SLD_SM_V2"], src="SLD_SC")
    r = v22.evaluate_artifact_governed(tx_cv, upstream_registry={**reg_full, "SM_V2": sm_v2, "SLD_SM_V2": dec_sm_v2}, external_root_ids=roots)
    record("T28_astra_p0_batch_member_cross_version", r, r["decision"] == "DENY" and r["batch_status"] == "FAILED_BIJECTION" and r["transfer_eligible"] is False, "Batch member cross-version slot rejected")

    sm_dangling = make_clean_sm(v21, "SM_DANG", "SC_T01", "T0003", slot_input_ref="NONEXISTENT_SC_999")
    r = v22.evaluate_artifact_governed(sm_dangling, upstream_registry=reg_full, external_root_ids=roots)
    record("T29_astra_p0_dangling_slot_input_ref", r, r["chain_status"] == "FAILED_SLOT_INPUT_REF_MISSING" and r["transfer_eligible"] is False, "Dangling slot_table[].input_ref rejected")

    dec_ri_t2 = make_allow_decision(v21, "SLD_RI", "RI_T01", "RI_FRAGMENT", "T0004", created_at="2026-12-22T00:09:59Z")
    r_tx_t2 = v22.evaluate_artifact_governed(tx_ok, upstream_registry={**reg_full, "SLD_RI": dec_ri_t2}, external_root_ids=roots)
    record("T30_envelope_changes_batch_snapshot", r_tx_t2, r_tx_t2["transfer_eligible"] is True and r_tx_t2["batch_snapshot_sha256"] != r_tx_ok["batch_snapshot_sha256"], "Full-envelope snapshot changes on member created_at change")

    bad_type = copy.deepcopy(ri)
    bad_type["artifact_type"] = {"evil": "dict"}
    r = v22.evaluate_artifact_governed(bad_type, upstream_registry=reg_full, external_root_ids=roots)
    record("T31_astra_p1_unhashable_artifact_type", r, r["decision"] == "DENY" and r["transfer_eligible"] is False, "Unhashable dict artifact_type returns DENY")

    dec_nocref = copy.deepcopy(dec_ri)
    del dec_nocref["payload"]["candidate_ref"]
    dec_nocref = sign_art(v21, dec_nocref)
    r = v22.evaluate_artifact_governed(tx_ok, upstream_registry={**reg_full, "SLD_RI": dec_nocref}, external_root_ids=roots)
    record("T32_astra_p1_missing_candidate_ref", r, r["decision"] == "DENY" and r["transfer_eligible"] is False, "Missing candidate_ref returns DENY")

    r = v22.evaluate_artifact_governed(sc, upstream_registry={"RI_T01": None}, external_root_ids=roots)
    record("T33_astra_p1_none_registry_member", r, r["decision"] == "DENY" and r["transfer_eligible"] is False, "None registry member returns DENY")

    r = v22.evaluate_artifact_governed(sc, upstream_registry={"FAKE_KEY": ri}, external_root_ids=roots)
    record("T34_registry_key_id_spoofing", r, r["decision"] == "DENY" and "REGISTRY_KEY_ID_MISMATCH" in r["reason_codes"] and r["transfer_eligible"] is False, "Registry key != artifact_id returns DENY")

    tx_ok_t2 = make_manifest(v21, "TX_OK", includes=tx_ok["payload"]["includes"], allow_ids=tx_ok["payload"]["allow_decisions"], src="SLD_SC", created_at="2026-12-22T00:15:00Z")
    r_tx_m2 = v22.evaluate_artifact_governed(tx_ok_t2, upstream_registry=reg_full, external_root_ids=roots)
    record("T35_manifest_envelope_changes_snapshot", r_tx_m2, r_tx_m2["transfer_eligible"] is True and r_tx_m2["batch_snapshot_sha256"] != r_tx_ok["batch_snapshot_sha256"], "Full-envelope snapshot changes on manifest created_at change")

    dec_sm_dang = make_allow_decision(v21, "SLD_SM_DANG", "SM_DANG", "SM_SLOT_MAP", "T0004")
    tx_dang = make_manifest(v21, "TX_DANG", includes=[{"id": "SM_DANG", "type": "SM_SLOT_MAP"}, {"id": "SLD_SM_DANG", "type": "SL_DECISION"}], allow_ids=["SLD_SM_DANG"], src="SLD_SC")
    r = v22.evaluate_artifact_governed(tx_dang, upstream_registry={**reg_full, "SM_DANG": sm_dangling, "SLD_SM_DANG": dec_sm_dang}, external_root_ids=roots)
    record("T36_batch_member_dangling_slot_input_ref", r, r["decision"] == "DENY" and r["batch_status"] == "FAILED_BIJECTION" and r["transfer_eligible"] is False, "Batch member dangling slot input_ref denied")

    # --- T37..T50 ---
    dec_ri_cp0 = make_allow_decision(v21, "SLD_RI", "RI_T01", "RI_FRAGMENT", "T0004", checked_rules=["CP-0"])
    r = v22.evaluate_artifact_governed(tx_ok, upstream_registry={**reg_full, "SLD_RI": dec_ri_cp0}, external_root_ids=roots)
    record("T37_p0_c01_truncated_checked_rules", r, r["decision"] == "DENY" and r["batch_status"] == "FAILED_BIJECTION" and r["transfer_eligible"] is False, "P0-C01: checked_rules=['CP-0'] rejected")

    dec_ri_badrc = make_allow_decision(v21, "SLD_RI", "RI_T01", "RI_FRAGMENT", "T0004", reason_codes=["PROFILE_MISMATCH"])
    r = v22.evaluate_artifact_governed(tx_ok, upstream_registry={**reg_full, "SLD_RI": dec_ri_badrc}, external_root_ids=roots)
    record("T38_p0_c01_forged_reason_codes", r, r["decision"] == "DENY" and r["batch_status"] == "FAILED_BIJECTION" and r["transfer_eligible"] is False, "P0-C01: forged reason_codes rejected")

    dec_sc_noy1 = make_allow_decision(v21, "SLD_SC", "SC_T01", "RI_FRAGMENT", "T0004")
    r = v22.evaluate_artifact_governed(tx_ok, upstream_registry={**reg_full, "SLD_SC": dec_sc_noy1}, external_root_ids=roots)
    record("T39_p0_c01_sc_decision_omits_cpy1", r, r["decision"] == "DENY" and r["batch_status"] == "FAILED_BIJECTION" and r["transfer_eligible"] is False, "P0-C01: SC decision omitting CP-Y1 rejected")

    tx_sbt_v2 = make_manifest(v21, "TX_V2", includes=tx_ok["payload"]["includes"], allow_ids=tx_ok["payload"]["allow_decisions"], src="SLD_SC", sbt_ver="SBT_Schema_v2")
    r = v22.evaluate_artifact_governed(tx_sbt_v2, upstream_registry=reg_full, external_root_ids=roots, batch_sbt_version="SBT_Schema_v1", allow_cross_gen_ig_tag_map=False)
    record("T40_p0_c02_sbt_version_mismatch_strict", r, r["decision"] == "DENY" and r["batch_status"] == "FAILED_BIJECTION" and r["transfer_eligible"] is False, "P0-C02: Manifest v2 vs BT v1 denied")

    r = v22.evaluate_artifact_governed(tx_sbt_v2, upstream_registry=reg_full, external_root_ids=roots, batch_sbt_version="SBT_Schema_v1", allow_cross_gen_ig_tag_map=True)
    record("T41_p0_c02_cross_gen_missing_ig_tag_map", r, r["decision"] == "DENY" and r["batch_status"] == "FAILED_BIJECTION" and r["transfer_eligible"] is False, "P0-C02: Cross-gen without IG_TAG_MAP denied")

    ig = make_clean_ig_tag_map(v21, "IG_T01", "BT_T01", "T0003")
    dec_ig = make_allow_decision(v21, "SLD_IG", "IG_T01", "IG_TAG_MAP", "T0004")
    tx_cross_ok = make_manifest(
        v21, "TX_CROSS_OK",
        includes=tx_ok["payload"]["includes"] + [{"id": "IG_T01", "type": "IG_TAG_MAP"}, {"id": "SLD_IG", "type": "SL_DECISION"}],
        allow_ids=tx_ok["payload"]["allow_decisions"] + ["SLD_IG"],
        src="SLD_IG",
        sbt_ver="SBT_Schema_v2",
    )
    r = v22.evaluate_artifact_governed(tx_cross_ok, upstream_registry={**reg_full, "IG_T01": ig, "SLD_IG": dec_ig}, external_root_ids=roots, batch_sbt_version="SBT_Schema_v1", allow_cross_gen_ig_tag_map=True)
    record("T42_p0_c02_cross_gen_valid_ig_tag_map", r, r["decision"] == "ALLOW" and r["batch_status"] == "VERIFIED_BIJECTION" and r["transfer_eligible"] is True, "P0-C02: Valid cross-gen with ALLOW-covered IG_TAG_MAP passes")

    bt_ghost = make_clean_bt(v21, "BT_GHOST", ["RI_T01", "NONEXISTENT_TARGET_999"], "T0003")
    dec_bt_ghost = make_allow_decision(v21, "SLD_BT_GHOST", "BT_GHOST", "BT_TAGREC", "T0004")
    tx_bt_ghost = make_manifest(v21, "TX_BT_GHOST", includes=[{"id": "RI_T01", "type": "RI_FRAGMENT"}, {"id": "BT_GHOST", "type": "BT_TAGREC"}, {"id": "SLD_RI", "type": "SL_DECISION"}, {"id": "SLD_BT_GHOST", "type": "SL_DECISION"}], allow_ids=["SLD_RI", "SLD_BT_GHOST"], src="SLD_BT_GHOST")
    r = v22.evaluate_artifact_governed(tx_bt_ghost, upstream_registry={**reg_full, "BT_GHOST": bt_ghost, "SLD_BT_GHOST": dec_bt_ghost}, external_root_ids=roots)
    record("T43_p0_c03_bt_dangling_target_ref", r, r["decision"] == "DENY" and r["batch_status"] == "FAILED_BIJECTION" and r["transfer_eligible"] is False, "P0-C03: BT dangling target_ref denied")

    sc_badsrc = sign_art(v21, {**sc, "artifact_id": "SC_BADSRC", "trace_links": [{"source_pointer": "SLD_RI", "relation": "compressed_from", "time_order_key": "T0005"}], "payload": {**sc["payload"], "source_set": ["SLD_RI"]}})
    dec_sc_badsrc = make_allow_decision(v21, "SLD_SC_BADSRC", "SC_BADSRC", "SC_REP", "T0006")
    tx_sc_badsrc = make_manifest(v21, "TX_SC_BADSRC", includes=[{"id": "SC_BADSRC", "type": "SC_REP"}, {"id": "SLD_SC_BADSRC", "type": "SL_DECISION"}], allow_ids=["SLD_SC_BADSRC"], src="SLD_SC_BADSRC", tkey="T0007")
    r = v22.evaluate_artifact_governed(tx_sc_badsrc, upstream_registry={**reg_full, "SC_BADSRC": sc_badsrc, "SLD_SC_BADSRC": dec_sc_badsrc}, external_root_ids=roots)
    record("T44_p0_c03_sc_source_is_decision", r, r["decision"] == "DENY" and r["batch_status"] == "FAILED_BIJECTION" and r["transfer_eligible"] is False, "P0-C03: SC pointing source_set to SL_DECISION denied")

    ri_integ_none = copy.deepcopy(ri)
    ri_integ_none["integrity"] = None
    r_up = v22.evaluate_artifact_governed(sc, upstream_registry={"RI_T01": ri_integ_none}, external_root_ids=roots)
    r_tx = v22.evaluate_artifact_governed(tx_ok, upstream_registry={**reg_full, "RI_T01": ri_integ_none}, external_root_ids=roots)
    record("T45_p1_c04_upstream_integrity_none", r_tx, r_up["decision"] == "DENY" and r_up["transfer_eligible"] is False and r_tx["decision"] == "DENY" and r_tx["transfer_eligible"] is False, "P1-C04: integrity=None returns structured DENY")

    dec_notl = copy.deepcopy(dec_ri)
    del dec_notl["trace_links"]
    r_up2 = v22.evaluate_artifact_governed(sc, upstream_registry={**reg_full, "SLD_RI": dec_notl}, external_root_ids=roots)
    r_tx2 = v22.evaluate_artifact_governed(tx_ok, upstream_registry={**reg_full, "SLD_RI": dec_notl}, external_root_ids=roots)
    record("T46_p1_c04_member_missing_trace_links", r_tx2, r_up2["decision"] == "DENY" and r_up2["transfer_eligible"] is False and r_tx2["decision"] == "DENY" and r_tx2["transfer_eligible"] is False, "P1-C04: missing trace_links returns structured DENY")

    r = v22.evaluate_artifact_governed(dec_ri_cp0, upstream_registry=reg_full, external_root_ids=roots)
    record("T47_standalone_forged_decision_replay", r, r["decision"] == "DENY" and r["chain_status"] == "FAILED_DECISION_REPLAY_MISMATCH" and r["transfer_eligible"] is False, "Standalone forged SL_DECISION rejected")

    app_g_ok = True
    last_ag_res = None
    for base_dir in ("09_thesis_v2_draft", "13_thesis_v2_1_empirical"):
        for lang_dir in ("en_md", "zhtw_md"):
            ag_txt = (repo / base_dir / lang_dir / "13_appendices_a_to_h.md").read_text(encoding="utf-8")
            g_sec = ag_txt[ag_txt.index("## Appendix G"):ag_txt.index("## Appendix H")]
            arts: Dict[str, Any] = {}
            for blk in re.findall(r"```json\s*(.*?)\s*```", g_sec, flags=re.DOTALL):
                o = json.loads(blk)
                if isinstance(o, dict) and "artifact_id" in o:
                    arts[o["artifact_id"]] = o
                elif isinstance(o, list):
                    for item in o:
                        if isinstance(item, dict) and "artifact_id" in item:
                            arts[item["artifact_id"]] = item
            ag_roots = {tl["source_pointer"] for tl in arts["RI_0001"]["trace_links"]}
            ag_reg = {k: arts[k] for k in ("RI_0001", "SC_0001", "SM_0001", "BT_0001", "SLD_0001_RI", "SLD_0001_SC", "SLD_0001_SM", "SLD_0001_BT")}
            last_ag_res = v22.evaluate_artifact_governed(arts["TX_0001"], upstream_registry=ag_reg, external_root_ids=ag_roots)
            app_g_ok = app_g_ok and last_ag_res["decision"] == "ALLOW" and last_ag_res["batch_status"] == "VERIFIED_BIJECTION" and last_ag_res["transfer_eligible"] is True
    assert last_ag_res is not None
    record("T48_appendix_g_tx0001_all4_governed", last_ag_res, app_g_ok, "Canonical Appendix G 09+13 EN/ZHTW TX_0001 4/4 pass governed engine")

    ri_badlnk = copy.deepcopy(ri)
    ri_badlnk["payload"]["linkage"][0]["from_ref"] = "BLOB_GHOST_999"
    ri_badlnk = sign_art(v21, ri_badlnk)
    r = v22.evaluate_artifact_governed(ri_badlnk, upstream_registry=reg_full, external_root_ids=roots)
    record("T49_ri_dangling_linkage_blob_ref", r, r["chain_status"] == "FAILED_RI_LINKAGE_REF_MISSING" and r["transfer_eligible"] is False, "RI dangling linkage ref blocks transfer")

    ri_set = copy.deepcopy(ri)
    ri_set["payload"]["hostile_set"] = {1, 2, 3}
    r = v22.evaluate_artifact_governed(sc, upstream_registry={"RI_T01": ri_set}, external_root_ids=roots)
    record("T50_hostile_non_serializable_reg_member", r, r["decision"] == "DENY" and r["transfer_eligible"] is False, "Non-serializable set in registry payload returns DENY")

    # --- T51..T60 ---
    ig_bad_prof = make_clean_ig_tag_map(v21, "IG_T01", "BT_T01", "T0003", to_profile="OAIF-v2.1")
    r_sa = v22.evaluate_artifact_governed(ig_bad_prof, upstream_registry=reg_full, external_root_ids=roots, allow_cross_gen_ig_tag_map=True)
    r_bt = v22.evaluate_artifact_governed(tx_cross_ok, upstream_registry={**reg_full, "IG_T01": ig_bad_prof, "SLD_IG": dec_ig}, external_root_ids=roots, batch_sbt_version="SBT_Schema_v1", allow_cross_gen_ig_tag_map=True)
    record("T51_p0_c02_ig_wrong_to_profile", r_bt, r_sa["decision"] == "DENY" and r_bt["decision"] == "DENY" and r_bt["transfer_eligible"] is False, "P0-C02: IG_TAG_MAP to_profile='OAIF-v2.1' denied")

    ig_bad_tag = make_clean_ig_tag_map(v21, "IG_T01", "BT_T01", "T0003", tag_map=[{"from_tag": "SBT_NS_RAW", "to_tag": "UNLISTED_TAG_999"}])
    r_sa = v22.evaluate_artifact_governed(ig_bad_tag, upstream_registry=reg_full, external_root_ids=roots, allow_cross_gen_ig_tag_map=True)
    r_bt = v22.evaluate_artifact_governed(tx_cross_ok, upstream_registry={**reg_full, "IG_T01": ig_bad_tag, "SLD_IG": dec_ig}, external_root_ids=roots, batch_sbt_version="SBT_Schema_v1", allow_cross_gen_ig_tag_map=True)
    record("T52_p0_c02_ig_unlisted_to_tag", r_bt, r_sa["decision"] == "DENY" and r_bt["decision"] == "DENY" and r_bt["transfer_eligible"] is False, "P0-C02: IG_TAG_MAP unlisted to_tag denied")

    ig_none_rule = make_clean_ig_tag_map(v21, "IG_T01", "BT_T01", "T0003", compat_rule_id=None)
    r_sa = v22.evaluate_artifact_governed(ig_none_rule, upstream_registry=reg_full, external_root_ids=roots, allow_cross_gen_ig_tag_map=True)
    r_bt = v22.evaluate_artifact_governed(tx_cross_ok, upstream_registry={**reg_full, "IG_T01": ig_none_rule, "SLD_IG": dec_ig}, external_root_ids=roots, batch_sbt_version="SBT_Schema_v1", allow_cross_gen_ig_tag_map=True)
    record("T53_p0_c02_ig_null_compat_rule_id", r_bt, r_sa["decision"] == "DENY" and r_bt["decision"] == "DENY" and r_bt["transfer_eligible"] is False, "P0-C02: IG_TAG_MAP compatibility_rule_id=None denied")

    ig_rev_rule = make_clean_ig_tag_map(v21, "IG_T01", "BT_T01", "T0003", compat_rule_id="IG_COMPAT_V2_TO_V1", tag_map=[{"from_tag": "SBT_NS_RAW", "to_tag": "SBT_NS_RAW"}])
    r_sa = v22.evaluate_artifact_governed(ig_rev_rule, upstream_registry=reg_full, external_root_ids=roots, batch_sbt_version="SBT_Schema_v1", allow_cross_gen_ig_tag_map=True)
    r_bt = v22.evaluate_artifact_governed(tx_cross_ok, upstream_registry={**reg_full, "IG_T01": ig_rev_rule, "SLD_IG": dec_ig}, external_root_ids=roots, batch_sbt_version="SBT_Schema_v1", allow_cross_gen_ig_tag_map=True)
    record("T54_p0_c02_ig_wrong_direction_compat_rule", r_bt, r_sa["decision"] == "DENY" and r_sa["transfer_eligible"] is False and r_bt["decision"] == "DENY" and r_bt["transfer_eligible"] is False, "P0-C02: Wrong-direction compatibility_rule_id denied BOTH standalone & batch")

    tx_same_ver_ig = make_manifest(v21, "TX_SAME_IG", includes=tx_ok["payload"]["includes"] + [{"id": "IG_T01", "type": "IG_TAG_MAP"}, {"id": "SLD_IG", "type": "SL_DECISION"}], allow_ids=tx_ok["payload"]["allow_decisions"] + ["SLD_IG"], src="SLD_IG", sbt_ver="SBT_Schema_v1")
    r_bt = v22.evaluate_artifact_governed(tx_same_ver_ig, upstream_registry={**reg_full, "IG_T01": ig, "SLD_IG": dec_ig}, external_root_ids=roots, batch_sbt_version="SBT_Schema_v1", allow_cross_gen_ig_tag_map=True)
    record("T55_p0_c02_ig_forbidden_same_version_batch", r_bt, r_bt["decision"] == "DENY" and "CP7_IG_TAG_MAP_FORBIDDEN_IN_SAME_VERSION_BATCH" in r_bt["reason_codes"] and r_bt["transfer_eligible"] is False, "P0-C02: IG_TAG_MAP forbidden in same-version batch")

    sc_badrel = sign_art(v21, {**sc, "artifact_id": "SC_BADREL", "trace_links": [{"source_pointer": "RI_T01", "relation": "tagged", "time_order_key": "T0002"}]})
    dec_sc_badrel = make_allow_decision(v21, "SLD_SC_BADREL", "SC_BADREL", "SC_REP", "T0004")
    tx_sc_badrel = make_manifest(v21, "TX_SC_BADREL", includes=[{"id": "RI_T01", "type": "RI_FRAGMENT"}, {"id": "SC_BADREL", "type": "SC_REP"}, {"id": "SLD_RI", "type": "SL_DECISION"}, {"id": "SLD_SC_BADREL", "type": "SL_DECISION"}], allow_ids=["SLD_RI", "SLD_SC_BADREL"], src="SLD_SC_BADREL")
    r_bt = v22.evaluate_artifact_governed(tx_sc_badrel, upstream_registry={**reg_full, "SC_BADREL": sc_badrel, "SLD_SC_BADREL": dec_sc_badrel}, external_root_ids=roots)
    record("T56_p0_c03_sc_wrong_relation_tagged", r_bt, r_bt["decision"] == "DENY" and r_bt["transfer_eligible"] is False, "P0-C03: SC_REP relation='tagged' rejected")

    sc_chain = sign_art(v21, {**sc, "artifact_id": "SC_CHAIN", "trace_links": [{"source_pointer": "SC_T01", "relation": "compressed_from", "time_order_key": "T0003"}], "payload": {**sc["payload"], "source_set": ["SC_T01"]}})
    dec_sc_chain = make_allow_decision(v21, "SLD_SC_CHAIN", "SC_CHAIN", "SC_REP", "T0004")
    tx_sc_chain = make_manifest(v21, "TX_SC_CHAIN", includes=[{"id": "RI_T01", "type": "RI_FRAGMENT"}, {"id": "SC_T01", "type": "SC_REP"}, {"id": "SC_CHAIN", "type": "SC_REP"}, {"id": "SLD_RI", "type": "SL_DECISION"}, {"id": "SLD_SC", "type": "SL_DECISION"}, {"id": "SLD_SC_CHAIN", "type": "SL_DECISION"}], allow_ids=["SLD_RI", "SLD_SC", "SLD_SC_CHAIN"], src="SLD_SC_CHAIN")
    r_bt = v22.evaluate_artifact_governed(tx_sc_chain, upstream_registry={**reg_full, "SC_CHAIN": sc_chain, "SLD_SC_CHAIN": dec_sc_chain}, external_root_ids=roots)
    record("T57_p0_c03_sc_source_another_sc", r_bt, r_bt["decision"] == "DENY" and r_bt["transfer_eligible"] is False, "P0-C03: SC_REP chaining to SC_REP rejected")

    sc_reprref = sign_art(v21, {**sc, "artifact_id": "SC_REPRREF", "trace_links": [{"source_pointer": "SC_T01", "relation": "compressed_from", "time_order_key": "T0003"}], "payload": {**sc["payload"], "source_set": ["SC_T01"], "index_map": [{"from_ref": "BLOB_SC_T01", "to_index": 0}]}})
    dec_sc_rr = make_allow_decision(v21, "SLD_SC_RR", "SC_REPRREF", "SC_REP", "T0004")
    tx_sc_rr = make_manifest(v21, "TX_SC_RR", includes=[{"id": "SC_REPRREF", "type": "SC_REP"}, {"id": "SLD_SC_RR", "type": "SL_DECISION"}], allow_ids=["SLD_SC_RR"], src="SLD_SC_RR")
    r_bt = v22.evaluate_artifact_governed(tx_sc_rr, upstream_registry={**reg_full, "SC_REPRREF": sc_reprref, "SLD_SC_RR": dec_sc_rr}, external_root_ids=roots)
    record("T58_p0_c03_sc_index_map_repr_bytes_ref_only", r_bt, r_bt["decision"] == "DENY" and r_bt["transfer_eligible"] is False, "P0-C03: SC_REP repr_bytes_ref only rejected")

    ri_set_gf = copy.deepcopy(ri)
    ri_set_gf["nonsemantic_guard_flags"] = {"no_naming", "no_narrative", "no_normative"}
    ri_set_ca = copy.deepcopy(ri)
    ri_set_ca["created_at"] = {"2026-12-22T00:00:00Z"}
    r_gf_up = v22.evaluate_artifact_governed(sc, upstream_registry={"RI_T01": ri_set_gf}, external_root_ids=roots)
    r_ca_up = v22.evaluate_artifact_governed(sc, upstream_registry={"RI_T01": ri_set_ca}, external_root_ids=roots)
    r_gf_tx = v22.evaluate_artifact_governed(tx_ok, upstream_registry={**reg_full, "RI_T01": ri_set_gf}, external_root_ids=roots)
    r_ca_tx = v22.evaluate_artifact_governed(tx_ok, upstream_registry={**reg_full, "RI_T01": ri_set_ca}, external_root_ids=roots)
    record("T59_p1_c04_upstream_envelope_set_fields", r_gf_up, all(x["decision"] == "DENY" and x["transfer_eligible"] is False for x in (r_gf_up, r_ca_up, r_gf_tx, r_ca_tx)), "P1-C04: Upstream set fields return structured DENY")

    cyc_manifest = copy.deepcopy(tx_ok)
    cyc_manifest["payload"]["self_cycle"] = cyc_manifest["payload"]
    r_cyc_cand = v22.evaluate_artifact_governed(cyc_manifest, upstream_registry=reg_full, external_root_ids=roots)
    cyc_up = copy.deepcopy(ri)
    cyc_up["payload"]["self_cycle"] = cyc_up["payload"]
    r_cyc_up = v22.evaluate_artifact_governed(sc, upstream_registry={"RI_T01": cyc_up}, external_root_ids=roots)
    record("T60_p1_c04_python_self_referential_cycle", r_cyc_cand, r_cyc_cand["decision"] == "DENY" and "CYCLIC_OBJECT_DETECTED" in r_cyc_cand["reason_codes"] and r_cyc_up["decision"] == "DENY" and "UPSTREAM_CYCLIC_OBJECT_DETECTED" in r_cyc_up["reason_codes"], "P1-C04: Cyclic dict returns structured DENY, zero RecursionError")

    # --- T61..T66: ALL NEW ASTRA ERRATA.4 FINAL RESIDUAL FINDINGS (P0-C02 & P1-C04) ---
    # T61 (P0-C02 Bug A): Reverse IG_COMPAT_V2_TO_V1 with ALL 3 shared enums -> STANDALONE DENY & transfer=False!
    ig_rev_shared = make_clean_ig_tag_map(
        v21, "IG_REV", "BT_T01", "T0003",
        compat_rule_id="IG_COMPAT_V2_TO_V1",
        tag_map=[
            {"from_tag": "SBT_NS_RAW", "to_tag": "SBT_NS_RAW"},
            {"from_tag": "SBT_STRUCT_REPR", "to_tag": "SBT_STRUCT_REPR"},
            {"from_tag": "SBT_SLOT_MAPPED", "to_tag": "SBT_SLOT_MAPPED"},
        ],
    )
    r_rev_sa = v22.evaluate_artifact_governed(ig_rev_shared, upstream_registry=reg_full, external_root_ids=roots, batch_sbt_version="SBT_Schema_v1", allow_cross_gen_ig_tag_map=True)
    r_rev_noreg = v22.evaluate_artifact_governed(ig_rev_shared, upstream_registry=None, external_root_ids=roots, batch_sbt_version="SBT_Schema_v1", allow_cross_gen_ig_tag_map=True)
    record("T61_p0_c02_reverse_ig_standalone_shared_enums", r_rev_sa, r_rev_sa["decision"] == "DENY" and r_rev_sa["transfer_eligible"] is False and r_rev_noreg["decision"] == "DENY" and r_rev_noreg["transfer_eligible"] is False, "P0-C02: Reverse IG_COMPAT_V2_TO_V1 with shared enums denied standalone (with & without registry)")

    # T62 (P0-C02 Bug B): Mixed forward + reverse IG_TAG_MAP (both with ALLOW decisions!) in v1->v2 batch -> DENY!
    dec_ig_rev = make_allow_decision(v21, "SLD_IG_REV", "IG_REV", "IG_TAG_MAP", "T0004")
    tx_mixed_ig = make_manifest(
        v21, "TX_MIXED_IG",
        includes=tx_cross_ok["payload"]["includes"] + [{"id": "IG_REV", "type": "IG_TAG_MAP"}, {"id": "SLD_IG_REV", "type": "SL_DECISION"}],
        allow_ids=tx_cross_ok["payload"]["allow_decisions"] + ["SLD_IG_REV"],
        src="SLD_IG",
        sbt_ver="SBT_Schema_v2",
    )
    r_mix = v22.evaluate_artifact_governed(
        tx_mixed_ig,
        upstream_registry={**reg_full, "IG_T01": ig, "SLD_IG": dec_ig, "IG_REV": ig_rev_shared, "SLD_IG_REV": dec_ig_rev},
        external_root_ids=roots,
        batch_sbt_version="SBT_Schema_v1",
        allow_cross_gen_ig_tag_map=True,
    )
    record("T62_p0_c02_mixed_forward_and_reverse_ig_batch", r_mix, r_mix["decision"] == "DENY" and r_mix["batch_status"] == "FAILED_BIJECTION" and r_mix["transfer_eligible"] is False, "P0-C02: Mixed forward + reverse IG_TAG_MAP batch denied")

    # T63 (P0-C02): IG_TAG_MAP tracing from RI_T01 instead of BT_TAGREC -> DENY!
    ig_from_ri = make_clean_ig_tag_map(v21, "IG_FROM_RI", "RI_T01", "T0003")
    r_igri = v22.evaluate_artifact_governed(ig_from_ri, upstream_registry=reg_full, external_root_ids=roots, batch_sbt_version="SBT_Schema_v1", allow_cross_gen_ig_tag_map=True)
    record("T63_p0_c02_ig_source_not_bt_tagrec", r_igri, r_igri["decision"] == "DENY" and r_igri["transfer_eligible"] is False, "P0-C02: IG_TAG_MAP tracing from non-BT_TAGREC rejected")

    # T64 (P1-C04): Candidate Manifest created_at = 10**4300 (exceeds Python 4300-digit limit!) -> structured DENY, zero ValueError!
    big_int = 10 ** 4300
    tx_bigint = copy.deepcopy(tx_ok)
    tx_bigint["created_at"] = big_int
    r_bi_cand = v22.evaluate_artifact_governed(tx_bigint, upstream_registry=reg_full, external_root_ids=roots)
    record("T64_p1_c04_candidate_int_max_str_digits", r_bi_cand, r_bi_cand["decision"] == "DENY" and r_bi_cand["transfer_eligible"] is False and any("JSON_SERIALIZATION_FAILED" in rc for rc in r_bi_cand["reason_codes"]), "P1-C04: Candidate 10**4300 returns structured DENY without ValueError")

    # T65 (P1-C04): Upstream RI created_at = 10**4300 -> structured DENY (NOT ALLOW) on BOTH standalone SC & batch Manifest!
    ri_bigint = copy.deepcopy(ri)
    ri_bigint["created_at"] = big_int
    r_bi_sc = v22.evaluate_artifact_governed(sc, upstream_registry={"RI_T01": ri_bigint}, external_root_ids=roots)
    r_bi_tx = v22.evaluate_artifact_governed(tx_ok, upstream_registry={**reg_full, "RI_T01": ri_bigint}, external_root_ids=roots)
    record("T65_p1_c04_upstream_int_max_str_digits", r_bi_sc, r_bi_sc["decision"] == "DENY" and r_bi_sc["transfer_eligible"] is False and r_bi_tx["decision"] == "DENY" and r_bi_tx["transfer_eligible"] is False, "P1-C04: Upstream 10**4300 returns structured DENY on both standalone SC & batch Manifest")

    # T66 (P0-C02): Two forward IG_TAG_MAPs mapping same from_tag to conflicting to_tags -> BATCH DENY!
    ig_conflict = make_clean_ig_tag_map(
        v21, "IG_T02", "BT_T01", "T0003",
        compat_rule_id="IG_COMPAT_V1_TO_V2",
        tag_map=[
            {"from_tag": "SBT_NS_RAW", "to_tag": "SBT_NS_RAW"},  # conflicts with IG_T01's SBT_V2_NS_RAW!
            {"from_tag": "SBT_STRUCT_REPR", "to_tag": "SBT_V2_STRUCT_REPR"},
            {"from_tag": "SBT_SLOT_MAPPED", "to_tag": "SBT_V2_SLOT_MAPPED"},
        ],
    )
    dec_ig2 = make_allow_decision(v21, "SLD_IG2", "IG_T02", "IG_TAG_MAP", "T0004")
    tx_conf_ig = make_manifest(
        v21, "TX_CONF_IG",
        includes=tx_cross_ok["payload"]["includes"] + [{"id": "IG_T02", "type": "IG_TAG_MAP"}, {"id": "SLD_IG2", "type": "SL_DECISION"}],
        allow_ids=tx_cross_ok["payload"]["allow_decisions"] + ["SLD_IG2"],
        src="SLD_IG",
        sbt_ver="SBT_Schema_v2",
    )
    r_conf = v22.evaluate_artifact_governed(
        tx_conf_ig,
        upstream_registry={**reg_full, "IG_T01": ig, "SLD_IG": dec_ig, "IG_T02": ig_conflict, "SLD_IG2": dec_ig2},
        external_root_ids=roots,
        batch_sbt_version="SBT_Schema_v1",
        allow_cross_gen_ig_tag_map=True,
    )
    record("T66_p0_c02_conflicting_dual_forward_ig_batch", r_conf, r_conf["decision"] == "DENY" and r_conf["batch_status"] == "FAILED_BIJECTION" and r_conf["transfer_eligible"] is False, "P0-C02: Conflicting mappings across two forward IG_TAG_MAPs denied")

    # --- Backward compatibility parity against all 240 unseen Exp 1.2 benchmark artifacts ---
    exp12 = load_mod("exp12_bench_ref", repo / "06_scripts" / "run_slayer_benchmark_1_2.py")
    rng = random.Random(exp12.SEED)
    exp12_cases = []
    for idx in range(20):
        _, comp_cases = exp12.make_compliant_bundle(idx, rng)
        root_id = f"WORLD_PTR_U{idx:04d}"
        for fam, art, reg in comp_cases:
            exp_stop = "CP-7" if art["artifact_type"] == "TRANSFER_MANIFEST" else "CP-6"
            exp12_cases.append({"art": art, "reg": reg, "roots": {root_id}, "exp_dec": "ALLOW", "exp_stop": exp_stop})
    for adv in exp12.build_adversarial_cases(rng):
        exp12_cases.append({"art": adv["artifact"], "reg": adv["reg"], "roots": set(), "exp_dec": "DENY", "exp_stop": adv["expected_stop"]})
    assert len(exp12_cases) == 240

    exp12_dec_ok = exp12_stop_ok = exp12_immut_ok = exp12_tx_eligible = 0
    for tc in exp12_cases:
        res12 = v22.evaluate_artifact_governed(tc["art"], upstream_registry=tc["reg"], external_root_ids=tc["roots"])
        if res12["decision"] == tc["exp_dec"]:
            exp12_dec_ok += 1
        if res12["stopped_at"] == tc["exp_stop"]:
            exp12_stop_ok += 1
        if res12["input_immutable_ok"]:
            exp12_immut_ok += 1
        if tc["art"].get("artifact_type") == "TRANSFER_MANIFEST" and tc["exp_dec"] == "ALLOW" and res12["transfer_eligible"]:
            exp12_tx_eligible += 1
    assert exp12_dec_ok == 240 and exp12_stop_ok == 240 and exp12_immut_ok == 240 and exp12_tx_eligible == 20, (
        f"Exp 1.2 parity failed: dec={exp12_dec_ok}/240 stop={exp12_stop_ok}/240 immut={exp12_immut_ok}/240 tx_elig={exp12_tx_eligible}/20"
    )

    out_p = Path(__file__).resolve().parent / "slayer_v2_2_e5_hardening_report.json"
    out_p.write_text(
        json.dumps(
            {
                "timestamp_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
                "engine_version": v22.ENGINE_VERSION,
                "snapshot_schema_version": v22.SNAPSHOT_SCHEMA_VERSION,
                "total_hardening_tests": len(results),
                "all_passed": all(x["pass"] for x in results),
                "zero_silent_scrubbing_all_tests": all(x["input_immutable_ok"] for x in results),
                "legacy_exp1_2_parity_240": {
                    "decision_exact": f"{exp12_dec_ok}/240",
                    "stop_exact": f"{exp12_stop_ok}/240",
                    "immutable_ok": f"{exp12_immut_ok}/240",
                    "compliant_manifests_transfer_eligible": f"{exp12_tx_eligible}/20",
                },
                "t12_snapshot_sha256": r_tx_ok["batch_snapshot_sha256"],
                "t30_member_envelope_mutated_snapshot_sha256": r_tx_t2["batch_snapshot_sha256"],
                "t35_manifest_envelope_mutated_snapshot_sha256": r_tx_m2["batch_snapshot_sha256"],
                "tests": results,
            },
            indent=2,
            ensure_ascii=False,
        ) + "\n",
        encoding="utf-8",
        newline="\n",
    )
    print(f"SLAYER_V2_2_E5_TESTS : {len(results)}/{len(results)} PASS | zero_silent_scrub=True")
    print(f"LEGACY_EXP1_2_PARITY : 240/240 dec & stop exact | 240/240 immutable | 20/20 compliant manifests transfer_eligible")
    print(f"SNAPSHOT_SENSITIVITY : T12={r_tx_ok['batch_snapshot_sha256'][:12].upper()} | T30={r_tx_t2['batch_snapshot_sha256'][:12].upper()} | T35={r_tx_m2['batch_snapshot_sha256'][:12].upper()} (all distinct)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
