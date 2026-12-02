"use client";

/* Vista Acervo: todas as peças com arte (o antigo Estúdio de criativos), com busca pelo texto e filtros por situação
   e formato. Tocar abre o painel ao lado. */
import { useMemo, useState } from "react";
import { ImageIcon, Search } from "lucide-react";
import { Input } from "@/components/ui/input";
import { Miniatura } from "./semana";
import { TIPOS, chaveData, midia, programacao, quando, reserva, rotuloStatus, titulo, type Pauta, type Peca } from "./dados";

export const FILTROS_SITUACAO: [string, string][] = [
  ["todos", "Todas as situações"],
  ["rascunho", "Para aprovar"],
  ["ajuste", "Alteração pedida"],
  ["agenda", "Na agenda"],
  ["reserva", "Guardadas sem data"],
  ["publicado", "Publicadas"],
  ["rejeitado", "Reprovadas"],
];

function passa(p: Peca, situacao: string): boolean {
  if (situacao === "todos") return p.status !== "rejeitado"; // reprovadas só no filtro delas
  if (situacao === "agenda") return p.status === "aprovado" && !reserva(p);
  if (situacao === "reserva") return p.status === "aprovado" && !!reserva(p);
  return p.status === situacao;
}

// O que espera decisão vem primeiro; depois a agenda por data; depois o publicado (mais novo antes).
function ordem(p: Peca): string {
  if (p.status === "ajuste") return `0 ${chaveData(p)}`;
  if (p.status === "rascunho") return `1 ${chaveData(p)}`;
  if (p.status === "publicado") return `3 ${String(9e15 - Date.parse(programacao(p).data ?? p.criado_em)).padStart(16, "0")}`;
  if (reserva(p)) return `4 ${p.criado_em}`;
  return `2 ${chaveData(p)}`;
}

type Props = {
  pecas: Peca[];
  pautas: Record<string, Pauta>;
  onAbrir: (p: Peca) => void;
  situacaoInicial: string;
};

export function VistaAcervo({ pecas, pautas, onAbrir, situacaoInicial }: Props) {
  const [busca, setBusca] = useState("");
  const [situacao, setSituacao] = useState(situacaoInicial);
  const [formato, setFormato] = useState("todos");

  const visiveis = useMemo(() => {
    const termo = busca.trim().toLowerCase();
    return pecas
      .filter((p) => midia(p).tipo !== "nenhuma")
      .filter((p) => passa(p, situacao) && (formato === "todos" || p.tipo === formato))
      .filter((p) => !termo || `${titulo(p, pautas)} ${p.corpo.legenda ?? ""}`.toLowerCase().includes(termo))
      .sort((a, b) => ordem(a).localeCompare(ordem(b)));
  }, [pecas, pautas, busca, situacao, formato]);

  const formatos = Array.from(new Set(pecas.map((p) => p.tipo))).filter((t) => t in TIPOS);
  const seletor = "h-10 rounded-md border border-border bg-background px-3 text-sm";

  return (
    <div className="space-y-4">
      <div className="flex flex-wrap gap-2">
        <label className="relative min-w-56 flex-1">
          <Search className="pointer-events-none absolute left-3 top-1/2 size-4 -translate-y-1/2 text-muted-foreground" />
          <Input value={busca} onChange={(e) => setBusca(e.target.value)} placeholder="Buscar pelo tema ou pela legenda" className="pl-9" aria-label="Buscar" />
        </label>
        <select value={situacao} onChange={(e) => setSituacao(e.target.value)} className={seletor} aria-label="Situação">
          {FILTROS_SITUACAO.map(([v, r]) => (
            <option key={v} value={v}>
              {r}
            </option>
          ))}
        </select>
        <select value={formato} onChange={(e) => setFormato(e.target.value)} className={seletor} aria-label="Formato">
          <option value="todos">Todos os formatos</option>
          {formatos.map((t) => (
            <option key={t} value={t}>
              {TIPOS[t]}
            </option>
          ))}
        </select>
      </div>

      <p className="text-xs text-muted-foreground tabular-nums">{visiveis.length} peças</p>

      {visiveis.length === 0 ? (
        <div className="flex flex-col items-center gap-3 rounded-xl border border-border bg-card p-12 text-center">
          <ImageIcon className="size-8 text-primary" />
          <p className="font-sans text-lg font-medium">Nenhuma peça com esse filtro</p>
          <p className="max-w-md text-sm text-muted-foreground">Mude a busca ou os filtros. Toda peça com arte aparece aqui.</p>
        </div>
      ) : (
        <div className="grid grid-cols-2 gap-4 sm:grid-cols-3 lg:grid-cols-4 xl:grid-cols-5">
          {visiveis.map((p) => (
            <button key={p.id} type="button" onClick={() => onAbrir(p)} className="overflow-hidden rounded-xl border border-border bg-card text-left transition-colors hover:border-primary/50">
              <Miniatura peca={p} className="aspect-[4/5] w-full rounded-none" />
              <span className="block p-3">
                <span className="block text-xs text-muted-foreground">
                  {TIPOS[p.tipo] ?? p.tipo} · {rotuloStatus(p)}
                </span>
                <span className="line-clamp-2 text-sm font-medium">{titulo(p, pautas)}</span>
                <span className="block text-xs text-muted-foreground">{quando(p)}</span>
              </span>
            </button>
          ))}
        </div>
      )}
    </div>
  );
}
