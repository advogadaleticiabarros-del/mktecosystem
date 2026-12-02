"use client";

// Peças de gráfico da tela Desempenho. Sem biblioteca: SVG e HTML com os tokens Satelis.
// Movimento: as linhas se desenham, as barras crescem e os números contam; tudo some com prefers-reduced-motion.

import { useEffect, useRef, useState } from "react";
import { ArrowDownRight, ArrowUpRight } from "lucide-react";
import { cn } from "@/lib/utils";
import { MES, dm, fmt, mediaMovel, variacao as calcVariacao } from "../_lib/formatar";
import type { Par, Ponto } from "../_lib/tipos";

export const COR = { cobre: "var(--cobre)", n1: "var(--neutro-1)", n2: "var(--neutro-2)", n3: "var(--neutro-3)", pos: "var(--positivo)", ate: "var(--atencao)", err: "var(--erro)" };

const reduzMovimento = () => typeof window !== "undefined" && window.matchMedia("(prefers-reduced-motion: reduce)").matches;

/** Largura atual do elemento (redesenha os SVGs quando a tela muda de tamanho). */
function useLargura<T extends HTMLElement>() {
  const ref = useRef<T>(null);
  const [largura, setLargura] = useState(0);
  useEffect(() => {
    if (!ref.current) return;
    const ro = new ResizeObserver(([e]) => setLargura(Math.round(e.contentRect.width)));
    ro.observe(ref.current);
    return () => ro.disconnect();
  }, []);
  return [ref, largura] as const;
}

/** true a partir da primeira vez que o elemento aparece na tela. */
export function useVisivel<T extends HTMLElement>(margem = "0px 0px -15% 0px") {
  const ref = useRef<T>(null);
  const [visivel, setVisivel] = useState(false);
  useEffect(() => {
    if (!ref.current || visivel) return;
    const io = new IntersectionObserver(([e]) => e.isIntersecting && setVisivel(true), { rootMargin: margem });
    io.observe(ref.current);
    return () => io.disconnect();
  }, [visivel, margem]);
  return [ref, visivel] as const;
}

/** Número que conta de 0 até o valor quando aparece. */
export function Numero({ valor, casas = 0, suf = "" }: { valor: number | null | undefined; casas?: number; suf?: string }) {
  const [ref, visivel] = useVisivel<HTMLSpanElement>("0px");
  const [mostrado, setMostrado] = useState<number | null>(null);
  useEffect(() => {
    if (!visivel || valor === null || valor === undefined) return;
    if (reduzMovimento() || valor === 0) return setMostrado(valor);
    const t0 = performance.now(), dur = 900 + Math.min(600, Math.log10(Math.abs(valor) + 1) * 150);
    let quadro = 0;
    const passo = (t: number) => {
      const p = Math.min(1, (t - t0) / dur);
      setMostrado(valor * (1 - Math.pow(1 - p, 3)));
      if (p < 1) quadro = requestAnimationFrame(passo);
    };
    quadro = requestAnimationFrame(passo);
    return () => cancelAnimationFrame(quadro);
  }, [visivel, valor]);
  return <span ref={ref}>{valor === null || valor === undefined ? "—" : `${fmt(mostrado ?? 0, casas)}${suf}`}</span>;
}

/** Variação escrita: "+130% vs. 30 dias antes", com seta e cor (verde é melhorar, vermelho é piorar). */
export function Variacao({ par, menorMelhor = false, texto = "vs. 30 dias antes", pct }: { par?: Par; menorMelhor?: boolean; texto?: string; pct?: number | null }) {
  const v = pct !== undefined ? pct : par ? calcVariacao(par[0], par[1]) : null;
  if (v === null) return null;
  const melhor = menorMelhor ? v < 0 : v > 0;
  const cls = v === 0 ? "igual" : melhor ? "sobe" : "desce";
  const Seta = v > 0 ? ArrowUpRight : ArrowDownRight;
  return (
    <span className={`var ${cls}`}>
      {v !== 0 && <Seta strokeWidth={2} aria-hidden />}
      {v > 0 ? "+" : v < 0 ? "−" : ""}{fmt(Math.abs(v))}% <small>{texto}</small>
    </span>
  );
}

