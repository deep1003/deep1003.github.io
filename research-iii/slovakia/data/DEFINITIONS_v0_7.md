# Definitions of the AI risk taxonomy, levels L0 to L4 (v0.6, owner decisions confirmed)

Source grades. **[Law]** Regulation (EU) 2024/1689 as consolidated on 27 July 2026, with its recitals from the Official Journal. **[Guidance]** adopted Commission guidelines (not binding). **[Draft]** Commission draft guidelines on high-risk classification, May 2026 (no adopted version found by 24 December 2026). **[Code]** General-Purpose AI Code of Practice (voluntary). **[Project]** a rule of this project where EU texts are silent.
The Act classifies AI practices, systems and models. It does not classify risks. Placing a risk card in a category is a research mapping, not a legal finding. [Project]

## L0. AI risk
**Definition.** The possibility that an AI system or a general-purpose AI model, through its development, design, failure, use, misuse or wide adoption, causes harm to people or to public interests protected by Union law. Its size depends on both the probability and the severity of the harm.
- Basis: risk is "the combination of the probability of an occurrence of harm and the severity of that harm" (Art. 3(2)) [Law]. Harm may be "physical, psychological, societal or economic" (recital 5) [Law]. AI system: Art. 3(1). General-purpose AI model: Art. 3(63). The Act does not define harm.
- Includes: harm to individuals, groups, society, the economy and the environment. Development and wide adoption as causes are added by the project, because many cards describe it. [Project]
- Excludes: harm in which AI plays no part.
- Unit: the whole field. Below it: L1.
- Test: does AI contribute to the harm, and can the harm be named?

## L1. Risk category
**What it separates.** How the AI Act treats the practice, system or model from which the risk typically arises. Four categories and no others (Guidelines C(2025) 5052, para. 2) [Guidance]. A card may belong to more than one, because the Act's rules can apply together (Art. 50(6), recital 132) [Law]. Minimal or no risk is always alone.
**Unit.** The most typical use described by the card. A use that is merely conceivable does not count. [Project]
**Evidence.** Everything on the card counts: title, definition, the descriptions of its risk type and area, and the quotation with the subject of its source. The definition prevails if they differ. [Project]
**Strength.** *Direct*: the card itself describes what the provision addresses. *Conditional*: it applies when a stated, typical condition is met. H4 uses its own scale. A reading that stretches the provision or the card is not enough. Minimal or no risk carries no strength. [Project]
**Order of testing.** Unacceptable, High, Transparency, Minimal, then Unclassified.

### Unacceptable risk
**Definition.** A risk that consists in, or typically arises from, one of the AI practices prohibited by Article 5(1).
- Basis: Art. 5(1)(a) to (h), (ba), (bb) [Law]; recital 28 [Law]; Guidelines C(2025) 5052 [Guidance].
- Includes: cards that show every element of a listed practice. Significant harm is an element only of (a) manipulation and (b) exploitation of vulnerability.
- Excludes: accidental errors; practices that are grave but not listed. The list is closed and read narrowly.
- Boundary: if an element is missing, test High next. Many systems that fall outside a prohibition are high-risk.
- Example: social scoring; intimate images of an identifiable person without consent.
- Test: which letter of Art. 5(1), and is every element present?

