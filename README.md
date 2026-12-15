# geomatics-reference

A comprehensive, research-driven technical reference for land surveying, geodesy, geomatics engineering, GIS, photogrammetry, LiDAR, and CAD standards. Consolidating regulatory requirements, historical practices, and modern methodologies into an independent, adaptable resource for developing professional and organizational standards.

## Survey & Geomatics Reference Manual

The [charter](PROJECT.md) defines the scope and independence of this publication. The [outline](src/content/docs/outline.md) is provisional. The [disclaimer](src/content/docs/disclaimer.mdx) applies to all pages. Stage 01 covers three jurisdictions, historical surveying and positional accuracy. See the [coverage ledger](docs/plan.md).

## Start locally

Use Linux with Git and mise. Review mise.toml before trusting it. Use one worktree per concurrent assignment.

```sh
mise trust mise.toml
mise install
mise exec -- just hooks
mise exec -- just install
mise exec -- just dev
```

With mise activated, use `just` directly. Open the local URL printed by Astro. Use `pnpm exec astro dev stop` if it starts detached. Run `just check` for the host suite or `just build` to validate research, build dist and check links.

For container builds use Docker Compose v2, Git, Python 3, Just 1.59 and the Dev Container CLI. Run the following from a trusted checkout.

```sh
just hooks
just image
just versions
just verify
just container
```

Use `just shell` for an ephemeral development shell or attach your editor to the running container. Run `just stop` when finished. Application dependencies use lockfiles. The image still downloads a mise installer and rotating Debian packages. Audit and keep the trusted reviewer image separate from candidate builds. Rebuild after manifest, lockfile or tool changes. Stop and recreate running containers to pick up new mounts. Local services do not deploy anything.

## Find the working material

- [Contributor workflow, isolated agents and gates](CONTRIBUTING.md)
- [Research methodology, authority, rights and review](docs/research.md)
- [Role assignments](docs/roles.md) and [pilot ledger and roadmap](docs/plan.md)
- [Versioned schemas](scripts/research.py), [sample records](tests/fixtures/valid) and [example page](tests/fixtures/pages/exercise.md)
- [Architectural decisions](docs/adr/0001-foundation.md)

The [public research index](src/content/docs/research/index.mdx) and [methodology](src/content/docs/research/methodology.md) explain the decision trail. The register includes checked observations and explicitly pending research. The static site keeps hand-authored guidance separate from generated record views. Fixtures stay in tests.

[ADR 0002](docs/adr/0002-transparency.md) defines version 2 and the trusted review workflow. See the [finding dispositions](docs/review-ed311b1.md) and [licensing proposal](docs/licensing.md). Use the host virtual environment for hooks and reviewer commands. Normal builds are previews. Only `just release-build` generates GitHub evidence links after checking a fetched main revision.

## Coordinated assignments

Codex delegates bounded packages, integrates findings, invokes independent Claude review and manages the task PR through CI. See [permissions](AGENTS.md#agent-authority), [execution procedure](CONTRIBUTING.md#coordinator-procedure) and [ADR 0003](docs/adr/0003-coordination.md). Professional approval, merge and publication remain human decisions.

## Vercel

Follow the [Vercel setup and release checks](docs/vercel.md) to configure static Git previews, the production origin and validated releases from main.
