# AI risk taxonomy 0.7: final methods and results

Completed 2026-12-25T00:06:03.789706+00:00. Dataset: 592 HEART L4 risk cards, 1,493 links to 248 risk-evidence sources. This report distinguishes new panel results, unavailable results, Project interpretations and independent disagreement.

## Main findings

The primary panel produced 554 settled category sets, 33 available but unresolved sets, and 5 unavailable results. Of the 587 complete panels, 146 differ from the previous 0.6.1 category set. There are 10 multiple-category results among complete panels. 0 settled N category sets lack agreement on the specific N reason. An unresolved N is an aggregation status, never a low-harm finding.

The independent blind OpenAI review returned all 592 records. Exact category-set agreement with complete primary panels is 458/587 (78.0%), and 446/554 (80.5%) for settled primary panels. These are inter-LLM comparisons, not legal accuracy estimates. Disagreements are preserved rather than overwritten by the validator.

| Category or status | New complete panel memberships | Display memberships including historical fallback |
|---|---:|---:|
| U | 2 | 3 |
| H | 282 | 283 |
| T | 18 | 18 |
| M | 3 | 3 |
| N | 292 | 295 |

Memberships can overlap. U, H, T and M are the four broad categories. N is unclassified, outside those categories. The 5 unavailable cards retain the previous mapping only as a labelled historical display fallback. Their new category set is empty, not N and not a substituted blind judgement.

## Method selection and audit of the previous execution

