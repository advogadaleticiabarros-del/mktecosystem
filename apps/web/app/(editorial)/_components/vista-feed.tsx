"use client";

import { useState } from "react";
import { Check, Copy } from "lucide-react";
import { aprovarPeca } from "@/lib/pecas";
import { isoDe, nomeDoDia, tituloCurto, type Dia } from "../_lib/agrupar";
import { TIPO_LABEL, legendaDaPeca, type ContentPieceEditorial } from "../_lib/types";
import { EtiquetaStatus, PecaMidia } from "./peca-midia";

const DIAS_NO_FEED = 7;

function BotaoCopiar({ texto }: { texto: string }) {
  const [ok, setOk] = useState(false);
  return (
    <button
      type="button"
      className="editorial-button"
      data-variant="secondary"
      disabled={!texto}
      onClick={async () => {
        try {
          await navigator.clipboard.writeText(texto);
          setOk(true);
          setTimeout(() => setOk(false), 1800);
        } catch {
          /* sem área de transferência */
        }
      }}
    >
      {ok ? <Check size={16} /> : <Copy size={16} />} {ok ? "Copiada" : "Copiar legenda"}
    </button>
  );
}

function BotaoAprovar({ peca, aoAtualizar }: { peca: ContentPieceEditorial; aoAtualizar: (p: ContentPieceEditorial) => void }) {
  const [ocupado, setOcupado] = useState(false);
  const [erro, setErro] = useState(false);
  return (
    <button
      type="button"
      className="editorial-button"
      data-variant="primary"
      disabled={ocupado}
      onClick={async () => {
        setOcupado(true);
        setErro(false);
        try {
          aoAtualizar(await aprovarPeca<ContentPieceEditorial>(peca.id));
        } catch {
          setErro(true);
        } finally {
          setOcupado(false);
        }
      }}
    >
      <Check size={16} /> {erro ? "Tentar de novo" : ocupado ? "Aprovando" : "Aprovar"}
    </button>
  );
}

/** Opção C: as peças de hoje e dos próximos dias em sequência, do tamanho do Instagram. */
export function VistaFeed({
  dias,
  hoje,
  abrir,
  aoAtualizar,
}: {
  dias: Dia<ContentPieceEditorial>[];
  hoje: Date;
  abrir: (p: ContentPieceEditorial) => void;
  aoAtualizar: (p: ContentPieceEditorial) => void;
}) {
  const proximos = dias.filter((d) => d.data >= isoDe(hoje)).slice(0, DIAS_NO_FEED);
  if (proximos.length === 0) {
    return <p className="m-4 rounded-lg border border-dashed border-line-strong px-4 py-8 text-center text-sm text-ink-muted">Nada agendado para os próximos dias.</p>;
  }
  return (
    <div className="mx-auto grid w-full max-w-[520px] gap-6 px-4 pb-8 pt-4">
      {proximos.map((d) => {
        const pecas = d.pecas.filter((p) => p.peca.tipo !== "tiktok");
        const tiktok = d.pecas.length - pecas.length;
        return (
          <section key={d.data} className="grid gap-3">
            <div className="flex items-baseline justify-between gap-3 px-1">
              <h2 className="font-display text-[17px] font-semibold leading-6">{nomeDoDia(d.data, hoje)}</h2>
              <span className="text-xs text-ink-muted">
                {pecas.length} {pecas.length === 1 ? "peça" : "peças"}
                {tiktok > 0 && ` · ${tiktok} do TikTok`}
              </span>
            </div>
            {pecas.map(({ peca, pauta, hora }) => {
              const legenda = legendaDaPeca(peca);
              return (
                <article key={peca.id} className="grid overflow-hidden rounded-lg border border-line bg-surface-raised">
                  <div className="flex items-center justify-between gap-2 px-3 py-2.5">
                    <span className="min-w-0 truncate text-[13px] font-medium">
                      {TIPO_LABEL[peca.tipo] ?? peca.tipo}
                      {hora && <span className="font-mono text-ink-muted"> · {hora}</span>}
                    </span>
                    <EtiquetaStatus status={peca.status} />
                  </div>
                  <button type="button" onClick={() => abrir(peca)} aria-label={`Abrir ${tituloCurto(pauta.titulo)}`}>
                    <PecaMidia peca={peca} className="block aspect-[4/5] w-full" />
                  </button>
                  <p className="m-0 line-clamp-3 whitespace-pre-line px-3 pt-2.5 text-[13px] leading-[19px]">{legenda || tituloCurto(pauta.titulo)}</p>
                  <div className="editorial-action-row px-3 pb-3">
                    <BotaoCopiar texto={legenda} />
                    {["rascunho", "ajuste"].includes(peca.status) ? (
                      <BotaoAprovar peca={peca} aoAtualizar={aoAtualizar} />
                    ) : (
                      <button type="button" className="editorial-button" data-variant="secondary" onClick={() => abrir(peca)}>
                        Abrir
                      </button>
                    )}
                  </div>
                </article>
              );
            })}
          </section>
        );
      })}
    </div>
  );
}
