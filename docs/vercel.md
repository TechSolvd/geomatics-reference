# Vercel builds

## Connect the project

1. Connect the public GitHub repository `TechSolvd/geomatics-reference` at the repository root. Keep the production branch on `main` and enable Git previews for pull requests. Choose Astro and Node.js 26.x. Use a Linux x64 or arm64 builder.
2. Retain the [checked-in commands](../vercel.json) and static output directory `dist`. Leave the framework and command overrides in the dashboard unset. Keep automatic exposure of [Vercel system environment variables](https://vercel.com/docs/environment-variables/system-environment-variables) enabled.
3. In Production only, set `SITE_URL` to the final HTTPS origin in lowercase, for example `https://manual.example.org`. Use no path, credentials, query or fragment. Add the real custom domain in Vercel. Rebuild from current main after changing the domain or site URL.
4. Give builds HTTPS access to GitHub, the configured tool distribution hosts, package registries and Socket Firewall. No GitHub token, provider login or Vercel API key belongs in the project environment. Keep fork protection enabled and inspect untrusted changes before allowing preview builds. A PR controls its own build scripts.
5. Keep the maintainer in control of release. Authorize production before enabling automatic production deployments or merging into the tracked production branch. Check the deployment URL, canonical links, sitemap, draft labels and research links. Never promote a preview artifact to production. Trigger a new production build from main.

## Build behavior

The [install command](../scripts/vercel-install.sh) verifies the [mise release](https://github.com/jdx/mise/releases/tag/v2026.12.7) against pinned checksums before extraction. Refresh both checksums when changing the bootstrap version. The [build command](../scripts/vercel-build.sh) selects the source tree and installs only the project’s build tools from [mise.toml](../mise.toml). It uses `just install` for both lockfiles through Socket Firewall. Python 3.14 and uv run the existing validation. Node.js and pnpm build Astro, Starlight and Celestia. The result is a static site with no server runtime.

- **Preview** builds the proposed files through `just build`. Drafts keep their labels and local YAML and Markdown references. The script clears release mode and the canonical site setting. The missing-site sitemap warning is expected for previews.
- **Production** checks GitHub provider, repository owner and name, branch and full commit identifier. It independently clones public main into disposable storage, compares HEAD with the deployment commit and runs `just release-build` in the clean clone. That preserves the existing tracking-ref, byte, validation and internal link checks independently of [Vercel’s shallow checkout](https://vercel.com/docs/builds/configure-a-build). Only the resulting static directory moves into the deployment output. The build requires a sitemap index. Starlight derives canonical and sitemap URLs from `SITE_URL`. Research and report links point to the exact GitHub commit.
- **Failures** stop deployment. A newer main commit, an older redeployment, missing Git metadata, a missing production origin or failed dependency checks call for investigation and a fresh build. Never set `MANUAL_RELEASE` in Vercel or substitute preview output.

For local checks, run `just check` and `just verify`. Use `SITE_URL=https://manual.example.org just build` to inspect the sitemap locally with preview references. See [release provenance](../CONTRIBUTING.md#release-provenance) for controlled release testing. No local check deploys the site.
