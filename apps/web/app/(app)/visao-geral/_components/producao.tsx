"use client";

import { useState } from "react";
import { cn } from "@/lib/utils";
import { useApareceu } from "./movimento";
import { type Resumo, dataDe, ddmm, numero } from "./tipos";

/** Tom de cobre misturado ao fundo do cartão: uma família de cor só, legível no claro e no escuro. */
export const cobre = (p: number) => `color-mix(in oklab, var(--cobre) ${p}%, var(--surface-raised))`;

/** Barras por semana: pautas em neutro, conteúdos em cobre. Crescem da base uma vez; ao passar o mouse mostram os valores. */
export function GraficoSemanas({ dados }: { dados: Resumo["producao_semanal"] }) {
  const { ref, ativo, reduzir } = useApareceu<HTMLDivElement>();
  const [foco, setFoco] = useState<number | null>(null);
  if (dados.length === 0) return <p className="m-0 text-sm text-ink-muted">Ainda sem produção registrada.</p>;

  const W = 720, H = 230, ml = 34, mb = 28, mt = 20;
  const maior = Math.max(1, ...dados.map((d) => Math.max(d.pautas, d.conteudos)));
  const passo = maior > 200 ? 50 : maior > 80 ? 20 : maior > 20 ? 10 : 5;
  const teto = Math.ceil(maior / passo) * passo;
  const y = (v: number) => mt + (H - mt - mb) * (1 - v / teto);
  const larg = (W - ml) / dados.length;
  const bw = Math.min(18, larg / 4);
  const linhas = Array.from({ length: teto / passo + 1 }, (_, i) => i * passo);
  // atrasos que encolhem (onda, não fila): ~260 ms no total
  const atraso = (i: number) => (dados.length > 1 ? Math.round(260 * Math.sqrt(i / (dados.length - 1))) : 0);
  const crescer = (i: number): React.CSSProperties => ({
    transformBox: "fill-box",
    transformOrigin: "bottom",
    transform: ativo ? "scaleY(1)" : "scaleY(0)",
    transition: reduzir ? "none" : `transform 600ms var(--ease-out) ${atraso(i)}ms, opacity 150ms ease`,
  });

  return (
    <div ref={ref} className="overflow-x-auto">
      <svg viewBox={`0 0 ${W} ${H}`} className="block h-auto w-full min-w-[520px]" role="img" aria-label="Pautas e conteúdos por semana" onMouseLeave={() => setFoco(null)}>
        {linhas.map((t) => (
          <g key={t}>
            <line x1={ml} x2={W} y1={y(t)} y2={y(t)} stroke="var(--line)" strokeWidth={1} strokeDasharray={t === 0 ? undefined : "2 4"} />
            <text x={ml - 8} y={y(t) + 4} textAnchor="end" fill="var(--ink-muted)" className="font-mono text-[11px]">{t}</text>
          </g>
        ))}
        {dados.map((d, i) => {
          const cx = ml + larg * i + larg / 2;
          const rotulo = ddmm(dataDe(d.semana));
          const apagado = foco !== null && foco !== i;
          return (
            <g key={d.semana} onMouseEnter={() => setFoco(i)}>
              <rect x={cx - larg / 2} y={mt - 14} width={larg} height={H - mt - mb + 14} rx={6}
                fill={foco === i ? "var(--surface-sunken)" : "transparent"} style={{ transition: "fill 150ms ease" }} />
              <rect x={cx - bw - 1.5} y={y(d.pautas)} width={bw} height={y(0) - y(d.pautas)} rx={3}
                fill="var(--line-strong)" opacity={apagado ? 0.35 : 0.55} style={crescer(i)} />
              <rect x={cx + 1.5} y={y(d.conteudos)} width={bw} height={y(0) - y(d.conteudos)} rx={3}
                fill="var(--cobre)" opacity={apagado ? 0.45 : 1} style={crescer(i)} />
              {foco === i && (
                <text x={cx} y={Math.min(y(d.pautas), y(d.conteudos)) - 6} textAnchor="middle" className="font-mono text-[11px]" fill="var(--ink)">
                  {d.pautas} · <tspan fill="var(--cobre-texto)">{d.conteudos}</tspan>
                </text>
              )}
              <text x={cx} y={H - 8} textAnchor="middle" fill={foco === i ? "var(--ink)" : "var(--ink-muted)"} className="font-mono text-[11px]">{rotulo}</text>
              <title>{`Semana de ${rotulo}: ${d.pautas} pautas, ${d.conteudos} conteúdos`}</title>
            </g>
          );
        })}
      </svg>
    </div>
  );
}

const ETAPAS: { chave: string; rotulo: string; tom: number }[] = [
  { chave: "para_gravar", rotulo: "Para gravar", tom: 22 },
  { chave: "para_editar", rotulo: "Para editar", tom: 34 },
  { chave: "rascunho", rotulo: "Rascunho", tom: 48 },
  { chave: "ajuste", rotulo: "Em ajuste", tom: 62 },
  { chave: "aprovado", rotulo: "Aprovado", tom: 78 },
  { chave: "publicado", rotulo: "Publicado", tom: 100 },
];

