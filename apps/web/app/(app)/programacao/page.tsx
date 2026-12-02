"use client";

/* Programação Editorial (pedido de 02/12/2026): um módulo só no lugar de Aprovação, Calendário editorial e Estúdio
   de criativos. Cinco vistas sobre as mesmas peças (Semana, Aprovar, Mês, Perfil, Acervo) e um painel ao lado que
   abre a peça em qualquer uma delas. A vista fica no endereço (?visao=), para os links da Visão geral, do
   Planejamento e dos endereços antigos caírem no lugar certo. */
import { useCallback, useEffect, useState } from "react";
import { Loader2 } from "lucide-react";
import { AppShell } from "@/components/app-shell";
import { cn } from "@/lib/utils";
import { VistaAcervo, FILTROS_SITUACAO } from "./acervo";
import { EditarAgendamento, type Agendamento } from "./agendamento";
import { VistaAprovar } from "./aprovar";
import { esperando, usePecas, type Peca } from "./dados";
import { PainelLateral } from "./detalhe";
import { VistaMes } from "./mes";
import { GradeInstagram } from "./perfil";
import { VistaSemana } from "./semana";

const VISOES = [
  ["semana", "Semana"],
  ["aprovar", "Aprovar"],
  ["mes", "Mês"],
  ["perfil", "Perfil"],
  ["acervo", "Acervo"],
] as const;
type Visao = (typeof VISOES)[number][0];

function lerEndereco() {
  const q = new URLSearchParams(window.location.search);
  const visao = VISOES.some(([v]) => v === q.get("visao")) ? (q.get("visao") as Visao) : "semana";
  const status = q.get("status");
  return {
    visao,
    pautaId: q.get("pautaId"),
    situacao: status && FILTROS_SITUACAO.some(([v]) => v === status) ? status : "todos",
  };
}

export default function ProgramacaoPage() {
  const { pecas, pautas, erro, atualizar, recarregar } = usePecas();
  const [visao, setVisao] = useState<Visao>("semana");
  const [pautaId, setPautaId] = useState<string | null>(null);
  const [situacao, setSituacao] = useState("todos");
  const [aberta, setAberta] = useState<string | null>(null);
  const [editando, setEditando] = useState<Agendamento | null>(null);
  const [versao, setVersao] = useState(0);

  useEffect(() => {
    const e = lerEndereco();
    setVisao(e.visao);
    setPautaId(e.pautaId);
    setSituacao(e.situacao);
  }, []);

  function trocar(v: Visao, extra: Record<string, string> = {}) {
    setVisao(v);
    const q = new URLSearchParams({ visao: v, ...extra });
    if (v === "aprovar" && pautaId && !("pautaId" in extra)) q.set("pautaId", pautaId);
    window.history.replaceState(null, "", `${window.location.pathname}?${q}`);
  }

  // Salvar no painel muda a peça na lista e avisa Semana e Mês para relerem o calendário.
  const aoAtualizar = useCallback(
    (p: Peca) => {
      atualizar(p);
      setVersao((n) => n + 1);
    },
    [atualizar],
  );
  const dataMudou = useCallback(() => {
    recarregar();
    setVersao((n) => n + 1);
  }, [recarregar]);
  const fechar = useCallback(() => setAberta(null), []);
  const abrir = useCallback((p: Peca) => setAberta(p.id), []);
  const pecaAberta = pecas?.find((p) => p.id === aberta) ?? null;
  const pendentes = (pecas ?? []).filter(esperando).length;

  return (
    <AppShell title="Programação Editorial" description="O que espera você, o que sai em cada dia e todas as peças, num lugar só">
      <div className="mb-5 flex gap-1 overflow-x-auto border-b border-border" role="tablist">
        {VISOES.map(([v, rotulo]) => (
          <button
            key={v}
            type="button"
            role="tab"
            aria-selected={visao === v}
            onClick={() => trocar(v)}
            className={cn(
              "-mb-px flex shrink-0 items-center gap-1.5 border-b-2 px-3 py-2 text-sm font-medium transition-colors",
              visao === v ? "border-[var(--brand-cobre)] text-foreground" : "border-transparent text-muted-foreground hover:text-foreground",
            )}
          >
            {rotulo}
            {v === "aprovar" && pendentes > 0 && (
              <span className="rounded-full bg-amber-100 px-1.5 text-xs text-amber-900 tabular-nums">{pendentes}</span>
            )}
          </button>
        ))}
      </div>

      {erro && <p className="mb-4 text-sm text-destructive">{erro}</p>}
      {pecas === null ? (
        !erro && (
          <div className="flex justify-center p-12">
            <Loader2 className="size-6 animate-spin text-primary" />
          </div>
        )
      ) : (
        <>
          {visao === "semana" && (
            <VistaSemana
              pecas={pecas}
              pautas={pautas}
              onAbrir={abrir}
              onEditar={setEditando}
              onAprovarEmSequencia={() => trocar("aprovar")}
              versao={versao}
            />
          )}
          {visao === "aprovar" && (
            <VistaAprovar
              pecas={pecas}
              pautas={pautas}
              onAtualizar={aoAtualizar}
              pautaId={pautaId}
              onDataMudou={dataMudou}
              onLimparPauta={() => {
                setPautaId(null);
                window.history.replaceState(null, "", `${window.location.pathname}?visao=aprovar`);
              }}
            />
          )}
          {visao === "mes" && <VistaMes pecas={pecas} pautas={pautas} onAbrir={abrir} onEditar={setEditando} versao={versao} />}
          {visao === "perfil" && <GradeInstagram />}
          {visao === "acervo" && <VistaAcervo pecas={pecas} pautas={pautas} onAbrir={abrir} situacaoInicial={situacao} />}
        </>
      )}

      <PainelLateral peca={visao === "aprovar" ? null : pecaAberta} pautas={pautas} onAtualizar={aoAtualizar} onFechar={fechar} onDataMudou={dataMudou} />
      {editando && <EditarAgendamento item={editando} onFechar={() => setEditando(null)} onSalvo={() => setVersao((n) => n + 1)} />}
    </AppShell>
  );
}