### High risk
**Definition.** A risk to health, safety or fundamental rights that typically arises in an AI system classified as high-risk under Article 6, or that the requirements for such systems are there to prevent; and, by decision of this project, a systemic risk of general-purpose AI models or a risk of weaponisation.
- **H1 Product.** AI as a safety component of, or as, a product under Annex I that needs third-party assessment (Art. 6(1)) [Law].
- **H2 Listed use.** A use listed in Annex III (Art. 6(2)) [Law]. The list is exhaustive (Draft, para. 65) [Draft]. The card must name the use or its area, or describe a decision that can only belong to it. General words such as "services" are not enough, and neither is an area that appears only as a topic of information.
- **H3 Requirement.** A failure that a specific paragraph of Arts. 9(6)-(8), 10-15 or an operator duty (Arts. 16-27, 43, 49, 72, 73, 86) is there to prevent. The card need not show that the system is high-risk; the result is always marked *conditional*, "only if the system is high-risk". The harm must be to health, safety or fundamental rights. Both the failure and the person protected must match the paragraph. For bias under Art. 10(2)(f), a discriminatory outcome is enough and the data cause need not be shown. The paragraph must fit the situation: Art. 14(4)(b), for example, concerns people who oversee a system, not everyday users. Arts. 9(1)-(5), 15(1) and the general duty of resilience to errors in 15(4) are too general to be cited, because they would cover every error. [Project inference from the Law]
- **H4 Systemic risk.** All three conditions must be shown by the card: (1) the risk comes from the capabilities of the most advanced general-purpose AI models, or from their reach; the card body (title, definition and risk-type/area descriptions) must concern general-purpose or frontier models; source titles alone cannot establish it. Content generation and conversation may establish general-purpose capability (recital 99); the word "AI" alone cannot; (2) it has a significant negative effect on public health, safety, public security, fundamental rights or society as a whole; (3) it can spread at scale. Where recital 110 or Code Appendix 1.1 explicitly names the harm, this project presumes the scale condition; label that presumption Project, not Law. This never substitutes for condition (1) or the significant-negative-effect condition (2). Basis: Art. 3(65), recital 110 [Law]; Code, Appendix 1 [Code]. In the Act this is a separate regime for models, not high risk; placing it here is a decision of the project owner. [Project] Strength: *strong* if it is one of the four specified risks (chemical, biological, radiological and nuclear; loss of control; cyber offence; harmful manipulation); *moderate* if recital 110 or Appendix 1.1 names the harm; *weak* if it rests on "society as a whole" alone.
- **H5 Weaponisation.** Weapons and the means to use them. A decision of the project owner, not a route in the Act; exclusively military use is outside the Act (Art. 2(3)). [Project]
- Excludes: severity alone. The Act asks for severity, probability and a listed area together (recital 52) [Law]. Economic or societal harm is not a ground under H1 to H3.
- Example: bias in recruitment; an AI system deciding dismissals.
- Test: which route, which provision, and which words of the card show it?

### Transparency risk
**Definition.** A risk of deception or impersonation that arises because people do not know that they are dealing with AI, or that content was generated or altered by AI, in a situation covered by Article 50.
- Basis: Art. 50(1) to (4), recital 132 [Law]; Guidelines C(2026) 7702 [Guidance].
- Includes: undisclosed AI interaction; unmarked synthetic content; unannounced emotion recognition or biometric categorisation; undisclosed deepfakes or AI-written public-interest text.
- Excludes: poor explainability or documentation (High, H3); harm that disclosure would not reduce. The second exclusion is a project rule: the Act applies the duty by function, whatever the harm. [Project]
- Boundary: may stand together with Unacceptable or High.
- Example: a deepfake of a politician; a chatbot posing as a person.
- Test: which paragraph of Art. 50, and would disclosure reduce the harm?

### Minimal or no risk
**Definition.** A risk that falls under none of the categories above and whose harm is shown to be small.
- Basis: systems "posing minimal to no risk are not regulated" and codes of conduct are voluntary (Guidelines C(2025) 5052, para. 2) [Guidance]; "lower risk" (recital 165), Art. 95 [Law]. The Act itself does not use or define the term. No EU text gives a test for small harm.
- Small harm [Project], using the factors of Art. 7(2): low intensity; few people or no particular group affected; people can avoid or contest the outcome; the effect is easily corrected or reversed. Judge them from the harm that the card describes; the card need not state them in words. If any of the four clearly fails, the harm is not small. A language or user community counts as a particular group only if it is put at a real disadvantage.
- Excludes: a card is not minimal because no provision fits it. A system outside the high-risk class can still present a risk (Art. 79(1)) [Law].
- Example: a spam filter; AI in a video game (Commission examples).
- Test: would an ordinary reader, going through the four factors, call this harm small?

