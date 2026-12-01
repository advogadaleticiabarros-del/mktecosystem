"use client";

import { useCallback, useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { CalendarDays, Columns3, ListChecks, Loader2, type LucideIcon } from "lucide-react";
import { apiFetch } from "@/lib/api";
import { AppShell } from "@/components/app-shell";
import { cn } from "@/lib/utils";
import { textoGrade } from "./_lib/datas";
import { type Acoes, type NaFila, type Situacao, Avisos, EditarVaga, Resumo } from "./_components/comum";
import { VistaTarefas } from "./_components/vista-tarefas";
import { VistaSemana } from "./_components/vista-semana";
import { VistaQuadro } from "./_components/vista-quadro";

type Vista = "tarefas" | "semana" | "quadro";
const VISTAS: { id: Vista; rotulo: string; icone: LucideIcon }[] = [
  { id: "tarefas", rotulo: "Tarefas", icone: ListChecks },
  { id: "semana", rotulo: "Semana", icone: CalendarDays },
  { id: "quadro", rotulo: "Quadro", icone: Columns3 },
];
const CHAVE_VISTA = "tiktok-vista";

export default function TiktokPage() {
  const router = useRouter();
  const [s, setS] = useState<Situacao | null>(null);
  const [falhaAoCarregar, setFalhaAoCarregar] = useState(false);
  const [vista, setVista] = useState<Vista>("tarefas");
  const [editando, setEditando] = useState<NaFila | null>(null);
  const [hoje] = useState(() => new Date());

  const carregar = useCallback(async () => {
    try {
      const r = await apiFetch("/tiktok");
      if (r.status === 401) return router.push("/login");
      if (!r.ok) throw new Error(String(r.status));
      setS(await r.json());
      setFalhaAoCarregar(false);
    } catch {
      setFalhaAoCarregar(true);
    }
  }, [router]);

  useEffect(() => {
    carregar();
    try {
      const salva = localStorage.getItem(CHAVE_VISTA) as Vista | null;
      if (salva && VISTAS.some((v) => v.id === salva)) setVista(salva);
    } catch {
      /* sem armazenamento */
    }
  }, [carregar]);

  function escolher(v: Vista) {
    setVista(v);
    try {
      localStorage.setItem(CHAVE_VISTA, v);
    } catch {
      /* sem armazenamento */
    }
  }

  const acoes: Acoes = {
    hoje,
    publicado: async (id) => {
      await apiFetch(`/tiktok/${id}/publicado`, { method: "POST" });
      await carregar();
    },
    editarVaga: (item) => setEditando(item),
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
          className={cn(
            "inline-flex h-8 items-center gap-2 rounded-sm px-3 text-sm font-medium transition-colors",
            vista === id ? "bg-surface-sunken text-ink" : "text-ink-muted hover:text-ink",
          )}
        >
          <Icone className="size-4" strokeWidth={1.5} />
          {rotulo}
        </button>
      ))}
    </div>
  );

  const descricao = s?.conectado
    ? `Conectado como ${s.nome}. ${s.grade ? `${Object.keys(s.grade).length} vídeos por semana: ${textoGrade(s.grade)}.` : ""}`
    : "Agenda própria do TikTok, sem esperar o Instagram.";

  return (
    <AppShell title="TikTok" description={descricao} headerActions={s?.conectado ? seletor : undefined}>
      {!s && !falhaAoCarregar && (
        <div className="flex items-center gap-2 text-sm text-ink-muted">
          <Loader2 className="size-4 animate-spin" /> Carregando a fila do TikTok
        </div>
      )}
      {falhaAoCarregar && (
        <div className="grid justify-items-start gap-3 rounded-md bg-erro-soft px-4 py-3 text-sm text-erro">
          Não foi possível carregar o TikTok agora. Confira a conexão e tente de novo.
          <button type="button" onClick={carregar} className="font-medium underline underline-offset-4">Tentar de novo</button>
        </div>
      )}
      {s && !s.conectado && (
        <div className="grid gap-1 rounded-lg border border-line bg-surface-raised p-6 text-sm">
          <p className="m-0 font-medium">O TikTok ainda não está conectado</p>
          <p className="m-0 text-ink-muted">Conecte no cartão do TikTok da Visão geral, entrando com a conta do TikTok da Dra.</p>
        </div>
      )}
      {s?.conectado && (
        <div className="grid gap-8">
          <div className="grid gap-4">
            <Avisos s={s} hoje={hoje} />
            {vista !== "semana" && <Resumo s={s} hoje={hoje} />}
          </div>
          {vista === "tarefas" && <VistaTarefas s={s} acoes={acoes} />}
          {vista === "semana" && <VistaSemana s={s} acoes={acoes} />}
          {vista === "quadro" && <VistaQuadro s={s} acoes={acoes} />}
        </div>
      )}
      {editando && (
        <EditarVaga
          item={editando}
          aoFechar={() => setEditando(null)}
          aoSalvar={async (vaga) => {
            await apiFetch(`/tiktok/${editando.id}/agenda`, { method: "PUT", body: JSON.stringify(vaga) });
            setEditando(null);
            await carregar();
          }}
        />
      )}
    </AppShell>
  );
}
