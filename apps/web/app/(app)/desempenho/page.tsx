"use client";

// Desempenho (refeito em 02/12/2026, versão A aprovada pela Jessica): placar e "Últimos 90 dias" no topo e,
// abaixo, o painel de cada canal. Dados de GET /desempenho (chave `painel`), sem chamada externa;
// só as capas dos melhores posts do Instagram vêm de /desempenho/capas, pedidas à parte.

import { useCallback, useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { Loader2, RefreshCw } from "lucide-react";
import { apiFetch } from "@/lib/api";
import { AppShell } from "@/components/app-shell";
import { Button } from "@/components/ui/button";
import { cn } from "@/lib/utils";
import "./desempenho.css";
import type { Desempenho } from "./_lib/tipos";
import { useVisivel } from "./_components/graficos";
import { Placar, Ultimos90 } from "./_components/topo";
import { CanalBusca, CanalPerfil, CanalSite } from "./_components/canais-google";
import { CanalInstagram } from "./_components/canal-instagram";
import { CanalBlog, CanalLinkedin, CanalTeste, CanalTiktok } from "./_components/canais-fila";

const CANAIS = [
  ["site", "Site"], ["busca", "Busca no Google"], ["perfil", "Perfil no Google"], ["instagram", "Instagram"],
  ["teste", "Reels de teste"], ["linkedin", "LinkedIn"], ["tiktok", "TikTok"], ["blog", "Blog"],
] as const;

/** Seção de um canal: as barras e números só animam quando ela aparece na tela. */
function SecaoCanal({ id, children }: { id: string; children: React.ReactNode }) {
  const [ref, visivel] = useVisivel<HTMLElement>();
  return <section ref={ref} id={`c-${id}`} aria-labelledby={`t-${id}`} className={cn("canal-sec revela", visivel && "visivel")}>{children}</section>;
}

export default function DesempenhoPage() {
  const router = useRouter();
  const [dados, setDados] = useState<Desempenho | null>(null);
  const [erro, setErro] = useState(false);
  const [atualizando, setAtualizando] = useState(false);
  const [noAr, setNoAr] = useState<string>("site");
  const hoje = new Date().toLocaleDateString("sv-SE"); // AAAA-MM-DD no fuso do aparelho

  const carregar = useCallback(async () => {
    const r = await apiFetch("/desempenho");
    if (r.status === 401) return router.push("/login");
    if (r.ok) setDados(await r.json());
    else setErro(true);
  }, [router]);

  useEffect(() => { carregar(); }, [carregar]);

  // marca na barra "Ir para" o canal que está na tela
  useEffect(() => {
    if (!dados) return;
    const io = new IntersectionObserver((es) => es.forEach((e) => e.isIntersecting && setNoAr(e.target.id.slice(2))), { rootMargin: "-30% 0px -60% 0px" });
    document.querySelectorAll(".canal-sec").forEach((s) => io.observe(s));
    return () => io.disconnect();
  }, [dados]);

  async function atualizarAgora() {
    setAtualizando(true);
    await Promise.allSettled([apiFetch("/presenca/atualizar", { method: "POST" }), apiFetch("/analise/instagram/atualizar", { method: "POST" })]);
    await carregar();
    setAtualizando(false);
  }

  const p = dados?.painel;
  return (
    <AppShell
      title="Desempenho"
      description="Últimos 30 dias contra os 30 anteriores. Os números chegam sozinhos todo dia de manhã."
      headerActions={
        <Button variant="outline" size="sm" disabled={atualizando} onClick={atualizarAgora}>
          {atualizando ? <Loader2 className="animate-spin" /> : <RefreshCw />} {atualizando ? "Buscando dados (até 1 minuto)" : "Atualizar agora"}
        </Button>
      }
    >
      {!dados && !erro && <Loader2 className="size-5 animate-spin text-ink-muted" aria-label="Carregando" />}
      {erro && <p className="text-sm text-erro">Não consegui carregar os números agora. Tente de novo em instantes.</p>}
      {dados && p && (
        <div className="dz">
          {dados.avisos.length > 0 && (
            <div className="grid gap-2">
              {dados.avisos.map((a) => (
                <div key={a.texto} className="flex flex-wrap items-center justify-between gap-3 rounded-md bg-atencao-soft px-4 py-3 text-sm font-medium text-atencao">
                  <span className="flex items-center gap-3"><span aria-hidden className="size-2 rounded-full bg-current" />{a.texto.replace(/\.$/, "")}</span>
                  <a href={a.link} className="inline-flex h-8 items-center rounded-md border border-current px-3 text-[13px]">Abrir</a>
                </div>
              ))}
            </div>
          )}
          <Placar p={p} />
          <Ultimos90 p={p} />
          <nav className="navcanais" aria-label="Canais">
            <span>Ir para</span>
            {CANAIS.map(([id, nome]) => <a key={id} href={`#c-${id}`} aria-current={noAr === id}>{nome}</a>)}
          </nav>
          <SecaoCanal id="site"><CanalSite p={p} /></SecaoCanal>
          <SecaoCanal id="busca"><CanalBusca p={p} /></SecaoCanal>
          <SecaoCanal id="perfil"><CanalPerfil p={p} hoje={hoje} /></SecaoCanal>
          <SecaoCanal id="instagram"><CanalInstagram p={p} hoje={hoje} /></SecaoCanal>
          <SecaoCanal id="teste"><CanalTeste secao={dados.secoes.find((s) => s.chave === "reels_teste")} /></SecaoCanal>
          <SecaoCanal id="linkedin"><CanalLinkedin p={p} /></SecaoCanal>
          <SecaoCanal id="tiktok"><CanalTiktok p={p} /></SecaoCanal>
          <SecaoCanal id="blog"><CanalBlog p={p} /></SecaoCanal>
        </div>
      )}
    </AppShell>
  );
}