/** Barras de cada dia + média de 7 dias em cobre; os dias antes dos últimos 30 ficam sobre fundo, para comparar. */
export function SerieDiaria({ serie, unidade, altura = 240, compacto = false }: { serie: Ponto[]; unidade: string; altura?: number; compacto?: boolean }) {
  const [ref, w] = useLargura<HTMLDivElement>();
  const [ponto, setPonto] = useState<number | null>(null);
  const h = altura, padL = compacto ? 0 : 36, padB = 22, padT = 8;
  const valores = serie.map((p) => p[1]);
  const mm = mediaMovel(valores);
  const max = Math.max(1, ...valores) * 1.08;
  const n = serie.length, bw = n ? (Math.max(w, 1) - padL) / n : 0;
  const y = (v: number) => padT + (h - padT - padB) * (1 - v / max);
  const x = (i: number) => padL + bw * i + bw / 2;
  const corte = Math.max(0, n - 30), gap = bw > 4 ? 1.5 : 0.5;
  const pts = mm.map((v, i) => `${x(i).toFixed(1)},${y(v).toFixed(1)}`);
  const mover = (cx: number, alvo: SVGRectElement) => {
    const r = alvo.ownerSVGElement!.getBoundingClientRect();
    setPonto(Math.max(0, Math.min(n - 1, Math.floor((cx - r.left - padL) / bw))));
  };
  return (
    <div ref={ref} className="grafico" style={{ height: h }}>
      {w > 0 && n > 0 && (
        <svg height={h} viewBox={`0 0 ${w} ${h}`} role="img" aria-label={`${unidade} por dia nos últimos ${n} dias`} className="anima" key={`${serie[0]?.[0]}-${n}-${valores[n - 1]}`}>
          <rect className="antes" x={padL} y={padT} width={bw * corte} height={h - padT - padB} />
          {compacto ? <line className="grade" x1={0} x2={w} y1={h - padB} y2={h - padB} /> : [0, 0.5, 1].map((f) => {
            const v = (max / 1.08) * f;
            return (
              <g key={f}>
                <line className="grade" x1={padL} x2={w} y1={y(v)} y2={y(v)} />
                <text className="eixo" x={padL - 8} y={y(v) + 4} textAnchor="end">{fmt(Math.round(v))}</text>
              </g>
            );
          })}
          {serie.map(([d], i) => (d.slice(8, 10) === "01" || i === 0) && (
            <text key={d} className="eixo" x={x(i)} y={h - 6} textAnchor={i === 0 ? "start" : "middle"}>{i === 0 ? dm(d) : MES[+d.slice(5, 7) - 1]}</text>
          ))}
          {valores.map((v, i) => (
            <rect key={i} className={cn("dia", i >= corte && "recente")} x={padL + bw * i + gap / 2} y={y(v)} width={Math.max(bw - gap, 1)}
              height={Math.max(h - padB - y(v), 0)} rx={1} style={{ animationDelay: `${i * 6}ms` }} />
          ))}
          <path className="area" d={`M${x(0)},${h - padB} L${pts.join(" L")} L${x(n - 1)},${h - padB} Z`} />
          <path className="media" pathLength={1} d={`M${pts.join(" L")}`} />
          {ponto !== null && (
            <>
              <line className="cruz" x1={x(ponto)} x2={x(ponto)} y1={padT} y2={h - padB} />
              <circle className="marcador" r={4} cx={x(ponto)} cy={y(mm[ponto])} />
            </>
          )}
          <rect x={padL} y={0} width={Math.max(w - padL, 0)} height={h} fill="transparent"
            onPointerMove={(e) => mover(e.clientX, e.currentTarget)} onPointerDown={(e) => mover(e.clientX, e.currentTarget)} onPointerLeave={() => setPonto(null)} />
        </svg>
      )}
      {ponto !== null && (
        <div className="dica" style={{ left: Math.min(Math.max(x(ponto), 70), w - 70), top: y(Math.max(valores[ponto], mm[ponto])) }}>
          {dm(serie[ponto][0])}
          <b>{fmt(valores[ponto], Number.isInteger(valores[ponto]) ? 0 : 1)} {unidade}</b>
          média de 7 dias: {fmt(Math.round(mm[ponto]))}
        </div>
      )}
    </div>
  );
}

