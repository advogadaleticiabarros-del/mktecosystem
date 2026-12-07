import { readFileSync } from "node:fs";
import path from "node:path";
import { AppShell } from "@/components/app-shell";
import { markdownParaHtml } from "@/lib/markdown";
import { SeCliente, CadernoVazio } from "@/components/caderno-do-cliente";

const DOCS = path.join(process.cwd(), "..", "..", "docs");
const ler = (caminho: string) => {
  try {
    return markdownParaHtml(readFileSync(path.join(DOCS, caminho), "utf8"));
  } catch {
    return "";
  }
};

const cadernoLeticia = ler("CADERNO_DA_MARCA.md");
const editorialLeticia = ler("EDITORIAL_DO_FEED.md");
const cadernoRafa = ler("caderno/rafaela-diniz.md");

export default function CadernoPage() {
  return (
    <AppShell title="Caderno da marca" description="Identidade, voz, estilos, Reels, quadros e editorial do feed">
      <SeCliente slug="leticia-barros">
        <nav className="mb-6 flex flex-wrap gap-2 text-sm">
          <a href="#caderno" className="rounded-full border px-4 py-1.5 hover:bg-muted">Caderno</a>
          <a href="#editorial" className="rounded-full border px-4 py-1.5 hover:bg-muted">Editorial do feed</a>
        </nav>
        <article id="caderno" className="caderno" dangerouslySetInnerHTML={{ __html: cadernoLeticia }} />
        <hr className="my-12" />
        <article id="editorial" className="caderno" dangerouslySetInnerHTML={{ __html: editorialLeticia }} />
      </SeCliente>
      <SeCliente slug="rafaela-diniz">
        <article className="caderno" dangerouslySetInnerHTML={{ __html: cadernoRafa }} />
      </SeCliente>
    </AppShell>
  );
}
