# Research, verification and editorial policy

## 1. Discover and prioritize

Frame one answerable question with an as-of date and place. Log searches, unsuccessful leads, source gaps and exclusions in the [coverage ledger](plan.md). For legal questions start at official enacted legislation, duly issued rules and authoritative decisions relevant to that place and date. Trace incorporated documents to the precise edition. Distinguish an agency explanation from its legal basis. Escalate ambiguous authority to a qualified reviewer.

For technical claims start with the issuing body's standard, errata and original measurement studies. For history prefer authenticated plats, notebooks, contemporary instructions and archival records with provenance. Check later scholarship against originals. Treat search results, vendor commentary, CEC and SCDOT as supplementary leads. Never derive the independent outline or conclusions from the existing manual.

## 2. Register sources and rights

Use one UTF-8 YAML mapping per file in research/sources, research/evidence or research/recommendations. Copy the structure of the [synthetic records](../tests/fixtures/valid). Replace all example content. The [Pydantic models](../scripts/research.py) define required keys, allowed values and relations. Use schema_version "1", ISO calendar dates, stable uppercase IDs and exactly matching filenames such as SRC-SC-001.yaml. Reserve a new ID for each edition. Never recycle a withdrawn ID.

Record the official publisher, canonical URL, version, actual access date, publication and effective dates and rights. Use explicit null for unknown or inapplicable nullable values and explain why in notes. Do not infer commencement from publication or treat retrieval as evidence of current force. Record repeal, transition and supersession in notes with successor IDs. Preserve prior editions through Git history and reassess every dependent record and page on change.

Record rights holder, applicable terms, permitted use and attribution in rights. Default to citation and original paraphrase when permission is uncertain. Verify permission separately for quotation, figures, tables, adaptations, provider processing and redistribution. Keep licensed documents, scans and raw captures outside tracked content. Never bypass access controls. A paywall or inaccessible edition is a verification blocker. Route licensing questions to the maintainer. No project-wide reuse license is granted here.

## 3. Extract evidence

Create one EV record per testable proposition. Preserve section and printed page as strings, or null where unavailable. Always give a precise locator such as a clause, named subsection and paragraph or archive call number and sheet. Quote only where permitted. Check OCR, symbols, units and tables against the original. Save the source digest and extraction limitations in notes where available.

Choose fact, historical, practice, standard or legal. Legal denotes a candidate obligation until verified. Record actors, place, time, triggering work, exclusions, exceptions, uncertainty and conflicting EV IDs. For measurements preserve the original decimal value, relation, unit and conditions including statistic, confidence, dimensionality, reference frame and test procedure when relevant. Use separate findings for independent limits. Empty lists indicate no entries identified within the stated scope. Document an incomplete search explicitly.

## 4. Verify independently

Start sources and evidence as pending. A second investigator opens the exact original independently and records reviewer, reviewed_on and notes describing the checks and discrepancies. Compare issuer, edition, locator, transcription, amendment history, effective period, applicability, authority, exceptions, units and calculations. For history reconstruct the period evidence and plausible precision. Verify the source before its evidence. Legal evidence requires an effective date and a statute or rule. For incorporated standards cite both the adoption provision and separate standard evidence.

Mark verified only after resolution. Use disputed for unresolved contradictions and superseded for displaced material. Leave inaccessible material pending. Retain dissent and the decision trail. Reopen review on substantive edits, clear stale signatures and withdraw affected pages and recommendations together until rechecked. The maintainer must confirm distinct identities and review of the exact diff. A different string in a file is insufficient proof.

## 5. Compare

Run `just compare "subject"` for the exact subject. Build a matrix by jurisdiction, edition, controlling authority, activity, units, confidence, method, uncertainty, exceptions and fitness for purpose. Preserve original values alongside any explained conversions. Link conflicts both ways. For incompatible law, different statistical definitions or different field conditions, present separate cases. Seek qualified interpretation when the governing provision is uncertain.

## 6. Draft recommendations

Use only verified evidence. Propose a REC record as draft, then in-review. Explain intended use, rationale, supporting IDs, limitations, alternatives and jurisdiction-specific exceptions. The most stringent comparable value may be proposed only after demonstrating comparability, feasibility, uncertainty and benefit. A tighter number alone establishes none of these. Keep binding provisions separate from professional preferences. Leave pages empty until a page is ready.

## 7. Technical review

An independent specialist checks the comparison against the original sources, reproduces calculations, challenges assumptions and exceptions, evaluates alternative methods and verifies the proposed wording. Record disposition, reviewer, date and reasons. Return defects to draft, mark obsolete guidance withdrawn and reserve approved for complete reviews. Block publication for unresolved conflicts affecting the claim, unclear rights, missing primary support or incomplete independent checks.

## 8. Edit and publish

Author a separate Markdown page under src/content/docs. Reserve MDX for reviewed components. Use title, description and citations in frontmatter. Only the three introductory pages may omit claims and use an empty citation list. Label facts and recommendations explicitly. Reserve mandatory language for verified obligations with authority, place, effective period and exceptions. Distinguish a standard's normative text from its legal adoption. Define terms and units, provide accessible descriptions, and describe alternatives without promoting products.

Follow the [page fixture](../tests/fixtures/pages/exercise.md). Include every EV and REC ID inline and in citations. Link the original canonical URL and repeat the exact locator for each EV. Include the edition and attribution. For every approved REC include all supporting EV IDs and list the page's relative filename in pages. Add the route to astro.config.ts. The proof reviewer checks the rendered claim against each passage, including scope and labels. Automated validation checks structure and references only.

Run the [release checks](../CONTRIBUTING.md). Record technical approval and independent proof review against the final revision. Human publication authorization is a separate decision. Never feed research YAML directly to the public site.
