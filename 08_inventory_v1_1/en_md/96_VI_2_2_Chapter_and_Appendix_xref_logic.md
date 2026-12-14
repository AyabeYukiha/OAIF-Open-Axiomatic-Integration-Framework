---
is_ssot: true
release_version: "v1.1"
derived_mirror_of: "OAIF Inventory normalization table_v1.0_EN_20260428.docx"
source_sha256_short: "60b517c9bc44"
section_key: "VI.2.2"
outline_order: 96
major_section: "Section VI"
en_heading: "VI.2.2 Chapter ↔ Appendix xref logic"
source_para_range: "P5523-P5583"
non_empty_paragraph_count: 56
excluded_blank_paragraphs: ["P5555", "P5565", "P5574", "P5582", "P5583"]
en_word_count: 716
en_word_count_method: "alnum_hyphen_token_regex"
en_word_count_regex: "[A-Za-z0-9]+(?:[-'’][A-Za-z0-9]+)*"
generated_at: "2026-12-03 01:41:51"
v1_0_source_mirror: "96_VI_2_2_Chapter_and_Appendix_xref_logic.md"
v1_0_source_sha12: "89185F4D7A2E"
generated_by: "v1.1 deterministic compositional builder (Rules v1.3 §12)"
---
# VI.2.2 Chapter ↔ Appendix xref logic
<!-- P5523 -->
VI.2.2 Chapter ↔ Appendix xref logic

<!-- P5524 -->
Normalized object type: Appendix-topology constraint / chapter-to-appendix cross-reference rule
Layer location: Section VI — Appendix Topology → VI.2 Appendix Topology
Primary function in OAIF: To preserve the logic by which main chapters refer to appendix-level support materials without absorbing those materials into the main argumentative flow
Not to be confused with: A full table of contents, a citation system, a footnote style rule, or a claim that appendix materials are secondary or optional

<!-- P5525 -->
VI.2.2 Chapter ↔ Appendix xref logic defines how OAIF main chapters and appendices are related.

<!-- P5526 -->
The central rule is:

<!-- P5527 -->
Main chapters carry the primary argumentative flow; appendices preserve detailed support structures, registries, procedures, artifacts, examples, and human-role infrastructure that make the main claims auditable without overloading the main text.

<!-- P5528 -->
This xref logic exists because OAIF contains many materials that are necessary for verification but too detailed for continuous main-body exposition. Chapter-to-appendix references therefore preserve both readability and auditability.

<!-- P5529 -->
For normalized OAIF interpretation, the following constraints are binding.

<!-- P5530 -->
1. Main chapters may invoke appendix support without duplicating it

<!-- P5531 -->
A chapter may state a concept, module, boundary, or procedure in the main text while directing the reader to the appendix for full registry, format, audit, or procedural detail.

<!-- P5532 -->
The correct reading is:

<!-- P5533 -->
xref prevents repetition while preserving traceability.

<!-- P5534 -->
2. Appendix references carry governance function

<!-- P5535 -->
An appendix reference is not merely a navigation convenience. It tells the reader where the supporting structure for a claim is stabilized.

<!-- P5536 -->
The correct reading is:

<!-- P5537 -->
xref links main claims to their support layer.

<!-- P5538 -->
3. Appendix support must not replace main-text argument

<!-- P5539 -->
Appendices provide detail, reproducibility, and audit support. They do not replace the conceptual responsibility of the main chapters.

<!-- P5540 -->
The correct reading is:

<!-- P5541 -->
main chapters argue; appendices support, specify, and audit.

<!-- P5542 -->
4. Appendix placement must remain function-sensitive

<!-- P5543 -->
Materials should be linked to the appendix that matches their support role.

<!-- P5544 -->
For example:

<!-- P5545 -->
genealogy and version lineage belong to Appendix A;

<!-- P5546 -->
terminology and invariants belong to Appendix B;

<!-- P5547 -->
v2.1 module registry belongs to Appendix C;

<!-- P5548 -->
artifacts and formats belong to Appendix D;

<!-- P5549 -->
boundary enforcement belongs to Appendix E;

<!-- P5550 -->
audit checklist belongs to Appendix F;

<!-- P5551 -->
minimal demonstration belongs to Appendix G;

<!-- P5552 -->
AST and human-role infrastructure belong to Appendix H.

<!-- P5553 -->
The correct reading is:

<!-- P5554 -->
xref must follow support function, not convenience.

<!-- P5556 -->
Normalized xref map

<!-- P5557 -->
The following chapter-to-appendix relations are the intended support logic:

<!-- P5558 -->
Chapter 3 — OAIF Overview → Appendix A
Genealogy and framework lineage support the overview of OAIF’s emergence and versioned structure.

<!-- P5559 -->
Chapter 4 — OAIF v2.1 LLM Profile → Appendices B–G
Terminology, module registry, artifact formats, boundary procedures, audit checklist, and minimal example support the v2.1-side specification.

<!-- P5560 -->
Chapter 5 — OAIF v3.0 AGI Profile → Appendices B and G
Terminology / invariants and minimal worked demonstration support the interpretation of v3.0 concepts without replacing the main v3.0 argument.

<!-- P5561 -->
Chapter 6 — Zero-Premise Ethics Architecture → Appendix B
Terminology and non-semantic invariants support the distinction between Zero-Premise Ethics and “no ethics.”

<!-- P5562 -->
Chapter 8 — Cross-Profile and Cross-Generational Compatibility → Appendices D–F
Data artifacts, boundary enforcement, and audit checklist support compatibility and cross-profile transfer logic.

<!-- P5563 -->
Chapter 9 — Human Role in OAIF: Aligned Sapient Translator → Appendix H
Human-role infrastructure supports the formal placement of AST within OAIF.

<!-- P5564 -->
This map is not meant to duplicate the Canonical TOC. It records only the appendix-support logic relevant to interpretation and audit.

<!-- P5566 -->
Forbidden readings

<!-- P5567 -->
The following readings are invalid under OAIF normalization:

<!-- P5568 -->
“Chapter-to-appendix xrefs are optional reading aids.”

<!-- P5569 -->
“Appendix material can be moved freely if the main chapter still reads smoothly.”

<!-- P5570 -->
“Appendix references are merely editorial notes.”

<!-- P5571 -->
“A chapter’s appendix support can be ignored without affecting auditability.”

<!-- P5572 -->
“Appendices replace the need for main-text argument.”

<!-- P5573 -->
“The xref map is a second full document topology.”

<!-- P5575 -->
Reviewer-facing rule

<!-- P5576 -->
Chapter ↔ Appendix xref logic preserves the traceable support relation between OAIF’s main argumentative chapters and appendix-level registries, procedures, artifacts, audit structures, examples, and human-role infrastructure.

<!-- P5577 -->
A reader has understood this xref logic correctly if they preserve all three distinctions:

<!-- P5578 -->
main chapters carry the primary argument;

<!-- P5579 -->
appendices preserve detailed support and audit structures;

<!-- P5580 -->
xref links are governance-relevant support relations, not decorative navigation aids.

<!-- P5581 -->
Therefore, VI.2.2 Chapter ↔ Appendix xref logic must be treated as the normalized cross-reference rule connecting OAIF’s main body to its appendix-side support topology, not as a footnote convention and not as a duplicate table of contents.
