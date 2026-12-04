"use client";

import { useEffect, useMemo, useState } from "react";
import { ExternalLink, Pencil, Search } from "lucide-react";
import { AppShell } from "@/components/app-shell";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { apiFetch } from "@/lib/api";
import { useEu } from "@/lib/cliente";
import {
  agrupar,
  enderecoCompleto,
  escreverLista,
  lerDaMarca,
  lerLista,
  type PaginasDoCliente,
} from "@/lib/paginas";

/* LPs e páginas do site do cliente, todas num lugar para clicar e abrir (pedido da Jessica, 04/12/2026).
   A lista fica na conta de cada cliente (marca → canais.paginas), então cada um vê só as próprias páginas. */

const MODELO = `# Uma página por linha:  Grupo | Título | /endereco/ | nota
# O endereço pode ser só o caminho (junta com o site acima) ou completo, com https://
Páginas de venda | Página principal | / | No ar`;

export default function PaginasPage() {
  const eu = useEu();
  const [dados, setDados] = useState<PaginasDoCliente | null>(null);
  const [erro, setErro] = useState("");
  const [busca, setBusca] = useState("");
  const [editando, setEditando] = useState(false);
  const [site, setSite] = useState("");
  const [texto, setTexto] = useState("");
  const [salvando, setSalvando] = useState(false);

  useEffect(() => {
    if (!eu) return;
    let vivo = true;
    apiFetch("/marca")
      .then(async (r) => {
        if (!r.ok) throw new Error(String(r.status));
        const marca = await r.json();
        if (vivo) setDados(lerDaMarca(marca.canais));
      })
      .catch(() => vivo && setErro("Não consegui carregar as páginas deste cliente."));
    return () => {
      vivo = false;
    };
  }, [eu]);

  const grupos = useMemo(() => {
    if (!dados) return [];
    const q = busca.trim().toLowerCase();
    const lista = q
      ? dados.lista.filter((p) => `${p.grupo} ${p.titulo} ${p.endereco} ${p.nota}`.toLowerCase().includes(q))
      : dados.lista;
    return agrupar(lista);
  }, [dados, busca]);

  function abrirEdicao() {
    setSite(dados?.site ?? "");
    setTexto(dados?.lista.length ? escreverLista(dados.lista) : MODELO);
    setEditando(true);
  }

  async function salvar() {
    setSalvando(true);
    setErro("");
    const novo: PaginasDoCliente = { site: site.trim(), lista: lerLista(texto) };
    try {
      const r = await apiFetch("/marca", { method: "PUT", body: JSON.stringify({ canais: { paginas: novo } }) });
      if (!r.ok) throw new Error(String(r.status));
      setDados(lerDaMarca((await r.json()).canais));
      setEditando(false);
    } catch {
      setErro("Não consegui salvar. Confira a conexão e tente de novo.");
    } finally {
      setSalvando(false);
    }
  }

  const total = dados?.lista.length ?? 0;

  return (
    <AppShell
      title="LPs e páginas"
      description={eu ? `Todas as páginas do site de ${eu.cliente.nome}, para abrir com um clique.` : undefined}
      headerActions={
        dados && !editando ? (
          <Button variant="outline" onClick={abrirEdicao}>
            <Pencil data-icon="inline-start" strokeWidth={1.5} />
            Editar lista
          </Button>
        ) : undefined
      }
    >
      {erro && <p className="mb-4 rounded-md bg-erro-soft px-4 py-3 text-sm text-erro">{erro}</p>}

      {editando && (
        <div className="grid max-w-3xl gap-4">
          <label className="grid gap-1.5">
            <span className="text-sm font-medium text-ink">Endereço do site</span>
            <Input value={site} onChange={(e) => setSite(e.target.value)} placeholder="https://seusite.com.br" />
          </label>
          <label className="grid gap-1.5">
            <span className="text-sm font-medium text-ink">Páginas</span>
            <span className="text-[13px] text-ink-muted">
              Uma por linha: <code>Grupo | Título | /endereco/ | nota</code>. Linhas com # são ignoradas.
            </span>
            <textarea
              value={texto}
              onChange={(e) => setTexto(e.target.value)}
              rows={18}
              spellCheck={false}
              className="w-full rounded-md border border-input bg-surface-raised px-3 py-2 font-mono text-[13px] leading-5 text-foreground outline-none focus-visible:border-[var(--focus)] focus-visible:shadow-[0_0_0_3px_var(--cobre-suave)]"
            />
          </label>
          <div className="flex gap-2">
            <Button onClick={salvar} disabled={salvando}>
              {salvando ? "Salvando…" : "Salvar"}
            </Button>
            <Button variant="ghost" onClick={() => setEditando(false)} disabled={salvando}>
              Cancelar
            </Button>
          </div>
        </div>
      )}

      {!editando && dados && total === 0 && (
        <div className="mx-auto max-w-xl rounded-lg border border-dashed border-line px-6 py-12 text-center">
          <p className="text-[15px] font-medium text-ink">Nenhuma página cadastrada para {eu?.cliente.nome}.</p>
          <p className="mt-2 text-[13px] text-ink-muted">Use "Editar lista" para colar os endereços do site.</p>
        </div>
      )}

      {!editando && dados && total > 0 && (
        <div className="grid gap-8">
          <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
            <div className="relative w-full max-w-sm">
              <Search className="pointer-events-none absolute left-3 top-1/2 size-4 -translate-y-1/2 text-ink-muted" strokeWidth={1.5} />
              <Input
                value={busca}
                onChange={(e) => setBusca(e.target.value)}
                placeholder="Procurar página"
                className="pl-9"
                aria-label="Procurar página"
              />
            </div>
            <p className="text-[13px] text-ink-muted">
              {total} {total === 1 ? "página" : "páginas"}
              {dados.site && (
                <>
                  {" · "}
                  <a href={enderecoCompleto(dados.site, "/") ?? "#"} target="_blank" rel="noopener noreferrer" className="text-cobre-texto hover:underline">
                    {dados.site.replace(/^https?:\/\//, "").replace(/\/$/, "")}
                  </a>
                </>
              )}
            </p>
          </div>

          {grupos.length === 0 && <p className="text-sm text-ink-muted">Nenhuma página com “{busca}”.</p>}

          {grupos.map(({ grupo, paginas }) => (
            <section key={grupo} className="grid gap-3">
              <h2 className="font-display text-lg font-semibold text-ink">
                {grupo} <span className="text-sm font-normal text-ink-muted">{paginas.length}</span>
              </h2>
              <ul className="grid gap-2 sm:grid-cols-2 xl:grid-cols-3">
                {paginas.map((p, i) => {
                  const url = enderecoCompleto(dados.site, p.endereco);
                  const conteudo = (
                    <>
                      <span className="min-w-0 flex-1">
                        <span className="block truncate text-[15px] font-medium text-ink">{p.titulo}</span>
                        <span className="block truncate text-[13px] text-ink-muted">{p.endereco || "sem endereço"}</span>
                        {p.nota && <span className="mt-1 block text-[12px] text-ink-muted">{p.nota}</span>}
                      </span>
                      {url && <ExternalLink className="size-4 shrink-0 text-ink-muted group-hover:text-ink" strokeWidth={1.5} />}
                    </>
                  );
                  return (
                    <li key={`${p.endereco}-${i}`}>
                      {url ? (
                        <a
                          href={url}
                          target="_blank"
                          rel="noopener noreferrer"
                          className="group flex h-full items-start gap-3 rounded-lg border border-line bg-surface-raised px-4 py-3 transition-colors hover:border-line-strong hover:bg-surface-sunken"
                        >
                          {conteudo}
                        </a>
                      ) : (
                        <div className="flex h-full items-start gap-3 rounded-lg border border-dashed border-line px-4 py-3">{conteudo}</div>
                      )}
                    </li>
                  );
                })}
              </ul>
            </section>
          ))}
        </div>
      )}
    </AppShell>
  );
}
