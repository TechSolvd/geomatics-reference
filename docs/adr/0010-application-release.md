# 0010 Application testing, security and release governance

Status: Proposed

## Context

A correct citation does not establish numerical correctness. An accurate library result can still be misrepresented by an interface, incompatible service or inaccessible explanation.

## Decision

1. Write failing acceptance and regression cases before implementation. Register rights, provenance, edition, units and integrity checks for scientific reference datasets. Keep restricted material out of Git and provider inputs. Independently derive expected values and justify tolerance choices under [0007](0007-surveycalc.md).
2. Test the library, OpenAPI compatibility, error handling and both interfaces in CI. Exercise malformed and oversized requests, resource limits, version skew, service failure and rollback. Verify keyboard operation, focus, screen reader output, units, contrast and alternatives to diagrams. Include human accessibility checks.
3. Review trust boundaries and abuse cases. Validate inputs on the service, minimize retained data and privileges, protect secrets, restrict network access and exclude sensitive coordinates from logs. Use locked dependencies, Socket Firewall and vulnerability checks. Preserve Docker isolation, offline verification, disclosure scans and the trusted review launcher. Require separate approval for any change to these controls.
4. Obtain independent code and numerical review for the exact candidate. Record reviewer roles, methods, datasets, discrepancies and dispositions. Reproduce defects and add regression cases. Repeat validation and independent review on changes. Require qualified human approval for professional claims and separate editorial proof where applicable.
5. Bind the source revision, dependency locks, method and API versions, evidence references, build inputs, test results and artifact digests to the release. Verify rollback and compatibility with existing static pages. Block release on unresolved defects affecting correctness, security, rights, accessibility or traceability.

## Consequences

Keep application and research publication releases independent. Apply existing public main, proof, provenance and release-build checks to the publication. Require explicit human authorization for each production release. Neither CI nor automated review confers professional approval or deployment authority.
