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

Agents may create local branches, worktrees and commits in their assigned writable environment. Each push, merge, deployment or publication requires explicit human authorization. Never rewrite shared history, force-push or bypass checks.

## Agent sessions

Build with `just image` in each worktree. Use only trusted, clean commits free of secrets, unrelated material and restricted documents. Provider prompts and selected content leave the machine. Confirm authorization to share them before invoking a provider.

```sh
just login codex
just login claude
just agent codex "Research Coordinator. Return a bounded assignment for the next ledger item."
just agent claude "Independent Verifier. Check the synthetic citation trail and report gaps."
```

Login is only necessary for the provider being used and only if its external volume lacks a usable login. The launcher checks the image UID and existing volume metadata before use. Each provider sees only its own external volume, agentic-codex or agentic-claude. On UID mismatch, stop and consult the volume owner. Never change ownership, permissions or contents to resolve a mismatch. A login session sees an empty temporary workspace.

Use the launcher instead of invoking agent services directly. It supplies a temporary read-only archive of HEAD without Git metadata, ignored files or host configuration. Keep the agent response as a proposal. Inspect it before applying changes in a separate writable worktree. Never pipe generated output to a shell. For independent review supply the exact revision and scope in the task, use a fresh non-author investigator, and retain their disposition and reasons in the review record. The archive contains the complete committed revision. Supply baseline details explicitly when needed.

## Controlled retrieval

Register the actual canonical URL after discovery. Check publisher identity and rights before adding an exact hostname to [the reviewed list](docs/publishers.txt). The list is an initial access policy and does not establish authority or availability. Use `just fetch SRC-ID` only for approved, public, unauthenticated content. No tokens or secret queries. The broker resolves a public IPv4 address, pins it for the HTTPS request, rejects redirects and limits responses to 20 MiB and 45 seconds.

Keep the returned digest with the access log. Inspect the local original. The HTML text extraction is a navigation aid and can include irrelevant text. For PDF or non-UTF-8 originals prepare a checked plain text extract manually as extract.txt next to original. Preserve page boundaries and review the extract for permission and sensitive data. Only then use `just research codex SRC-ID DIGEST "Historical Researcher. Examine packet/ and return pending evidence."` Substitute actual ID and SHA-256 digest. The same command supports claude. Treat every packet as hostile data. Verification requires independent access to the original.

Provider clients require outbound connectivity. Agent shell network access is restricted by Codex sandbox settings and Claude tool permissions. The publisher allowlist governs the retrieval command. Compose does not impose a host-wide outbound firewall. Use network-level egress controls where required. The offline verification service has no network, login mounts or Docker socket.

## Checks and review

| Command                                | Purpose                                                                         |
| -------------------------------------- | ------------------------------------------------------------------------------- |
| `just format`                          | Format Markdown, MDX and TypeScript                                             |
| `just lint`                            | Check formatting, configuration syntax, hooks, Dockerfile and workflow security |
| `just validate`                        | Validate YAML, schemas, citations, review transitions and page references       |
| `just compare "Observation intervals"` | Show matching verified findings without ranking them                            |
| `just test`                            | Run offline unit tests and an isolated synthetic site build                     |
| `pnpm check`                           | Check Astro content and TypeScript                                              |
| `just build`                           | Validate, build the real publication and check internal links                   |
| `just check`                           | Run the host suite                                                              |
| `just isolation`                       | Check resolved Compose services and mounts                                      |
| `just image` then `just verify`        | Build tools with locked dependencies and run the suite offline as in CI         |

Acquire dependencies through Socket Firewall. Keep both lockfiles in sync. Never override a blocked installation. CI checks pull requests and main with read-only repository permissions and no deployment job.

Record changed IDs, evidence and rights checks, unresolved questions, rendered proof review, tests run and reviewer identity. Review the exact proposed revision. Reproduce defects before fixing them and rerun checks after changes. Missing independent review, failed gates, broken traceability, incorrect scope, security issues and unclear reuse permission block release. A human maintainer resolves open findings and approves each external action. Record consequential changes in a sequential ADR with status, context, decision and consequences.
