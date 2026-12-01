"use client";

import { useMemo, useState } from "react";
import { Search } from "lucide-react";
import { Input } from "@/components/ui/input";
import { cn } from "@/lib/utils";
import { type Acoes, type Pauta, Jornalista, Meta, NovaPauta, Relevancia, Selo, Urgencia, areaDe, ordenar, origemDe, quando } from "./comum";

const POR_VEZ = 25;

function Barras({ itens }: { itens: [string, number][] }) {
  const max = Math.max(1, ...itens.map(([, v]) => v));
  return (
    <ul className="m-0 grid list-none gap-2.5 p-0">
      {itens.map(([rotulo, v], i) => (
        <li key={rotulo} className="grid grid-cols-[minmax(0,9rem)_minmax(0,1fr)_3rem] items-center gap-3 text-[13px]">
          <span className="truncate" title={rotulo}>{rotulo}</span>
          <span className="block h-2 overflow-hidden rounded-full bg-surface-sunken">
            <span className={cn("block h-full rounded-full", i === 0 ? "bg-cobre" : "bg-line-strong")} style={{ width: `${(v / max) * 100}%` }} />
          </span>
          <span className="text-right font-mono tabular-nums">{v.toLocaleString("pt-BR")}</span>
        </li>
      ))}
    </ul>
  );
}

const ETAPAS = [
  { chave: "sugerida", rotulo: "Novas" },
  { chave: "aprovada", rotulo: "Aprovadas" },
  { chave: "em_producao", rotulo: "Em produção" },
  { chave: "guardada", rotulo: "Guardadas" },
] as const;

