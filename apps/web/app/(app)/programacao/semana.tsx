"use client";

/* Vista Semana (a de entrada): no topo o que espera você; embaixo os 7 dias, com o feed (12h e 19h, os vagos da
   grade semanal), o que sai fora do feed (blog, e-mail) e o "+ planejar". */
import { useEffect, useState } from "react";
import { ChevronLeft, ChevronRight, Film, Plus } from "lucide-react";
import { apiFetch } from "@/lib/api";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { cn } from "@/lib/utils";
import { CANAL_COR, montarDias, planejar, useAgendamentos, type Agendamento, type ItemDia } from "./agendamento";
import { SEMANA, TIPOS, br, capa, chaveData, deIso, esperando, isoLocal, midia, quando, segundaDa, somarDias, titulo, type Pauta, type Peca } from "./dados";

type Props = {
  pecas: Peca[];
  pautas: Record<string, Pauta>;
  onAbrir: (p: Peca) => void;
  onEditar: (a: Agendamento) => void;
  onAprovarEmSequencia: () => void;
  versao: number; // muda quando algo foi salvo fora daqui, para recarregar o calendário
};

export function VistaSemana({ pecas, pautas, onAbrir, onEditar, onAprovarEmSequencia, versao }: Props) {
  const hoje = isoLocal(new Date());
  const [inicio, setInicio] = useState(segundaDa(hoje));
  const fim = somarDias(inicio, 6);
  const { itens, carregar } = useAgendamentos(inicio, fim);
  const [previsto, setPrevisto] = useState<Record<string, Record<string, string>>>({});
  const [novoDia, setNovoDia] = useState<string | null>(null);
  const [novoTitulo, setNovoTitulo] = useState("");

  useEffect(() => {
    if (versao) carregar();
  }, [versao, carregar]);

  useEffect(() => {
    apiFetch(`/producao/editorial?inicio=${inicio}&dias=7`).then(async (r) => {
      if (!r.ok) return;
      const { dias } = (await r.json()) as { dias: { data: string; previsto: Record<string, string> }[] };
      setPrevisto(Object.fromEntries(dias.map((d) => [d.data, d.previsto])));
    });
  }, [inicio]);

  const fila = pecas.filter(esperando).sort((a, b) => chaveData(a).localeCompare(chaveData(b)));
  const dias = montarDias(itens ?? [], pecas, pautas, inicio, fim);

  async function criar(dia: string) {
    if (!novoTitulo.trim()) return;
    await planejar(novoTitulo.trim(), dia);
    setNovoTitulo("");
    setNovoDia(null);
    await carregar();
  }

  return (
    <div className="space-y-6">
      <section className="rounded-xl border border-border bg-card p-4">
        <div className="mb-3 flex flex-wrap items-center justify-between gap-2">
          <h2 className="font-sans text-base font-medium">
            Esperando você <span className="text-muted-foreground tabular-nums">({fila.length})</span>
          </h2>
          {fila.length > 0 && (
            <Button size="sm" onClick={onAprovarEmSequencia}>
              Aprovar em sequência
            </Button>
          )}
        </div>
        {fila.length === 0 ? (
          <p className="text-sm text-muted-foreground">Nada esperando aprovação. Tudo o que foi produzido já tem decisão.</p>
        ) : (
          <div className="flex gap-3 overflow-x-auto pb-1">
            {fila.map((p) => (
              <button key={p.id} type="button" onClick={() => onAbrir(p)} className="w-28 shrink-0 text-left">
                <Miniatura peca={p} className="h-36 w-28" />
                <p className="mt-1 text-xs font-medium">{TIPOS[p.tipo] ?? p.tipo}</p>
                <p className={cn("text-xs", p.status === "ajuste" ? "text-amber-700" : "text-muted-foreground")}>
                  {p.status === "ajuste" ? "Ajuste pedido" : quando(p)}
                </p>
              </button>
            ))}
          </div>
        )}
      </section>

      <section>
        <div className="mb-3 flex flex-wrap items-center gap-2">
          <Button variant="outline" size="icon-sm" onClick={() => setInicio(somarDias(inicio, -7))} aria-label="Semana anterior">
            <ChevronLeft />
          </Button>
          <span className="min-w-44 text-center font-sans text-sm font-medium">
            {br(inicio)} a {br(fim)}
          </span>
          <Button variant="outline" size="icon-sm" onClick={() => setInicio(somarDias(inicio, 7))} aria-label="Próxima semana">
            <ChevronRight />
          </Button>
          {inicio !== segundaDa(hoje) && (
            <Button variant="ghost" size="sm" onClick={() => setInicio(segundaDa(hoje))}>
              Esta semana
            </Button>
          )}
        </div>

        <div className="grid gap-2 sm:grid-cols-2 lg:grid-cols-4 xl:grid-cols-7">
          {Array.from({ length: 7 }, (_, i) => somarDias(inicio, i)).map((dia) => {
            const doDia = dias[dia] ?? [];
            const feed = doDia.filter((x) => x.canal === "instagram");
            const fora = doDia.filter((x) => x.canal !== "instagram");
            const vagos = dia >= hoje ? Object.entries(previsto[dia] ?? {}).filter(([h]) => !feed.some((x) => x.hora === h)) : [];
            return (
              <div key={dia} className={cn("group flex min-h-48 flex-col rounded-xl border border-border bg-card p-2", dia === hoje && "border-primary")}>
                <div className="mb-2 flex items-center justify-between px-1">
                  <span className={cn("text-sm font-semibold", dia < hoje && "text-muted-foreground")}>
                    {SEMANA[deIso(dia).getDay()]} {br(dia)}
                  </span>
                  <Button
                    variant="ghost"
                    size="icon-xs"
                    onClick={() => {
                      setNovoDia(novoDia === dia ? null : dia);
                      setNovoTitulo("");
                    }}
                    aria-label={`Planejar em ${br(dia)}`}
                  >
                    <Plus />
                  </Button>
                </div>
                {novoDia === dia && (
                  <Input
                    autoFocus
                    value={novoTitulo}
                    placeholder="O que planejar? Enter salva"
                    className="mb-2 h-8 text-xs"
                    onChange={(e) => setNovoTitulo(e.target.value)}
                    onKeyDown={(e) => {
                      if (e.key === "Enter") criar(dia);
                      if (e.key === "Escape") setNovoDia(null);
                    }}
                  />
                )}
                <div className="flex flex-1 flex-col gap-2">
                  {feed.map((x) => (
                    <CartaoDoFeed key={x.chave} item={x} pautas={pautas} onAbrir={onAbrir} onEditar={onEditar} />
                  ))}
                  {vagos.map(([h, o]) => (
                    <div key={h} className="rounded-lg border border-dashed border-border p-2 text-xs text-muted-foreground">
                      {h} · vago <span className="block">grade: {o}</span>
                    </div>
                  ))}
                  {fora.map((x) => (
                    <button
                      key={x.chave}
                      type="button"
                      onClick={() => (x.peca ? onAbrir(x.peca) : x.agendamento && onEditar(x.agendamento))}
                      className={cn("rounded border-l-2 px-2 py-1 text-left text-xs leading-tight", CANAL_COR[x.canal])}
                    >
                      <span className="text-muted-foreground">
                        {publicado(x) && <BolinhaPublicado />}
                        {x.canal === "email" ? "E-mail" : "Blog"} {x.hora}
                      </span>
                      <span className="line-clamp-2">{x.titulo}</span>
                    </button>
                  ))}
                  {doDia.length === 0 && vagos.length === 0 && <p className="px-1 text-xs text-muted-foreground">Nada neste dia.</p>}
                </div>
              </div>
            );
          })}
        </div>
      </section>
    </div>
  );
}