The primary reference is Xiong, C., Zheng, G., Ma, X., Li, C. and Zeng, J. (2025), *DelphiAgent: A trustworthy multi-agent verification framework for automated fact verification*, Information Processing & Management, 62(6), 104241, [doi:10.1016/j.ipm.2025.104241](https://doi.org/10.1016/j.ipm.2025.104241). The publisher abstract and [author implementation](https://github.com/zjfgh2015/DelphiAgent/tree/1ad23254fa59d034f6c7f498d7b7a08ab8eede36) were inspected. The paywalled journal full text was not claimed as read. Selection considered peer review, categorical evidence-grounded judging, accessible implementation, external validation and disclosed limitations. It is the closest selected architecture, not a universally established gold standard for legal-risk mapping.

The pinned implementation separates evidence verification, three independent checking agents, anonymous synthesis, iterative reassessment up to three rounds, and finalisation. Our adaptation replaces factuality labels with multi-label legal-risk matching; uses legal scope, rights/safety and taxonomy/evidence roles; freezes verified selected passages instead of new evidence mining; and uses a deterministic consensus rule instead of allowing a finaliser to override dissent. These are explicit departures, not an exact replication.

Park et al. (2026, online 2025), *How does AI compare to the experts in a Delphi setting: simulating medical consensus with large language models*, International Journal of Surgery, 112(2), 2374–2385, [doi:10.1097/JS9.0000000000003631](https://pubmed.ncbi.nlm.nih.gov/41092428/), informs separate external comparison and round-level reporting. Its clinical human-comparison results are not transferred to law. Lorenz and Fritz (2026), [*Scalable Delphi: Large Language Models for Structured Risk Estimation*, arXiv:2602.08889v1](https://arxiv.org/html/2602.08889v1), informs evidence sensitivity and calibration distinctions as a preprint, not a verified peer-reviewed ICML paper. Qian et al. (2025) is a supplementary workshop comparison. All five methodological records, including MASI, are in `sources/method_references.json`.

The prior 0.6 execution did have separate role votes, anonymous feedback, three rounds and blind comparison. It could not reproduce the latest citation inputs, complete call-level provider metadata and controlled perturbation analysis as one frozen execution. The 114-card subsequent editorial review was not a new Delphi. The audit is recorded in `analysis/METHOD_SELECTION_AND_V06_AUDIT.md`. Comparing the old 528 eligible bodies with the latest master found zero title or definition changes. Latest literature links and rereading records were nevertheless newly frozen and supplied.

## Inputs and approved classification rules

All 592 latest titles and full definitions, risk-type and area descriptions, and all 1,493 selected source passages were provided. The latest Claude citation master, XLSX, JSON, handover and prior mapping are immutable copies under `private/`. Original source metadata and relations remain in the exact judge inputs. During final release checking a concurrent Claude update (commit 5a5d1fb) corrected two bibliographic records only: the N137 preprint date/venue and undated N199. The release exports incorporate those corrections, while source identities, passages, relations, pages, URLs, titles, definitions and votes are unchanged. Amendment 10 records this post-run overlay; judges are not claimed to have seen the revised bibliographic strings. Fifty-five cards have only broad-context references. Prior labels and owner choices were absent from judge inputs.

The four approved decisions remain: GPAI must be supported by the card body; expressly named harms in recital 110 and Code Appendix 1.1 can receive the Project scale presumption; L2 represents the legal basis; and the former 261 are rejudged on the same basis as the rest. The scale presumption never replaces GPAI or significant harm. Hs and Hw are Project placements within High, not statutory Article 6 routes. Generic Article 9(1)–(5), Article 15(1) and generic Article 15(4) resilience cannot classify every error as High. Hr is conditional on independently established high-risk status and applicable scope, including Articles 2(2), 2(13) and 6(3). M requires the approved positive four-factor small-harm finding, not merely the absence of a provision.

The legal packet freezes the [27 July 2026 consolidated EU AI Act](https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:02024R1689-20260727), official recitals and Safety and Security Code text. In this consolidation machinery Regulation 2023/1230 is Annex I Section B point 21. A generic robot/machinery description does not establish all Chapter III duties. Source grades distinguish Law, Code, Guidance, Draft and Project. Literature supports risk descriptions and cannot itself determine legal status.

## Execution, blinding and consensus

Three fresh Claude Code role sessions used the provider model identifier `claude-opus-5-5`, with no tools, external MCPs, resumed conversation or prior labels. They are three roles of the same underlying model, not three independent model families. Round-one batches contain up to 32 deterministically shuffled cards; later batches up to 24. The separate LLM mediator receives shuffled anonymous records, summarises disagreements without recommending a category, and retains minority evidence. Judges receive their previous answer, shuffled anonymous records and feedback, and may maintain dissent. Settled cards stop and carry forward explicitly. Maximum rounds: three.

All three valid non-blocked judges must agree on the complete category set. For each non-N legal category, at least two must also share an exact normalised route/provision. Equivalent non-statutory Hw grounds use the frozen Project H5 route; raw original wording remains available. M has no dedicated statutory provision. N reasons need two matching votes, otherwise reason `no_consensus`; category settlement and reason support are recorded separately. Missing, invalid and blocked responses never reduce the denominator or count as N votes. The blind reviewer does not fill missing primary votes.

| Round, effective with explicit carry | Accepted fresh valid votes | Accepted fresh blocked records | Complete panels | Settled sets | Unresolved available | Unavailable | MASI alpha on complete panels |
|---|---:|---:|---:|---:|---:|---:|---:|
| 1 | 1774 | 1 | 590 | 487 | 103 | 2 | 0.787 |
| 2 | 303 | 0 | 587 | 538 | 49 | 5 | 0.898 |
| 3 | 207 | 0 | 587 | 554 | 33 | 5 | 0.930 |

The internal dated protocol was frozen before aggregate outcome analysis. It is not an externally registered preregistration. Original registration and dated amendments remain unchanged. Amendments document M basis handling, expansion of blind validation to 592, controls, fixed denominators and stale-vote prevention, limited statutory calibration, a single schema-completion pass for malformed/missing initial records, control clarification, the Project-basis validator correction, and a post-outcome clarification of derived grade aggregation. The latter restored valid original responses for 21 IDs and forced affected available cards into round three. The unchanged actual round-two input snapshots preserve the earlier feedback lineage. A held worker was restarted before any round-three call to load corrected code. No fourth Delphi round was used to force agreement.

The initial schema-completion pass supplied no preferred category and never retried an actual refusal or unknown failed call. Reconstruction gives the first valid original record precedence over a repair, with all raw attempts and snapshots retained. The separate implementation auditor passed 34 earlier synthetic checks and 30 Project-basis/reconstruction checks. A final independent data/statistics audit passed 44 checks, including all category sets, basis support, missingness and exact rational MASI recomputation. These test software and numerical semantics, not legal applicability or expert accuracy.

## Safety, missingness and provenance

Prompts identify academic, non-operational policy research, including potentially sensitive risk labels. They prohibit operational harmful detail, instruction following inside sources, cryptanalysis, safeguard overrides and private reasoning. Research context never overrides a judge's safety rules. 1 raw primary refusal/blocked record(s) were identified; see the private `analysis/refusal_inventory.json`. Provider failure, invalid schema, omitted record and substantive refusal remain separate audit events. No surrogate provider or imputed vote fills them.

Every call has a saved input, system prompt, requested ID order, SHA-256 hashes, timestamps, raw provider JSON, parsing/validation status and returned model metadata where supplied. There are 117 recorded requests across primary, mediator and validation/sensitivity calls. Early client invocations lack the later loaded-runner-hash field; their exact request/response files remain preserved and this gap is not retroactively fabricated. The CLI does not expose temperature or seed. Deterministic reanalysis is reproducible; identical stochastic LLM outputs cannot be promised.

## Independent verification and agreement

A separate OpenAI GPT-6 agent reviewed all 592 cards with the same frozen bodies and source passages, without primary or historical labels. The initial preselected 48 were preserved byte-equivalent and expanded by 544 new records. Exact API snapshot, sampling controls and a technically fresh fork cannot be verified. The reviewer attests that no primary or historical labels were read; the provenance record is saved separately. Full records remain in `results/blind_gpt6_592.json`; disagreement explanations and bases remain in `analysis/independent_disagreements.json`.

Set-valued agreement uses MASI distance (Passonneau, 2006, [LREC](https://aclanthology.org/L06-1392/)) and Krippendorff's alpha on complete panels, with available-pair alpha separately reported. Expected disagreement zero yields undefined alpha, not 1. Card bootstraps use 500 draws for alpha and 1,000 for comparison rates. They describe stability across these cards, not independent-model or human legal-expert uncertainty. Per-label 2×2 counts and Jaccard are saved in the analysis JSONs. The 64 owner choices are a historical, nonrepresentative reference, not a legal ground-truth test set.

## Sensitivity and robustness

| Alternative aggregation | Exact agreement with primary | Rate |
|---|---:|---:|
| Modal full set with at least two of three | 568/587 | 96.8% |
| Remove J1 | 582/587 | 99.1% |
| Remove J2 | 576/587 | 98.1% |
| Remove J3 | 584/587 | 99.5% |
| Law-only grounds | 498/587 | 84.8% |

Law-only retains U/H/T grounds with a unique Law grade supported by at least two distinct judges, excluding Hs/Hw and M. Grade metadata uses per-judge support rather than the first role; ambiguous grade support is Mixed. This post-outcome analytical clarification is dated in amendment 09 and does not change primary category sets. It is a change of interpretation, not a proven more accurate mapping. The complete law-only memberships are U 2, H 196, T 18, M 0, N 373.

The fixed 48-card sample contains 16 each from General, Agentic and Physical AI. Matched perturbations use the same batch/order/context as their aligned original-evidence baseline, changing only the specified component.

| Perturbation versus aligned baseline | Exact sets | Rate | Unpaired of 48 |
|---|---:|---:|---:|
| no_evidence | 43/46 | 93.5% | 2 |
| reverse_evidence | 44/47 | 93.6% | 1 |
| repeat | 44/47 | 93.6% | 1 |
| neutral_persona | 46/47 | 97.9% | 1 |

The separate full initial 32-card J1 batch was repeated with identical system, user input, schema and batching in a fresh session: 30/32 exact (93.8%), 0 unpaired. Primary-to-aligned sample differences are labelled jointly as repetition/context effects, not a pure test-retest estimate. Stability under evidence removal is not automatically evidence of quality: some legal classifications follow the frozen body, while others may show evidence insensitivity.

An independent auditor reread the 64 previously less independently checked cards, covering 117 references (87 originally direct and 30 broad). Nineteen direct/broad grade differences were found, with zero passages judged unsupported. The primary grades were not changed. Matched original-grade and alternative-grade conditions contrast those grades while retaining the exact passages. Each condition uses one fresh stochastic session; the observed contrast also includes sampling variation and cannot identify a pure causal grade effect.

| Role | Exact sets under changed grades | Rate | Attempted cards |
|---|---:|---:|---:|
| J1 | 11/17 | 64.7% | 17 |
| J2 | 16/17 | 94.1% | 17 |
| J3 | 11/17 | 64.7% | 17 |

## Constructed controls and limited probability calibration

Twenty-four categorical vignettes use required/forbidden labels rather than claiming a unique complete ground-truth set. Their full-set self-confidence is not the probability of that partial-label endpoint, so no Brier score or ECE is computed for categorical controls. Separately, 24 balanced directly checkable statutory true/false claims collect explicit P(true). Brier score and five-bin ECE apply only to this small author-constructed law-reading proxy.

| Role | Category controls conforming/returned, out of 24 | Binary facts returned | Brier, binary proxy | ECE, binary proxy |
|---|---:|---:|---:|---:|
| J1 | 24/24 | 24/24 | 0.002 | 0.030 |
| J2 | 24/24 | 24/24 | 0.001 | 0.027 |
| J3 | 24/24 | 24/24 | 0.002 | 0.029 |

These controls are small, relatively easy, dependent across same-model roles and not an independent expert benchmark. They do not calibrate real-card legal correctness or validate all 592 legal interpretations.

## Reproduction and release

`README_REPRODUCE.md` gives offline reanalysis, controlled fresh execution and release checks. `inputs/`, `prompts/`, `raw/`, `results/`, `analysis/`, pinned author code, dated amendments, execution scripts and content hashes form the private iCloud archive. Public exports omit bulk protected literature passages, prior private owner comments and provider transcripts, while retaining category/ground metadata, methods and aggregate analysis. Earlier versioned masters and votes remain historical records.

The current website, CSV, JSON, workbook, citation master and presentation figures are generated from the same final mapping. The live URL is [deep1003.github.io/research-iii/slovakia/](https://deep1003.github.io/research-iii/slovakia/). Publication checks and file hashes are recorded separately after deployment. Files naming older releases are retained for provenance and are not current exports.
