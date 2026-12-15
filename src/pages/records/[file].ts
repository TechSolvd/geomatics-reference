import { readFileSync } from "node:fs";
import type { APIRoute } from "astro";
import { catalog } from "../../catalog";
export function getStaticPaths() {
  if (catalog.revision) return [];
  return Object.values(catalog.entries).flatMap((item) => [
    { params: { file: item.id + ".yaml" }, props: { path: item.path } },
    {
      params: { file: item.id + ".md" },
      props: { path: "research/reports/" + item.id + ".md" },
    },
  ]);
}
export const GET: APIRoute = ({ props }) =>
  new Response(readFileSync(props.path, "utf8"), {
    headers: { "Content-Type": "text/plain; charset=utf-8" },
  });
