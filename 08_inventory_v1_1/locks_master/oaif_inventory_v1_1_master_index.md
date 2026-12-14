# OAIF Inventory Normalization Table `v1.1` — Master Terminology Lock Index

- **Release Version**: `v1.1` (Pre-Sign-Off Release Candidate — `2026-12-13`)
- **Master Workbook (`.xlsx`)**: `locks_master/oaif_inventory_v1_1_master_locks.xlsx` (`SHA-256 = 99B346C48CD2`)
- **Master JSON (`.json`)**: `locks_master/oaif_inventory_v1_1_master_locks.json` (`SHA-256 = E83D2A7CE112`)
- **Frozen `v1.0` Provenance Anchor**: `05_locks_master/OAIF_Inventory_Normalization_Table_v1.0_Master_Terminology_Locks_v2.0_Antigravity_20261213.xlsx` (`06EF06D25936`) / `.json` (`8499D6B51634`)
- **Active Canonical Locks (`Sheet 1`)**: **`4,585`** (`Confirmed = 181`, `Candidate lock = 1151`, `Provisional = 3253`, `PENDING = 0`)
- **Uniquely Bound Atomic Abbreviations (`Col 4 != N/A`)**: **`30`** (`29` inherited incl. `I-OV-014` `API → 應用程式介面` [software API only] + `1` new `V11-001` `HGPI → 人類端治理程序性介面`)
- **`FR13-10` Transition Provenance**: **`18`** `Superseded` `v1.0` locks archived in `Sheet 5` + JSON `superseded_v1_0_locks`; **`1`** scope-refined (`I-OV-014`, `Confirmed`); **`11`** newly minted (`V11-001`–`V11-011`); **`76`** surviving locks cross-reference synced (`F07`); **`0`** Check #5 prose-synonym errata exemptions remaining.
- **`Col 6` Taxonomy Scope Disclosure (Watchlist #3)**: All `11` newly minted `V11-*` locks + refined `I-OV-014` (`12` rows) strictly pass `Rules v1.3 §6.6` 13-class validation; `854` inherited `v1.0` rows retain pre-`v1.3` legacy `Col 6` labels without retroactive `v1.0` rewrite.

## Newly Minted `v1.1` Canonical Locks (`V11-001`–`V11-011`)

| Lock ID | Source section | EN full script | Col 4 | ZH-TW full script | Lock status | Errata |
| :--- | :--- | :--- | :---: | :--- | :---: | :--- |
| `V11-001` | `I Section Overview / IV.B` | Human-side Governance Procedural Interface | `HGPI` | 人類端治理程序性介面 | `Provisional` | `ERR-EN-020` |
| `V11-002` | `IV.A.7` | UCCI_MG-HGPI | `N/A` | UCCI_MG-HGPI | `Provisional` | `ERR-EN-020` |
| `V11-003` | `IV.B` | IV.B Section Overview — Human-side Governance Procedures / HGPIs | `N/A` | IV.B 節概論——人類端治理程序／人類端治理程序性介面 | `Provisional` | `ERR-EN-020` |
| `V11-004` | `IV.B.1` | HGPI-UCCI-INIT | `N/A` | HGPI-UCCI-INIT | `Provisional` | `ERR-EN-020` |
| `V11-005` | `IV.B.2` | HGPI-TMA-REGISTER | `N/A` | HGPI-TMA-REGISTER | `Provisional` | `ERR-EN-020` |
| `V11-006` | `IV.B.3` | HGPI-SSCI-CHECK | `N/A` | HGPI-SSCI-CHECK | `Provisional` | `ERR-EN-020` |
| `V11-007` | `IV.B.4` | HGPI-LIT-R0-ADD | `N/A` | HGPI-LIT-R0-ADD | `Provisional` | `ERR-EN-020` |
| `V11-008` | `IV.A` | human-side governance artifact layer | `N/A` | 人類端治理產出物件層 | `Provisional` | `ERR-EN-029` |
| `V11-009` | `V.A` | Section V.A Artifacts layer | `N/A` | V.A 產出物件輸出層 | `Provisional` | `ERR-EN-029` |
| `V11-010` | `I.6` | pragmatic layer of human governance practice | `N/A` | 人類治理實務層 | `Provisional` | `ERR-EN-009` |
| `V11-011` | `III.B.9` | pragmatic layer of scholarly discourse in OAIF-LIT | `N/A` | OAIF-LIT 學術論述語用層 | `Provisional` | `ERR-EN-009` |

## Archived `Superseded` `v1.0` Locks (`18` Locks in `Sheet 5`)

| `v1.0` Lock ID | `v1.0` EN full script | `v1.0` Status → `v1.1` | Successor | Errata |
| :--- | :--- | :---: | :--- | :--- |
| `III-A-01-OV-044` | causal stories | `Confirmed` → `Superseded` | `III-A-01-b-043` | `ERR-EN-001` |
| `II-04-142` | Stylistic consistency | `Confirmed` → `Superseded` | `I-04-012` | `ERR-EN-002` |
| `III-A-03-c-046` | ontological classes | `Provisional` → `Superseded` | `III-A-03-d-062` | `ERR-EN-003` |
| `III-A-03-a-050` | conceptual classes | `Provisional` → `Superseded` | `III-A-01-b-090` | `ERR-EN-004` |
| `III-A-03-b-106` | semantic classes | `Provisional` → `Superseded` | `III-A-03-g-101` | `ERR-EN-005` |
| `II-06-013` | standalone axiom | `Candidate lock` → `Superseded` | `II-OV-050` | `ERR-EN-006` |
| `II-04-141` | Output agreement | `Candidate lock` → `Superseded` | `I-04-011` | `ERR-EN-007` |
| `I-06-043` | Pragmatic layer | `Provisional` → `Superseded` | `V11-010` | `ERR-EN-009` |
| `III-B-11-015` | literature-led semantic capture | `Provisional` → `Superseded` | `III-B-09-017` | `ERR-EN-011` |
| `IV-OV-025` | human-side procedural APIs | `Provisional` → `Superseded` | `V11-001` | `ERR-EN-020` |
| `IV-A-07-001` | UCCI_MG-API | `Provisional` → `Superseded` | `V11-002` | `ERR-EN-020` |
| `IV-B-OV-001` | IV.B Section Overview — Human-side Governance Procedures / APIs | `Provisional` → `Superseded` | `V11-003` | `ERR-EN-020` |
| `IV-B-OV-012` | API-like naming | `Provisional` → `Superseded` | `V11-001` | `ERR-EN-020` |
| `IV-B-01-001` | API-UCCI-INIT | `Provisional` → `Superseded` | `V11-004` | `ERR-EN-020` |
| `IV-B-02-001` | API-TMA-REGISTER | `Provisional` → `Superseded` | `V11-005` | `ERR-EN-020` |
| `IV-B-03-001` | API-SSCI-CHECK | `Provisional` → `Superseded` | `V11-006` | `ERR-EN-020` |
| `IV-B-04-001` | API-LIT-R0-ADD | `Provisional` → `Superseded` | `V11-007` | `ERR-EN-020` |
| `IV-A-OV-012` | artifact layer | `Provisional` → `Superseded` | `V11-008` | `ERR-EN-029` |
