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
        { label: "Publication outline", link: "/outline/" },
        {
          label: "Technical chapters",
          items: [{ autogenerate: { directory: "chapters" } }],
        },
        {
          label: "Federal references",
          items: [{ autogenerate: { directory: "federal" } }],
        },
        {
          label: "State and District references",
          items: [
            { label: "Practice and supervision", link: "/practice/" },
            { label: "State reference index", link: "/practice/states/" },
            { label: "Interstate comparisons", link: "/practice/interstate/" },
            {
              label: "Draft project checklist",
              link: "/practice/interstate-checks/",
            },
            {
              label: "Northeast",
              collapsed: true,
              items: [
                { autogenerate: { directory: "practice/northeast" } },
                {
                  label: "Measurement and exemptions",
                  link: "/practice/comparisons/",
                },
                { label: "Draft project checks", link: "/practice/checks/" },
              ],
            },
            {
              label: "Mid-Atlantic and Southeast",
              collapsed: true,
              items: [
                {
                  autogenerate: {
                    directory: "practice/mid-atlantic-and-southeast",
                  },
                },
              ],
            },
            {
              label: "South Central",
              collapsed: true,
              items: [
                { autogenerate: { directory: "practice/south-central" } },
              ],
            },
            {
              label: "Midwest",
              collapsed: true,
              items: [{ autogenerate: { directory: "practice/midwest" } }],
            },
            {
              label: "Plains and Mountain",
              collapsed: true,
              items: [
                { autogenerate: { directory: "practice/plains-and-mountain" } },
              ],
            },
            {
              label: "West and Pacific",
              collapsed: true,
              items: [
                { autogenerate: { directory: "practice/west-and-pacific" } },
              ],
            },
          ],
        },
        {
          label: "Research library",
          items: [
            { label: "Research progress", link: "/research/progress/" },
            { label: "Research index", link: "/research/" },
            { label: "Methodology", link: "/research/methodology/" },
            { label: "Sources and citations", link: "/research/sources/" },
            { label: "Review and verification", link: "/research/review/" },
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
        { label: "Disclaimer", link: "/disclaimer/" },
      ],
    }),
  ],
});
