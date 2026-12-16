# 0007 SurveyCalc integration and computational integrity

Status: Proposed

## Context

Read-only inspection of SurveyCalc on December 16, 2026 at revision `f6c1e33967428fd243e2b804b7b3c485eadb44a9` (README, web/src/App.svelte, web/package.json, api/pyproject.toml, api/main.py and api/app) found a Svelte, TypeScript and Vite starter. Its example imports a counter absent from tracked files. The Python project declares FastAPI and settings dependencies. Its entry point prints a greeting and the tracked application, route, schema, service and calculation modules are empty. No implemented surveying engine or numerical test suite was identified at this revision. The repository describes licensing as unfinished. This provisional inventory establishes neither build success nor permission to copy.

## Decision

At A1 confirm the intended upstream revision, inspect changes, verify ownership, notices and redistribution rights, and reproduce a clean build before selecting components. Inventory each candidate as reusable, adaptable or excluded with reasons. Preserve useful interaction designs and the separation of calculation from presentation. Avoid importing starter assets or maintaining an unused service. If later revisions contain working methods, compare them against independent cases before choosing migration or reuse.

For each method, record the following before implementing its Go module.

- Identify the method, revision, purpose, alternatives, assumptions, domain and exclusions. Resolve supporting evidence and reviewed explanations through [canonical records](0009-data.md).
- Define input and output dimensions, explicit units, conversions, angle conventions and sign rules. For spatial operations include CRS identifiers, axes, reference frame, epoch, height type, operation, grid edition and extent where applicable. Reject ambiguous combinations.
- Specify numeric representation, precision budget, conditioning, convergence criteria and display rounding. Retain working precision through intermediate operations. Distinguish display resolution, numerical error and measurement uncertainty. Describe uncertainty inputs, propagation assumptions and unsupported estimates.
- Validate finite values, shape, ranges, dimensional consistency and degeneracies before calculation. Check output bounds, residuals and convergence. Return structured errors for unsupported operations and failed checks. Never substitute a plausible numeric default.
- Establish expected results independently from cleared published examples, a separately derived solution or an independent reference implementation. Record provenance, input precision, rationale for absolute or relative tolerances and expected errors. Test boundary cases, unit changes, near-singular cases and regression cases. Round trips and agreement between two clients of one library are supplementary checks.

Use the same versioned module for standalone and embedded calculations. Keep transport, persistence, rendering and formatting outside it. Show the method version, units, relevant assumptions, limitations and citation path with each result.

## Consequences

Independent code and numerical reviewers reproduce results before release. Require qualified human professional review for the stated use and repeat affected reviews after a method, source, dependency or tolerance changes. Label unreviewed demonstrations clearly and withhold professional validation claims. A passing suite alone cannot establish fitness for a survey.
