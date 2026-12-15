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

Local hooks are convenience checks. Their enforcement ends at the local Git process, and Git permits bypass. CI does not enforce branch names or commit subjects. Server-side branch protection and required checks are future maintainer decisions. Never rely on hooks for confidentiality. Review material before staging. The pre-commit scan inspects index blobs, including forced additions, and requires the host virtual environment. It rejects document archives, binaries, sensitive paths, common secret patterns, some confidentiality markings and invalid research reports. False positives and undetectable restrictions require human review. Use cleared textual SVG for original illustrations. See [rights and licensing](docs/licensing.md).

## Agent sessions

Launch from a clean, independently trusted checkout containing the remediation, the pinned tooling and the Git object to inspect. Keep the candidate branch in a different worktree. Never run its Just, mise, hooks, Compose or Dockerfile to launch the review. Trust must be established before invoking any host code. Build the trusted image with `just image` there. Use the launcher checkout's own `just install` environment.

Login only for a provider you need. `just login codex` and `just login claude` check the image UID and external volume metadata. Each uses only its own agentic-codex or agentic-claude volume. Stop on mismatch. Never change ownership or permissions. Neither login nor review mounts the repository. Use dedicated provider accounts with limited privileges and inspect the state volume's trust history before reuse. The provider process has access to its own login. CLI restrictions do not protect secrets against a compromised client.

Supply an explicit commit or ref, task and one or more literal tracked paths. For example, from the trusted revised checkout this command reviews part of the earlier implementation.

```sh
just agent claude ed311b1 "Review the prior launch boundary. Report limitations." scripts/agent.sh .devcontainer/compose.yaml
```

The launcher resolves the full object ID, rejects the launcher revision itself, and selects regular UTF-8 blobs directly from that object. An ignored, missing or unsafe selection fails closed. Select only shareable paths. A dot selects every tracked file and may exceed provider limits. Narrow the scope and retain each report if necessary. Senders must confirm external sharing authorization before running the command.

The first output line records provider, launcher and target commit IDs, scope and input digest. Preserve it with the provider response and exit status. Each JSON snapshot is supplied through standard input. It contains no live filesystem or configuration. Include any policy documents needed as evidence. Provide trusted evaluation criteria in the task. The reviewer has no guarantee of complete context beyond the selected input. Use fresh, independent investigators and inspect their proposals before application. Never execute generated commands blindly.

## Controlled retrieval

After discovery register the actual public canonical URL and rights. Review any new exact hostname in [the publisher list](docs/publishers.txt). Use `just fetch SRC-ID` only for a public document cleared for retrieval. Queries, credentials, redirects, proxy use and non-public addresses are prohibited. The broker pins the resolved public IPv4 address for HTTPS, limits the download to 20 MiB and allows 45 seconds.

The ignored local cache records attempts, originals, per-digest retrieval metadata and supported text extracts. Check content and encoding manually. When extraction is unsupported, prepare a permitted UTF-8 extract as extract.txt beside original. Repeated downloads preserve that file. Record the source digest, retrievable edition, dates, method and limitations on the public record where allowed. Never commit the raw files or local logs.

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
| `just image` then `just verify` | Build tools with locked dependencies and run the suite offline as in CI                |

Acquire dependencies through Socket Firewall. Keep both lockfiles in sync. Never override a blocked installation. CI checks pull requests and main with read-only repository permissions and no deployment job.

Record changed IDs, evidence and rights checks, unresolved questions, rendered proof review, tests run and reviewer identity. Review the exact proposed revision. Reproduce defects before fixing them and rerun checks after changes. Missing independent review, failed gates, broken traceability, incorrect scope, security issues and unclear reuse permission block release. A human maintainer resolves open findings and approves each external action. Record consequential changes in a sequential ADR with status, context, decision and consequences.

## Release provenance

Run `just digests` for proposed review hashes, `just reports` to generate Markdown and `just validate` to verify the register. Regenerate the development server after research changes. Both `pnpm build` and `just build` run publication validation. Preview builds serve local YAML and Markdown links. Never deploy a preview.

After the authorized revision is publicly available on main, refresh the trusted origin/main ref and confirm public accessibility. From that exact checkout run `just release-build`. The release gate compares every research and content file to that commit and generates pinned GitHub links. It rejects wrong remotes, missing refs, changed bytes and extra or missing files. A local tracking ref alone cannot establish current remote availability. Check the proof and public links before separate human authorization. No recipe deploys the result.
