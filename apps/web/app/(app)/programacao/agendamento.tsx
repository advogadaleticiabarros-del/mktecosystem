"use client";

/* Itens do calendário (/calendario): o que foi aprovado entra sozinho (com content_piece_id) e o que ela planeja à
   mão entra sem peça. Semana e Mês leem por aqui; o modal edita o item planejado à mão. */
import { useCallback, useEffect, useState } from "react";
import { Trash2, X } from "lucide-react";
import { apiFetch } from "@/lib/api";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { esperando, programacao, titulo, type Pauta, type Peca } from "./dados";

export type Agendamento = {
  id: string;
  content_piece_id: string | null;
  titulo: string;
  canal: string;
  formato: string;
  data_agendada: string;
  horario: string;
  status: string;
};

export const CANAL_COR: Record<string, string> = {
  instagram: "border-l-primary bg-primary/10",
  blog: "border-l-sky-400 bg-sky-400/10",
  email: "border-l-emerald-400 bg-emerald-400/10",
};

/** Itens dos meses que cobrem [inicio, fim] (datas ISO). */
export function useAgendamentos(inicio: string, fim: string) {
  const [itens, setItens] = useState<Agendamento[] | null>(null);
  const meses = Array.from(new Set([inicio.slice(0, 7), fim.slice(0, 7)]));
  const chave = meses.join(",");

  const carregar = useCallback(async () => {
    const respostas = await Promise.all(chave.split(",").map((m) => apiFetch(`/calendario?mes=${m}`)));
    const listas = await Promise.all(respostas.map((r) => (r.ok ? r.json() : [])));
    setItens(listas.flat());
  }, [chave]);

  useEffect(() => {
    carregar();
  }, [carregar]);

  const doPeriodo = (itens ?? []).filter((i) => i.data_agendada >= inicio && i.data_agendada <= fim);
  return { itens: itens === null ? null : doPeriodo, carregar };
}

/** O que aparece num dia: item do calendário (com ou sem peça) ou peça ainda para aprovar com data combinada. */
export type ItemDia = {
  chave: string;
  hora: string;
  canal: string;
  formato: string;
  titulo: string;
  peca: Peca | null;
  agendamento: Agendamento | null;
  paraAprovar: boolean;
};

const CANAL_DO_TIPO: Record<string, string> = { artigo: "blog", jornal: "email" };

export function montarDias(itens: Agendamento[], pecas: Peca[], pautas: Record<string, Pauta>, inicio: string, fim: string) {
  const porId = new Map(pecas.map((p) => [p.id, p]));
  const dias: Record<string, ItemDia[]> = {};
  for (const a of itens) {
    const peca = a.content_piece_id ? porId.get(a.content_piece_id) ?? null : null;
    (dias[a.data_agendada] ??= []).push({
      chave: a.id, hora: a.horario, canal: a.canal, formato: a.formato, titulo: a.titulo, peca, agendamento: a,
      paraAprovar: false,
    });
  }
  const noCalendario = new Set(itens.map((a) => a.content_piece_id));
  for (const p of pecas) {
    const { data, hora } = programacao(p);
    if (!esperando(p) || !data || data < inicio || data > fim || noCalendario.has(p.id)) continue;
    (dias[data] ??= []).push({
      chave: p.id, hora: hora ?? "", canal: CANAL_DO_TIPO[p.tipo] ?? "instagram", formato: p.tipo,
      titulo: titulo(p, pautas), peca: p, agendamento: null, paraAprovar: true,
    });
  }
  for (const lista of Object.values(dias)) lista.sort((a, b) => a.hora.localeCompare(b.hora));
  return dias;
}

export async function planejar(titulo: string, dia: string) {
  await apiFetch("/calendario", { method: "POST", body: JSON.stringify({ titulo, data_agendada: dia }) });
}

export function EditarAgendamento({ item, onFechar, onSalvo }: { item: Agendamento; onFechar: () => void; onSalvo: () => void }) {
  const [editando, setEditando] = useState(item);
  const [erro, setErro] = useState<string | null>(null);

  async function enviar(init: RequestInit) {
    const r = await apiFetch(`/calendario/${item.id}`, init);
    if (!r.ok) {
      setErro("Não foi possível salvar. Tente de novo.");
      return;
    }
    onSalvo();
    onFechar();
  }

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/60 p-4" onClick={onFechar}>
      <div className="w-full max-w-md rounded-2xl border border-border bg-card p-6" onClick={(e) => e.stopPropagation()}>
        <div className="mb-4 flex items-center justify-between">
          <h2 className="font-display text-lg font-semibold">Item planejado</h2>
          <Button variant="ghost" size="icon-sm" onClick={onFechar} aria-label="Fechar">
            <X />
          </Button>
        </div>
        <div className="space-y-3">
          <label className="block text-xs text-muted-foreground">
            Título
            <Input className="mt-1" value={editando.titulo} onChange={(e) => setEditando({ ...editando, titulo: e.target.value })} />
          </label>
          <div className="grid grid-cols-2 gap-3">
            <label className="block text-xs text-muted-foreground">
              Data
              <Input
                className="mt-1"
                type="date"
                value={editando.data_agendada}
                onChange={(e) => setEditando({ ...editando, data_agendada: e.target.value })}
              />
            </label>
            <label className="block text-xs text-muted-foreground">
              Horário
              <Input className="mt-1" type="time" value={editando.horario} onChange={(e) => setEditando({ ...editando, horario: e.target.value })} />
            </label>
          </div>
          <div className="grid grid-cols-3 gap-3">
            {(
              [
                ["canal", "Canal", ["instagram", "blog", "email"]],
                ["formato", "Formato", ["carrossel", "post", "story", "reels", "artigo", "newsletter"]],
                ["status", "Situação", ["planejado", "pronto", "publicado"]],
              ] as const
            ).map(([campo, rotulo, opcoes]) => (
              <label key={campo} className="block text-xs text-muted-foreground">
                {rotulo}
                <select
                  value={editando[campo]}
                  onChange={(e) => setEditando({ ...editando, [campo]: e.target.value })}
                  className="mt-1 h-9 w-full rounded-md border border-border bg-background px-2 text-sm capitalize text-foreground"
                >
                  {opcoes.map((o) => (
                    <option key={o} value={o}>
                      {o}
                    </option>
                  ))}
                </select>
              </label>
            ))}
          </div>
        </div>
        {erro && <p className="mt-3 text-sm text-destructive">{erro}</p>}
        <div className="mt-5 flex items-center justify-between">
          <Button variant="destructive" size="sm" onClick={() => enviar({ method: "DELETE" })}>
            <Trash2 /> Remover
          </Button>
          <Button
            onClick={() =>
              enviar({
                method: "PATCH",
                body: JSON.stringify({
                  titulo: editando.titulo,
                  canal: editando.canal,
                  formato: editando.formato,
                  data_agendada: editando.data_agendada,
                  horario: editando.horario,
                  status: editando.status,
                }),
              })
            }
          >
            Salvar
          </Button>
        </div>
      </div>
    </div>
  );
}