/** Posição média no Google (média de 7 dias), com o eixo invertido: o 1º lugar fica no alto. */
export function LinhaPosicao({ serie }: { serie: Ponto[] }) {
  const [ref, w] = useLargura<HTMLDivElement>();
  const h = 180, padL = 36, padB = 22, padT = 14;
  const vals = mediaMovel(serie.map((p) => p[1]));
  if (!serie.length) return <p className="nota">Sem dados de posição ainda.</p>;
  const lo = Math.floor(Math.min(...vals)) - 1, hi = Math.ceil(Math.max(...vals)) + 1;
  const x = (i: number) => padL + ((Math.max(w, 1) - padL) * i) / Math.max(1, serie.length - 1);
  const y = (v: number) => padT + ((h - padT - padB) * (v - lo)) / Math.max(1, hi - lo);
  const u = vals.length - 1;
  return (
    <div ref={ref} className="grafico" style={{ height: h }}>
      {w > 0 && (
        <svg height={h} viewBox={`0 0 ${w} ${h}`} className="anima" role="img" aria-label="Posição média no Google por dia">
          {[lo, Math.round((lo + hi) / 2), hi].map((v) => (
            <g key={v}>
              <line className="grade" x1={padL} x2={w} y1={y(v)} y2={y(v)} />
              <text className="eixo" x={padL - 8} y={y(v) + 4} textAnchor="end">{Math.max(1, v)}º</text>
            </g>
          ))}
          {serie.map(([d], i) => d.slice(8, 10) === "01" && <text key={d} className="eixo" x={x(i)} y={h - 6} textAnchor="middle">{MES[+d.slice(5, 7) - 1]}</text>)}
          <path className="media" pathLength={1} d={`M${vals.map((v, i) => `${x(i).toFixed(1)},${y(v).toFixed(1)}`).join(" L")}`} />
          <circle className="marcador" r={4} cx={x(u)} cy={y(vals[u])} />
          <text className="eixo forte" x={x(u) - 8} y={y(vals[u]) - 10} textAnchor="end">{fmt(vals[u], 1)}º</text>
        </svg>
      )}
    </div>
  );
}

export type Coluna = { rotulo?: string; dica: string; partes: [number, string][]; classe?: string };

/** Colunas verticais com partes empilhadas; dica ao passar o mouse ou focar. `teto` corta o que passa da escala. */
export function Colunas({ itens, altura = 160, cada = 1, valores = false, marca = null, teto = null }: {
  itens: Coluna[]; altura?: number; cada?: number; valores?: boolean; marca?: number | null; teto?: number | null;
}) {
  const [ativo, setAtivo] = useState<number | null>(null);
  const somas = itens.map((i) => i.partes.reduce((s, p) => s + p[0], 0));
  const max = teto ?? Math.max(1, ...somas);
  const recorde = Math.max(...somas);
  return (
    <div className="colunas" style={{ "--h": `${altura}px` } as React.CSSProperties} onPointerLeave={() => setAtivo(null)}>
      <div className="cols">
        {itens.map((it, k) => {
          const tot = somas[k], estoura = tot > max;
          return (
            <div key={k} className={cn("col", it.classe, estoura && "estoura")} tabIndex={0} aria-label={it.dica}
              onPointerEnter={() => setAtivo(k)} onFocus={() => setAtivo(k)} onBlur={() => setAtivo(null)}>
              {((valores && tot > 0) || (estoura && tot === recorde)) && <span className="vt">{fmt(tot)}</span>}
              <span className="pv" style={{ height: `${Math.min(100, (tot / max) * 100)}%`, animationDelay: `${k * 25}ms` }}>
                {it.partes.filter((p) => p[0]).map((p, j) => <i key={j} style={{ flex: p[0], background: p[1] }} />)}
              </span>
            </div>
          );
        })}
        {marca !== null && marca >= 0 && (
          <span className="hoje" style={{ left: `${((marca + 0.5) / itens.length) * 100}%` }}><em>hoje</em></span>
        )}
      </div>
      <div className="rots" aria-hidden>{itens.map((it, k) => <span key={k}>{k % cada === 0 ? it.rotulo ?? "" : ""}</span>)}</div>
      {ativo !== null && (
        <div className="dica" style={{ left: `${Math.min(Math.max(((ativo + 0.5) / itens.length) * 100, 18), 82)}%`, top: 0 }}>
          {itens[ativo].dica.split("\n").map((l, i) => (i === 0 ? <span key={i}>{l}</span> : <span key={i} className="dl">{l}</span>))}
        </div>
      )}
    </div>
  );
}

