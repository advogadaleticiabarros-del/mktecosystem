"use client";

import { useEffect, useMemo, useState } from "react";
import { Check, Copy } from "lucide-react";
import { AppShell } from "@/components/app-shell";
import { Button } from "@/components/ui/button";
import { apiFetch } from "@/lib/api";
import { useEu } from "@/lib/cliente";
import {
  SERIE,
  STATUS,
  dataCurta,
  porSemana,
  textoDaCopy,
  textoDoRoteiro,
  type Roteiro,
  type Serie,
  type Status,
} from "@/lib/roteiros";
import { cn } from "@/lib/utils";

/* Roteiros: roteiro e copy de cada Reels do editorial (pedido da Jessica, 22/12/2026). Quem escreve é o Claude do
   projeto do cliente, pelo conector; aqui a equipe lê, copia e muda o status. Texto mudado volta a rascunho. */

const MESES = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"];

function Copiar({ texto, rotulo, id, copiado, onCopiar }: {
  texto: string; rotulo: string; id: string; copiado: string; onCopiar: (id: string, texto: string) => void;
}) {
  const feito = copiado === id;
  return (
    <Button variant="outline" onClick={() => onCopiar(id, texto)}>
      {feito ? <Check data-icon="inline-start" strokeWidth={1.5} /> : <Copy data-icon="inline-start" strokeWidth={1.5} />}
      <span aria-live="polite">{feito ? "Copiado" : rotulo}</span>
    </Button>
  );
}

function Bloco({ titulo, children }: { titulo: string; children: React.ReactNode }) {
  return (
    <div className="grid gap-1">
      <h3 className="text-[12px] font-semibold uppercase tracking-wide text-ink-muted">{titulo}</h3>
      <div className="text-sm text-ink">{children}</div>
    </div>
  );
}