/** Rosca com o total no meio; cada etapa num tom de cobre. Desenha-se uma vez ao aparecer. */
export function Etapas({ porStatus }: { porStatus: Record<string, number> }) {
  const { ref, ativo, reduzir } = useApareceu<HTMLDivElement>();
  const [foco, setFoco] = useState<string | null>(null);
  const conhecidas = new Set(ETAPAS.map((e) => e.chave));
  const outras = Object.entries(porStatus).filter(([k]) => !conhecidas.has(k)).reduce((s, [, v]) => s + v, 0);
  const itens = [
    ...ETAPAS.map((e) => ({ ...e, cor: cobre(e.tom), v: porStatus[e.chave] ?? 0 })),
    ...(outras ? [{ chave: "outras", rotulo: "Outras", tom: 0, cor: "var(--line)", v: outras }] : []),
  ].filter((e) => e.v > 0);
  const total = itens.reduce((s, e) => s + e.v, 0);
  if (total === 0) return <p className="m-0 text-sm text-ink-muted">Nenhum conteúdo ainda.</p>;

  const R = 52, C = 2 * Math.PI * R, folga = itens.length > 1 ? 2 : 0;
  let acumulado = 0;
  const destaque = itens.find((e) => e.chave === foco);

  return (
    <div ref={ref} className="grid items-center gap-6 sm:grid-cols-[150px_minmax(0,1fr)]">
      <div className="relative mx-auto size-[150px]">
        <svg viewBox="0 0 140 140" className="size-full -rotate-90" role="img" aria-label="Conteúdos por etapa">
          <circle cx={70} cy={70} r={R} fill="none" stroke="var(--surface-sunken)" strokeWidth={16} />
          {itens.map((e, i) => {
            const tam = (e.v / total) * C;
            const inicio = acumulado;
            acumulado += tam;
            const visivel = Math.max(0, tam - folga);
            return (
              <circle key={e.chave} cx={70} cy={70} r={R} fill="none" stroke={e.cor} strokeWidth={foco === e.chave ? 19 : 16}
                strokeDasharray={`${ativo ? visivel : 0} ${C}`} strokeDashoffset={-inicio}
                onMouseEnter={() => setFoco(e.chave)} onMouseLeave={() => setFoco(null)}
                style={{ transition: reduzir ? "none" : `stroke-dasharray 700ms var(--ease-out) ${i * 60}ms, stroke-width 150ms ease` }}>
                <title>{`${e.rotulo}: ${e.v}`}</title>
              </circle>
            );
          })}
        </svg>
        <div className="pointer-events-none absolute inset-0 grid place-content-center text-center">
          <b className="font-display text-[26px] font-semibold leading-8 tabular-nums">{numero(destaque?.v ?? total)}</b>
          <span className="text-xs text-ink-muted">{destaque ? destaque.rotulo.toLowerCase() : "conteúdos"}</span>
        </div>
      </div>
      <ul className="m-0 grid list-none gap-1 p-0">
        {itens.map((e) => (
          <li key={e.chave} onMouseEnter={() => setFoco(e.chave)} onMouseLeave={() => setFoco(null)}
            className={cn("grid grid-cols-[12px_minmax(0,1fr)_auto_44px] items-center gap-2.5 rounded-md px-2 py-1.5 text-[13px] transition-colors duration-150",
              foco === e.chave && "bg-surface-sunken")}>
            <i className="size-2.5 rounded-full" style={{ background: e.cor }} />
            <span>{e.rotulo}</span>
            <b className="font-medium tabular-nums">{numero(e.v)}</b>
            <span className="text-right font-mono text-xs tabular-nums text-ink-muted">{Math.round((e.v / total) * 100)}%</span>
          </li>
        ))}
      </ul>
    </div>
  );
}

/** Linha pequena com área, para mostrar a tendência de uma série real (desenha-se uma vez). */
export function Minigrafico({ valores, rotulo }: { valores: number[]; rotulo: string }) {
  const { ref, ativo, reduzir } = useApareceu<SVGSVGElement>();
  if (valores.length < 2) return null;
  const W = 120, H = 32, maior = Math.max(1, ...valores), menor = Math.min(...valores);
  const pts = valores.map((v, i) => [(i / (valores.length - 1)) * W, H - 3 - ((v - menor) / Math.max(1, maior - menor)) * (H - 8)]);
  const linha = pts.map(([x, yy], i) => `${i ? "L" : "M"}${x.toFixed(1)},${yy.toFixed(1)}`).join(" ");
  return (
    <svg ref={ref} viewBox={`0 0 ${W} ${H}`} className="h-8 w-full" preserveAspectRatio="none" role="img" aria-label={rotulo}>
      <path d={`${linha} L${W},${H} L0,${H} Z`} fill="var(--cobre-suave)" style={{ opacity: ativo ? 1 : 0, transition: reduzir ? "none" : "opacity 500ms ease 300ms" }} />
      <path d={linha} fill="none" stroke="var(--cobre)" strokeWidth={1.5} strokeLinecap="round" strokeLinejoin="round" vectorEffect="non-scaling-stroke"
        pathLength={1} strokeDasharray="1" strokeDashoffset={ativo ? 0 : 1}
        style={{ transition: reduzir ? "none" : "stroke-dashoffset 800ms var(--ease-out)" }} />
    </svg>
  );
}
