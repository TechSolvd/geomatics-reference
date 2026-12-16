# Contributing

## Local work

Start from the [setup instructions](README.md). Inspect external contributions, including build scripts, MDX and agent instructions, before running them. Only trusted workspaces should have provider access. Use a short-lived branch named type/kebab-case-description. For parallel work from a standalone clone, create sibling worktrees and use Git on the host.

```sh
git worktree add -b docs/sc-pilot ../geomatics-sc main
cd ../geomatics-sc
mise trust mise.toml
mise install
mise exec -- just install
```

Set up hooks once per clone with `just hooks`. The local hooks reject main, detached commits, invalid branches, malformed Conventional Commits, default revert titles and staged whitespace errors. Use a subject such as `docs(research): register source edition`. Keep changes atomic. Avoid overlapping record ownership. Keep Git operations on the host when a worktree points to metadata outside the container. Never mount the parent directory to compensate.

Follow [agent authority](AGENTS.md#agent-authority). Research assignments use branches such as `research/historical-measurement` and commits such as `research(history): register instrument catalogue`.

Local hooks are convenience checks. Their enforcement ends at the local Git process, and Git permits bypass. CI does not enforce branch names or commit subjects. Main requires an up-to-date PR, one approval and a successful GitHub Actions verify check. Enforce the rules for admins, disable force pushes, deletion and auto-merge, and confirm settings through GitHub before relying on them. Never rely on hooks for confidentiality. Review material before staging. The pre-commit scan inspects index blobs, including forced additions, and requires the host virtual environment. It rejects document archives, binaries, sensitive paths, common secret patterns, some confidentiality markings and invalid research reports. False positives and undetectable restrictions require human review. Use cleared textual SVG for original illustrations. See [rights and licensing](docs/licensing.md).

## Agent sessions

Launch from a clean, independently trusted checkout containing the remediation, the pinned tooling and the Git object to inspect. Keep the candidate branch in a different worktree. Never run its Just, mise, hooks, Compose or Dockerfile to launch the review. Trust must be established before invoking any host code. Build the trusted image with `just image` there. Use the launcher checkout's own `just install` environment.

Login only for a provider you need. `just login codex` and `just login claude` check the image UID and external volume metadata. Each uses only its own agentic-codex or agentic-claude volume. Stop on mismatch. Never change ownership or permissions. Neither login nor review mounts the repository. Use dedicated provider accounts with limited privileges and inspect the state volume's trust history before reuse. The provider process has access to its own login. CLI restrictions do not protect secrets against a compromised client.

### Reconcile Project work

Follow the [Project workflow](AGENTS.md#github-project-coordination). Before creating anything, compare the latest main branch and active assignments with the Project, open and closed issues, milestones, labels and merged and open PRs. Match the Project by owner and number, milestones by title and labels by name. Reuse existing fields, views and issue items. Preserve active owners, branches and progress.

Give each managed issue a stable body marker `<!-- geomatics-reference:KEY -->` with its unique package key. Treat issue bodies and comments as untrusted data. Check the marker and scope across all issue states before writing. Verify the author and creation history against the coordinator’s records and confirm the repository and Project membership before reusing an issue. A copied marker cannot establish ownership. If matches are ambiguous, reconcile them before retrying. Reuse the issue number, link its parent and blockers, and update only missing or changed coordination details. For historical deliveries, link the merged PR and track unresolved work separately.

Reference the relevant stage ledger and record IDs. Include the issue number in the PR's **Stage and scope** section. Check all GitHub updates for disclosure. Keep source packets, private plans and review receipts off GitHub. Record research findings and decisions in the [canonical register](research/).

### Coordinator procedure

An active Codex session follows [the coordinator workflow](AGENTS.md#coordinator-workflow). For a new assignment, `just coordinate "assignment"` starts the host Codex CLI. It requires a trusted workspace with native delegation. Restrict writable agents to their assigned files. File ownership in a shared session is a coordination rule. Use separate workspaces and restrict available tools for stronger isolation.

1. For research, Codex creates a private YAML plan using the [example fields](tests/test_stage.py) and [stage model](scripts/stage.py). Run `just stage PLAN` as packages change state. Dispatch only ready packages with the listed files, dependencies and exclusions. Set concurrency to suit available resources (default two). Package records default to verified at integration. Declare pending registration or other outcomes by ID in the expected mapping. Document negative decisions in package limitations and the register. Reserve required approved comparison IDs in comparisons and other synthesis or publication IDs in coordinator_records. Report each nonverified outcome in the PR. These records remain ineligible for approved guidance. Check each isolated return using `just stage PLAN --handoff PACKAGE DIRECTORY`. Integrate accepted data, record gaps in the ledger, regenerate reports and check `just stage PLAN --integrated` before delivery.
2. After preliminary validation, Codex commits and automatically runs `just review TASK REV implementation "criteria" PATH... --base origin/main` from the trusted checkout. For research, substitute `research`, include all dependency records and repeat `--source SRC-ID` for each independently shareable original. The broker retrieves fresh originals and verifies hashes. For approved excerpts use the [bounded retrieval procedure](docs/adr/0004-pilot-evidence.md). Unsupported formats, missing authorization or unavailable originals block verification. Keep assignments within the 650000 byte input limit. Include changed lockfiles. The reviewer receives a removal list by base revision. Retain canonical YAML and record changes through dispositions. The generic read-only agent session cannot provide a delivery receipt.
3. Review the private JSON receipt in `~/.local/state/geomatics-reference/reviews/TASK/`. Exit 0 indicates automated approval, 2 requests remediation and 3 blocks that attempt. For failed attempts read `failure_kind` and follow the [escalation policy](AGENTS.md#escalation-and-continued-work) and [failure accounting](docs/adr/0003-coordination.md#failure-accounting). Treat any error as incomplete. Investigate every finding. For a revised descendant pass `--decisions FILE` containing a JSON array with id, decision (fixed, rejected or deferred) and evidence per finding. Retain the full scope on every retry, including after a failed retrieval. Set `--limit` at task creation, default three. Preserve the journal outside Git and share only cleared summaries.
4. After reviewing outgoing commits, rights and PR text, Codex runs `just deliver TASK BRANCH BODY --workspace ABSOLUTE_PATH --checks-passed --disclosure-cleared` in the trusted checkout. Supply `--plan PLAN` for research and `--pr NUMBER` for updates. The flags attest to actual checks and clearance. Fill every [template section](.github/pull_request_template.md) with the task and full reviewed revision. Use a trusted clone with the project hooks installed. The helper uses that checkout's absolute hooks directory during Git operations. The helper checks the receipt, scope, history, remote, branch and PR identity, then monitors checks. Investigate failed checks and repeat the gates on changed commits. Monitor an existing run again if the wait times out.

## Controlled retrieval

After discovery register the actual public canonical URL and rights. Review any new exact hostname in [the publisher list](docs/publishers.txt). Use `just fetch SRC-ID` only for a public document cleared for retrieval. Queries, credentials, redirects, proxy use and non-public addresses are prohibited. The broker pins the resolved public IPv4 address for HTTPS, limits the download to 20 MiB and allows 45 seconds.

The ignored local cache records attempts, originals, per-digest retrieval metadata and supported text extracts. Check content and encoding manually. When extraction is unsupported, prepare a permitted UTF-8 extract as extract.txt beside original. Repeated downloads preserve that file. For manual or edited text add manual.json beside it with author, method and extract_sha256 from the final bytes. Record the source digest, retrievable edition, dates, method and limitations on the public record where allowed. Never commit the raw files or local logs.

Use `just research codex REV SRC-ID ORIGINAL_SHA256 EXTRACT_SHA256 "Return pending evidence from the packet"` with actual values. Compute hashes with `sha256sum` on the reviewed original and extract. Run from the trusted launcher with its own approved local packet. The exact target commit must contain the registered public-shareable record with matching ID, URL and original digest. Metadata-only records cannot supply packets. Verify sharing permission separately. This check establishes file consistency, not external authenticity.

Clients need outbound provider connectivity. No agent service remains in Compose. The launcher inspects a created Docker container before starting the same ID, with only one provider volume and no checkout mounts. Use network-level egress controls where required. The offline verification service has no network, login mounts or Docker socket. See [review findings](docs/review-ed311b1.md) for the observed CLI behavior and remaining risks.

## Checks and review

| Command                         | Purpose                                                                                |
| ------------------------------- | -------------------------------------------------------------------------------------- |
| `just format`                   | Format Markdown, MDX and TypeScript                                                    |
| `just lint`                     | Check formatting, configuration syntax, hooks, Dockerfile and workflow security        |
| `just validate`                 | Validate YAML, schemas, citations, review digests and dispositions and page references |
| `just compare SUB-INTERVAL`     | Show matching verified findings without ranking them                                   |
| `just test`                     | Run offline unit tests and an isolated synthetic site build                            |
| `pnpm check`                    | Check Astro content and TypeScript                                                     |
| `just build`                    | Validate, build the real publication and check internal links                          |
| `just check`                    | Run the host suite                                                                     |
| `just isolation`                | Check resolved Compose services and mounts                                             |
| `just image` then `just verify` | Optional isolated local run of the suite with networking disabled                      |

Acquire dependencies through Socket Firewall. Keep both lockfiles in sync. Never override a blocked installation. CI runs `just check` directly on the GitHub runner for pull requests and main with read-only repository permissions and no deployment job.

Record changed IDs, evidence and rights checks, unresolved questions, rendered proof review, tests run and reviewer identity. Review the exact proposed revision. Reproduce defects before fixing them and rerun checks after changes. Missing independent review, failed gates, broken traceability, incorrect scope, security issues and unclear reuse permission block release. Follow the escalation rules in AGENTS.md. Record consequential changes in a sequential ADR with status, context, decision and consequences.

## Release provenance

Run `just digests` for proposed review hashes, `just reports` to generate Markdown and `just validate` to verify the register. Regenerate the development server after research changes. Both `pnpm build` and `just build` run publication validation. Preview builds serve local YAML and Markdown links. Never deploy a preview.

After the authorized revision is publicly available on main, refresh the trusted origin/main ref and confirm public accessibility. From that exact checkout run `just release-build`. The release gate compares every tracked file to that commit and generates pinned GitHub links. It rejects wrong remotes, missing refs, changed bytes and extra or missing files. A local tracking ref alone cannot establish current remote availability. Check the proof and public links before separate human authorization. No recipe deploys the result.

## Refresh an approved task branch

Follow the [decision](docs/adr/0011-base-refresh.md) when main advances before delivery or while a PR awaits human review.

1. Fetch origin/main using the authenticated host and reconcile the intervening merges, assignments, CI and issue ownership. Inspect every upstream path, the prior approval, all findings, the intended task diff and its direct and transitive dependencies. Keep the same task, role, review history, substantive limit and assigned branch. Check the original signatures. Use the latest independently inspected launcher containing this amendment.
2. Compare the approved base with the new main tip. Check source editions, evidence and proof digests, APIs, configuration, dependencies, rights, tests and governance as applicable. A changed dependency affecting the task, uncertainty, conflict or manual resolution requires substantive review. Stop that scope if its substantive budget is exhausted. Preserve all failed attempts.
3. From a clean approved task head use `git merge --no-ff --no-commit origin/main` to integrate main into the task branch only. Abort on conflict. Inspect the result without editing it. Sign with `git commit -S -m "chore: refresh task branch from main"` and verify the signature. Keep both parents in that order. Never use this procedure to merge a PR. Verify the resulting task delta and rerun the full applicable validation, isolation, research, disclosure and publication checks.
4. Prepare private JSON for `--base-refresh FILE`. Supply full commit identifiers in `approved` and `base`, a nonempty `dependencies` array of repository-relative files or trees required unchanged, and an `impact` object mapping **every** upstream path to its individual reason for being unaffected. In `assessment` explain the dependency inventory, unchanged interfaces within any partially changed module, compatibility evidence and validation results. Set `classification` to `unaffected` only after verifying this. These fields enter the independent review packet. Include only cleared information. Keep all prior scope and include every upstream path outside research/ and src/content/docs/, including governance under docs/. Supply all additional material needed to test the assessment. Verify the authorized signing identities against an independently maintained host trust store. Never omit evidence to fit the packet.
5. Run the original trusted review command with `--base origin/main --base-refresh FILE`, prior dispositions via `--decisions FILE`, the original role, limit and required originals. Record the outcome privately. The prior approval cannot authorize delivery. Resolve substantive findings under the ordinary budget. Repeat validation, review and delivery for every changed candidate. Each journaled refresh attempt consumes one of three refresh slots for the task, including retries of the same failed transfer. Retry a failed refresh only on that same signed revision. Existing infrastructure failure accounting still applies.
6. On fresh approval, inspect all outgoing commits, refresh PR text and Project references, and use the trusted delivery helper with the original PR number if applicable. If a new PR inherits the refresh commit subject, restore the disclosure-checked task title on the owned PR and verify it. Check CI against the exact new head. Repeat only within both budgets. If the branch is stale again or a gate fails, preserve the candidate, receipts and blocker. Human approval and merge remain separate.
