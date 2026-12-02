"use client";

import Link from "next/link";
import { ArrowRight, CalendarDays, ChevronRight, type LucideIcon } from "lucide-react";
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

/** Abertura da tela: a data, a frase do dia (calculada da agenda real) e o atalho para a agenda. */
export function Abertura({ agenda, agora }: { agenda: Agendamento[]; agora: Date }) {
  const hoje = agenda.filter((a) => a.data_agendada === isoDe(agora));
  const proxima = agenda.find((a) => !jaPassou(a, agora));
  let titulo: string;
  if (hoje.length === 0) {
    titulo = proxima
      ? `Nada sai hoje. A próxima publicação é ${nomeDoDia(proxima.data_agendada, agora).toLowerCase()}, às ${proxima.horario}.`
      : "Nada agendado por enquanto.";
  } else {
    const pendente = hoje.find((a) => !jaPassou(a, agora));
    const n = hoje.length === 1 ? "1 publicação hoje" : `${hoje.length} publicações hoje`;
    titulo = pendente
      ? `${n}. A das ${pendente.horario} ${pendente.status === "pronto" ? "já está pronta" : "ainda não está pronta"}.`
      : `${n}, ${hoje.length === 1 ? "já publicada" : "todas já publicadas"}.`;
  }
  const depois = agenda.filter((a) => a.data_agendada > isoDe(agora));
  const dias = [...new Set(depois.map((a) => a.data_agendada))];
  const detalhe = dias.length
    ? `Nos próximos dias: ${dias
        .slice(0, 3)
        .map((d) => `${depois.filter((a) => a.data_agendada === d).length} ${nomeDoDia(d, agora).split(",")[0].toLowerCase()}`)
        .join(", ")}.`
    : "Aprove conteúdos e eles entram na agenda sozinhos.";
  const pronta = proxima?.status === "pronto";
  return (
    <section className="relative overflow-hidden rounded-xl border border-line bg-cobre-suave px-5 py-6 sm:px-8 sm:py-7">
      {/* Luz de papel: dois brilhos suaves, só decoração */}
      <span aria-hidden className="pointer-events-none absolute -right-24 -top-24 size-72 rounded-full bg-[radial-gradient(closest-side,color-mix(in_oklab,var(--surface-raised)_70%,transparent),transparent)]" />
      <span aria-hidden className="pointer-events-none absolute -bottom-32 right-1/3 size-64 rounded-full bg-[radial-gradient(closest-side,color-mix(in_oklab,var(--cobre)_14%,transparent),transparent)]" />
      <div className="relative flex flex-wrap items-end justify-between gap-5">
        <div className="grid max-w-[62ch] gap-2">
          <span className="flex items-center gap-2 text-[13px] font-medium text-cobre-texto">
            <CalendarDays className="size-4" strokeWidth={1.75} /> {dataPorExtenso(agora)}
          </span>
          <h2 className="m-0 font-editorial text-[30px] font-medium leading-[1.12] text-balance sm:text-[36px]">{titulo}</h2>
          <p className="m-0 text-[15px] leading-[22px] text-ink-muted">{detalhe}</p>
        </div>
        <div className="flex flex-wrap items-center gap-3">
          {proxima && (
            <span className="inline-flex h-8 items-center gap-2 rounded-full bg-surface-raised px-3 text-[13px] shadow-[var(--shadow-sm)]">
              <span className={cn("size-2 rounded-full", pronta ? "bg-positivo" : "bg-atencao")} />
              Próxima às {proxima.horario} · {pronta ? "pronta" : "em preparo"}
            </span>
          )}
          <Link
            href="/programacao/?visao=mes"
            className="group inline-flex h-8 items-center gap-1.5 rounded-full bg-[var(--action)] px-3.5 text-[13px] font-medium text-[var(--on-action)] transition-colors duration-150 hover:bg-[var(--action-hover)]"
          >
            Ver agenda <ArrowRight className="size-3.5 transition-transform duration-200 ease-[var(--ease-out)] group-hover:translate-x-0.5" />
          </Link>
        </div>
      </div>
    </section>
  );
}