### Unclassified (not a category)
A card that honestly fits none of the four categories, or on which the panel did not agree. It says nothing about how serious the harm is. One reason is stated, the first that applies:
1. `gpai_duty`: a duty on general-purpose AI models addresses it, such as the copyright policy of Art. 53(1)(c), but none of the four categories does.
2. `out_of_scope`: an AI risk under L0, but outside what the AI Act regulates, because the harm does not come from what an AI system or model does, but from the market, labour conditions, geopolitics, governance, research methods or the infrastructure around AI.
3. `no_provision`: an AI system or model causes the harm, but no rule above addresses it. Another law may.
4. `unclear`: the card is too broad to separate.
5. `no_consensus`: the panel did not agree.

## L2. Legal basis
**Definition.** The provision, or group of provisions, by which a card belongs to its L1 category.
- Units: Unacceptable: each letter of Art. 5(1). High: products (Art. 6(1)); each of the eight areas of Annex III; requirements; systemic risk; weaponisation. Transparency: each paragraph of Art. 50. Minimal or no risk: voluntary codes (Art. 95).
- Relation: every L2 unit belongs to one L1 category, so L2 adds no category. A card has one L2 for each L1 it belongs to, and may have more. An Unclassified card has no L2; it carries its reason instead.
- Basis: the structure of the Act [Law]; its use as a level [Project].
- Test: can the provision be cited?

## L3. Risk type
**Definition.** A group of risk cards that share the same mechanism or the same kind of harm.
- Units: the 55 risk types of the HEART taxonomy. Titles and descriptions are unchanged.
- Relation: every card has exactly one L3. L3 comes from HEART and not from the Act, so one L3 may appear under several L1 and L2. It does not decide the category.
- Basis: HEART taxonomy [Project].
- Test: which mechanism or harm does the card describe?

## L4. Risk card
**Definition.** One specific risk: what the AI does or fails to do, how harm follows, and who or what is harmed, supported by a cited source.
- Units: the 592 cards of the HEART taxonomy. Titles and definitions are unchanged.
- Relation: one L3, and one or more pairs of L1 and L2, or Unclassified with a reason.
- Basis: HEART taxonomy, with the source cited on each card. [Project]
- Test: can the risk be stated in one sentence with a cause and a harm, and is it different from the other cards?


## Panel output and consensus
Read every evidence quote and the full card descriptions. Do not classify using scripts, keyword rules or templates. Use scripts only to save and validate decisions.
Routes: U (unacceptable), Hu (H1/H2 use/product), Hr (H3 requirement), Hs (H4 systemic), Hw (H5 weaponisation; held-back cards are not supplied), T, M, N. Hs/Hw are Project placements, not legal high-risk findings.
Every vote supplies cat, prov, cond, str, grade. Grades: Law, Guidance, Draft, Code, Project. Hs/Hw must use grade Project. For Hs additionally supply systemic_tests: gpai_body (quote from card body), significant_effect, scale, scale_basis (card or named_harm_project_presumption), and harm_source (recital 110 or Code Appendix 1.1 if presumed). Hs strength: strong/moderate/weak. Hr is conditional. M and N have empty strength and are alone. N uses prov none and one of the five specified grounds. Panel members should not vote no_consensus as a substantive reason; that reason is reserved to the final aggregation.
Citation syntax: Art. 5(1)(a), Annex III(4)(b), Art. 3(65), Recital 110, Code Appendix 1.1, Project weaponisation. If citing multiple provisions, provide separate votes, not semicolon strings. Hs must anchor on Art. 3(65), Recital 110 or Code Appendix 1/1.1; Art. 55 alone cannot establish systemic-risk conditions. The general-error obligation in Art. 15(4), Arts. 9(1)-(5), and Art. 15(1) are not H3 routes.
Consensus is measured over category sets U/H/T/M/N, with Hu/Hr/Hs/Hw grouped as H. At least four of five must support a category. With three or four valid judges all must support it. Invalid or missing records do not count as a judge. No majority filling; unresolved outcomes after three rounds become N/no_consensus. M and N may never coexist with another category.


# Release 0.7 execution note

Card titles and definitions and original citation metadata are preserved from the Claude 0.6.1 citation master. New category results, grounded conditions, availability and statistical validation are in the 0.7 mapping and report. Hs/Hw/M are Project judgements, not statutory classification tests. In the frozen 27 July 2026 consolidation machinery Regulation 2023/1230 is Annex I Section B point 21.
