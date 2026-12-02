"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import {
  ArrowRight,
  BarChart3,
  CalendarDays,
  Clapperboard,
  FileCheck2,
  Lightbulb,
  Loader2,
  MapPin,
  PenLine,
  RefreshCw,
  Search,
  TriangleAlert,
  Users,
  Video,
  type LucideIcon,
} from "lucide-react";
import { apiFetch } from "@/lib/api";
import { AppShell } from "@/components/app-shell";
import { Button } from "@/components/ui/button";
import { cn } from "@/lib/utils";
import { Abertura, Agenda, Pendencias } from "./_components/agenda";
import { Canais } from "./_components/canais";
import { Contador, Revelar } from "./_components/movimento";
import { Etapas, GraficoSemanas, Minigrafico } from "./_components/producao";
import { type Conexao, type Dica, type Resumo, dataDe, ddmm, numero } from "./_components/tipos";

// Visão geral (01/12/2026, segunda versão): mesma informação da mescla A+B+C, com abertura em papel quente,
// números em cartões, agenda em linha do tempo, etapas em rosca e movimento só de entrada (skills animate e
// choreograph). Nenhum número é inventado: minigráfico só onde existe série real (produção por semana).

function Painel({
  titulo,
  icone: Icone,
  extra,
  children,
  className,
}: {
  titulo: string;
  icone?: LucideIcon;
  extra?: React.ReactNode;
  children: React.ReactNode;
  className?: string;
}) {
  return (
    <section className={cn("grid min-w-0 content-start gap-4 rounded-xl border border-line bg-surface-raised p-5 shadow-[var(--shadow-sm)] sm:px-6", className)}>
      <div className="flex flex-wrap items-center justify-between gap-2">
        <h2 className="m-0 flex items-center gap-2.5 font-display text-[17px] font-semibold leading-6">
          {Icone && <Icone className="size-[18px] text-cobre" strokeWidth={1.75} />}
          {titulo}
        </h2>
        {extra}
      </div>
      {children}
    </section>
  );
}

function LinkSeta({ href, children }: { href: string; children: React.ReactNode }) {
  return (
    <Link href={href} className="group inline-flex items-center gap-1 text-[13px] font-medium text-cobre-texto">
      {children}
      <ArrowRight className="size-3.5 transition-transform duration-200 ease-[var(--ease-out)] group-hover:translate-x-0.5" />
    </Link>
  );
}

type Numero = { valor: number; rotulo: string; detalhe?: string; icone: LucideIcon; serie?: number[] };

function CartaoNumero({ n, className }: { n: Numero; className?: string }) {
  return (
    <div className={cn("relative grid min-w-0 content-start gap-1 rounded-xl border border-line bg-surface-raised p-4 shadow-[var(--shadow-sm)] sm:p-5", className)}>
      <n.icone className="mb-2 size-5 text-ink-muted" strokeWidth={1.5} />
      <Contador valor={n.valor} className="font-display text-[30px] font-semibold leading-9 tracking-[-0.015em] tabular-nums" />
      <span className="text-[13px] leading-[18px]">{n.rotulo}</span>
      {n.detalhe && <span className="text-xs leading-4 text-ink-muted">{n.detalhe}</span>}
      {n.serie && (
        // no canto de cima, ao lado do ícone, para o cartão ter a mesma altura dos outros
        <div className="absolute right-4 top-4 w-[48%] max-w-[140px] sm:right-5 sm:top-5">
          <Minigrafico valores={n.serie} rotulo={n.detalhe ?? n.rotulo} />
        </div>
      )}
    </div>
  );
}