/** Próximas publicações numa linha do tempo; a próxima fica em destaque. */
export function Agenda({ agenda, agora }: { agenda: Agendamento[]; agora: Date }) {
  if (agenda.length === 0) {
    return <p className="m-0 text-sm text-ink-muted">Nada agendado. Aprove conteúdos e eles entram aqui sozinhos.</p>;
  }
  const dias = [...new Set(agenda.map((a) => a.data_agendada))];
  const proxima = agenda.find((a) => !jaPassou(a, agora));
  return (
    <div className="grid gap-4">
      {dias.map((dia) => (
        <div key={dia} className="grid gap-1">
          <h4 className="m-0 mb-1 text-[13px] font-medium leading-[18px] text-ink-muted">{nomeDoDia(dia, agora)}</h4>
          <ol className="relative m-0 grid list-none gap-1 p-0 before:absolute before:bottom-4 before:left-[11px] before:top-4 before:w-px before:bg-line">
            {agenda
              .filter((a) => a.data_agendada === dia)
              .map((a) => {
                const passou = jaPassou(a, agora);
                const eProxima = a.id === proxima?.id;
                return (
                  <li
                    key={a.id}
                    className={cn(
                      "relative grid grid-cols-[24px_48px_minmax(0,1fr)] items-center gap-2 rounded-lg py-2.5 pr-3 sm:grid-cols-[24px_52px_minmax(0,1fr)_auto] sm:gap-3",
                      eProxima && "bg-cobre-suave shadow-[inset_3px_0_0_var(--cobre)]",
                    )}
                  >
                    <span
                      aria-hidden
                      className={cn(
                        "relative z-[1] mx-auto size-[9px] rounded-full border-2",
                        eProxima ? "border-cobre bg-cobre" : passou ? "border-line-strong bg-line-strong" : "border-line-strong bg-surface-raised",
                      )}
                    />
                    <span className={cn("font-mono text-[13px] tabular-nums", eProxima ? "text-ink" : "text-ink-muted")}>{a.horario}</span>
                    <span className="grid min-w-0 gap-0.5">
                      <b className={cn("truncate text-sm font-medium leading-5", passou && !eProxima && "text-ink-muted")} title={a.titulo}>
                        {a.titulo}
                      </b>
                      <span className="text-xs leading-4 text-ink-muted">
                        {CANAL[a.canal] ?? a.canal}
                        {a.formato ? ` · ${FORMATO[a.formato] ?? a.formato}` : ""}
                      </span>
                    </span>
                    <span
                      className={cn(
                        "hidden h-6 items-center rounded-full px-2.5 text-xs font-medium sm:inline-flex",
                        a.status === "publicado"
                          ? "bg-positivo-soft text-positivo"
                          : a.status === "erro"
                            ? "bg-erro-soft text-erro"
                            : a.status === "pronto"
                              ? "bg-surface-raised text-ink ring-1 ring-line"
                              : "bg-surface-sunken text-ink-muted",
                      )}
                    >
                      {a.status === "publicado" ? "Publicado" : a.status === "pronto" ? "Pronto" : a.status === "erro" ? "Erro" : a.status}
                    </span>
                  </li>
                );
              })}
          </ol>
        </div>
      ))}
    </div>
  );
}

export type Pendencia = { n: number; titulo: string; detalhe: string; href: string; icone: LucideIcon };

/** O que precisa da usuária: cada linha leva direto à tela onde se resolve. */
export function Pendencias({ itens }: { itens: Pendencia[] }) {
  const visiveis = itens.filter((i) => i.n > 0);
  if (visiveis.length === 0) return <p className="m-0 text-sm text-ink-muted">Nada esperando você agora.</p>;
  return (
    <ul className="m-0 -mx-2 grid list-none p-0">
      {visiveis.map((i, k) => (
        <li key={i.titulo} className={cn(k > 0 && "border-t border-line")}>
          <Link
            href={i.href}
            className="group grid grid-cols-[36px_44px_minmax(0,1fr)_28px] items-center gap-3 rounded-lg px-2 py-3 transition-colors duration-150 hover:bg-surface-sunken"
          >
            <span className="grid size-9 place-items-center rounded-full bg-surface-sunken text-ink-muted transition-colors duration-150 group-hover:bg-surface-raised">
              <i.icone className="size-[18px]" strokeWidth={1.6} />
            </span>
            <span className="font-display text-[24px] font-semibold leading-7 tabular-nums">{i.n}</span>
            <span className="grid min-w-0 gap-0.5 text-sm leading-5">
              {i.titulo}
              <span className="text-xs leading-4 text-ink-muted">{i.detalhe}</span>
            </span>
            <span className="grid size-7 place-items-center rounded-full ring-1 ring-line transition-transform duration-200 ease-[var(--ease-out)] group-hover:translate-x-0.5">
              <ChevronRight className="size-4" strokeWidth={1.75} />
            </span>
          </Link>
        </li>
      ))}
    </ul>
  );
}
