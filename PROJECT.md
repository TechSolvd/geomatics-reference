# Project charter

Geomatics Reference is an independent, vendor-neutral platform for professional research, reference, computation and education in surveying and geomatics. The Survey & Geomatics Reference Manual helps surveying, geomatics, engineering and construction organizations develop their own technical standards. The independent publication has no status as a legally adopted national standard or organizational operations manual.

The [subject outline](src/content/docs/outline.md) defines the provisional scope from historical evidence through field practice, spatial computing, deliverables, quality control and federal, state and professional references. The [disclaimer](src/content/docs/disclaimer.mdx) applies throughout.

## Platform scope

The [platform proposals](docs/plan.md#track-a--application-and-education-development) describe intended capabilities. Implementation, professional acceptance and release require separate decisions.

- **Research.** Investigate primary sources, maintain canonical source and evidence registries, and build federal and state reference collections. Preserve historical and technical investigations, comparisons, limitations, draft recommendations, independent verification and revision history.
- **Survey & Geomatics Reference Manual.** Explain fundamentals, professional practice, methods, procedures, quality assurance and quality control through technical chapters, worked examples and original illustrations.
- **SurveyCalc.** Offer standalone surveying calculators and interactive chapter demonstrations using shared mathematical and geospatial libraries. Show methods, evidence, assumptions, units, uncertainty and limits alongside results.
- **Education.** Organize manual content into learning paths for surveyors in training and independent preparation for the NCEES Fundamentals of Surveying (FS) examination. Develop original worked examples, exercises, question banks and interactive diagrams. Explore professional continuing education separately.

Calculations and lessons support professional judgment. They cannot establish compliance, decide a boundary or confer a qualification. Claim no endorsement, accreditation, approval or education credit from NCEES or any licensing authority without documented authorization.

## Principles

1. **Accuracy and traceability.** Connect each published claim to an identifiable edition and passage. Keep units, assumptions and uncertainty visible.
2. **Primary research.** Start with original evidence and the issuing authority. Develop the work independently of the CEC-derived manual. CEC and SCDOT materials serve only as supplementary comparisons.
3. **Independent verification.** A different investigator checks the original. Nobody approves their own conclusions.
4. **Classification.** Label facts, binding requirements, industry provisions and proposed recommendations separately.
5. **Professional judgment.** Describe fitness for purpose and the decision that the work must support.
6. **Jurisdiction.** Bound assertions by place, date, activity, practitioner and governing instrument.
7. **Historical context.** Reconstruct contemporary instruments, units, evidence, practices and achievable accuracy. Greater modern precision alone cannot disqualify historical evidence.
8. **Technology neutrality.** Specify testable outcomes and avoid vendor dependence.
9. **Alternatives.** Explain credible methods, tradeoffs and circumstances that change the choice.
10. **Rights.** Confirm copyright, licensing, attribution and redistribution terms before copying or sharing.

## Accountability

Codex coordinates delivery from assignment through independent review and an unmerged pull request. Specialists return bounded findings. Claude independently examines the evidence and implementation. Codex investigates each finding and remains accountable for the integrated result. The [agent authority policy](AGENTS.md) reserves direction, architecture, professional approval, final merge and release for the human maintainer. Automation cannot certify legal meaning, identity, correctness or permission.

## Permanent public research record

Transparency and reproducibility are release requirements. Preserve every cleared source record, finding, disagreement, comparison, verification decision, limitation, rejection and retired recommendation in [research](research/) and Git history. Keep governance in [docs](docs/) and reviewed prose in [the manual](src/content/docs/). Generate public reports and indexes from those canonical records. Every substantive published claim must lead to its reviewed support, a commit-pinned record, the original authority and the page's technical and editorial decisions. Retain earlier decisions when the evidence changes.

Publish only cleared original writing and authorized metadata. Exclude confidential or commercially restricted source material even from history, intermediate commits and fixtures. A declared reviewer role and a passing build cannot establish professional credentials. See [the transparency decision](docs/adr/0002-transparency.md) and [proposed licensing structure](docs/licensing.md).
