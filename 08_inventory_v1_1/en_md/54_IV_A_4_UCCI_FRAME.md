---
is_ssot: true
release_version: "v1.1"
derived_mirror_of: "OAIF Inventory normalization table_v1.0_EN_20260428.docx"
source_sha256_short: "60b517c9bc44"
section_key: "IV.A.4"
outline_order: 54
major_section: "Section IV"
en_heading: "IV.A.4 UCCI_FRAME"
source_para_range: "P2227-P2283"
non_empty_paragraph_count: 56
excluded_blank_paragraphs: ["P2283"]
en_word_count: 1294
en_word_count_method: "alnum_hyphen_token_regex"
en_word_count_regex: "[A-Za-z0-9]+(?:[-'’][A-Za-z0-9]+)*"
generated_at: "2026-12-03 01:41:51"
v1_0_source_mirror: "54_IV_A_4_UCCI_FRAME.md"
v1_0_source_sha12: "1B7656048C5D"
generated_by: "v1.1 deterministic compositional builder (Rules v1.3 §12)"
---
# IV.A.4 UCCI_FRAME
<!-- P2227 -->
IV.A.4 UCCI_FRAME

<!-- P2228 -->
(EN Version)

<!-- P2229 -->
Normalized object type: Human-side governance artifact / context-governance frame artifact
Layer location: Human-side Governance Infrastructure → Human-side Governance Artifacts
Primary function in OAIF: To preserve the structured human-side frame by which context flow is classified, interpreted, and governed across OAIF work, especially through the distinction between Narrative, Directive, and Declaration streams
Not to be confused with: A machine-side memory module, a semantic self-model, a generic conversation log, a theory-domain ontology, or an unrestricted container for all prior discourse

<!-- P2230 -->
UCCI_FRAME is the human-side governance artifact in OAIF that records the active context-governance frame under which OAIF-related discourse is being organized and interpreted. Its purpose is to ensure that context does not circulate as an undifferentiated mass of prior text, but instead remains classified, bounded, and governable according to its functional role in the framework’s continuing development.

<!-- P2231 -->
This artifact is necessary because OAIF work unfolds across long time spans, many windows, multiple workspaces, different drafting phases, and mixed forms of discourse. In such conditions, not all prior text serves the same function. Some text expresses self-narration or situational background. Some text gives process instructions. Some text declares canonical decisions, approvals, or pragmatic commitments. If all of these are treated as the same kind of context, the framework becomes vulnerable to misweighting, semantic contamination, and false carryover of authority. UCCI_FRAME exists to prevent that collapse.

<!-- P2232 -->
It therefore answers the following governance question:

<!-- P2233 -->
By what explicit frame does OAIF classify and govern the different kinds of context that circulate through long-range human-side work, so that later reconstruction does not mistake all prior discourse for the same kind of authority?

<!-- P2234 -->
Its answer is: by preserving a context-classification frame in which incoming and inherited materials are understood through distinct stream roles rather than as one undifferentiated memory mass.

<!-- P2235 -->
This is why UCCI_FRAME must be understood as more than a storage artifact. It is not primarily a container of content. It is the governing frame that determines how content is to be interpreted once it enters the human-side continuity layer.

<!-- P2236 -->
In normalized OAIF usage, UCCI_FRAME is especially tied to the three core stream types:

<!-- P2237 -->
Narrative — self-narrative or situational material that provides historical or experiential context;

<!-- P2238 -->
Directive — process instructions that govern how work should proceed;

<!-- P2239 -->
Declaration — statements at the pragmatic layer of human governance practice that record approvals, adopted positions, locked decisions, or other authority-bearing governance acts.

<!-- P2240 -->
These stream types are not interchangeable. Their distinction is one of the main reasons User Context Continuity Interface (UCCI) can function as a continuity-supporting governance system rather than as a raw accumulation of discourse. UCCI_FRAME is the artifact that preserves this distinction as an explicit working frame.

<!-- P2241 -->
For this reason, UCCI_FRAME operates under four core UCCI_FRAME constraints on context governance.

<!-- P2242 -->
1. Functional differentiation of context

<!-- P2243 -->
The artifact must preserve that not all context has the same governance status. A narrative statement, a process directive, and a formal declaration may all be important, but they must not be treated as equivalent sources of authority.

<!-- P2244 -->
2. Context interpretation before context reuse

<!-- P2245 -->
The frame requires that inherited context be interpreted through its stream role before it is reused in later work. Reuse without stream-aware interpretation risks turning incidental prose into false canon, or vice versa.

<!-- P2246 -->
3. Human-side governance over continuity

<!-- P2247 -->
UCCI_FRAME belongs to the human-side governance plane. It does not function as a machine-side semantic memory or autonomous weighting engine. Its role is to preserve an explicit frame by which human participants can maintain context discipline across time.