export default function RoteirosPage() {
  const eu = useEu();
  const [itens, setItens] = useState<Roteiro[] | null>(null);
  const [erro, setErro] = useState("");
  const [mes, setMes] = useState("todos");
  const [serie, setSerie] = useState<"todas" | Serie>("todas");
  const [copiado, setCopiado] = useState("");

  useEffect(() => {
    if (!eu) return;
    let vivo = true;
    apiFetch("/roteiros")
      .then(async (r) => {
        if (!r.ok) throw new Error(String(r.status));
        const lista = await r.json();
        if (vivo) setItens(lista);
      })
      .catch(() => vivo && setErro("Não consegui carregar os roteiros deste cliente."));
    return () => {
      vivo = false;
    };
  }, [eu]);

  const meses = useMemo(() => [...new Set((itens ?? []).map((i) => i.data.slice(0, 7)))], [itens]);
  const visiveis = (itens ?? []).filter(
    (i) => (mes === "todos" || i.data.startsWith(mes)) && (serie === "todas" || i.serie === serie),
  );
  const contagem = (s: Status) => visiveis.filter((i) => i.status === s).length;

  async function copiar(id: string, texto: string) {
    setErro("");
    try {
      await navigator.clipboard.writeText(texto);
      setCopiado(id);
      setTimeout(() => setCopiado((atual) => (atual === id ? "" : atual)), 2000);
    } catch {
      setErro("O navegador não deixou copiar. Libere a área de transferência e tente de novo.");
    }
  }

  async function mudarStatus(item: Roteiro, status: Status) {
    setErro("");
    const r = await apiFetch(`/roteiros/${item.codigo}/status`, {
      method: "PATCH",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ status }),
    }).catch(() => null);
    if (!r?.ok) {
      setErro("Não consegui mudar o status. Tente de novo.");
      return;
    }
    const novo: Roteiro = await r.json();
    setItens((lista) => lista?.map((i) => (i.codigo === novo.codigo ? novo : i)) ?? null);
  }

  return (
    <AppShell
      title="Roteiros"
      description="Roteiro e copy de cada Reels do editorial. Copie para gravar, editar ou publicar, e marque o andamento."
    >
      {erro && <p role="alert" className="mb-4 rounded-md bg-erro-soft px-4 py-3 text-sm text-erro">{erro}</p>}

      {itens?.length === 0 && (
        <div className="mx-auto max-w-xl rounded-lg border border-dashed border-line px-6 py-12 text-center">
          <p className="text-[15px] font-medium text-ink">Nenhum roteiro cadastrado para {eu?.cliente.nome}.</p>
          <p className="mt-2 text-[13px] text-ink-muted">
            Peça ao Claude, no projeto deste cliente, para montar o editorial de Reels e colocar nos Roteiros.
          </p>
        </div>
      )}

      {itens && itens.length > 0 && (
        <div className="grid gap-6">
          <div className="flex flex-wrap items-center gap-2" role="group" aria-label="Filtrar por mês">
            {["todos", ...meses].map((m) => (
              <Button key={m} variant={mes === m ? "default" : "outline"} aria-pressed={mes === m} onClick={() => setMes(m)}>
                {m === "todos" ? "Todos os meses" : `${MESES[Number(m.slice(5)) - 1]}/${m.slice(2, 4)}`}
              </Button>
            ))}
            <span className="mx-1 h-6 w-px bg-line" aria-hidden />
            {(["todas", "mito-ou-lei", "flagrante", "domingo-com-a-dra"] as const).map((s) => (
              <Button
                key={s}
                variant={serie === s ? "default" : "outline"}
                aria-pressed={serie === s}
                onClick={() => setSerie(s)}
              >
                {s === "todas" ? "Todas as séries" : SERIE[s]}
              </Button>
            ))}
          </div>

          <p className="text-[13px] text-ink-muted">
            {visiveis.length} roteiros · {STATUS.map((s) => `${contagem(s.id)} ${s.rotulo.toLowerCase()}`).join(" · ")}
          </p>

          {porSemana(visiveis).map((grupo) => (
            <section key={grupo.rotulo} className="grid gap-3">
              <h2 className="font-display text-lg font-semibold text-ink">{grupo.rotulo}</h2>
              <ul className="grid gap-3">
                {grupo.itens.map((item) => (
                  <li key={item.codigo} className="rounded-lg border border-line bg-surface-raised">
                    <details className="group">
                      <summary className="flex cursor-pointer list-none flex-wrap items-center gap-x-4 gap-y-1 px-4 py-3">
                        <span className="shrink-0 text-[13px] font-medium text-ink-muted sm:w-28">
                          {dataCurta(item.data)} · {item.hora}
                        </span>
                        <span className="rounded-full bg-surface-sunken px-2.5 py-0.5 text-[12px] font-medium text-ink">
                          {SERIE[item.serie]}
                          {item.veredito && ` · ${item.veredito === "mito" ? "Mito" : "Lei"}`}
                        </span>
                        <span className="order-last min-w-0 basis-full font-medium text-ink sm:order-none sm:basis-0 sm:flex-1">
                          {item.titulo}
                        </span>
                        <span
                          className={cn(
                            "ml-auto text-[12px] font-semibold uppercase tracking-wide sm:ml-0",
                            item.status === "rascunho" ? "text-ink-muted" : "text-cobre-texto",
                          )}
                        >
                          {STATUS.find((s) => s.id === item.status)?.rotulo}
                        </span>
                      </summary>

                      <div className="grid gap-5 border-t border-line px-4 py-4 lg:grid-cols-2">
                        <div className="grid content-start gap-4">
                          <Bloco titulo={item.quem_grava === "dra" ? "Gravado pela Dra." : "Produzido no motor"}>
                            {[item.duracao, item.capa && `Capa: ${item.capa}`].filter(Boolean).join(" · ")}
                          </Bloco>
                          <Bloco titulo="Gancho">{item.gancho}</Bloco>
                          <Bloco titulo="Roteiro">
                            <ol className="grid gap-2">
                              {item.cenas.map((c, n) => (
                                <li key={n} className="grid grid-cols-[64px_minmax(0,1fr)] gap-2">
                                  <span className="text-[12px] text-ink-muted">{c.tempo}</span>
                                  <span>
                                    {c.fala && <span className="block">{c.fala}</span>}
                                    {c.tela && <span className="block text-[13px] text-ink-muted">Tela: {c.tela}</span>}
                                  </span>
                                </li>
                              ))}
                            </ol>
                          </Bloco>
                          {item.fechamento && <Bloco titulo="Fechamento">{item.fechamento}</Bloco>}
                        </div>
                        <div className="grid content-start gap-4">
                          <Bloco titulo="Legenda">
                            <p className="whitespace-pre-line">{item.legenda}</p>
                          </Bloco>
                          {item.primeiro_comentario && (
                            <Bloco titulo="Primeiro comentário">
                              <p className="whitespace-pre-line">{item.primeiro_comentario}</p>
                            </Bloco>
                          )}
                          {item.observacoes && (
                            <p className="rounded-md bg-surface-sunken px-3 py-2 text-sm">
                              <strong className="font-semibold">Conferir:</strong> {item.observacoes}
                            </p>
                          )}
                        </div>
                        <div className="flex flex-wrap items-center gap-3 lg:col-span-2">
                          <Copiar texto={textoDoRoteiro(item)} rotulo="Copiar roteiro" id={`${item.codigo}:r`}
                            copiado={copiado} onCopiar={copiar} />
                          <Copiar texto={textoDaCopy(item)} rotulo="Copiar legenda e comentário" id={`${item.codigo}:c`}
                            copiado={copiado} onCopiar={copiar} />
                          <label className="ml-auto flex items-center gap-2 text-[13px] text-ink-muted">
                            Andamento
                            <select
                              value={item.status}
                              onChange={(e) => mudarStatus(item, e.target.value as Status)}
                              className="rounded-md border border-line bg-surface px-2 py-1.5 text-sm text-ink"
                            >
                              {STATUS.map((s) => (
                                <option key={s.id} value={s.id}>{s.rotulo}</option>
                              ))}
                            </select>
                          </label>
                        </div>
                      </div>
                    </details>
                  </li>
                ))}
              </ul>
            </section>
          ))}
        </div>
      )}
    </AppShell>
  );
}
