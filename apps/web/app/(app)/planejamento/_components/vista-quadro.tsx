"use client";

import { useState } from "react";
import { type Acoes, type Pauta, Jornalista, Meta, NovaPauta, Relevancia, Selo, ordenar } from "./comum";

const COLUNAS = [
  { chave: "sugerida", rotulo: "Novas", ajuda: "Mais relevantes primeiro" },
  { chave: "aprovada", rotulo: "Aprovadas", ajuda: "Esperando a revisão do conteúdo" },
  { chave: "em_producao", rotulo: "Em produção", ajuda: "Com conteúdo sendo feito" },
  { chave: "guardada", rotulo: "Guardadas", ajuda: "Para depois" },
] as const;
const POR_COLUNA = 8;

/** Opção B (secundária): as pautas em colunas por etapa; o detalhe abre na gaveta. */
export function VistaQuadro({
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
  const [mostrar, setMostrar] = useState<Record<string, number>>({});
  return (
    <div className="grid gap-6">
      <Jornalista pautas={pautas} onApurar={onApurar} apurando={apurando} />
      <div className="flex justify-end">
        <NovaPauta onCriada={recarregar} />
      </div>
      <div className="grid auto-cols-[minmax(260px,1fr)] grid-flow-col items-start gap-4 overflow-x-auto pb-2">
        {COLUNAS.map((c) => {
          const lista = c.chave === "em_producao"
            ? [...pautas.filter((p) => p.status === c.chave)].sort((a, b) => (b.data_editorial ?? b.criado_em).localeCompare(a.data_editorial ?? a.criado_em))
            : ordenar(pautas.filter((p) => p.status === c.chave));
          const limite = mostrar[c.chave] ?? POR_COLUNA;
          return (
            <section key={c.chave} className="grid content-start gap-2 rounded-lg bg-surface-sunken p-3" aria-label={c.rotulo}>
              <h2 className="flex items-center justify-between px-1 pt-1 text-[13px] font-medium leading-4 text-ink-muted">
                {c.rotulo}
                <span className="font-mono text-xs">{lista.length.toLocaleString("pt-BR")}</span>
              </h2>
              <p className="-mt-0.5 mb-1 px-1 text-xs leading-4 text-ink-muted">{c.ajuda}</p>
              {lista.slice(0, limite).map((p) => (
                <button
                  key={p.id}
                  type="button"
                  onClick={() => acoes.abrir(p)}
                  className="grid gap-2 rounded-md border border-line bg-surface-raised p-3 text-left transition-colors hover:border-line-strong"
                >
                  <Meta p={p} />
                  <span className="line-clamp-3 text-sm font-medium leading-[19px]">{p.titulo}</span>
                  <span className="flex flex-wrap items-center gap-2">
                    <Selo p={p} />
                    <Relevancia valor={p.relevancia} />
                  </span>
                </button>
              ))}
              {lista.length === 0 && <p className="m-0 px-1 py-2 text-[13px] text-ink-muted">Nenhuma pauta aqui.</p>}
              {lista.length > limite && (
                <button
                  type="button"
                  onClick={() => setMostrar((m) => ({ ...m, [c.chave]: limite + POR_COLUNA }))}
                  className="justify-self-start px-1 py-1 text-[13px] text-ink-muted underline decoration-line-strong underline-offset-4 hover:text-ink"
                >
                  Ver mais {Math.min(POR_COLUNA, lista.length - limite)} de {(lista.length - limite).toLocaleString("pt-BR")}
                </button>
              )}
            </section>
          );
        })}
      </div>
    </div>
  );
}
