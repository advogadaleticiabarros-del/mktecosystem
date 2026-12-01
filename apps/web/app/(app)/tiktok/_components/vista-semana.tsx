"use client";

import { useState } from "react";
import { ChevronLeft, ChevronRight } from "lucide-react";
import { Button } from "@/components/ui/button";
import { cn } from "@/lib/utils";
import { ddmm, gradeDaSemana, ha, inicioSemana, isoDe, nomeDia, nomeSemana, rotuloSemana, somaDias } from "../_lib/datas";
import { type Acoes, type EmProducao, type Situacao, AcoesRascunho, Passos, falhou, tituloCurto } from "./comum";

/** Opção B: a semana em grade, só com os dias que têm vaga, e os rascunhos na coluna da direita. */
export function VistaSemana({ s, acoes }: { s: Situacao; acoes: Acoes }) {
  const [deslocamento, setDeslocamento] = useState(0);
  const [aberto, setAberto] = useState<EmProducao | null>(null);
  const inicio = somaDias(inicioSemana(acoes.hoje), deslocamento * 7);
  const vagas = gradeDaSemana(s.grade);
  const hojeIso = isoDe(acoes.hoje);
  const ultimaSemana = s.fila.length ? inicioSemana(new Date(s.fila[s.fila.length - 1].data + "T12:00")) : inicio;

  return (
    <div className="grid items-start gap-8 xl:grid-cols-[minmax(0,1fr)_340px]">
      <section className="grid min-w-0 gap-3" aria-label="Semana">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div className="flex items-center gap-3">
            <Button size="icon-sm" variant="outline" aria-label="Semana anterior" disabled={deslocamento <= 0} onClick={() => setDeslocamento((d) => d - 1)}>
              <ChevronLeft />
            </Button>
            <div className="min-w-[180px] text-center">
              <div className="font-display text-[17px] font-semibold leading-6">{nomeSemana(inicio, acoes.hoje)}</div>
              <div className="font-mono text-xs text-ink-muted">{rotuloSemana(inicio)}</div>
            </div>
            <Button
              size="icon-sm"
              variant="outline"
              aria-label="Próxima semana"
              disabled={inicio.getTime() >= ultimaSemana.getTime()}
              onClick={() => setDeslocamento((d) => d + 1)}
            >
              <ChevronRight />
            </Button>
          </div>
          <div className="flex flex-wrap gap-4 text-xs text-ink-muted">
            <span className="inline-flex items-center gap-1.5"><i className="size-2.5 rounded-[3px] border border-line-strong" />Na fila</span>
            <span className="inline-flex items-center gap-1.5"><i className="size-2.5 rounded-[3px] border border-dashed border-line-strong" />Gravar ou editar</span>
            <span className="inline-flex items-center gap-1.5"><i className="size-2.5 rounded-[3px] border border-erro bg-erro-soft" />Não enviado</span>
          </div>
        </div>

        <div className="overflow-x-auto">
          <div
            className="grid min-w-[600px] overflow-hidden rounded-lg border border-line bg-surface-raised"
            style={{ gridTemplateColumns: `repeat(${vagas.length || 5}, minmax(120px, 1fr))` }}
          >
            {vagas.map((v, i) => {
              const dia = somaDias(inicio, v.dia);
              const iso = isoDe(dia);
              const fila = s.fila.filter((f) => f.data === iso);
              const producao = s.producao.filter((p) => p.data_prevista === iso);
              const ehHoje = iso === hojeIso;
              return (
                <div key={v.dia} className={cn("grid min-h-60 grid-rows-[auto_1fr]", i > 0 && "border-l border-line")}>
                  <header className="grid gap-0.5 border-b border-line px-3 py-2.5">
                    <b className="text-[13px] font-medium leading-[18px]">
                      {nomeDia(dia)}
                      {ehHoje && " · hoje"}
                      {ehHoje && <span aria-hidden className="ml-1.5 inline-block size-1.5 rounded-full bg-[var(--brand-cobre)] align-[2px]" />}
                    </b>
                    <span className="font-mono text-xs text-ink-muted">{ddmm(dia)} · {v.horario}</span>
                  </header>
                  <div className="grid content-start gap-2 p-2.5">
                    {fila.map((f) => (
                      <button
                        key={`${f.id}-${f.horario}`}
                        type="button"
                        onClick={() => acoes.editarVaga(f)}
                        title="Mudar data ou tirar do TikTok"
                        className={cn(
                          "grid gap-1.5 rounded-md border p-2.5 text-left text-[13px] leading-[18px] transition-colors",
                          falhou(f) ? "border-erro bg-erro-soft" : "border-line bg-surface-raised hover:border-line-strong",
                        )}
                      >
                        <span className="font-mono text-xs text-ink-muted">{f.horario}{falhou(f) && " · não enviado"}</span>
                        {tituloCurto(f.titulo)}
                      </button>
                    ))}
                    {producao.map((p) => (
                      <button
                        key={p.id}
                        type="button"
                        onClick={() => setAberto(p)}
                        className="grid gap-1.5 rounded-md border border-dashed border-line-strong p-2.5 text-left text-[13px] leading-[18px] transition-colors hover:bg-surface-sunken"
                      >
                        <span className="font-mono text-xs text-ink-muted">{p.status === "para_gravar" ? "Dra. grava" : "Corte para editar"}</span>
                        {tituloCurto(p.titulo)}
                      </button>
                    ))}
                    {!fila.length && !producao.length && (
                      <span className="rounded-md border border-dashed border-line p-2.5 text-xs text-ink-muted">Horário livre</span>
                    )}
                  </div>
                </div>
              );
            })}
          </div>
        </div>
        <p className="m-0 text-[13px] text-ink-muted">
          Cada Reels aprovado entra sozinho na próxima vaga livre. Clique num vídeo da fila para mudar a data ou tirar do TikTok, ou
          num item tracejado para ver o roteiro.
        </p>

        {aberto && (
          <div className="grid gap-3 rounded-lg border border-line bg-surface-raised p-5 shadow-[var(--shadow-sm)]">
            <div className="flex items-start justify-between gap-3">
              <div className="grid gap-0.5">
                <span className="text-[13px] font-medium text-cobre-texto">{aberto.status === "para_gravar" ? "Para a Dra. gravar" : "Corte para editar"}</span>
                <h3 className="font-display text-[17px] font-semibold leading-6">{tituloCurto(aberto.titulo)}</h3>
              </div>
              <Button size="sm" variant="ghost" onClick={() => setAberto(null)}>Fechar</Button>
            </div>
            <dl className="grid gap-2 text-sm leading-5">
              {([["Gancho", aberto.gancho], ["Fala", aberto.fala], ["Fecho", aberto.fecho], ["Trecho do Reels", aberto.origem], ["Fonte", aberto.fonte]] as const)
                .filter(([, v]) => v)
                .map(([k, v]) => (
                  <div key={k} className="grid gap-0.5">
                    <dt className="text-xs text-ink-muted">{k}</dt>
                    <dd className="m-0">{v}</dd>
                  </div>
                ))}
            </dl>
          </div>
        )}
      </section>

      <aside className="grid gap-3" aria-labelledby="s-rascunhos">
        <div className="flex items-baseline justify-between gap-2">
          <h2 id="s-rascunhos" className="font-display text-[17px] font-semibold leading-6">Esperando você no app</h2>
          <span className="font-mono text-[13px] text-ink-muted">{s.no_rascunho.length}</span>
        </div>
        {s.no_rascunho.length === 0 ? (
          <div className="rounded-lg border border-dashed border-line-strong px-4 py-6 text-center text-sm text-ink-muted">Nada esperando</div>
        ) : (
          <ul className="divide-y divide-line rounded-lg border border-line bg-surface-raised shadow-[var(--shadow-sm)]">
            {s.no_rascunho.map((r) => (
              <li key={r.id} className="grid gap-1.5 px-4 py-3">
                <span className="text-sm font-medium">{tituloCurto(r.titulo)}</span>
                {r.em && <span className="text-xs text-ink-muted">nos rascunhos do TikTok {ha(r.em, acoes.hoje)}</span>}
                <AcoesRascunho e={r} acoes={acoes} compacto />
              </li>
            ))}
          </ul>
        )}
        <details className="rounded-lg border border-line bg-surface-raised px-4 py-3">
          <summary className="cursor-pointer text-sm font-medium">Como publicar pelo app</summary>
          <div className="mt-3"><Passos /></div>
        </details>
      </aside>
    </div>
  );
}
