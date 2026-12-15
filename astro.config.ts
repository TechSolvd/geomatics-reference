import { execFileSync } from "node:child_process";
import { defineConfig } from "astro/config";
import starlight from "@astrojs/starlight";
import celestia from "starlight-theme-celestia";

const production = process.env.VERCEL_ENV === "production";
const domain = process.env.VERCEL_PROJECT_PRODUCTION_URL;
if (production && process.env.MANUAL_RELEASE !== "1") {
  throw new Error("Production requires the release build");
}
if (production && (!domain || !/^[a-z0-9-]+(\.[a-z0-9-]+)+$/i.test(domain))) {
  throw new Error("Missing or invalid Vercel production domain");
}

export default defineConfig({
  site: production ? `https://${domain}` : undefined,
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
      plugins: [celestia()],
      customCss: ["./src/styles/celestia.css"],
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
        {
          label: "Stage 01 \u00b7 Pilot studies",
          items: [
            {
              label: "Which tasks fall within surveying?",
              link: "/pilots/practice/",
            },
            {
              label: "Boundary checks and plat evidence",
              link: "/pilots/boundary/",
            },
            { label: "Reading a chain survey", link: "/pilots/chains/" },
            {
              label: "Planning an aerial accuracy assessment",
              link: "/pilots/mapping/",
            },
            {
              label: "Four proposals for a project specification",
              link: "/pilots/proposals/",
            },
          ],
        },
        {
          label: "Regulatory framework",
          items: [
            { label: "Practice and supervision", link: "/practice/" },
            { label: "Federal reference", link: "/federal/" },
            { label: "State reference index", link: "/practice/states/" },
            {
              label: "Northeast",
              items: [{ autogenerate: { directory: "practice/northeast" } }],
            },
            {
              label: "Reading the comparisons",
              link: "/practice/comparisons/",
            },
            { label: "Draft project checks", link: "/practice/checks/" },
          ],
        },
        { label: "Disclaimer", slug: "disclaimer" },
      ],
    }),
  ],
});