export const Legenda = ({ itens }: { itens: [string, string][] }) => (
  <div className="legenda-g">{itens.map(([n, c]) => <span key={n}><i style={{ background: c }} />{n}</span>)}</div>
);

/** Lista ordenada com barra fina; a primeira em cobre. */
export function Ranking({ itens, unidade = "" }: { itens: [string, number][]; unidade?: string }) {
  if (!itens.length) return <p className="nota">Sem dados ainda.</p>;
  const max = Math.max(1, ...itens.map((i) => i[1]));
  return (
    <ol className="ranking">
      {itens.map(([nome, v], k) => (
        <li key={`${nome}-${k}`}>
          <span className="r1"><span title={nome}>{nome}</span><span>{fmt(v)}{unidade}</span></span>
          <span className="trilho"><i className={cn("anima-barra", k === 0 && "lider")} style={{ width: `${(v / max) * 100}%`, animationDelay: `${200 + k * 70}ms` }} /></span>
        </li>
      ))}
    </ol>
  );
}

/** Uma barra dividida em partes (participação de cada uma) e a lista com número e %. */
export function Divisao({ partes }: { partes: [string, number, string][] }) {
  const tot = partes.reduce((s, p) => s + p[1], 0) || 1;
  const pct = (v: number) => Math.round((v / tot) * 100);
  return (
    <>
      <span className="pilha">
        {partes.filter((p) => p[1] > 0).map((p, k) => (
          <i key={p[0]} className="anima-barra" title={`${p[0]}: ${fmt(p[1])} (${pct(p[1])}%)`} style={{ width: `${(p[1] / tot) * 100}%`, background: p[2], animationDelay: `${200 + k * 80}ms` }} />
        ))}
      </span>
      <ul className="fontes">
        {partes.map((p) => <li key={p[0]}><i style={{ background: p[2] }} /><span>{p[0]}</span><span>{fmt(p[1])} · {pct(p[1])}%</span></li>)}
      </ul>
    </>
  );
}

export function Painel({ titulo, nota, children, className }: { titulo: string; nota?: React.ReactNode; children: React.ReactNode; className?: string }) {
  return (
    <section className={cn("cartao painel", className)}>
      <div className="painel-cab"><h4>{titulo}</h4>{nota && <span className="muted">{nota}</span>}</div>
      {children}
    </section>
  );
}

export type ItemFaixa = { rotulo: string; valor: number | null | undefined; par?: Par; casas?: number; suf?: string; detalhe?: string; menorMelhor?: boolean; texto?: string };

/** Faixa de números de um canal. */
export function Faixa({ itens }: { itens: ItemFaixa[] }) {
  return (
    <div className="cartao faixa">
      {itens.map((k) => (
        <div key={k.rotulo} className="fk">
          <span className="rot">{k.rotulo}</span>
          <b><Numero valor={k.valor} casas={k.casas} suf={k.suf} /></b>
          {k.par && <Variacao par={k.par} menorMelhor={k.menorMelhor} texto={k.texto} />}
          {k.detalhe && <span className="det">{k.detalhe}</span>}
        </div>
      ))}
    </div>
  );
}
