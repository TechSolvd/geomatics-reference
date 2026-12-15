import { defineConfig } from "astro/config";
import starlight from "@astrojs/starlight";

export default defineConfig({
  integrations: [
    starlight({
      title: "Survey & Geomatics Reference Manual",
      sidebar: [
        { label: "Guiding principles", link: "/" },
        { label: "Publication outline", slug: "outline" },
        { label: "Disclaimer", slug: "disclaimer" },
      ],
    }),
  ],
});