/** Desenho simples de barras subindo, só decoração do cartão "O que melhorar". */
function Subida() {
  const barras = [26, 38, 52, 70];
  return (
    <svg viewBox="0 0 120 90" aria-hidden className="h-20 w-auto shrink-0">
      {barras.map((h, i) => (
        <rect key={i} x={8 + i * 26} y={86 - h} width={18} height={h} rx={3}
          fill={`color-mix(in oklab, var(--cobre) ${35 + i * 20}%, var(--cobre-suave))`} />
      ))}
      <path d="M6 64 L34 50 L60 40 L88 22 L112 8" fill="none" stroke="var(--cobre-texto)" strokeWidth={2} strokeLinecap="round" />
      <path d="M102 6 L113 7 L111 18" fill="none" stroke="var(--cobre-texto)" strokeWidth={2} strokeLinecap="round" strokeLinejoin="round" />
    </svg>
  );
}

export default function VisaoGeralPage() {
  const router = useRouter();
  const [resumo, setResumo] = useState<Resumo | null>(null);
  const [falhou, setFalhou] = useState(false);
  const [conexoes, setConexoes] = useState<Conexao[]>([]);
  const [tiktok, setTiktok] = useState<{ fila: number; rascunhos: number } | null>(null);
  const [dicas, setDicas] = useState<Dica[] | null>(null);
  const [analisando, setAnalisando] = useState(false);
  const [agora] = useState(() => new Date());

  useEffect(() => {
    apiFetch("/dashboard/resumo")
      .then(async (r) => {
        if (r.status === 401) return router.push("/login");
        if (!r.ok) throw new Error(String(r.status));
        setResumo(await r.json());
      })
      .catch(() => setFalhou(true));
    apiFetch("/integracoes").then(async (r) => r.ok && setConexoes(await r.json())).catch(() => {});
    apiFetch("/tiktok")
      .then(async (r) => {
        if (!r.ok) return;
        const t = await r.json();
        setTiktok({ fila: t.fila?.length ?? 0, rascunhos: t.no_rascunho?.length ?? 0 });
      })
      .catch(() => {});
  }, [router]);

  async function analisar() {
    setAnalisando(true);
    try {
      const r = await apiFetch("/dashboard/insights", { method: "POST" });
      if (r.ok) setDicas((await r.json()).dicas);
    } finally {
      setAnalisando(false);
    }
  }

  const descricao = "O que sai, o que precisa de você e como está o público";

  if (!resumo) {
    return (
      <AppShell title="Visão geral" description={descricao}>
        {falhou ? (
          <p className="m-0 rounded-md bg-erro-soft px-4 py-3 text-sm text-erro">Não foi possível carregar a visão geral agora. Recarregue a página em instantes.</p>
        ) : (
          <div className="grid gap-6" aria-busy>
            <div className="h-[150px] animate-pulse rounded-xl bg-cobre-suave" />
            <div className="grid grid-cols-2 gap-4 md:grid-cols-3 xl:grid-cols-5">
              {Array.from({ length: 5 }, (_, i) => <div key={i} className="h-[132px] animate-pulse rounded-xl bg-surface-sunken" />)}
            </div>
            <p className="m-0 flex items-center gap-2 text-sm text-ink-muted"><Loader2 className="size-4 animate-spin" /> Carregando</p>
          </div>
        )}
      </AppShell>
    );
  }

  const st = resumo.conteudos_por_status;
  const semanas = resumo.producao_semanal;
  const numeros: Numero[] = [
    ...(resumo.instagram
      ? [
          { valor: resumo.instagram.seguidores, rotulo: "Seguidores no Instagram", icone: Users },
          { valor: resumo.instagram.alcance_7d, rotulo: "Alcance no Instagram", detalhe: "últimos 7 dias", icone: BarChart3 },
        ]
      : []),
    ...(resumo.google_business
      ? [
          { valor: resumo.google_business.buscas, rotulo: "Buscas no Google", detalhe: "últimos 30 dias", icone: Search },
          { valor: resumo.google_business.pedidos_rota, rotulo: "Pedidos de rota", detalhe: "últimos 30 dias", icone: MapPin },
        ]
      : []),
    {
      valor: st.publicado ?? 0,
      rotulo: "Conteúdos publicados",
      detalhe: semanas.length > 1 ? "produção por semana" : undefined,
      icone: FileCheck2,
      serie: semanas.length > 1 ? semanas.map((s) => s.conteudos) : undefined,
    },
  ];
  const totalConteudos = Object.values(st).reduce((a, b) => a + b, 0);
  const produzidos = semanas.reduce((s, d) => s + d.conteudos, 0);
  const ultima = semanas[semanas.length - 1];
  const anterior = semanas[semanas.length - 2];
  const diferenca = ultima && anterior ? ultima.conteudos - anterior.conteudos : 0;

  const pendencias = [
    { n: tiktok?.rascunhos ?? 0, titulo: "Vídeos para publicar no TikTok", detalhe: "Estão nos rascunhos do app; sem isso não aparecem no perfil", href: "/tiktok", icone: Clapperboard },
    { n: st.rascunho ?? 0, titulo: "Rascunhos para revisar", detalhe: "Conteúdo pronto esperando aprovação", href: "/programacao/?visao=aprovar", icone: PenLine },
    { n: st.ajuste ?? 0, titulo: "Em ajuste", detalhe: "Voltaram com pedido de mudança", href: "/programacao/?visao=acervo&status=ajuste", icone: RefreshCw },
    { n: st.para_gravar ?? 0, titulo: "Roteiros para a Dra. gravar", detalhe: "Pauta do TikTok", href: "/tiktok", icone: Video },
  ];
  const totalPendencias = pendencias.reduce((s, p) => s + p.n, 0);

  return (
    <AppShell title="Visão geral" description={descricao}>
      <div className="grid gap-6 lg:gap-7">
        <Abertura agenda={resumo.proximos_agendamentos} agora={agora} />

        {/* Números do público e da produção */}
        <div className={cn("grid grid-cols-2 gap-3 sm:gap-4 md:grid-cols-3", numeros.length >= 5 ? "xl:grid-cols-5" : "xl:grid-cols-4")}>
          {numeros.map((n, i) => (
            <CartaoNumero key={n.rotulo} n={n}
              className={cn(numeros.length % 2 === 1 && i === numeros.length - 1 && "col-span-2 md:col-span-1")} />
          ))}
        </div>

        {/* O dia */}
        <div className="grid items-start gap-6 xl:grid-cols-[minmax(0,1.45fr)_minmax(0,1fr)]">
          <Painel titulo="Agenda editorial" icone={CalendarDays} extra={<LinkSeta href="/programacao/?visao=mes">Calendário completo</LinkSeta>}>
            <Agenda agenda={resumo.proximos_agendamentos} agora={agora} />
          </Painel>
          <Painel
            titulo="Precisa de você"
            icone={TriangleAlert}
            extra={totalPendencias > 0 && (
              <span className="rounded-full bg-cobre-suave px-2.5 py-0.5 text-xs font-medium tabular-nums text-cobre-texto">
                {numero(totalPendencias)} {totalPendencias === 1 ? "ação" : "ações"}
              </span>
            )}
          >
            <Pendencias itens={pendencias} />
          </Painel>
        </div>

        {/* Produção */}
        <Revelar className="grid items-start gap-6 xl:grid-cols-[minmax(0,1.6fr)_minmax(0,1fr)]">
          <Painel
            titulo="Produção de conteúdo"
            icone={BarChart3}
            extra={
              <div className="flex flex-wrap gap-4 text-xs text-ink-muted">
                <span className="inline-flex items-center gap-1.5"><i className="size-2.5 rounded-full bg-cobre" />Conteúdos</span>
                <span className="inline-flex items-center gap-1.5"><i className="size-2.5 rounded-full bg-line-strong opacity-60" />Pautas</span>
              </div>
            }
          >
            <div className="flex flex-wrap items-end justify-between gap-3">
              <p className="m-0 text-[13px] text-ink-muted">
                Últimas {semanas.length} semanas
                {ultima && anterior && (
                  <>
                    {" · "}
                    {ultima.conteudos} na semana de {ddmm(dataDe(ultima.semana))},{" "}
                    {diferenca === 0 ? "o mesmo que na anterior" : `${Math.abs(diferenca)} ${diferenca < 0 ? "a menos" : "a mais"} que na anterior`}
                  </>
                )}
              </p>
              <span className="grid text-right">
                <Contador valor={produzidos} className="font-display text-[26px] font-semibold leading-8 tabular-nums" />
                <span className="text-xs text-ink-muted">conteúdos produzidos</span>
              </span>
            </div>
            <GraficoSemanas dados={semanas} />
          </Painel>
          <Painel
            titulo="Conteúdos por etapa"
            extra={<span className="text-[13px] tabular-nums text-ink-muted">{numero(totalConteudos)} conteúdos · {numero(resumo.pautas_total)} pautas</span>}
          >
            <Etapas porStatus={st} />
          </Painel>
        </Revelar>

        {/* Canais */}
        <Revelar className="grid gap-3">
          <div className="flex flex-wrap items-baseline justify-between gap-2">
            <h2 className="m-0 font-display text-[17px] font-semibold leading-6">Canais conectados</h2>
            <span className="rounded-full bg-positivo-soft px-2.5 py-0.5 text-xs font-medium text-positivo">
              {conexoes.filter((c) => c.status === "ativo").length} conectados
            </span>
          </div>
          <Canais resumo={resumo} conexoes={conexoes} setConexoes={setConexoes} tiktok={tiktok} />
        </Revelar>

        {/* O que melhorar */}
        <Revelar>
          <section className="relative grid gap-4 overflow-hidden rounded-xl border border-line bg-cobre-suave p-5 sm:px-7 sm:py-6">
            <div className="flex flex-wrap items-start justify-between gap-4">
              <div className="grid max-w-[60ch] gap-2">
                <h2 className="m-0 flex items-center gap-2.5 font-display text-[17px] font-semibold leading-6">
                  <Lightbulb className="size-[18px] text-cobre" strokeWidth={1.75} /> O que melhorar
                </h2>
                <p className="m-0 text-sm leading-5 text-ink-muted">
                  Cruza produção, aprovações, edições e e-mail das últimas 4 semanas e devolve o que fazer, em ordem de impacto.
                </p>
                <div>
                  <Button size="sm" onClick={analisar} disabled={analisando} className="mt-1">
                    {analisando && <Loader2 className="animate-spin" />}
                    {analisando ? "Analisando" : dicas ? "Analisar de novo" : "Analisar desempenho"}
                  </Button>
                </div>
              </div>
              <Subida />
            </div>
            {dicas && dicas.length === 0 && <p className="m-0 text-sm text-ink-muted">Nada a apontar nas últimas 4 semanas.</p>}
            {dicas && dicas.length > 0 && (
              <ol className="m-0 grid list-none gap-0 rounded-lg bg-surface-raised p-0 px-4 shadow-[var(--shadow-sm)]">
                {dicas.map((d, i) => (
                  <li key={i} className={cn("grid grid-cols-[24px_minmax(0,1fr)] gap-3 py-3", i > 0 && "border-t border-line")}>
                    <span className="font-mono text-[13px] leading-5 text-cobre-texto">{i + 1}</span>
                    <div className="grid gap-1 text-sm leading-5">
                      <b className="font-medium">{d.titulo}</b>
                      <span className="text-ink-muted">{d.diagnostico}</span>
                      <span><span className="text-cobre-texto">O que fazer:</span> {d.acao}</span>
                    </div>
                  </li>
                ))}
              </ol>
            )}
          </section>
        </Revelar>
      </div>
    </AppShell>
  );
}
