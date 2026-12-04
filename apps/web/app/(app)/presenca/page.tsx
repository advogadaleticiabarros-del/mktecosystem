"use client";

import { useCallback, useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { Loader2, RefreshCw } from "lucide-react";
import { apiFetch } from "@/lib/api";
import { AppShell } from "@/components/app-shell";
import { Button } from "@/components/ui/button";
import { cn } from "@/lib/utils";
import { AbaMelhorias, AbaResumo, AbaSite } from "./_components/abas-leitura";
import { AbaBuscas } from "./_components/aba-buscas";
import { AbaAvaliacoes, AbaPosts } from "./_components/abas-gestao";
import { AbaPerfil } from "./_components/aba-perfil";
import { Aviso } from "./_components/comuns";
import { lerErro, type Aba, type Recomendacao, type RespostaPainel } from "./_components/tipos";

const ABAS: { chave: Aba; rotulo: string }[] = [
  { chave: "resumo", rotulo: "Resumo" },
  { chave: "melhorias", rotulo: "Melhorias" },
  { chave: "perfil", rotulo: "Perfil" },
  { chave: "avaliacoes", rotulo: "Avaliações" },
  { chave: "posts", rotulo: "Posts" },
  { chave: "buscas", rotulo: "Buscas" },
  { chave: "site", rotulo: "Site e IAs" },
];

function atualizadoEm(iso: string) {
  const d = new Date(iso);
  const hoje = new Date();
  const ontem = new Date(hoje);
  ontem.setDate(hoje.getDate() - 1);
  const hora = d.toLocaleTimeString("pt-BR", { hour: "2-digit", minute: "2-digit" });
  if (d.toDateString() === hoje.toDateString()) return `hoje às ${hora}`;
  if (d.toDateString() === ontem.toDateString()) return `ontem às ${hora}`;
  return `${d.toLocaleDateString("pt-BR", { day: "2-digit", month: "2-digit" })} às ${hora}`;
}

export default function PresencaPage() {
  const router = useRouter();
  const [dados, setDados] = useState<RespostaPainel | null>(null);
  const [aba, setAba] = useState<Aba>("resumo");
  const [atualizando, setAtualizando] = useState(false);
  const [erro, setErro] = useState<string | null>(null);

  const carregar = useCallback(async () => {
    const resp = await apiFetch("/presenca");
    if (resp.status === 401) return router.push("/login");
    if (resp.ok) setDados(await resp.json());
  }, [router]);

  const atualizar = useCallback(async () => {
    setAtualizando(true);
    setErro(null);
    try {
      const resp = await apiFetch("/presenca/atualizar", { method: "POST" });
      if (!resp.ok) setErro((await lerErro(resp)).mensagem);
      else setDados(await resp.json());
    } finally {
      setAtualizando(false);
    }
  }, []);

  useEffect(() => {
    const inicial = window.location.hash.replace("#", "") as Aba;
    if (ABAS.some((a) => a.chave === inicial)) setAba(inicial);
    carregar();
  }, [carregar]);

  function irPara(nova: Aba) {
    setAba(nova);
    window.history.replaceState(null, "", `#${nova}`);
    window.scrollTo({ top: 0, behavior: "smooth" });
  }

  async function marcar(chave: string, status: Recomendacao["status"]) {
    setDados((d) => d && { ...d, recomendacoes: d.recomendacoes.map((r) => (r.chave === chave ? { ...r, status } : r)) });
    await apiFetch(`/presenca/recomendacoes/${encodeURIComponent(chave)}`, { method: "PUT", body: JSON.stringify({ status }) });
  }

  const painel = dados?.painel;
  const pendentes = dados?.recomendacoes.filter((r) => r.status === "pendente").length ?? 0;
  const semResposta = painel?.avaliacoes?.sem_resposta ?? 0;

  return (
    <AppShell
      title="Google e site"
      description="Perfil da Empresa, avaliações, posts, busca orgânica, site e IAs"
      headerActions={
        <div className="flex flex-wrap items-center gap-3">
          {dados?.coletado_em && <span className="text-[13px] text-ink-muted">Atualizado {atualizadoEm(dados.coletado_em)}</span>}
          <Button size="sm" variant="outline" onClick={atualizar} disabled={atualizando}>
            {atualizando ? <Loader2 className="animate-spin" /> : <RefreshCw />} {atualizando ? "Buscando no Google" : "Atualizar agora"}
          </Button>
        </div>
      }
    >
      <div className="grid gap-6">
        {erro && <Aviso tom="erro">{erro}</Aviso>}

        {!dados && (
          <p className="m-0 flex items-center gap-2 text-sm text-ink-muted"><Loader2 className="size-4 animate-spin" /> Carregando</p>
        )}

        {dados && !painel && (
          <div className="grid justify-items-center gap-3 rounded-lg border border-dashed border-line-strong px-6 py-12 text-center">
            <b className="font-sans text-[17px] font-medium">Ainda não há dados do Google</b>
            <p className="m-0 max-w-[60ch] text-sm text-ink-muted">
              A primeira busca leva cerca de 1 minuto. Depois disso o Orbit atualiza sozinho toda madrugada.
            </p>
            <Button onClick={atualizar} disabled={atualizando}>
              {atualizando ? <Loader2 className="animate-spin" /> : <RefreshCw />} Buscar dados no Google
            </Button>
          </div>
        )}

        {painel && (
          <>
            <nav aria-label="Partes do Google e site" className="-mx-4 overflow-x-auto px-4 lg:-mx-8 lg:px-8">
              <div role="tablist" className="flex min-w-max gap-6 border-b border-line">
                {ABAS.map((a) => {
                  const contagem = a.chave === "melhorias" ? pendentes : a.chave === "avaliacoes" ? semResposta : 0;
                  return (
                    <button
                      key={a.chave}
                      type="button"
                      role="tab"
                      aria-selected={aba === a.chave}
                      onClick={() => irPara(a.chave)}
                      className={cn(
                        "-mb-px inline-flex h-10 items-center gap-2 whitespace-nowrap border-b-2 text-sm font-medium transition-colors",
                        aba === a.chave ? "border-ink text-ink" : "border-transparent text-ink-muted hover:text-ink",
                      )}
                    >
                      {a.rotulo}
                      {contagem > 0 && (
                        <span className="inline-grid h-5 min-w-5 place-items-center rounded-full bg-atencao-soft px-1.5 font-mono text-[11px] text-atencao" aria-label={`${contagem} pendentes`}>
                          {contagem}
                        </span>
                      )}
                    </button>
                  );
                })}
              </div>
            </nav>
            {aba === "resumo" && <AbaResumo painel={painel} irPara={irPara} pendentes={pendentes} />}
            {aba === "melhorias" && <AbaMelhorias recomendacoes={dados!.recomendacoes} marcar={marcar} irPara={irPara} />}
            {aba === "perfil" && <AbaPerfil painel={painel} recarregar={carregar} />}
            {aba === "avaliacoes" && <AbaAvaliacoes painel={painel} recarregar={carregar} />}
            {aba === "posts" && <AbaPosts painel={painel} recarregar={carregar} />}
            {aba === "buscas" && <AbaBuscas painel={painel} cliente={dados!.cliente ?? null} />}
            {aba === "site" && <AbaSite painel={painel} />}
          </>
        )}
      </div>
    </AppShell>
  );
}
