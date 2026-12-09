"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { ArrowRight, Loader2 } from "lucide-react";
import { apiFetch } from "@/lib/api";
import { AppShell } from "@/components/app-shell";
import { Button } from "@/components/ui/button";
import { cn } from "@/lib/utils";
import { quando, type Aniversariante } from "@/lib/aniversarios";
import { Abertura, Agenda, Pendencias } from "./_components/agenda";
import { Canais } from "./_components/canais";
import { Contador, Revelar } from "./_components/movimento";
import { Etapas, GraficoSemanas } from "./_components/producao";
import { type Conexao, type Dica, type Resumo, dataDe, ddmm, numero } from "./_components/tipos";

// Visão geral, terceira versão (02/12/2026, pedido: "melhorar a disposição, alinhamento, fontes e tirar a cara de IA";
// skills unslop + impeccable). Mesma informação de antes. Duas linhas com a MESMA divisão de colunas (conteúdo | 380 px)
// para as bordas baterem; números numa faixa só em vez de 5 cartões com ícone; títulos sem ícone, peso 500.

/** Divisão única das linhas principais: tudo que fica à direita tem a mesma largura. */
const LINHA = "grid items-start gap-6 xl:grid-cols-[minmax(0,1fr)_380px]";

function Painel({
  titulo,
  extra,
  children,
  className,
}: {
  titulo: string;
  extra?: React.ReactNode;
  children: React.ReactNode;
  className?: string;
}) {
  return (
    <section className={cn("grid min-w-0 content-start gap-5 rounded-xl border border-line bg-surface-raised p-5 sm:p-6", className)}>
      <header className="flex min-h-6 flex-wrap items-baseline justify-between gap-x-4 gap-y-1">
        <h2 className="m-0 font-sans text-base font-medium leading-6">{titulo}</h2>
        {extra}
      </header>
      {children}
    </section>
  );
}

function LinkSeta({ href, children }: { href: string; children: React.ReactNode }) {
  return (
    <Link href={href} className="group inline-flex items-center gap-1 text-[13px] text-ink-muted transition-colors duration-150 hover:text-ink">
      {children}
      <ArrowRight className="size-3.5 transition-transform duration-200 ease-[var(--ease-out)] group-hover:translate-x-0.5" strokeWidth={1.75} />
    </Link>
  );
}

const meta = "text-[13px] tabular-nums text-ink-muted";

type Numero = { valor: number; rotulo: string; detalhe?: string };

