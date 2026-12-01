"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { Loader2 } from "lucide-react";
import { apiFetch } from "@/lib/api";
import { AppShell } from "@/components/app-shell";
import { Button } from "@/components/ui/button";
import { cn } from "@/lib/utils";
import { Agenda, FraseDoDia, Pendencias } from "./_components/agenda";
import { Canais } from "./_components/canais";
import { Etapas, GraficoSemanas } from "./_components/producao";
import { type Conexao, type Dica, type Resumo, numero } from "./_components/tipos";

// Visão geral (01/12/2026): mescla das três propostas que a Jessica aprovou:
// o dia (A), os números do público e da produção (B) e os canais em cartões (C).

function Painel({ titulo, extra, children, className }: { titulo: string; extra?: React.ReactNode; children: React.ReactNode; className?: string }) {
  return (
    <section className={cn("grid min-w-0 content-start gap-4 rounded-lg border border-line bg-surface-raised p-4 shadow-[var(--shadow-sm)] sm:px-6 sm:py-5", className)}>
      <div className="flex flex-wrap items-baseline justify-between gap-2">
        <h2 className="font-display text-[17px] font-semibold leading-6">{titulo}</h2>
        {extra}
      </div>
      {children}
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
          <p className="m-0 flex items-center gap-2 text-sm text-ink-muted"><Loader2 className="size-4 animate-spin" /> Carregando</p>
        )}
      </AppShell>
    );
  }

  const st = resumo.conteudos_por_status;
  const numeros: [number, string][] = [
    ...(resumo.instagram ? ([[resumo.instagram.seguidores, "seguidores no Instagram"], [resumo.instagram.alcance_7d, "alcance no Instagram em 7 dias"]] as [number, string][]) : []),
    ...(resumo.google_business ? ([[resumo.google_business.buscas, "buscas no Google em 30 dias"], [resumo.google_business.pedidos_rota, "pedidos de rota em 30 dias"]] as [number, string][]) : []),
    [st.publicado ?? 0, "conteúdos publicados"],
  ];
  const totalConteudos = Object.values(st).reduce((a, b) => a + b, 0);

  return (
    <AppShell title="Visão geral" description={descricao}>
      <div className="grid gap-6 lg:gap-8">
        <FraseDoDia agenda={resumo.proximos_agendamentos} agora={agora} />

        {/* Números do público e da produção */}
        <div
          className="grid grid-cols-2 overflow-hidden rounded-lg border border-line bg-surface-raised shadow-[var(--shadow-sm)] md:grid-cols-3 xl:[grid-template-columns:repeat(var(--n),minmax(0,1fr))]"
          style={{ "--n": numeros.length } as React.CSSProperties}
        >
          {numeros.map(([v, r]) => (
            <div key={r} className="-ml-px -mt-px grid gap-0.5 border-l border-t border-line px-4 py-4 sm:px-6">
              <b className="font-display text-[28px] font-semibold leading-8 tracking-[-0.01em] tabular-nums">{numero(v)}</b>
              <span className="text-xs leading-4 text-ink-muted">{r}</span>
            </div>
          ))}
        </div>

        {/* O dia */}
        <div className="grid items-start gap-6 xl:grid-cols-[minmax(0,1.6fr)_minmax(0,1fr)]">
          <Painel titulo="Agenda" extra={<Link href="/calendario" className="text-[13px] font-medium underline decoration-line-strong underline-offset-4 hover:decoration-ink">Calendário completo</Link>}>
            <Agenda agenda={resumo.proximos_agendamentos} agora={agora} />
          </Painel>
          <Painel titulo="Precisa de você">
            <Pendencias
              itens={[
                { n: tiktok?.rascunhos ?? 0, titulo: "vídeos para publicar no app do TikTok", detalhe: "Estão nos rascunhos do TikTok; sem isso não aparecem no perfil", href: "/tiktok", acao: "Abrir TikTok" },
                { n: st.rascunho ?? 0, titulo: "rascunhos para revisar", detalhe: "Conteúdo pronto esperando aprovação", href: "/criativos?status=rascunho", acao: "Revisar" },
                { n: st.ajuste ?? 0, titulo: "em ajuste", detalhe: "Voltaram com pedido de mudança", href: "/criativos?status=ajuste", acao: "Ver" },
                { n: st.para_gravar ?? 0, titulo: "roteiros para a Dra. gravar", detalhe: "Pauta do TikTok", href: "/tiktok", acao: "Ver roteiros" },
              ]}
            />
          </Painel>
        </div>

        {/* Produção */}
        <div className="grid items-start gap-6 xl:grid-cols-[minmax(0,1.6fr)_minmax(0,1fr)]">
          <Painel titulo="Produção" extra={<span className="text-[13px] text-ink-muted">últimas 8 semanas</span>}>
            <GraficoSemanas dados={resumo.producao_semanal} />
          </Painel>
          <Painel titulo="Conteúdos por etapa" extra={<span className="text-[13px] text-ink-muted tabular-nums">{numero(totalConteudos)} conteúdos · {numero(resumo.pautas_total)} pautas</span>}>
            <Etapas porStatus={st} />
          </Painel>
        </div>

        {/* Canais */}
        <section className="grid gap-3">
          <div className="flex flex-wrap items-baseline justify-between gap-2">
            <h2 className="font-display text-[17px] font-semibold leading-6">Canais</h2>
            <span className="text-[13px] text-ink-muted">{conexoes.filter((c) => c.status === "ativo").length} conectados</span>
          </div>
          <Canais resumo={resumo} conexoes={conexoes} setConexoes={setConexoes} tiktok={tiktok} />
        </section>

        {/* O que melhorar */}
        <Painel
          titulo="O que melhorar"
          extra={
            <Button size="sm" variant="outline" onClick={analisar} disabled={analisando}>
              {analisando && <Loader2 className="animate-spin" />}
              {analisando ? "Analisando" : dicas ? "Analisar de novo" : "Analisar as últimas 4 semanas"}
            </Button>
          }
        >
          {!dicas && (
            <p className="m-0 max-w-[70ch] text-sm leading-5 text-ink-muted">
              Cruza produção, aprovações, edições e e-mail das últimas 4 semanas e devolve o que fazer, em ordem de impacto.
            </p>
          )}
          {dicas && dicas.length === 0 && <p className="m-0 text-sm text-ink-muted">Nada a apontar nas últimas 4 semanas.</p>}
          {dicas && dicas.length > 0 && (
            <ol className="m-0 grid list-none gap-0 p-0">
              {dicas.map((d, i) => (
                <li key={i} className={cn("grid grid-cols-[24px_minmax(0,1fr)] gap-3 py-3", i > 0 && "border-t border-line")}>
                  <span className="font-mono text-[13px] leading-5 text-ink-muted">{i + 1}</span>
                  <div className="grid gap-1 text-sm leading-5">
                    <b className="font-medium">{d.titulo}</b>
                    <span className="text-ink-muted">{d.diagnostico}</span>
                    <span><span className="text-cobre-texto">O que fazer:</span> {d.acao}</span>
                  </div>
                </li>
              ))}
            </ol>
          )}
        </Painel>
      </div>
    </AppShell>
  );
}