function CartaoDoFeed({ item, pautas, onAbrir, onEditar }: { item: ItemDia; pautas: Record<string, Pauta>; onAbrir: (p: Peca) => void; onEditar: (a: Agendamento) => void }) {
  const { peca } = item;
  if (!peca) {
    return (
      <button
        type="button"
        onClick={() => item.agendamento && onEditar(item.agendamento)}
        className="rounded-lg border border-dashed border-primary/50 p-2 text-left text-xs"
      >
        <span className="text-muted-foreground">
          {publicado(item) && <BolinhaPublicado />}
          {item.hora} · {item.agendamento?.status ?? "planejado"}
        </span>
        <span className="line-clamp-2 font-medium">{item.titulo}</span>
      </button>
    );
  }
  const pendente = item.paraAprovar || esperando(peca);
  return (
    <button
      type="button"
      onClick={() => onAbrir(peca)}
      className={cn("flex gap-2 rounded-lg border p-1.5 text-left text-xs", pendente ? "border-amber-400 bg-amber-50/60" : "border-border")}
    >
      <Miniatura peca={peca} className="h-16 w-12" />
      <span className="min-w-0">
        <span className="block text-muted-foreground">
          {publicado(item) && <BolinhaPublicado />}
          {item.hora} · {TIPOS[peca.tipo] ?? peca.tipo}
        </span>
        <span className="line-clamp-2 font-medium">{titulo(peca, pautas)}</span>
        {pendente && <span className="text-amber-700">para aprovar</span>}
      </span>
    </button>
  );
}

/* Já foi ao ar: a peça marcada como publicada (ou o agendamento sem peça com situação "publicado"). */
function publicado(item: ItemDia) {
  return item.peca?.status === "publicado" || item.agendamento?.status === "publicado";
}

function BolinhaPublicado() {
  return (
    <span
      role="img"
      aria-label="Publicado"
      title="Publicado"
      className="mr-1 inline-block size-2 rounded-full bg-emerald-500 align-middle ring-2 ring-emerald-500/20"
    />
  );
}

export function Miniatura({ peca, className }: { peca: Peca; className?: string }) {
  const m = midia(peca);
  const img = capa(peca);
  return (
    <span className={cn("relative block shrink-0 overflow-hidden rounded-md bg-muted", className)}>
      {img ? (
        // eslint-disable-next-line @next/next/no-img-element
        <img src={img} alt="" loading="lazy" className="h-full w-full object-cover" />
      ) : m.tipo === "video" ? (
        <>
          <video src={`${m.url}#t=1`} muted playsInline preload="metadata" className="h-full w-full bg-black object-cover" />
          <Film className="absolute right-1 top-1 size-3.5 text-white drop-shadow" />
        </>
      ) : (
        <span className="flex h-full items-center justify-center p-1 text-center text-[10px] text-muted-foreground">
          {TIPOS[peca.tipo] ?? peca.tipo}
        </span>
      )}
    </span>
  );
}
