---
is_ssot: true
release_version: "v1.1"
derived_mirror_of: "OAIF Inventory normalization table_v1.0_EN_20260428.docx"
source_sha256_short: "60b517c9bc44"
section_key: "VI.2.3"
outline_order: 97
major_section: "Section VI"
en_heading: "VI.2.3 Main-body topology governed by Canonical TOC"
source_para_range: "P5584-P5624"
non_empty_paragraph_count: 38
excluded_blank_paragraphs: ["P5607", "P5616", "P5624"]
en_word_count: 476
en_word_count_method: "alnum_hyphen_token_regex"
en_word_count_regex: "[A-Za-z0-9]+(?:[-'’][A-Za-z0-9]+)*"
generated_at: "2026-12-03 01:41:51"
v1_0_source_mirror: "97_VI_2_3_Main_body_topology_governed_by_Canonical_TOC.md"
v1_0_source_sha12: "487EACBC0B54"
generated_by: "v1.1 deterministic compositional builder (Rules v1.3 §12)"
---
# VI.2.3 Main-body topology governed by Canonical TOC
<!-- P5584 -->
VI.2.3 Main-body topology governed by Canonical TOC

<!-- P5585 -->
Normalized object type: Appendix-topology constraint / main-body topology authority rule
Layer location: Section VI — Appendix Topology → VI.2 Appendix Topology
Primary function in OAIF: To prevent Section VI from becoming a second authority over the main-body structure of the OAIF paper
Not to be confused with: A restatement of the full OAIF table of contents, an appendix map, a chapter summary, or a replacement for V.C.3 Canonical TOC

<!-- P5586 -->
VI.2.3 Main-body topology governed by Canonical TOC defines the authority boundary between Canonical TOC and Section VI Appendix Topology.

<!-- P5587 -->
The central rule is:

<!-- P5588 -->
The main-body structure of the OAIF paper is governed by the Canonical TOC. Section VI may record appendix-side topology and chapter-to-appendix support logic, but it must not duplicate or replace the Canonical TOC.

<!-- P5589 -->
This guardrail exists to prevent document-topology authority from splitting into two competing sources.

<!-- P5590 -->
For normalized OAIF interpretation, the following constraints are binding.

<!-- P5591 -->
1. Canonical TOC governs the main body

<!-- P5592 -->
The structure of the main OAIF paper—chapters, major sections, appendix placement, references, and index position—is governed by V.C.3 Canonical TOC.

<!-- P5593 -->
The correct reading is:

<!-- P5594 -->
main-body topology belongs to Canonical TOC, not to Section VI.

<!-- P5595 -->
2. Section VI governs only appendix-side support logic

<!-- P5596 -->
Section VI may describe how appendices support the main chapters, but it must not restate the full chapter hierarchy.

<!-- P5597 -->
The correct reading is:

<!-- P5598 -->
Section VI records support topology, not full document topology.

<!-- P5599 -->
3. No duplicate topology authority is allowed

<!-- P5600 -->
If the main-body structure is repeated in Section VI, later readers may become uncertain whether Canonical TOC or Section VI is authoritative.

<!-- P5601 -->
The correct reading is:

<!-- P5602 -->
one framework must not contain two competing sources of document-topology authority.

<!-- P5603 -->
4. Appendix xref logic does not replace chapter structure

<!-- P5604 -->
Chapter-to-appendix references explain support relations. They do not redefine the structure of the main text.

<!-- P5605 -->
The correct reading is:

<!-- P5606 -->
xref logic supports navigation and auditability; it does not govern chapter order.

<!-- P5608 -->
Forbidden readings

<!-- P5609 -->
The following readings are invalid under OAIF normalization:

<!-- P5610 -->
“Section VI is a second full table of contents.”

<!-- P5611 -->
“Appendix topology can redefine main-body structure.”

<!-- P5612 -->
“Canonical TOC and Section VI share equal authority over chapter topology.”

<!-- P5613 -->
“Chapter-to-appendix xrefs determine the order of main chapters.”

<!-- P5614 -->
“The main-body structure should be re-expanded inside Section VI.”

<!-- P5615 -->
“Section VI can replace V.C.3 Canonical TOC for document navigation.”

<!-- P5617 -->
Reviewer-facing rule

<!-- P5618 -->
Canonical TOC is the authority for OAIF main-body topology; Section VI only preserves appendix-side support structure and cross-reference logic.

<!-- P5619 -->
A reader has understood this guardrail correctly if they preserve all three distinctions:

<!-- P5620 -->
Canonical TOC governs the main body;

<!-- P5621 -->
Appendix Topology governs appendix-side support structure;

<!-- P5622 -->
xref logic supports interpretation and auditability without replacing chapter topology.

<!-- P5623 -->
Therefore, VI.2.3 Main-body topology governed by Canonical TOC must be treated as the normalized topology-authority rule preventing Section VI from duplicating or displacing the Canonical TOC.
