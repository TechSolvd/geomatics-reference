# Vercel builds

Connect the GitHub repository at its root. Choose Astro, use `main` for production and enable pull request previews. Keep [system environment variables](https://vercel.com/docs/environment-variables/system-environment-variables) enabled. The [project configuration](../vercel.json) provides the install and build commands and the static output directory.

Add your domain in Vercel and rebuild. No custom environment variables or credentials are needed. Astro uses Vercel’s production domain for canonical links and the sitemap. Vercel selects the shortest production custom domain, falling back to the project’s `vercel.app` domain.

- **Previews** run `just build` with draft labels, local research links and no production sitemap.
- **Production** checks the deployment commit against a fresh public clone of `main` and runs `just release-build` for validated, commit-pinned links. A stale commit stops the build. Deploy from current main instead of promoting a preview.

GitHub’s required `verify` check builds the site and tests both modes directly on the GitHub runner before merge. The checksum-verified mise bootstrap installs the pinned tools. Socket Firewall protects the locked project dependency installs. Keep fork protection enabled and authorize production releases separately. See [release checks](../CONTRIBUTING.md#release-provenance).

Enable [Web Analytics](https://vercel.com/docs/analytics/quickstart) in the Vercel project to collect production page views. Local builds and previews omit the tracker.