<!-- P2248 -->
4. Boundary against undifferentiated carryover

<!-- P2249 -->
The artifact must prevent the common long-project failure mode in which “previously said” becomes a single undivided authority source. UCCI_FRAME exists precisely so that continuity is structured continuity, not indiscriminate accumulation.

<!-- P2250 -->
These constraints distinguish UCCI_FRAME from several superficially similar objects.

<!-- P2251 -->
It is not a generic conversation archive, because a conversation archive may store everything without distinguishing governance role.

<!-- P2252 -->
It is not a memory module, because it does not itself “remember” or semantically integrate past discourse.

<!-- P2253 -->
It is not a theory-domain construct, because it does not define OAIF’s ontology. It governs how context around the ontology is classified and preserved.

<!-- P2254 -->
It is not identical to UCCI as a broader governance layer. UCCI is the larger memory-governance framework; UCCI_FRAME is the specific artifact that records the interpretive frame through which UCCI-classified content is understood.

<!-- P2255 -->
Its identity is therefore precise: UCCI_FRAME is the artifact-level context-classification frame of UCCI within OAIF’s human-side governance infrastructure.

<!-- P2256 -->
This artifact is especially important because long-term theoretical work is easily damaged not only by forgetting, but also by remembering in the wrong way. A framework can preserve too much context without preserving the distinctions that make that context usable. In such cases, continuity becomes noise. UCCI_FRAME helps convert continuity from mere retention into governable context structure.

<!-- P2257 -->
It also supports cross-window and cross-workspace reconstruction. When work resumes after interruption, or when state is migrated between environments, later participants must know not only what prior material exists, but what kind of material it is. UCCI_FRAME provides that meta-level continuity. It helps answer questions such as:

<!-- P2258 -->
Is this prior text a narrative background statement or a binding declaration?

<!-- P2259 -->
Is this passage a directive for process or a conceptual claim?

<!-- P2260 -->
Should this item be treated as contextual support, operational instruction, or governance-level commitment?

<!-- P2261 -->
Without an explicit frame artifact, those questions are left to fragile recollection.

<!-- P2262 -->
UCCI_FRAME also works closely with other human-side governance artifacts and procedures.

<!-- P2263 -->
It relates to AST_CONFIG, because AST-side governance often depends on correctly interpreting the role of inherited context.

<!-- P2264 -->
It relates to UCCI_MG-HGPI, because memory-governance procedures need a stable frame in order to classify export, pruning, import, and reconstruction decisions.

<!-- P2265 -->
It supports SSCI_REPORT, because semantic-consistency review depends on knowing whether a statement being checked is canonical, directive, or merely narrative.

<!-- P2266 -->
It interacts with TERM_ENTRY and ABBREV_LOCK, because terminology governance may depend on whether a prior usage appeared in a declaration or only in exploratory narrative.

<!-- P2267 -->
It supports migration and initialization workflows, because transferred bundles must preserve not just content, but the frame under which content is to be read.

<!-- P2268 -->
At the same time, UCCI_FRAME must not be overread. It does not mean that every piece of discourse must be rigidly boxed into a single eternal category in all possible contexts. Nor does it replace higher-level canonical judgment. Its role is narrower and more practical: it preserves the active interpretive frame so that context can be reused without collapsing governance distinctions.

<!-- P2269 -->
Within the OAIF workflow, UCCI_FRAME is especially useful for:

<!-- P2270 -->
long-range continuity management,

<!-- P2271 -->
memory-governance operations,

<!-- P2272 -->
pruning and safe export/import procedures,

<!-- P2273 -->
cross-window reconstruction,

<!-- P2274 -->
reviewer-facing explanation of how context authority is differentiated,

<!-- P2275 -->
and reducing the risk that exploratory or autobiographical text is later mistaken for canonical theory.

<!-- P2276 -->
For reviewer use, the key interpretive rule is:

<!-- P2277 -->
UCCI_FRAME is the human-side artifact that records how OAIF context is functionally classified and interpreted across continuity work; it governs the frame of reuse, not the semantic content of the framework itself.

<!-- P2278 -->
A reader has understood this artifact correctly if they can distinguish all three of the following:

<!-- P2279 -->
UCCI_FRAME classifies context by governance role rather than storing content indiscriminately.

<!-- P2280 -->
Its purpose is to preserve structured continuity of context, not to function as a machine-side memory system.

<!-- P2281 -->
It matters because long-range OAIF work depends not only on preserving prior text, but on preserving the interpretive distinctions that tell later readers what that text counts as.

<!-- P2282 -->
If this distinction is lost, OAIF continuity work will become unstable in a characteristic way: prior discourse will still exist, but its authority structure will blur, causing narrative, directive, and declaration material to contaminate one another. Therefore, UCCI_FRAME must always be interpreted as the normalized context-governance frame artifact of OAIF, not as a generic memory store and not as a theory-domain object.
