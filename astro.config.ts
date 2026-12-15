import { execFileSync } from "node:child_process";
import { defineConfig } from "astro/config";
import starlight from "@astrojs/starlight";

export default defineConfig({
  integrations: [
    {
      name: "validated-research",
      hooks: {
        "astro:config:setup": () => {
          execFileSync(
            ".venv/bin/python",
            ["-m", "scripts.publication", "site"],
            { stdio: "inherit" },
          );
        },
      },
    },
    starlight({
      title: "Survey & Geomatics Reference Manual",
      components: { MarkdownContent: "./src/components/ManualContent.astro" },
      sidebar: [
        { label: "Guiding principles", link: "/" },
        { label: "Publication outline", slug: "outline" },
        {
          label: "Research",
          items: [
            { label: "Research index", link: "/research/" },
            { label: "Methodology", slug: "research/methodology" },
            { label: "Sources and citations", slug: "research/sources" },
            { label: "Review and verification", slug: "research/review" },
          ],
        },
        { label: "Disclaimer", slug: "disclaimer" },
      ],
    }),
  ],
});
