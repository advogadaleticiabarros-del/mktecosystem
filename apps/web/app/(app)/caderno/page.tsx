import { readFileSync } from "node:fs";
import path from "node:path";
import { AppShell } from "@/components/app-shell";
import { markdownParaHtml } from "@/lib/markdown";
import { CadernoDoCliente } from "@/components/caderno-do-cliente";

const DOCS = path.join(process.cwd(), "..", "..", "docs");
const ler = (caminho: string) => {
  try {
    return markdownParaHtml(readFileSync(path.join(DOCS, caminho), "utf8"));
  } catch {
    return "";
  }
};

const cadernos: Record<string, { caderno: string; editorial: string }> = {
  "leticia-barros": { caderno: ler("CADERNO_DA_MARCA.md"), editorial: ler("EDITORIAL_DO_FEED.md") },
  "rafaela-diniz": { caderno: ler("caderno/rafaela-diniz.md"), editorial: "" },
};

export default function CadernoPage() {
  return (
    <AppShell title="Caderno da marca" description="Identidade, voz, estilos, Reels, quadros e editorial do feed">
      <CadernoDoCliente cadernos={cadernos} />
    </AppShell>
  );
}