/** Opção C (principal): números, de onde vêm as pautas, destaques do dia e a lista com filtros. */
export function VistaPainel({
  pautas,
  acoes,
  apurando,
  onApurar,
  recarregar,
}: {
  pautas: Pauta[];
  acoes: Acoes;
  apurando: boolean;
  onApurar: (foco?: string) => void;
  recarregar: () => void;
}) {
  const [etapa, setEtapa] = useState<string>("sugerida");
  const [area, setArea] = useState<string | null>(null);
  const [soUrgentes, setSoUrgentes] = useState(false);
  const [procura, setProcura] = useState("");
  const [mostrar, setMostrar] = useState(POR_VEZ);

  const dados = useMemo(() => {
    const novas = pautas.filter((p) => p.status === "sugerida");
    const semana = Date.now() - 7 * 86_400_000;
    const conta = (lista: Pauta[], f: (p: Pauta) => string) => {
      const m = new Map<string, number>();
      lista.forEach((p) => m.set(f(p), (m.get(f(p)) ?? 0) + 1));
      return [...m.entries()].sort((a, b) => b[1] - a[1]);
    };
    const contagem: Record<string, number> = {};
    pautas.forEach((p) => (contagem[p.status] = (contagem[p.status] ?? 0) + 1));
    return {
      novas,
      contagem,
      urgentes: novas.filter((p) => p.urgencia === "alta").length,
      semana: novas.filter((p) => new Date(p.criado_em).getTime() >= semana).length,
      porArea: conta(novas, areaDe),
      porOrigem: conta(novas, origemDe),
      destaques: ordenar(novas.filter((p) => p.apuracao?.gancho)).slice(0, 3),
    };
  }, [pautas]);

  const lista = useMemo(() => {
    const termo = procura.trim().toLowerCase();
    return ordenar(
      pautas.filter(
        (p) =>
          p.status === etapa &&
          (!area || areaDe(p) === area) &&
          (!soUrgentes || p.urgencia === "alta") &&
          (!termo || p.titulo.toLowerCase().includes(termo) || (p.apuracao?.gancho ?? "").toLowerCase().includes(termo)),
      ),
    );
  }, [pautas, etapa, area, soUrgentes, procura]);

  const areasDaEtapa = useMemo(() => {
    const m = new Map<string, number>();
    pautas.filter((p) => p.status === etapa).forEach((p) => m.set(areaDe(p), (m.get(areaDe(p)) ?? 0) + 1));
    return [...m.entries()].sort((a, b) => b[1] - a[1]).slice(0, 6);
  }, [pautas, etapa]);

  const chip = (ativo: boolean) =>
    cn(
      "inline-flex h-8 items-center gap-1.5 rounded-full border px-3 text-[13px] font-medium transition-colors",
      ativo ? "border-cobre bg-cobre-suave text-cobre-texto" : "border-line-strong text-ink hover:bg-surface-sunken",
    );

  return (
    <div className="grid gap-6">
      <div className="grid grid-cols-2 overflow-hidden rounded-lg border border-line bg-surface-raised shadow-[var(--shadow-sm)] md:grid-cols-4">
        {(
          [
            [dados.novas.length, "pautas novas para decidir"],
            [dados.urgentes, "marcadas como urgentes"],
            [dados.semana, "chegaram nos últimos 7 dias"],
            [dados.contagem.em_producao ?? 0, "em produção"],
          ] as const
        ).map(([v, r]) => (
          <div key={r} className="-ml-px -mt-px grid gap-0.5 border-l border-t border-line px-4 py-4 sm:px-6">
            <b className="font-display text-[28px] font-semibold leading-8 tracking-[-0.01em] tabular-nums">{v.toLocaleString("pt-BR")}</b>
            <span className="text-xs leading-4 text-ink-muted">{r}</span>
          </div>
        ))}
      </div>

      <div className="grid items-start gap-6 xl:grid-cols-[minmax(0,1fr)_minmax(0,1fr)_minmax(0,1.25fr)]">
        <section className="grid content-start gap-4 rounded-lg border border-line bg-surface-raised p-4 shadow-[var(--shadow-sm)] sm:px-6 sm:py-5">
          <h2 className="font-display text-[17px] font-semibold leading-6">Novas por área</h2>
          <Barras itens={dados.porArea.slice(0, 6)} />
        </section>
        <section className="grid content-start gap-4 rounded-lg border border-line bg-surface-raised p-4 shadow-[var(--shadow-sm)] sm:px-6 sm:py-5">
          <h2 className="font-display text-[17px] font-semibold leading-6">De onde vieram</h2>
          <Barras itens={dados.porOrigem} />
        </section>
        <Jornalista pautas={pautas} onApurar={onApurar} apurando={apurando} compacto />
      </div>

      {dados.destaques.length > 0 && (
        <section className="grid gap-3">
          <div className="flex items-baseline justify-between gap-2">
            <h2 className="font-display text-[17px] font-semibold leading-6">Destaques para decidir</h2>
            <span className="text-[13px] text-ink-muted">as 3 mais relevantes com apuração</span>
          </div>
          <div className="grid gap-4 lg:grid-cols-3">
            {dados.destaques.map((p) => (
              <button
                key={p.id}
                type="button"
                onClick={() => acoes.abrir(p)}
                className="grid content-start gap-2.5 rounded-lg border border-line bg-surface-raised p-5 text-left shadow-[var(--shadow-sm)] transition-colors hover:border-line-strong"
              >
                <Meta p={p} />
                <b className="line-clamp-2 font-display text-[15px] font-semibold leading-[21px]">{p.titulo}</b>
                <span className="line-clamp-3 text-[13px] leading-[19px] text-ink-muted">{p.apuracao?.gancho}</span>
                <span className="flex flex-wrap items-center gap-2 text-xs text-ink-muted">
                  <Selo p={p} />
                  {p.apuracao?.fontes?.length ? `${p.apuracao.fontes.length} fontes` : null}
                </span>
              </button>
            ))}
          </div>
        </section>
      )}

      <section className="grid gap-4 rounded-lg border border-line bg-surface-raised p-4 shadow-[var(--shadow-sm)] sm:px-6 sm:py-5">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div role="tablist" aria-label="Etapa" className="flex gap-6 overflow-x-auto border-b border-line">
            {ETAPAS.map((e) => (
              <button
                key={e.chave}
                type="button"
                role="tab"
                aria-selected={etapa === e.chave}
                onClick={() => {
                  setEtapa(e.chave);
                  setArea(null);
                  setMostrar(POR_VEZ);
                }}
                className={cn("-mb-px inline-flex h-10 items-center gap-2 whitespace-nowrap border-b-2 text-sm font-medium transition-colors", etapa === e.chave ? "border-ink text-ink" : "border-transparent text-ink-muted hover:text-ink")}
              >
                {e.rotulo} <span className="font-mono text-xs text-ink-muted">{(dados.contagem[e.chave] ?? 0).toLocaleString("pt-BR")}</span>
              </button>
            ))}
          </div>
          <NovaPauta onCriada={recarregar} />
        </div>

        <div className="flex flex-wrap items-center gap-2">
          <div className="relative w-full sm:w-64">
            <Search className="pointer-events-none absolute left-3 top-1/2 size-4 -translate-y-1/2 text-ink-muted" strokeWidth={1.5} />
            <Input aria-label="Procurar pauta" placeholder="Procurar" value={procura} onChange={(e) => setProcura(e.target.value)} className="pl-9" />
          </div>
          <button type="button" aria-pressed={!area} className={chip(!area)} onClick={() => setArea(null)}>Todas as áreas</button>
          {areasDaEtapa.map(([a, n]) => (
            <button key={a} type="button" aria-pressed={area === a} className={chip(area === a)} onClick={() => setArea(area === a ? null : a)}>
              {a} <span className="font-mono text-xs opacity-70">{n}</span>
            </button>
          ))}
          {etapa === "sugerida" && (
            <button type="button" aria-pressed={soUrgentes} className={chip(soUrgentes)} onClick={() => setSoUrgentes((v) => !v)}>Só urgentes</button>
          )}
        </div>

        {lista.length === 0 ? (
          <p className="m-0 rounded-lg border border-dashed border-line-strong px-6 py-8 text-center text-sm text-ink-muted">
            {etapa === "sugerida" ? "Nenhuma pauta nova com esse filtro. Peça uma ao Jornalista ou faça a ronda." : "Nenhuma pauta nesta etapa com esse filtro."}
          </p>
        ) : (
          <div className="-mx-4 overflow-x-auto px-4 sm:-mx-6 sm:px-6">
            <table className="w-full min-w-[760px] border-collapse text-sm">
              <thead>
                <tr className="text-left text-xs text-ink-muted">
                  <th className="border-b border-line pb-2.5 pr-3 font-medium">Pauta</th>
                  <th className="border-b border-line px-3 pb-2.5 font-medium">Área</th>
                  <th className="border-b border-line px-3 pb-2.5 font-medium">Urgência</th>
                  <th className="border-b border-line px-3 pb-2.5 font-medium">Verificação</th>
                  <th className="border-b border-line px-3 pb-2.5 font-medium">Relevância</th>
                  <th className="border-b border-line pb-2.5 pl-3 text-right font-medium">Chegou</th>
                </tr>
              </thead>
              <tbody>
                {lista.slice(0, mostrar).map((p) => (
                  <tr key={p.id} onClick={() => acoes.abrir(p)} className="cursor-pointer transition-colors hover:bg-surface-sunken/60">
                    <td className="border-b border-line py-3 pr-3 align-top">
                      <button type="button" className="line-clamp-2 max-w-[560px] text-left font-medium" onClick={(e) => { e.stopPropagation(); acoes.abrir(p); }}>
                        {p.titulo}
                      </button>
                    </td>
                    <td className="border-b border-line px-3 py-3 align-top">{areaDe(p)}</td>
                    <td className="border-b border-line px-3 py-3 align-top"><Urgencia u={p.urgencia} /></td>
                    <td className="border-b border-line px-3 py-3 align-top"><Selo p={p} /></td>
                    <td className="border-b border-line px-3 py-3 align-top"><Relevancia valor={p.relevancia} /></td>
                    <td className="border-b border-line py-3 pl-3 text-right align-top font-mono text-[13px] text-ink-muted">{quando(p.criado_em)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
        {lista.length > mostrar && (
          <div className="flex flex-wrap items-center gap-3 text-[13px] text-ink-muted">
            <span>Mostrando {mostrar} de {lista.length.toLocaleString("pt-BR")}</span>
            <button type="button" onClick={() => setMostrar((m) => m + POR_VEZ)} className="font-medium text-ink underline decoration-line-strong underline-offset-4 hover:decoration-ink">
              Ver mais {Math.min(POR_VEZ, lista.length - mostrar)}
            </button>
          </div>
        )}
      </section>
    </div>
  );
}
