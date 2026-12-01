"use client";

import { useCallback, useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { Columns3, LayoutDashboard, Loader2, type LucideIcon } from "lucide-react";
import { apiFetch } from "@/lib/api";
import { AppShell } from "@/components/app-shell";
import { cn } from "@/lib/utils";
import { type Acoes, type Pauta, Gaveta } from "./_components/comum";
import { VistaPainel } from "./_components/vista-painel";
import { VistaQuadro } from "./_components/vista-quadro";

// Planejamento (01/12/2026): duas formas de ver, que a Jessica escolheu ("C principal e B secundário").
// Painel = números, origens, destaques e lista com filtros; Quadro = colunas por etapa.

type Vista = "painel" | "quadro";
const VISTAS: { id: Vista; rotulo: string; icone: LucideIcon }[] = [
  { id: "painel", rotulo: "Painel", icone: LayoutDashboard },
  { id: "quadro", rotulo: "Quadro", icone: Columns3 },
];
const CHAVE = "planejamento-vista";

export default function PlanejamentoPage() {
  const router = useRouter();
  const [pautas, setPautas] = useState<Pauta[] | null>(null);
  const [vista, setVista] = useState<Vista>("painel");
  const [aberta, setAberta] = useState<Pauta | null>(null);
  const [apurando, setApurando] = useState(false);
  const [erro, setErro] = useState<string | null>(null);

  const carregar = useCallback(async () => {
    const r = await apiFetch("/pautas");
    if (r.status === 401) return router.push("/login");
    if (r.ok) setPautas(await r.json());
    else setErro("Não foi possível carregar as pautas agora. Recarregue a página em instantes.");
  }, [router]);

  useEffect(() => {
    carregar();
    try {
      const salva = localStorage.getItem(CHAVE);
      if (salva === "painel" || salva === "quadro") setVista(salva);
    } catch {
      /* sem armazenamento */
    }
  }, [carregar]);

  function escolher(v: Vista) {
    setVista(v);
    try {
      localStorage.setItem(CHAVE, v);
    } catch {
      /* sem armazenamento */
    }
  }

  async function apurar(foco?: string) {
    setApurando(true);
    setErro(null);
    try {
      const r = foco
        ? await apiFetch("/pautas/jornalista", { method: "POST", body: JSON.stringify({ foco }) })
        : await apiFetch("/pautas/buscar", { method: "POST" });
      if (!r.ok) throw new Error();
      const novas: Pauta[] = await r.json();
      await carregar();
      if (novas[0]) setAberta(novas[0]);
      if (!novas.length) setErro("O Jornalista não encontrou nada novo e confiável desta vez. Tente outro assunto ou mais tarde.");
    } catch {
      setErro("O Jornalista não conseguiu terminar a apuração. Tente de novo em alguns minutos.");
    } finally {
      setApurando(false);
    }
  }

  const acoes: Acoes = {
    abrir: (p) => setAberta(p),
    mudarStatus: async (p, status) => {
      await apiFetch(`/pautas/${p.id}`, { method: "PATCH", body: JSON.stringify({ status }) });
      setAberta(null);
      await carregar();
    },
    gerar: async (p) => {
      if (p.status === "sugerida" || p.status === "guardada") {
        await apiFetch(`/pautas/${p.id}`, { method: "PATCH", body: JSON.stringify({ status: "aprovada" }) });
      }
      router.push(`/aprovacao?pautaId=${p.id}`);
    },
  };

  const seletor = (
    <div role="tablist" aria-label="Forma de ver" className="inline-flex rounded-md border border-line bg-surface-raised p-1">
      {VISTAS.map(({ id, rotulo, icone: Icone }) => (
        <button
          key={id}
          type="button"
          role="tab"
          aria-selected={vista === id}
          onClick={() => escolher(id)}
          className={cn("inline-flex h-8 items-center gap-2 rounded-sm px-3 text-sm font-medium transition-colors", vista === id ? "bg-surface-sunken text-ink" : "text-ink-muted hover:text-ink")}
        >
          <Icone className="size-4" strokeWidth={1.5} />
          {rotulo}
        </button>
      ))}
    </div>
  );

  return (
    <AppShell title="Planejamento" description="O Jornalista apura as notícias; você escolhe o que vira editorial" headerActions={seletor}>
      <div className="grid gap-6">
        {erro && (
          <p role="alert" className="m-0 grid grid-cols-[auto_minmax(0,1fr)] gap-3 rounded-md bg-erro-soft px-4 py-3 text-sm text-erro before:mt-1.5 before:size-2 before:rounded-full before:bg-current">
            <span>{erro}</span>
          </p>
        )}
        {!pautas ? (
          <p className="m-0 flex items-center gap-2 text-sm text-ink-muted"><Loader2 className="size-4 animate-spin" /> Carregando as pautas</p>
        ) : vista === "painel" ? (
          <VistaPainel pautas={pautas} acoes={acoes} apurando={apurando} onApurar={apurar} recarregar={carregar} />
        ) : (
          <VistaQuadro pautas={pautas} acoes={acoes} apurando={apurando} onApurar={apurar} recarregar={carregar} />
        )}
      </div>
      {aberta && <Gaveta pauta={aberta} acoes={acoes} aoFechar={() => setAberta(null)} />}
    </AppShell>
  );
}
