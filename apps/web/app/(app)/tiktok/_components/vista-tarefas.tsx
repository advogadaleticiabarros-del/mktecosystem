"use client";

import { useState } from "react";
import { ChevronRight } from "lucide-react";
import { Button } from "@/components/ui/button";
import { cn } from "@/lib/utils";
import { diaCurto, diasDesde, ha, nomeSemana, porSemana } from "../_lib/datas";
import {
  type Acoes, type Situacao, AcoesRascunho, Etiqueta, Legenda, Passos, Vazio, atrasado, diaDoItem, falhou, tituloCurto,
} from "./comum";

const NOME_STATUS: Record<string, string> = {
  publicado: "Publicado",
  no_rascunho: "Nos rascunhos do TikTok",
  tentando: "Tentando de novo",
  erro: "Não enviado",
};

/** Opção A: o que fazer agora (rascunhos, do mais antigo ao mais novo) e a fila ao lado. */
export function VistaTarefas({ s, acoes }: { s: Situacao; acoes: Acoes }) {
  const rascunhos = [...s.no_rascunho].reverse();
  const [aberto, setAberto] = useState<string | null>(rascunhos[0]?.id ?? null);
  const [semanas, setSemanas] = useState(2);
  const [aba, setAba] = useState<"producao" | "envios">("producao");
  const grupos = porSemana(s.fila, diaDoItem);

  return (
    <div className="grid gap-8">
      <div className="grid items-start gap-8 xl:grid-cols-[minmax(0,1fr)_340px]">
        <section className="grid gap-3" aria-labelledby="t-publicar">
          <div className="flex flex-wrap items-baseline justify-between gap-2">
            <h2 id="t-publicar" className="font-display text-[17px] font-semibold leading-6">Publicar pelo app</h2>
            <span className="text-[13px] text-ink-muted">do mais antigo para o mais novo</span>
          </div>
          {rascunhos.length === 0 ? (
            <Vazio>Nada esperando. Os próximos vídeos chegam aqui no horário da fila.</Vazio>
          ) : (
            <ul className="divide-y divide-line rounded-lg border border-line bg-surface-raised shadow-[var(--shadow-sm)]">
              {rascunhos.map((r) => {
                const estaAberto = r.id === aberto;
                return (
                  <li key={r.id}>
                    <button
                      type="button"
                      onClick={() => setAberto(estaAberto ? null : r.id)}
                      aria-expanded={estaAberto}
                      className="grid w-full grid-cols-[minmax(0,1fr)_auto_auto] items-center gap-3 px-4 py-3 text-left transition-colors hover:bg-surface-sunken"
                    >
                      <span className="truncate font-medium">{tituloCurto(r.titulo)}</span>
                      {r.em && <Etiqueta tom={diasDesde(r.em, acoes.hoje) > 14 ? "atencao" : undefined}>{ha(r.em, acoes.hoje)}</Etiqueta>}
                      <ChevronRight className={cn("size-4 text-ink-muted transition-transform", estaAberto && "rotate-90")} strokeWidth={1.5} />
                    </button>
                    {estaAberto && (
                      <div className="grid gap-4 px-4 pb-5 pt-1 md:grid-cols-[minmax(0,1fr)_260px]">
                        <div className="grid min-w-0 gap-3">
                          <Legenda texto={r.legenda} />
                          <AcoesRascunho e={r} acoes={acoes} />
                        </div>
                        <div className="grid content-start gap-2">
                          <span className="text-[13px] font-medium text-cobre-texto">Como publicar</span>
                          <Passos />
                        </div>
                      </div>
                    )}
                  </li>
                );
              })}
            </ul>
          )}
        </section>

        <section className="grid gap-3" aria-labelledby="t-fila">
          <div className="flex flex-wrap items-baseline justify-between gap-2">
            <h2 id="t-fila" className="font-display text-[17px] font-semibold leading-6">Fila</h2>
            <span className="text-[13px] text-ink-muted tabular-nums">{s.fila.length} vídeos</span>
          </div>
          {grupos.length === 0 && <Vazio>Fila vazia. Cada Reels aprovado entra sozinho na próxima vaga.</Vazio>}
          {grupos.slice(0, semanas).map((g) => (
            <div key={g.inicio.toISOString()} className="grid gap-1">
              <h3 className="mb-1 mt-2 text-[13px] font-medium leading-[18px] text-ink-muted">{nomeSemana(g.inicio, acoes.hoje)}</h3>
              {g.itens.map((f) => (
                <button
                  key={`${f.id}-${f.data}-${f.horario}`}
                  type="button"
                  onClick={() => acoes.editarVaga(f)}
                  title="Mudar data ou tirar do TikTok"
                  className={cn(
                    "grid min-h-11 grid-cols-[96px_minmax(0,1fr)] items-center gap-3 rounded-md border px-3 py-1.5 text-left text-sm transition-colors",
                    falhou(f) ? "border-erro bg-erro-soft" : "border-line bg-surface-raised hover:border-line-strong",
                  )}
                >
                  <span className="font-mono text-[13px] leading-[18px] text-ink-muted tabular-nums">
                    {falhou(f) && <span aria-hidden className="mr-1.5 inline-block size-2 rounded-full bg-[var(--brand-cobre)] align-[1px]" />}
                    {diaCurto(f.data)} {f.horario}
                  </span>
                  <span className="line-clamp-2 leading-[19px]">{tituloCurto(f.titulo)}</span>
                </button>
              ))}
            </div>
          ))}
          {semanas < grupos.length && (
            <Button size="sm" variant="outline" className="justify-self-start" onClick={() => setSemanas((n) => n + 2)}>
              Ver mais 2 semanas
            </Button>
          )}
        </section>
      </div>

      <section className="grid gap-3">
        <div className="flex gap-6 overflow-x-auto border-b border-line" role="tablist">
          {([
            ["producao", "Para gravar e editar", s.producao.length],
            ["envios", "Últimos envios", s.ultimos.length],
          ] as const).map(([id, rotulo, n]) => (
            <button
              key={id}
              type="button"
              role="tab"
              aria-selected={aba === id}
              onClick={() => setAba(id)}
              className={cn(
                "-mb-px h-10 whitespace-nowrap border-b-2 text-sm font-medium transition-colors",
                aba === id ? "border-ink text-ink" : "border-transparent text-ink-muted hover:text-ink",
              )}
            >
              {rotulo} <span className="font-mono text-xs text-ink-muted">{n}</span>
            </button>
          ))}
        </div>
        {aba === "producao" ? (
          s.producao.length === 0 ? (
            <Vazio>Nada em produção.</Vazio>
          ) : (
            <ul className="divide-y divide-line rounded-lg border border-line bg-surface-raised">
              {s.producao.map((p) => (
                <li key={p.id}>
                  <details className="group">
                    <summary className="grid cursor-pointer list-none grid-cols-[88px_minmax(0,1fr)] items-center gap-3 px-3 py-2.5 text-sm transition-colors hover:bg-surface-sunken sm:grid-cols-[96px_minmax(0,1fr)_auto] [&::-webkit-details-marker]:hidden">
                      <span className="font-mono text-[13px] text-ink-muted">{p.data_prevista ? diaCurto(p.data_prevista) : "sem data"}</span>
                      <span className="min-w-0">{tituloCurto(p.titulo)}</span>
                      <span className="col-start-2 sm:col-start-auto">
                        <Etiqueta tom={atrasado(p, acoes.hoje) ? "atencao" : p.status === "para_gravar" ? "marca" : undefined}>
                          {p.status === "para_gravar" ? "Dra. grava" : "Corte"}
                          {atrasado(p, acoes.hoje) && " · atrasado"}
                        </Etiqueta>
                      </span>
                    </summary>
                    <dl className="mx-3 mb-3 grid gap-2 rounded-md bg-surface-sunken p-4 text-sm leading-5 sm:ml-[120px]">
                      {([["Gancho", p.gancho], ["Fala", p.fala], ["Fecho", p.fecho], ["Trecho do Reels", p.origem], ["Palavra-chave", p.palavra_chave], ["Fonte", p.fonte]] as const)
                        .filter(([, v]) => v)
                        .map(([k, v]) => (
                          <div key={k} className="grid gap-0.5">
                            <dt className="text-xs text-ink-muted">{k}</dt>
                            <dd className="m-0">{v}</dd>
                          </div>
                        ))}
                    </dl>
                  </details>
                </li>
              ))}
            </ul>
          )
        ) : s.ultimos.length === 0 ? (
          <Vazio>Nenhum envio ainda.</Vazio>
        ) : (
          <ul className="divide-y divide-line rounded-lg border border-line bg-surface-raised">
            {s.ultimos.map((e) => (
              <li key={e.id} className="grid grid-cols-[88px_minmax(0,1fr)] items-center gap-3 px-3 py-2.5 text-sm sm:grid-cols-[96px_minmax(0,1fr)_auto]">
                <span className="font-mono text-[13px] text-ink-muted">{e.em ? diaCurto(e.em) : ""}</span>
                <span className="min-w-0">
                  {tituloCurto(e.titulo)}
                  {e.motivo && e.status !== "publicado" && <span className="block text-xs text-erro">{e.motivo}</span>}
                </span>
                <span className="col-start-2 sm:col-start-auto">
                  <Etiqueta tom={e.status === "publicado" ? "positivo" : e.status === "no_rascunho" ? "atencao" : "erro"}>
                    {NOME_STATUS[e.status ?? ""] ?? e.status}
                  </Etiqueta>
                </span>
              </li>
            ))}
          </ul>
        )}
      </section>
    </div>
  );
}
