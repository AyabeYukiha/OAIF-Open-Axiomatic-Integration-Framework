---
is_ssot: true
release_version: "v1.1"
derived_mirror_of: "OAIF Inventory normalization table_v1.0_EN_20260428.docx"
source_sha256_short: "60b517c9bc44"
section_key: "VI.2"
outline_order: 94
major_section: "Section VI"
en_heading: "VI.2 Appendix Topology"
source_para_range: "P5410-P5447"
non_empty_paragraph_count: 34
excluded_blank_paragraphs: ["P5429", "P5438", "P5446", "P5447"]
en_word_count: 473
en_word_count_method: "alnum_hyphen_token_regex"
en_word_count_regex: "[A-Za-z0-9]+(?:[-'’][A-Za-z0-9]+)*"
generated_at: "2026-12-03 01:41:51"
v1_0_source_mirror: "94_VI_2_Appendix_Topology.md"
v1_0_source_sha12: "8BB407530B4B"
generated_by: "v1.1 deterministic compositional builder (Rules v1.3 §12)"
---
# VI.2 Appendix Topology
<!-- P5410 -->
VI.2 Appendix Topology

<!-- P5411 -->
Normalized object type: Document-topology control section / appendix-side reference structure
Layer location: Section VI — Interpretation Constraints / Appendix Topology / Terminology Locks → VI.B Appendix Topology
Primary function in OAIF: To preserve the appendix-side structure and chapter-to-appendix reference logic required for stable navigation, auditability, and reviewer interpretation
Not to be confused with: The Canonical TOC, a full restatement of the main paper structure, a generic appendix list, or a miscellaneous supplement index

<!-- P5412 -->
VI.2 Appendix Topology defines the normalized structure of OAIF’s appendix support layer. Its purpose is to ensure that the appendices are read as a governed support architecture rather than as loose supplementary material.

<!-- P5413 -->
The central rule is:

<!-- P5414 -->
Appendix Topology governs the structure and reference function of Appendix A–H, while the main-body structure remains governed by the Canonical TOC.

<!-- P5415 -->
This distinction prevents the inventory from creating two competing sources of document-topology authority.

<!-- P5416 -->
For normalized OAIF interpretation, the following constraints are binding.

<!-- P5417 -->
1. Appendix A–H form a structured support layer

<!-- P5418 -->
The appendices must be interpreted as a planned support topology. They preserve materials that are necessary for reproducibility, auditability, terminology control, boundary enforcement, and human-role explanation, but that would overload the main text if fully expanded there.

<!-- P5419 -->
The correct reading is:

<!-- P5420 -->
Appendix A–H are structured support components, not leftover storage.

<!-- P5421 -->
2. Chapter ↔ Appendix references preserve audit logic

<!-- P5422 -->
Main chapters may depend on appendix-level detail without fully embedding it in the main argument. The appendix cross-reference structure allows the paper to remain readable while preserving deeper support material.

<!-- P5423 -->
The correct reading is:

<!-- P5424 -->
chapter-to-appendix references preserve traceable support relations between argument and evidence / specification / procedure.

<!-- P5425 -->
3. Main-body topology is governed elsewhere

<!-- P5426 -->
VI.2 must not restate the full chapter structure of OAIF. That authority belongs to V.C.3 Canonical TOC.

<!-- P5427 -->
The correct reading is:

<!-- P5428 -->
Canonical TOC governs the main body; Appendix Topology governs appendix-side support and xref structure.

<!-- P5430 -->
Forbidden readings

<!-- P5431 -->
The following readings are invalid under OAIF normalization:

<!-- P5432 -->
“VI.2 is another table of contents for the whole paper.”

<!-- P5433 -->
“Appendix A–H are optional extras.”

<!-- P5434 -->
“Appendix placement has no interpretive function.”

<!-- P5435 -->
“Chapter-to-appendix references are merely editorial conveniences.”

<!-- P5436 -->
“The appendix structure can be freely rearranged without affecting auditability.”

<!-- P5437 -->
“Section VI replaces the Canonical TOC as the document-topology authority.”

<!-- P5439 -->
Reviewer-facing rule

<!-- P5440 -->
VI.2 Appendix Topology preserves the appendix-side support structure of OAIF and its chapter-cross-reference logic, while leaving the main-body topology under the authority of the Canonical TOC.

<!-- P5441 -->
A reader has understood this section correctly if they preserve all three distinctions:

<!-- P5442 -->
Appendix Topology governs appendix-side structure, not the whole paper structure.

<!-- P5443 -->
Appendix A–H are audit and support components, not miscellaneous supplements.

<!-- P5444 -->
Canonical TOC remains the authority for main-body organization.

<!-- P5445 -->
Therefore, VI.2 Appendix Topology must be treated as the normalized appendix-side document-topology control section of the OAIF inventory, not as a duplicate TOC and not as an unstructured appendix inventory.
