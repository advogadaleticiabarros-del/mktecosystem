"use client";

import Link from "next/link";
import { cn } from "@/lib/utils";
import { type Agendamento, dataDe, dataPorExtenso, ddmm, diaDaSemana, isoDe } from "./tipos";

const CANAL: Record<string, string> = { instagram: "Instagram", blog: "Blog", linkedin: "LinkedIn", tiktok: "TikTok", facebook: "Facebook" };
const FORMATO: Record<string, string> = { post: "Post", reels: "Reels", carrossel: "Carrossel", artigo: "Artigo", stories: "Stories" };

function jaPassou(a: Agendamento, agora: Date): boolean {
  if (a.status === "publicado") return true;
  if (a.data_agendada !== isoDe(agora)) return a.data_agendada < isoDe(agora);
  const [h, m] = a.horario.split(":").map(Number);
  return h * 60 + m <= agora.getHours() * 60 + agora.getMinutes();
}

function nomeDoDia(iso: string, agora: Date): string {
  const amanha = new Date(agora);
  amanha.setDate(amanha.getDate() + 1);
  const d = dataDe(iso);
  if (iso === isoDe(agora)) return `Hoje, ${diaDaSemana(d)}`;
  if (iso === isoDe(amanha)) return `Amanhã, ${diaDaSemana(d)}`;
  const s = diaDaSemana(d);
  return `${s[0].toUpperCase()}${s.slice(1)}, ${ddmm(d)}`;
}

/** Frase do topo: o que sai hoje e o que vem depois, a partir da agenda real. */
export function FraseDoDia({ agenda, agora }: { agenda: Agendamento[]; agora: Date }) {
  const hoje = agenda.filter((a) => a.data_agendada === isoDe(agora));
  const proxima = agenda.find((a) => !jaPassou(a, agora));
  let titulo: string;
  if (hoje.length === 0) {
    titulo = proxima ? `Nada sai hoje. A próxima publicação é ${nomeDoDia(proxima.data_agendada, agora).toLowerCase()}, às ${proxima.horario}` : "Nada agendado por enquanto";
  } else {
    const pendente = hoje.find((a) => !jaPassou(a, agora));
    const n = hoje.length === 1 ? "1 publicação hoje" : `${hoje.length} publicações hoje`;
    titulo = pendente
      ? `${n}, a das ${pendente.horario} ${pendente.status === "pronto" ? "já está pronta" : "ainda não está pronta"}`
      : `${n}, ${hoje.length === 1 ? "já publicada" : "todas já publicadas"}`;
  }
  const depois = agenda.filter((a) => a.data_agendada > isoDe(agora));
  const dias = [...new Set(depois.map((a) => a.data_agendada))];
  const detalhe = dias.length
    ? `Nos próximos dias: ${dias
        .slice(0, 3)
        .map((d) => `${depois.filter((a) => a.data_agendada === d).length} ${nomeDoDia(d, agora).split(",")[0].toLowerCase()}`)
        .join(", ")}.`
    : "Aprove conteúdos e eles entram na agenda sozinhos.";
  return (
    <div className="grid gap-1">
      <span className="text-[13px] font-medium leading-[18px] text-cobre-texto">{dataPorExtenso(agora)}</span>
      <h2 className="font-display text-[22px] font-semibold leading-[30px] tracking-[-0.01em] text-balance">{titulo}</h2>
      <p className="m-0 max-w-[70ch] text-[15px] leading-[22px] text-ink-muted">{detalhe}</p>
    </div>
  );
}

export function Agenda({ agenda, agora }: { agenda: Agendamento[]; agora: Date }) {
  if (agenda.length === 0) {
    return <p className="m-0 text-sm text-ink-muted">Nada agendado. Aprove conteúdos e eles entram aqui sozinhos.</p>;
  }
  const dias = [...new Set(agenda.map((a) => a.data_agendada))];
  const proxima = agenda.find((a) => !jaPassou(a, agora));
  return (
    <div className="grid gap-1">
      {dias.map((dia, i) => (
        <div key={dia} className="grid gap-1">
          <h4 className={cn("mb-1 text-[13px] font-medium leading-[18px] text-ink-muted", i > 0 && "mt-2")}>{nomeDoDia(dia, agora)}</h4>
          {agenda
            .filter((a) => a.data_agendada === dia)
            .map((a) => {
              const passou = jaPassou(a, agora);
              const eProxima = a.id === proxima?.id;
              return (
                <div
                  key={a.id}
                  className={cn(
                    "grid min-h-[52px] grid-cols-[48px_minmax(0,1fr)] items-center gap-3 rounded-md border px-3 py-2 sm:grid-cols-[56px_minmax(0,1fr)_auto]",
                    eProxima ? "border-[var(--action)] bg-[var(--action)] text-[var(--on-action)]" : passou ? "border-line bg-transparent" : "border-line bg-surface-raised",
                  )}
                >
                  <span className={cn("font-mono text-[13px] tabular-nums", eProxima ? "opacity-80" : "text-ink-muted")}>
                    {eProxima && <span aria-hidden className="mr-1.5 inline-block size-2 rounded-full bg-[var(--brand-cobre)] align-[1px]" />}
                    {a.horario}
                  </span>
                  <span className="grid min-w-0 gap-0.5">
                    <b className={cn("truncate text-sm font-medium leading-5", passou && !eProxima && "text-ink-muted")} title={a.titulo}>
                      {a.titulo}
                    </b>
                    <span className={cn("text-xs leading-4", eProxima ? "opacity-80" : "text-ink-muted")}>
                      {CANAL[a.canal] ?? a.canal}
                      {a.formato ? ` · ${FORMATO[a.formato] ?? a.formato}` : ""}
                    </span>
                  </span>
                  <span
                    className={cn(
                      "hidden h-6 items-center gap-1.5 rounded-full px-2.5 text-xs font-medium before:size-1.5 before:rounded-full before:bg-current sm:inline-flex",
                      eProxima
                        ? "bg-white/15"
                        : a.status === "publicado"
                          ? "bg-positivo-soft text-positivo"
                          : a.status === "erro"
                            ? "bg-erro-soft text-erro"
                            : "bg-surface-sunken text-ink-muted",
                    )}
                  >
                    {a.status === "publicado" ? "Publicado" : a.status === "pronto" ? "Pronto" : a.status === "erro" ? "Erro" : a.status}
                  </span>
                </div>
              );
            })}
        </div>
      ))}
    </div>
  );
}

export function Pendencias({ itens }: { itens: { n: number; titulo: string; detalhe: string; href: string; acao: string }[] }) {
  const visiveis = itens.filter((i) => i.n > 0);
  if (visiveis.length === 0) return <p className="m-0 text-sm text-ink-muted">Nada esperando você agora.</p>;
  return (
    <ul className="m-0 grid list-none p-0">
      {visiveis.map((i, k) => (
        <li key={i.titulo} className={cn("grid grid-cols-[44px_minmax(0,1fr)_auto] items-center gap-3 py-3", k > 0 && "border-t border-line", k === 0 && "pt-0")}>
          <span className="font-display text-[22px] font-semibold leading-7 tabular-nums">{i.n}</span>
          <span className="grid gap-0.5 text-sm leading-5">
            {i.titulo}
            <span className="text-xs leading-4 text-ink-muted">{i.detalhe}</span>
          </span>
          <Link href={i.href} className="text-[13px] font-medium underline decoration-line-strong underline-offset-4 transition-colors hover:decoration-ink">
            {i.acao}
          </Link>
        </li>
      ))}
    </ul>
  );
}
