---
is_ssot: true
release_version: "v1.1"
derived_mirror_of: "OAIF Inventory normalization table_v1.0_EN_20260428.docx"
source_sha256_short: "60b517c9bc44"
section_key: "III.B.10"
outline_order: 47
major_section: "Section III"
en_heading: "III.B.10 LIT-R0 — Reference Index Layer"
source_para_range: "P1774-P1835"
non_empty_paragraph_count: 61
excluded_blank_paragraphs: ["P1835"]
en_word_count: 971
en_word_count_method: "alnum_hyphen_token_regex"
en_word_count_regex: "[A-Za-z0-9]+(?:[-'’][A-Za-z0-9]+)*"
generated_at: "2026-12-03 01:41:51"
v1_0_source_mirror: "47_III_B_10_LIT_R0_Reference_Index_Layer.md"
v1_0_source_sha12: "F4A36E8622F2"
generated_by: "v1.1 deterministic compositional builder (Rules v1.3 §12)"
---
# III.B.10 LIT-R0 — Reference Index Layer
<!-- P1774 -->
III.B.10 LIT-R0 — Reference Index Layer

<!-- P1775 -->
Normalized object type: Governance object / metadata-only reference indexing layer
Layer location: Governance Objects / Protocols → OAIF-LIT Subsystem
Primary function in OAIF: To preserve a lightweight, auditable index of cited or consulted literature without importing semantic content from those sources into OAIF’s canonical architecture
Not to be confused with: A literature summary layer, a semantic knowledge base, a concept-ingestion mechanism, a related-work interpretation engine, or a repository of adopted theoretical content

<!-- P1776 -->
LIT-R0 — Reference Index Layer is the metadata-only indexing layer within the OAIF-LIT Subsystem. Its purpose is to record that a source exists, what it is, and where it belongs in the citation and review workflow, while explicitly refusing to treat the source as already semantically integrated into OAIF.

<!-- P1777 -->
LIT-R0 is necessary because OAIF requires a way to interact with literature in a traceable and reviewer-legible manner, but it also requires strong protection against semantic contamination. In ordinary research workflows, once a paper is logged into a literature system, it is often treated as implicitly available for conceptual borrowing. OAIF rejects that default. A source may be indexed for reference, citation, retrieval, comparison, or audit without being admitted as part of OAIF’s internal semantic layer. LIT-R0 exists to formalize that distinction.

<!-- P1778 -->
It therefore answers the following governance question:

<!-- P1779 -->
How may OAIF keep an auditable record of external literature without allowing the indexing layer itself to become a hidden semantic import channel?

<!-- P1780 -->
Its answer is: by restricting the layer to reference metadata only.

<!-- P1781 -->
This restriction is the defining feature of LIT-R0. The layer may store items such as:

<!-- P1782 -->
title,

<!-- P1783 -->
author,

<!-- P1784 -->
publication year,

<!-- P1785 -->
DOI or persistent identifier,

<!-- P1786 -->
publication venue,

<!-- P1787 -->
section coverage,

<!-- P1788 -->
internal paper ID,

<!-- P1789 -->
citation-management hooks,

<!-- P1790 -->
and other retrieval-oriented metadata.

<!-- P1791 -->
But it must not store, as part of its canonical function:

<!-- P1792 -->
semantic summaries of the paper’s claims,

<!-- P1793 -->
adopted conceptual definitions,

<!-- P1794 -->
evaluative interpretations of the paper’s meaning,

<!-- P1795 -->
hidden mappings from the paper’s vocabulary into OAIF ontology,

<!-- P1796 -->
or prose that silently transforms “indexed source” into “integrated theory component.”

<!-- P1797 -->
In other words, LIT-R0 preserves reference traceability without semantic uptake.

<!-- P1798 -->
For this reason, LIT-R0 operates under four core LIT-R0 constraints on reference indexing.

<!-- P1799 -->
1. Metadata-only admissibility

<!-- P1800 -->
Only metadata-level reference information may enter LIT-R0 as canonical content. If semantic content is needed for analysis, that content must be handled elsewhere under stricter governance, not inside the index layer itself.

<!-- P1801 -->
2. No implicit adoption through indexing

