"use client";

import { useEffect, useRef } from "react";
import { cn } from "@/lib/utils";
import { diaDaSemanaCurto, isoDe, nomeDoDia, tituloCurto, type Dia } from "../_lib/agrupar";
import { TIPO_LABEL, type ContentPieceEditorial } from "../_lib/types";
import { EtiquetaStatus, PecaMidia } from "./peca-midia";

/** Opção B: faixa de dias no topo e as artes do dia escolhido em grade. */
export function VistaDias({
  dias,
  dia,
  setDia,
  hoje,
  abrir,
}: {
  dias: Dia<ContentPieceEditorial>[];
  dia: string;
  setDia: (d: string) => void;
  hoje: Date;
  abrir: (p: ContentPieceEditorial) => void;
}) {
  const faixa = useRef<HTMLDivElement>(null);
  const atual = dias.find((d) => d.data === dia);
  const pecas = atual?.pecas ?? [];
  const hojeIso = isoDe(hoje);

  // Deixa o dia escolhido visível na faixa
  useEffect(() => {
    const el = faixa.current?.querySelector<HTMLElement>('[aria-pressed="true"]');
    if (el && faixa.current) faixa.current.scrollTo({ left: el.offsetLeft - faixa.current.clientWidth / 2 + el.clientWidth / 2 });
  }, [dia]);

  return (
    <>
      <div
        ref={faixa}
        className="editorial-faixa sticky z-10 flex gap-1.5 overflow-x-auto border-b border-line bg-surface px-4 pb-3 pt-1"
        role="tablist"
        aria-label="Dias"
      >
        {dias.map((d) => {
          const escolhido = d.data === dia;
          const paraAprovar = d.pecas.some((p) => ["rascunho", "ajuste"].includes(p.peca.status));
          return (
            <button
              key={d.data}
              type="button"
              role="tab"
              aria-pressed={escolhido}
              aria-selected={escolhido}
              onClick={() => setDia(d.data)}
              className={cn(
                "grid w-[52px] shrink-0 justify-items-center gap-0.5 rounded-lg border py-2 transition-colors",
                escolhido ? "border-[var(--action)] bg-[var(--action)] text-[var(--on-action)]" : "border-line bg-surface-raised text-ink",
              )}
            >
              <span className={cn("text-[11px] leading-[14px]", escolhido ? "opacity-80" : "text-ink-muted")}>
                {d.data === hojeIso ? "hoje" : diaDaSemanaCurto(d.data)}
              </span>
              <b className="font-display text-[17px] font-semibold leading-[22px] tabular-nums">{d.data.slice(8, 10)}</b>
              <i
                aria-hidden
                className={cn("size-[5px] rounded-full", escolhido ? "bg-[var(--brand-cobre)]" : paraAprovar ? "bg-atencao" : "bg-line-strong")}
              />
            </button>
          );
        })}
      </div>

      <div className="grid gap-4 px-4 pb-8 pt-4">
        <div className="flex items-baseline justify-between gap-3">
          <h2 className="font-display text-[17px] font-semibold leading-6">{nomeDoDia(dia, hoje)}</h2>
          <span className="flex gap-3 text-xs text-ink-muted">
            <span><b className="font-display text-sm text-ink">{pecas.length}</b> {pecas.length === 1 ? "peça" : "peças"}</span>
            <span><b className="font-display text-sm text-ink">{pecas.filter((p) => p.peca.status === "publicado").length}</b> postadas</span>
            <span><b className="font-display text-sm text-ink">{pecas.filter((p) => ["rascunho", "ajuste"].includes(p.peca.status)).length}</b> para aprovar</span>
          </span>
        </div>
        {pecas.length === 0 ? (
          <p className="m-0 rounded-lg border border-dashed border-line-strong px-4 py-8 text-center text-sm text-ink-muted">Nenhuma peça neste dia.</p>
        ) : (
          <div className="grid grid-cols-2 gap-3 sm:grid-cols-3 lg:grid-cols-4">
            {pecas.map(({ peca, pauta, hora }) => (
              <button key={peca.id} type="button" onClick={() => abrir(peca)} className="grid min-w-0 content-start gap-1.5 text-left">
                <PecaMidia peca={peca} className="aspect-[4/5] w-full rounded-lg border border-line" />
                <span className="text-[13px] font-medium leading-[18px]">
                  {TIPO_LABEL[peca.tipo] ?? peca.tipo}
                  {hora && <span className="font-mono text-ink-muted"> · {hora}</span>}
                </span>
                <span className="line-clamp-2 text-xs leading-4 text-ink-muted">{tituloCurto(pauta.titulo)}</span>
                <EtiquetaStatus status={peca.status} />
              </button>
            ))}
          </div>
        )}
      </div>
    </>
  );
}
