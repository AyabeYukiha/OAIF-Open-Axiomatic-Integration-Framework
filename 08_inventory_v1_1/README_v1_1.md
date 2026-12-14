# OAIF Inventory Normalization Table `v1.1` — Pre-Sign-Off Release Candidate (`2026-12-13`)

- **Status**: Pre-Sign-Off Release Candidate staged in `07_audit_logs\v1_1_release_candidate\` (`Rules v1.3 FINAL §12`, `FR13-12` / `FR13-13` / `F01`). Ready for Astra 6.2 Pass 2 closure verification and single-package Human AST final sign-off.
- **Publication Protocol**: Upon Human AST sign-off bound to `RELEASE_CANDIDATE_SHA256_MANIFEST.json` (`package_root_sha256`), publish byte-identically into `08_inventory_v1_1\`, verify 100% file-by-file SHA-256 identity, and simultaneously activate `08_inventory_v1_1\migration_manifest_v1_0_to_v1_1.json` + `08_inventory_v1_1\en_md\` as the unique `v1.1` structural outline carrier.
- **Deferred Human-Facing `.docx`**: Intentionally deferred per `Rules v1.3 §12.3` until post-`2026-02` OAIF thesis discourse and local sandbox experimental records are integrated.
- **Immutable `v1.0` Provenance**: Zero mutations made to `02_manuscript_en\`, `03_manuscript_zhtw\`, `04_locks_raw\` (`97` files), `05_locks_master\` (`06EF06D25936` / `8499D6B51634`), or `07_audit_logs\vi3_frozen\` (`3777B6AA8D9C` / `BD5C36C5B6AD`).

## Verified Candidate Package Highlights

| Deliverable | Relative Path | Key Verified Metrics | SHA-256 (12) |
| :--- | :--- | :--- | :---: |
| **Bilingual Manuscript (`EN` & `ZH-TW`)** | `en_md/` & `zhtw_md/` | `99` + `99` = `198` files (`00_TOC_Index.md` + `#01`–`#98`), 100% 1:1 identical filenames, `310` EN paragraphs + `97` ZH files updated + `#98` rebuilt from `v1.1` Master | See `RELEASE_CANDIDATE_SHA256_MANIFEST.json` |
| **`v1.1` Master Workbook (`.xlsx`)** | `locks_master/oaif_inventory_v1_1_master_locks.xlsx` | `4,585` active locks (`181` Confirmed / `1,151` Candidate / `3,253` Provisional / `0` PENDING), `30` bound atomic abbrs, `18` `Superseded` in `Sheet 5`, `76` surviving locks synced (`F07`) | `99B346C48CD2` |
| **`v1.1` Master JSON (`.json`)** | `locks_master/oaif_inventory_v1_1_master_locks.json` | Full 5-sheet JSON + `superseded_v1_0_locks` + `FR13-10` derivation provenance | `E83D2A7CE112` |
| **`v1.1` Master Index** | `locks_master/oaif_inventory_v1_1_master_index.md` | Quick lookup of `V11-001`–`V11-011`, `18` `Superseded` locks, & Watchlist #3 `Col 6` disclosure | `6591CED7DF21` |
| **`v1.0 → v1.1` Migration Manifest** | `migration_manifest_v1_0_to_v1_1.json` | Complete 99-unit map, `56/56` `ERR-EN` dispositions, `22`-chapter `ERR-EN-025` map, `310` EN paragraph + `97` ZH file diffs | `6F0BA197DF36` |
| **Official `16/16` Master Audit Report** | `audit_reports/audit_16pt_v1_1_candidate.md` | **`PASS (16/16, 0 WARN, 0 FAIL)`**, `MASTER_CONSOLIDATED`, `97` raw files verified, **`0`** Check #5 prose-synonym errata exemptions (`F10`) | `D110A8777D72` |
| **Official `16/16` Master Audit JSON** | `audit_reports/audit_16pt_v1_1_candidate.json` | Structured `HGPI-SSCI-CHECK` report (`schema oaif_ssci_16pt_audit_v2.1`) | `888B8D59F06A` |
| **Section `VI.3` (`#98`) Bilingual** | `en_md/98_VI_3_terminology_locks.md` & `zhtw_md/98_VI_3_terminology_locks.md` | Rebuilt from `v1.1` Master JSON (`F09`): Table B = `30` abbrs, Table C = `V11-002`/`V11-004`–`007`, Table 3.3.A = `4,585` | `47B49F720726` / `6BFD78545C4C` |

## Honest `Col 6` Taxonomy Scope Disclosure (`Watchlist #3`)
- All `11` newly minted `V11-*` locks and scope-refined `I-OV-014` (`12` rows) strictly pass `Rules v1.3 §6.6` 13-class validation (`0` illegal classes).
- `854` inherited `v1.0` rows retain pre-`v1.3` legacy `Col 6` labels (e.g., `I-OV-001`) preserved without retroactive mutation of immutable `v1.0` raw archives.
