"use client";

/* Vista Aprovar: a fila em sequência. Lista à esquerda, a peça aberta à direita; "Aprovar e ir para a próxima".
   Teclas: J próxima, K anterior, A aprovar. Vindo do Planejamento (?pautaId=), mostra só a pauta escolhida. */
import { useEffect, useMemo, useRef, useState } from "react";
import { X } from "lucide-react";
import { aprovarPeca } from "@/lib/pecas";
import { Button } from "@/components/ui/button";
import { cn } from "@/lib/utils";
import { DetalhePeca } from "./detalhe";
import { Miniatura } from "./semana";
import { TIPOS, antigo, chaveData, quando, titulo, type Pauta, type Peca } from "./dados";

type Fila = "rascunho" | "ajuste" | "antigo";
const FILAS: [Fila, string][] = [
  ["rascunho", "Para aprovar"],
  ["ajuste", "Alteração pedida"],
  ["antigo", "Rascunhos antigos sem arte"],
];
const VAZIO: Record<Fila, string> = {
  rascunho: "Nada esperando aprovação.",
  ajuste: "Nenhuma alteração pendente.",
  antigo: "Nenhum rascunho antigo.",
};

function filaDa(p: Peca): Fila | null {
  if (p.status === "ajuste") return "ajuste";
  if (p.status !== "rascunho") return null;
  return antigo(p) ? "antigo" : "rascunho";
}

type Props = {
  pecas: Peca[];
  pautas: Record<string, Pauta>;
  onAtualizar: (p: Peca) => void;
  pautaId: string | null;
  onLimparPauta: () => void;
  onDataMudou: () => void;
};

export function VistaAprovar({ pecas, pautas, onAtualizar, pautaId, onLimparPauta, onDataMudou }: Props) {
  const [fila, setFila] = useState<Fila>("rascunho");
  const [aberta, setAberta] = useState<string | null>(null);
  const [aprovando, setAprovando] = useState(false);
  const detalheRef = useRef<HTMLDivElement>(null);

  const daPauta = useMemo(() => pecas.filter((p) => !pautaId || p.pauta_id === pautaId), [pecas, pautaId]);
  const lista = useMemo(
    () => daPauta.filter((p) => filaDa(p) === fila).sort((a, b) => chaveData(a).localeCompare(chaveData(b))),
    [daPauta, fila],
  );
  const contar = (f: Fila) => daPauta.filter((p) => filaDa(p) === f).length;
  const atual = lista.find((p) => p.id === aberta) ?? lista[0] ?? null;
  const indice = atual ? lista.indexOf(atual) : -1;

  // Ao aprovar, a peça sai da fila: abre a que estava depois dela (ou a anterior, se era a última).
  function seguir(aprovada: Peca) {
    const i = lista.findIndex((p) => p.id === aprovada.id);
    const proxima = lista[i + 1] ?? lista[i - 1] ?? null;
    setAberta(proxima?.id ?? null);
  }

  function ir(delta: number) {
    const p = lista[indice + delta];
    if (!p) return;
    setAberta(p.id);
    detalheRef.current?.scrollIntoView({ block: "start", behavior: "smooth" });
  }

  const teclas = useRef({ ir, atual, aprovando });
  teclas.current = { ir, atual, aprovando };
  useEffect(() => {
    async function tecla(e: KeyboardEvent) {
      const alvo = e.target as HTMLElement;
      if (alvo.closest("input, textarea, select, [contenteditable]") || e.metaKey || e.ctrlKey || e.altKey) return;
      const { ir: mover, atual: peca, aprovando: ocupado } = teclas.current;
      if (e.key === "j" || e.key === "J") mover(1);
      if (e.key === "k" || e.key === "K") mover(-1);
      if ((e.key === "a" || e.key === "A") && peca && peca.status === "rascunho" && !ocupado) {
        setAprovando(true);
        try {
          const p = await aprovarPeca<Peca>(peca.id);
          seguirRef.current(p);
          onAtualizarRef.current(p);
        } finally {
          setAprovando(false);
        }
      }
    }
    window.addEventListener("keydown", tecla);
    return () => window.removeEventListener("keydown", tecla);
  }, []);
  const seguirRef = useRef(seguir);
  seguirRef.current = seguir;
  const onAtualizarRef = useRef(onAtualizar);
  onAtualizarRef.current = onAtualizar;

  return (
    <div className="space-y-4">
      {pautaId && (
        <div className="flex flex-wrap items-center gap-2 rounded-lg border border-primary/40 bg-primary/5 px-3 py-2 text-sm">
          <span>
            Só a pauta: <strong>{pautas[pautaId]?.titulo ?? "escolhida no Planejamento"}</strong>
          </span>
          <Button variant="ghost" size="xs" onClick={onLimparPauta}>
            <X /> Ver todas
          </Button>
        </div>
      )}

      <div className="flex flex-wrap gap-2">
        {FILAS.map(([f, rotulo]) => (
          <Button
            key={f}
            size="sm"
            variant={fila === f ? "default" : "outline"}
            onClick={() => {
              setFila(f);
              setAberta(null);
            }}
          >
            {rotulo} ({contar(f)})
          </Button>
        ))}
        <span className="ml-auto hidden self-center text-xs text-muted-foreground lg:block">J próxima · K anterior · A aprovar</span>
      </div>

      {lista.length === 0 ? (
        <p className="rounded-xl border border-border bg-card p-8 text-center text-sm text-muted-foreground">{VAZIO[fila]}</p>
      ) : (
        <div className="grid gap-5 lg:grid-cols-[280px_1fr]">
          <ol className="flex gap-2 overflow-x-auto pb-1 lg:max-h-[75vh] lg:flex-col lg:overflow-y-auto lg:overflow-x-visible lg:pb-0 lg:pr-1">
            {lista.map((p, i) => (
              <li key={p.id} className="shrink-0 lg:shrink">
                <button
                  type="button"
                  onClick={() => setAberta(p.id)}
                  aria-current={p.id === atual?.id ? "true" : undefined}
                  className={cn(
                    "flex w-56 items-center gap-3 rounded-lg border p-2 text-left text-xs transition-colors lg:w-full",
                    p.id === atual?.id ? "border-primary bg-primary/5" : "border-border hover:bg-muted",
                  )}
                >
                  <Miniatura peca={p} className="h-16 w-12" />
                  <span className="min-w-0">
                    <span className="block text-muted-foreground">
                      {i + 1}. {TIPOS[p.tipo] ?? p.tipo} · {quando(p)}
                    </span>
                    <span className="line-clamp-2 font-medium">{titulo(p, pautas)}</span>
                  </span>
                </button>
              </li>
            ))}
          </ol>

          {atual && (
            <div ref={detalheRef} className="max-w-2xl scroll-mt-4 rounded-xl border border-border bg-card p-5">
              <p className="mb-3 text-xs text-muted-foreground tabular-nums">
                {indice + 1} de {lista.length}
              </p>
              <DetalhePeca
                peca={atual}
                pautas={pautas}
                onAtualizar={onAtualizar}
                onAprovada={seguir}
                onDataMudou={onDataMudou}
                rotuloAprovar={lista.length > 1 ? "Aprovar e ir para a próxima" : "Aprovar"}
              />
            </div>
          )}
        </div>
      )}
    </div>
  );
}
