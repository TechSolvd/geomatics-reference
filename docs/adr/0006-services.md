# 0006 Frontend and application service architecture

Status: Proposed

## Context

A static chapter must remain readable when a calculator times out, a browser blocks scripts or an application release is rolled back. Dynamic computations need a controlled interface without coupling the publication to a running service.

## Decision

If accepted, amend only the prohibition on a runtime application backend in [ADR 0001](0001-foundation.md) to permit independently deployed application capabilities. Until acceptance that prohibition remains in force. Preserve static publication, research decisions, independent verification, security, the ban on automatic promotion and the existing amendments.

Keep Astro and Starlight as the primary frontend. Generate the manual and research library from Git without service calls, credentials, database access or an application build. Keep reviewed technical pages in Markdown. Restrict MDX to the designated informational infrastructure under existing validation.

Use TypeScript islands for interaction. Evaluate Svelte components individually for useful behavior, rights, accessibility, bundle cost and compatibility before reuse. Document the need and tradeoffs before adding any framework. Keep standalone application routes in an independent build. For chapter embeds, propose a reviewed wrapper keyed by page path outside the claim text. Require separate approval before changing publication routes, schemas or validation.

Define versioned OpenAPI contracts for inputs, responses, method versions, units, errors and compatibility. Prefer one Go application with a transport layer calling pure calculation modules. Keep Python retrieval, research, validation and publication intact. Introduce scientific Python only after comparison demonstrates an accuracy, capability or maintenance advantage from an established library. Document its version, data, failure boundary and reproducibility. Start with offline processing where sufficient. Require a separate justification for any new runtime or service.

Use Docker for isolated development and deployment. Keep application images, credentials, storage and networks separate from publication, broker and reviewer environments. Deploy and roll back the service and static site independently.

## Consequences

An unavailable or incompatible service disables only the affected interaction. Keep explanatory text, assumptions, static examples and citations visible. Report errors accessibly and prevent stale results from appearing current. Test with scripts disabled, failed requests and mismatched API versions. Review both the page proof and the exact component revision because a page digest alone cannot cover rendering code.
