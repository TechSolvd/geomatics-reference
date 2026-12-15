import { readFileSync } from "node:fs";
export interface Entry {
  id: string;
  path: string;
  support: string[];
  conflicts?: string[];
  record: string;
  report: string;
  history: string | null;
  status: string;
  reviewed_on: string | null;
  reviewer_kind: string | null;
  subject?: string;
  analysis?: string;
  disagreements?: string[];
  title?: string;
  edition?: string;
  publisher?: string;
  url?: string;
  locator?: string;
  jurisdiction?: string;
  discipline?: string;
  source?: string;
  subject_id?: string;
  page?: string;
  editorial_status?: string;
  edited_on?: string;
  limitations: string[];
}
export const catalog: {
  base: string;
  revision: string | null;
  entries: Record<string, Entry>;
} = JSON.parse(readFileSync(".generated/catalog.json", "utf8"));
export function trail(ids: string[]) {
  const seen = new Set<string>();
  function visit(id: string) {
    if (seen.has(id)) return;
    const item = catalog.entries[id];
    if (!item) throw new Error("Broken research reference " + id);
    seen.add(id);
    item.support.forEach(visit);
  }
  ids.forEach(visit);
  return [...seen].map((id) => catalog.entries[id]!);
}