/** Faixa de números: um painel só, células separadas por fio. Rótulo, número e período, nada de decoração. */
function FaixaNumeros({ numeros }: { numeros: Numero[] }) {
  return (
    <section
      aria-label="Números do público e da produção"
      className={cn(
        "grid grid-cols-2 overflow-hidden rounded-xl border border-line bg-surface-raised md:grid-cols-3",
        numeros.length >= 5 ? "xl:grid-cols-5" : numeros.length === 4 ? "xl:grid-cols-4" : "xl:grid-cols-3",
      )}
    >
      {numeros.map((n, i) => (
        <div
          key={n.rotulo}
          // fio à esquerda e em cima: o -ml/-mt esconde o fio da borda do painel em qualquer quebra de colunas
          className={cn(
            "-ml-px -mt-px grid min-w-0 content-start gap-1 border-l border-t border-line px-5 py-5 sm:px-6",
            numeros.length % 2 === 1 && i === numeros.length - 1 && "col-span-2 md:col-span-1",
          )}
        >
          <span className="text-[13px] leading-5 text-ink-muted">{n.rotulo}</span>
          <Contador valor={n.valor} className="font-display text-[32px] font-medium leading-10 tracking-[-0.02em] tabular-nums" />
          <span className="text-xs leading-4 text-ink-muted">{n.detalhe ?? " "}</span>
        </div>
      ))}
    </section>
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
  const [aniversarios, setAniversarios] = useState<Aniversariante[]>([]);

  useEffect(() => {
    apiFetch("/dashboard/resumo")
      .then(async (r) => {
        if (r.status === 401) return router.push("/login");
        if (!r.ok) throw new Error(String(r.status));
        setResumo(await r.json());
      })
      .catch(() => setFalhou(true));
    apiFetch("/integracoes").then(async (r) => r.ok && setConexoes(await r.json())).catch(() => {});
    apiFetch("/aniversariantes")
      .then(async (r) => r.ok && setAniversarios(((await r.json()) as Aniversariante[]).filter((p) => p.dias <= 7)))
      .catch(() => {});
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
            <div className="h-[136px] animate-pulse rounded-xl bg-cobre-suave" />
            <div className="h-[116px] animate-pulse rounded-xl bg-surface-sunken" />
            <div className={LINHA}>
              <div className="h-[420px] animate-pulse rounded-xl bg-surface-sunken" />
              <div className="h-[420px] animate-pulse rounded-xl bg-surface-sunken" />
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
          { valor: resumo.instagram.seguidores, rotulo: "Seguidores no Instagram", detalhe: "no perfil" },
          { valor: resumo.instagram.alcance_7d, rotulo: "Alcance no Instagram", detalhe: "últimos 7 dias" },
        ]
      : []),
    ...(resumo.google_business
      ? [
          { valor: resumo.google_business.buscas, rotulo: "Buscas no Google", detalhe: "últimos 30 dias" },
          { valor: resumo.google_business.pedidos_rota, rotulo: "Pedidos de rota", detalhe: "últimos 30 dias" },
        ]
      : []),
    { valor: st.publicado ?? 0, rotulo: "Conteúdos publicados", detalhe: "desde o início" },
  ];
  const totalConteudos = Object.values(st).reduce((a, b) => a + b, 0);
  const produzidos = semanas.reduce((s, d) => s + d.conteudos, 0);
  const ultima = semanas[semanas.length - 1];
  const anterior = semanas[semanas.length - 2];
  const diferenca = ultima && anterior ? ultima.conteudos - anterior.conteudos : 0;

  const pendencias = [
    { n: tiktok?.rascunhos ?? 0, titulo: "Vídeos para publicar no TikTok", detalhe: "Estão nos rascunhos do app e só aparecem no perfil depois de publicados", href: "/tiktok" },
    { n: st.rascunho ?? 0, titulo: "Rascunhos para revisar", detalhe: "Conteúdo pronto esperando aprovação", href: "/programacao/?visao=aprovar" },
    { n: st.ajuste ?? 0, titulo: "Em ajuste", detalhe: "Voltaram com pedido de mudança", href: "/programacao/?visao=acervo&status=ajuste" },
    { n: st.para_gravar ?? 0, titulo: "Roteiros para a Dra. gravar", detalhe: "Pauta do TikTok", href: "/tiktok" },
  ];
  const totalPendencias = pendencias.reduce((s, p) => s + p.n, 0);
  const conectados = conexoes.filter((c) => c.status === "ativo").length;

  return (
    <AppShell title="Visão geral" description={descricao}>
      <div className="grid gap-6">
        <Abertura agenda={resumo.proximos_agendamentos} agora={agora} />

        <FaixaNumeros numeros={numeros} />

        {aniversarios.length > 0 && (
          <Link
            href="/aniversariantes"
            className="flex flex-wrap items-center gap-x-3 gap-y-1 rounded-xl border border-line bg-surface-raised px-5 py-3 text-sm transition-colors hover:bg-surface-sunken"
          >
            <span className="font-medium text-ink">Aniversariantes da semana</span>
            <span className="min-w-0 flex-1 text-ink-muted">
              {aniversarios
                .slice(0, 4)
                .map((p) => `${p.categoria === "empresa" ? p.nome : p.nome.split(" ")[0]} (${quando(p.dias).toLowerCase()})`)
                .join(" · ")}
              {aniversarios.length > 4 && ` e mais ${aniversarios.length - 4}`}
            </span>
            <ArrowRight className="size-4 text-ink-muted" strokeWidth={1.5} />
          </Link>
        )}

        {/* O dia: agenda à esquerda; à direita o que depende de alguém e a análise */}
        <div className={LINHA}>
          <Painel titulo="Agenda editorial" extra={<LinkSeta href="/programacao/?visao=mes">Calendário completo</LinkSeta>}>
            <Agenda agenda={resumo.proximos_agendamentos} agora={agora} />
          </Painel>

          <div className="grid min-w-0 content-start gap-6">
            <Painel
              titulo="Precisa de você"
              extra={totalPendencias > 0 && <span className={meta}>{numero(totalPendencias)} {totalPendencias === 1 ? "item" : "itens"}</span>}
            >
              <Pendencias itens={pendencias} />
            </Painel>

            <Painel titulo="O que melhorar">
              <p className="m-0 -mt-2 text-sm leading-[22px] text-ink-muted">
                Cruza produção, aprovações, edições e e-mail das últimas 4 semanas e devolve o que fazer, em ordem de impacto.
              </p>
              {dicas && dicas.length === 0 && <p className="m-0 text-sm text-ink-muted">Nada a apontar nas últimas 4 semanas.</p>}
              {dicas && dicas.length > 0 && (
                <ol className="m-0 grid list-none p-0">
                  {dicas.map((d, i) => (
                    <li key={i} className={cn("grid grid-cols-[20px_minmax(0,1fr)] gap-2 py-3", i > 0 && "border-t border-line")}>
                      <span className="font-mono text-[13px] leading-5 text-cobre-texto">{i + 1}</span>
                      <div className="grid gap-1 text-sm leading-5">
                        <span className="font-medium">{d.titulo}</span>
                        <span className="text-ink-muted">{d.diagnostico}</span>
                        <span><span className="text-cobre-texto">O que fazer:</span> {d.acao}</span>
                      </div>
                    </li>
                  ))}
                </ol>
              )}
              <div>
                <Button size="sm" variant={dicas ? "outline" : "default"} onClick={analisar} disabled={analisando}>
                  {analisando && <Loader2 className="animate-spin" />}
                  {analisando ? "Analisando" : dicas ? "Analisar de novo" : "Analisar desempenho"}
                </Button>
              </div>
            </Painel>
          </div>
        </div>

        {/* Produção: mesma divisão da linha de cima */}
        <Revelar className={cn(LINHA, "xl:items-stretch")}>
          <Painel
            titulo="Produção de conteúdo"
            className="xl:grid-rows-[auto_auto_1fr] xl:content-stretch"
            extra={
              <div className="flex gap-4 text-xs text-ink-muted">
                <span className="inline-flex items-center gap-1.5"><i className="size-2 rounded-full bg-cobre" />Conteúdos</span>
                <span className="inline-flex items-center gap-1.5"><i className="size-2 rounded-full bg-line-strong opacity-60" />Pautas</span>
              </div>
            }
          >
            <div className="flex flex-wrap items-end justify-between gap-x-6 gap-y-2">
              <div className="grid gap-0.5">
                <Contador valor={produzidos} className="font-editorial text-[44px] font-normal leading-10 tabular-nums lining-nums" />
                <span className="text-[13px] text-ink-muted">conteúdos nas últimas {semanas.length} semanas</span>
              </div>
              {ultima && anterior && (
                <p className="m-0 text-[13px] leading-5 text-ink-muted sm:text-right">
                  {ultima.conteudos} na semana de {ddmm(dataDe(ultima.semana))}
                  <br className="hidden sm:block" />
                  <span className="sm:hidden">, </span>
                  {diferenca === 0 ? "o mesmo que na anterior" : `${Math.abs(diferenca)} ${diferenca < 0 ? "a menos" : "a mais"} que na anterior`}
                </p>
              )}
            </div>
            <GraficoSemanas dados={semanas} />
          </Painel>
          <Painel
            titulo="Conteúdos por etapa"
            extra={<span className={meta}>{numero(totalConteudos)} conteúdos · {numero(resumo.pautas_total)} pautas</span>}
          >
            <Etapas porStatus={st} />
          </Painel>
        </Revelar>

        {/* Canais */}
        <Revelar className="grid gap-4">
          <header className="flex flex-wrap items-baseline justify-between gap-x-4 gap-y-1">
            <h2 className="m-0 font-sans text-base font-medium leading-6">Canais</h2>
            <span className={meta}>{conectados} {conectados === 1 ? "conectado" : "conectados"}</span>
          </header>
          <Canais resumo={resumo} conexoes={conexoes} setConexoes={setConexoes} tiktok={tiktok} />
        </Revelar>
      </div>
    </AppShell>
  );
}
