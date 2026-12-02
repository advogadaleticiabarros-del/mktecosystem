"use client";

/* Vista Mês: o calendário de antes (Instagram, blog, e-mail e o planejado à mão), agora com as peças para aprovar
   que já têm data. Tocar num item com peça abre o painel; item planejado à mão abre a edição. */
import { useEffect, useState } from "react";
import { ChevronLeft, ChevronRight, Plus } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { cn } from "@/lib/utils";
import { CANAL_COR, montarDias, planejar, useAgendamentos, type Agendamento } from "./agendamento";
import { isoLocal, type Pauta, type Peca } from "./dados";

const DIAS_SEMANA = ["Dom", "Seg", "Ter", "Qua", "Qui", "Sex", "Sáb"];

type Props = {
  pecas: Peca[];
  pautas: Record<string, Pauta>;
  onAbrir: (p: Peca) => void;
  onEditar: (a: Agendamento) => void;
  versao: number;
};

export function VistaMes({ pecas, pautas, onAbrir, onEditar, versao }: Props) {
  const agora = new Date();
  const [ano, setAno] = useState(agora.getFullYear());
  const [mes, setMes] = useState(agora.getMonth() + 1);
  const [novoDia, setNovoDia] = useState<string | null>(null);
  const [novoTitulo, setNovoTitulo] = useState("");

  const prefixo = `${ano}-${String(mes).padStart(2, "0")}`;
  const diasNoMes = new Date(ano, mes, 0).getDate();
  const inicio = `${prefixo}-01`;
  const fim = `${prefixo}-${String(diasNoMes).padStart(2, "0")}`;
  const { itens, carregar } = useAgendamentos(inicio, fim);
  const porDia = montarDias(itens ?? [], pecas, pautas, inicio, fim);
  const hoje = isoLocal(agora);

  useEffect(() => {
    if (versao) carregar();
  }, [versao, carregar]);

  function navegar(delta: number) {
    const d = new Date(ano, mes - 1 + delta, 1);
    setAno(d.getFullYear());
    setMes(d.getMonth() + 1);
  }

  async function criar(dia: string) {
    if (!novoTitulo.trim()) return;
    await planejar(novoTitulo.trim(), dia);
    setNovoTitulo("");
    setNovoDia(null);
    await carregar();
  }

  const offset = new Date(ano, mes - 1, 1).getDay();
  const celulas: (string | null)[] = [
    ...Array.from({ length: offset }, () => null),
    ...Array.from({ length: diasNoMes }, (_, i) => `${prefixo}-${String(i + 1).padStart(2, "0")}`),
  ];
  const rotuloMes = new Intl.DateTimeFormat("pt-BR", { month: "long", year: "numeric" }).format(new Date(ano, mes - 1, 1));

  return (
    <div>
      <div className="mb-4 flex flex-wrap items-center justify-between gap-3">
        <div className="flex items-center gap-2">
          <Button variant="outline" size="icon-sm" onClick={() => navegar(-1)} aria-label="Mês anterior">
            <ChevronLeft />
          </Button>
          <span className="min-w-40 text-center font-display text-sm font-semibold capitalize">{rotuloMes}</span>
          <Button variant="outline" size="icon-sm" onClick={() => navegar(1)} aria-label="Próximo mês">
            <ChevronRight />
          </Button>
        </div>
        <div className="flex flex-wrap items-center gap-4 text-xs text-muted-foreground">
          <Legenda cor="bg-primary" texto="Instagram" />
          <Legenda cor="bg-sky-400" texto="Blog" />
          <Legenda cor="bg-emerald-400" texto="E-mail" />
          <Legenda cor="bg-amber-400" texto="Para aprovar" />
          <Legenda cor="border border-dashed border-muted-foreground" texto="Planejado" />
        </div>
      </div>

      <div className="overflow-x-auto">
        <div className="grid min-w-[700px] grid-cols-7 gap-px overflow-hidden rounded-xl border border-border bg-border">
          {DIAS_SEMANA.map((d) => (
            <div key={d} className="bg-card px-2 py-2 text-center text-xs font-semibold text-muted-foreground">
              {d}
            </div>
          ))}
          {celulas.map((dia, i) => (
            <div key={dia ?? `v${i}`} className={cn("group min-h-28 bg-background p-1.5", dia === hoje && "bg-accent/40")}>
              {dia && (
                <>
                  <div className="mb-1 flex items-center justify-between">
                    <span
                      className={cn(
                        "text-xs",
                        dia === hoje
                          ? "flex size-5 items-center justify-center rounded-full bg-primary font-semibold text-primary-foreground"
                          : "text-muted-foreground",
                      )}
                    >
                      {Number(dia.slice(8))}
                    </span>
                    <button
                      type="button"
                      onClick={() => {
                        setNovoDia(novoDia === dia ? null : dia);
                        setNovoTitulo("");
                      }}
                      className="rounded p-0.5 text-muted-foreground opacity-0 transition-opacity hover:bg-accent hover:text-foreground focus-visible:opacity-100 group-hover:opacity-100"
                      aria-label={`Planejar em ${dia}`}
                    >
                      <Plus className="size-3.5" />
                    </button>
                  </div>
                  {novoDia === dia && (
                    <Input
                      autoFocus
                      value={novoTitulo}
                      placeholder="Título..."
                      className="mb-1 h-7 text-xs"
                      onChange={(e) => setNovoTitulo(e.target.value)}
                      onKeyDown={(e) => {
                        if (e.key === "Enter") criar(dia);
                        if (e.key === "Escape") setNovoDia(null);
                      }}
                    />
                  )}
                  <div className="space-y-1">
                    {(porDia[dia] ?? []).map((x) => (
                      <button
                        key={x.chave}
                        type="button"
                        onClick={() => (x.peca ? onAbrir(x.peca) : x.agendamento && onEditar(x.agendamento))}
                        className={cn(
                          "block w-full rounded border-l-2 px-1.5 py-1 text-left text-[11px] leading-tight",
                          x.paraAprovar
                            ? "border-l-amber-400 bg-amber-50"
                            : !x.peca && x.agendamento?.status === "planejado"
                              ? "border border-l-2 border-dashed border-muted-foreground/50"
                              : CANAL_COR[x.canal] ?? "border-l-muted bg-muted/20",
                        )}
                      >
                        <span className="text-muted-foreground">{x.hora}</span> <span className="line-clamp-2">{x.titulo}</span>
                      </button>
                    ))}
                  </div>
                </>
              )}
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}

function Legenda({ cor, texto }: { cor: string; texto: string }) {
  return (
    <span className="flex items-center gap-1.5">
      <span className={cn("size-2 rounded-full", cor)} /> {texto}
    </span>
  );
}