<!-- P1802 -->
The presence of a paper in LIT-R0 does not imply that OAIF agrees with it, inherits from it, or has normalized its terminology. Indexing is not endorsement, and it is not conceptual adoption.

<!-- P1803 -->
3. Retrieval and audit priority

<!-- P1804 -->
The layer exists to support reproducibility, citation traceability, and later reviewer-facing recovery. Its value lies in making literature handling auditable, not interpretively complete.

<!-- P1805 -->
4. Separation from semantic comparison

<!-- P1806 -->
If an indexed source later becomes part of a structural comparison, critique, or conceptual contrast, that later act must remain explicitly separate from the LIT-R0 record itself. The index entry stays metadata-only even when later discourse becomes semantically richer elsewhere.

<!-- P1807 -->
These constraints distinguish LIT-R0 from an annotated bibliography or literature-notes database. An annotated bibliography already begins to interpret sources. LIT-R0 does not. Its role is closer to a reference registry than to a knowledge layer. OAIF adopts this restriction because even brief summaries can carry uncontrolled assumptions from external frameworks into the system’s internal language.

<!-- P1808 -->
This makes LIT-R0 especially important in long-running work. As OAIF grows, cited literature accumulates. Without a metadata-only layer, two problems appear quickly:

<!-- P1809 -->
sources become hard to track and audit, or

<!-- P1810 -->
source tracking gradually mutates into concept assimilation.

<!-- P1811 -->
LIT-R0 prevents both by giving OAIF a minimal reference memory that is stable, reusable, and semantically disciplined.

<!-- P1812 -->
LIT-R0 also helps separate three acts that academic writing often blurs:

<!-- P1813 -->
Indexing a source

<!-- P1814 -->
Discussing a source

<!-- P1815 -->
Adopting part of a source into one’s framework

<!-- P1816 -->
Under OAIF-LIT governance, LIT-R0 only performs the first. The second and third, if they occur at all, must happen in explicitly governed later layers of work.

<!-- P1817 -->
This object works closely with other governance structures.

<!-- P1818 -->
It sits inside the OAIF-LIT Subsystem, which governs literature handling overall.

<!-- P1819 -->
It is supported by the Literature SOP, which defines how literature may be compared or processed at the pragmatic layer of scholarly discourse in OAIF-LIT.

<!-- P1820 -->
It is protected by Appendix B terminology locks, because source indexing must not silently overwrite canonical OAIF definitions.

<!-- P1821 -->
It is relevant to preprint review and references preparation, because it gives reviewers and future editors a stable way to identify what sources have been registered.

<!-- P1822 -->
At the same time, LIT-R0 must not be overread. It is not an anti-literature device. It does not forbid deep reading, comparison, or critique. It simply insists that the reference index itself remain semantically light so that citation infrastructure does not become a covert ontology layer.

<!-- P1823 -->
Within the OAIF workflow, LIT-R0 is especially useful for:

<!-- P1824 -->
maintaining reproducible reference inventories,

<!-- P1825 -->
recording section coverage for cited works,

<!-- P1826 -->
supporting later reference formatting,

<!-- P1827 -->
and distinguishing canonical OAIF content from merely indexed external literature.

<!-- P1828 -->
For reviewer use, the key interpretive rule is:

<!-- P1829 -->
LIT-R0 is a metadata-only reference registry: it records what sources exist and how they are tracked, but it does not itself summarize, interpret, or semantically integrate those sources into OAIF.

<!-- P1830 -->
A reader has understood this governance object correctly if they can distinguish all three of the following:

<!-- P1831 -->
LIT-R0 stores reference metadata, not conceptual content.

<!-- P1832 -->
Indexing a source in LIT-R0 does not mean OAIF has adopted that source’s theory or terminology.

<!-- P1833 -->
The layer exists to support auditability and citation discipline while preventing literature indexing from becoming semantic contamination.

<!-- P1834 -->
If this distinction is lost, OAIF’s reference layer will gradually become a hidden literature-assimilation layer, and the framework’s external citations will begin to rewrite its internal architecture by stealth. Therefore, LIT-R0 — Reference Index Layer must always be interpreted as the normalized metadata-only literature index of OAIF, not as an annotated bibliography and not as a semantic literature store.
