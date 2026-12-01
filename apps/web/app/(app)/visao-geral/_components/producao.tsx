"use client";

import { type Resumo, dataDe, ddmm, numero } from "./tipos";

/** Barras por semana: pautas em neutro, conteúdos em cobre (a série que importa). Escala de 50 em 50. */
export function GraficoSemanas({ dados }: { dados: Resumo["producao_semanal"] }) {
  if (dados.length === 0) return <p className="m-0 text-sm text-ink-muted">Ainda sem produção registrada.</p>;
  const W = 720, H = 220, ml = 36, mb = 28, mt = 12;
  const maior = Math.max(1, ...dados.map((d) => Math.max(d.pautas, d.conteudos)));
  const passo = maior > 200 ? 50 : maior > 80 ? 20 : maior > 20 ? 10 : 5;
  const teto = Math.ceil(maior / passo) * passo;
  const y = (v: number) => mt + (H - mt - mb) * (1 - v / teto);
  const larg = (W - ml) / dados.length;
  const bw = Math.min(16, larg / 4);
  const linhas = Array.from({ length: teto / passo + 1 }, (_, i) => i * passo);
  const ultima = dados[dados.length - 1];
  const anterior = dados[dados.length - 2];
  const diferenca = anterior ? ultima.conteudos - anterior.conteudos : 0;

  return (
    <div className="grid gap-3">
      <div className="flex flex-wrap gap-4 text-xs text-ink-muted">
        <span className="inline-flex items-center gap-1.5"><i className="size-2.5 rounded-[2px] bg-line-strong" />Pautas pesquisadas</span>
        <span className="inline-flex items-center gap-1.5"><i className="size-2.5 rounded-[2px] bg-cobre" />Conteúdos produzidos</span>
      </div>
      <div className="overflow-x-auto">
        <svg viewBox={`0 0 ${W} ${H}`} className="block h-auto w-full min-w-[520px]" role="img" aria-label="Pautas e conteúdos por semana">
          {linhas.map((t) => (
            <g key={t}>
              <line x1={ml} x2={W} y1={y(t)} y2={y(t)} stroke="var(--line)" strokeWidth={1} />
              <text x={ml - 6} y={y(t) + 4} textAnchor="end" fill="var(--ink-muted)" className="font-mono text-[11px]">{t}</text>
            </g>
          ))}
          {dados.map((d, i) => {
            const cx = ml + larg * i + larg / 2;
            const rotulo = ddmm(dataDe(d.semana));
            return (
              <g key={d.semana}>
                <rect x={cx - bw - 1} y={y(d.pautas)} width={bw} height={y(0) - y(d.pautas)} rx={2} fill="var(--line-strong)">
                  <title>{`Semana de ${rotulo}: ${d.pautas} pautas`}</title>
                </rect>
                <rect x={cx + 1} y={y(d.conteudos)} width={bw} height={y(0) - y(d.conteudos)} rx={2} fill="var(--cobre)">
                  <title>{`Semana de ${rotulo}: ${d.conteudos} conteúdos`}</title>
                </rect>
                <text x={cx} y={H - 8} textAnchor="middle" fill="var(--ink-muted)" className="font-mono text-[11px]">{rotulo}</text>
              </g>
            );
          })}
        </svg>
      </div>
      {anterior && (
        <p className="m-0 text-[13px] text-ink-muted">
          {ultima.conteudos} conteúdos na semana de {ddmm(dataDe(ultima.semana))},{" "}
          {diferenca === 0 ? "o mesmo que na anterior" : `${Math.abs(diferenca)} ${diferenca < 0 ? "a menos" : "a mais"} que na anterior`}
        </p>
      )}
    </div>
  );
}

const ETAPAS: { chave: string; rotulo: string; cor: string }[] = [
  { chave: "para_gravar", rotulo: "Para gravar", cor: "var(--line)" },
  { chave: "para_editar", rotulo: "Para editar", cor: "var(--line-strong)" },
  { chave: "rascunho", rotulo: "Rascunho", cor: "var(--ink-muted)" },
  { chave: "ajuste", rotulo: "Em ajuste", cor: "var(--atencao)" },
  { chave: "aprovado", rotulo: "Aprovado", cor: "var(--positivo)" },
  { chave: "publicado", rotulo: "Publicado", cor: "var(--cobre)" },
];

/** Uma barra empilhada com cada etapa do conteúdo e a lista com os números. */
export function Etapas({ porStatus }: { porStatus: Record<string, number> }) {
  const conhecidas = new Set(ETAPAS.map((e) => e.chave));
  const outras = Object.entries(porStatus).filter(([k]) => !conhecidas.has(k)).reduce((s, [, v]) => s + v, 0);
  const itens = [
    ...ETAPAS.map((e) => ({ ...e, v: porStatus[e.chave] ?? 0 })),
    ...(outras ? [{ chave: "outras", rotulo: "Outras", cor: "var(--surface-sunken)", v: outras }] : []),
  ].filter((e) => e.v > 0);
  const total = itens.reduce((s, e) => s + e.v, 0);
  if (total === 0) return <p className="m-0 text-sm text-ink-muted">Nenhum conteúdo ainda.</p>;
  return (
    <div className="grid gap-4">
      <div className="flex h-3 overflow-hidden rounded-full bg-surface-sunken" role="img" aria-label="Conteúdos por etapa">
        {itens.map((e) => (
          <span key={e.chave} className="block h-full" style={{ width: `${(e.v / total) * 100}%`, background: e.cor }} title={`${e.rotulo}: ${e.v}`} />
        ))}
      </div>
      <ul className="m-0 grid list-none grid-cols-2 gap-x-4 gap-y-3 p-0 sm:grid-cols-3">
        {itens.map((e) => (
          <li key={e.chave} className="grid gap-0.5">
            <b className="font-display text-xl font-semibold leading-[26px] tabular-nums">{numero(e.v)}</b>
            <span className="inline-flex items-center gap-1.5 text-xs leading-4 text-ink-muted">
              <i className="size-2 rounded-full" style={{ background: e.cor }} />
              {e.rotulo}
            </span>
          </li>
        ))}
      </ul>
    </div>
  );
}
