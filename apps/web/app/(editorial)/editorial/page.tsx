"use client";

import { useCallback, useEffect, useMemo, useState } from "react";
import { CalendarDays, Rows3, type LucideIcon } from "lucide-react";
import { cn } from "@/lib/utils";
import { PecaViewerSheet } from "../_components/peca-viewer-sheet";
import { VistaDias } from "../_components/vista-dias";
import { VistaFeed } from "../_components/vista-feed";
import { agruparPorDia, diaInicial, isoDe, nomeDoDia, tituloCurto, type Dia } from "../_lib/agrupar";
import { listarPautasEditorial, listarTodasPecas } from "../_lib/editorial-api";
import type { ContentPieceEditorial, PautaEditorial } from "../_lib/types";

// Editorial (celular da Dra.), 01/12/2026: duas formas de ver, que a Jessica escolheu manter.
// Dias = faixa de dias + artes em grade; Feed = as peças em sequência, do tamanho do Instagram.

type Vista = "dias" | "feed";
const VISTAS: { id: Vista; rotulo: string; icone: LucideIcon }[] = [
  { id: "dias", rotulo: "Dias", icone: CalendarDays },
  { id: "feed", rotulo: "Feed", icone: Rows3 },
];
const CHAVE = "editorial-vista";

function dataISO(offsetDias: number): string {
  const d = new Date();
  d.setDate(d.getDate() + offsetDias);
  return isoDe(d);
}

export default function EditorialPage() {
  const [pautas, setPautas] = useState<PautaEditorial[]>([]);
  const [pecas, setPecas] = useState<ContentPieceEditorial[]>([]);
  const [carregando, setCarregando] = useState(true);
  const [erro, setErro] = useState(false);
  const [vista, setVista] = useState<Vista>("dias");
  const [dia, setDia] = useState<string | null>(null);
  const [aberta, setAberta] = useState<ContentPieceEditorial | null>(null);
  const [hoje] = useState(() => new Date());

  const carregar = useCallback(async () => {
    setCarregando(true);
    setErro(false);
    try {
      const [lista, todas] = await Promise.all([listarPautasEditorial(dataISO(-30), dataISO(14)), listarTodasPecas()]);
      setPautas(lista);
      setPecas(todas);
    } catch {
      setErro(true);
    } finally {
      setCarregando(false);
    }
  }, []);

  useEffect(() => {
    carregar();
    try {
      const salva = localStorage.getItem(CHAVE);
      if (salva === "dias" || salva === "feed") setVista(salva);
    } catch {
      /* sem armazenamento */
    }
  }, [carregar]);

  const dias: Dia<ContentPieceEditorial>[] = useMemo(() => agruparPorDia(pautas, pecas), [pautas, pecas]);
  const diaAtual = dia ?? diaInicial(dias, hoje);

  function escolher(v: Vista) {
    setVista(v);
    try {
      localStorage.setItem(CHAVE, v);
    } catch {
      /* sem armazenamento */
    }
  }

  function atualizar(p: ContentPieceEditorial) {
    setPecas((lista) => lista.map((x) => (x.id === p.id ? p : x)));
    setAberta((a) => (a && a.id === p.id ? p : a));
  }

  const abertaInfo = aberta ? dias.flatMap((d) => d.pecas.map((x) => ({ ...x, data: d.data }))).find((x) => x.peca.id === aberta.id) : null;
  const hojeTexto = hoje.toLocaleDateString("pt-BR", { weekday: "long", day: "numeric", month: "long" });

  return (
    <>
      <header className="editorial-cab">
        <div className="editorial-cab-dentro">
          <div className="min-w-0">
            <h1 className="font-display text-2xl font-semibold leading-[30px] tracking-[-0.015em]">Editorial</h1>
            <p className="m-0 text-[13px] text-ink-muted first-letter:uppercase">{hojeTexto}</p>
          </div>
          <div role="tablist" aria-label="Forma de ver" className="inline-flex shrink-0 rounded-md border border-line bg-surface-raised p-1">
            {VISTAS.map(({ id, rotulo, icone: Icone }) => (
              <button
                key={id}
                type="button"
                role="tab"
                aria-selected={vista === id}
                onClick={() => escolher(id)}
                className={cn(
                  "inline-flex h-8 items-center gap-1.5 rounded-sm px-3 text-sm font-medium transition-colors",
                  vista === id ? "bg-surface-sunken text-ink" : "text-ink-muted hover:text-ink",
                )}
              >
                <Icone className="size-4" strokeWidth={1.5} />
                {rotulo}
              </button>
            ))}
          </div>
        </div>
      </header>

      <main className="editorial-conteudo">
        {carregando ? (
          <p className="editorial-vazio">Carregando</p>
        ) : erro ? (
          <div className="editorial-vazio">
            Não foi possível carregar o editorial. Confira a internet e tente de novo.
            <button type="button" className="editorial-button mx-auto mt-4 max-w-[220px]" data-variant="secondary" onClick={carregar}>
              Tentar de novo
            </button>
          </div>
        ) : dias.length === 0 || !diaAtual ? (
          <p className="editorial-vazio">Nenhuma peça entre os últimos 30 dias e os próximos 14.</p>
        ) : vista === "dias" ? (
          <VistaDias dias={dias} dia={diaAtual} setDia={setDia} hoje={hoje} abrir={setAberta} />
        ) : (
          <VistaFeed dias={dias} hoje={hoje} abrir={setAberta} aoAtualizar={atualizar} />
        )}
      </main>

      {aberta && (
        <PecaViewerSheet
          peca={aberta}
          titulo={abertaInfo ? tituloCurto(abertaInfo.pauta.titulo) : undefined}
          quando={abertaInfo ? `${nomeDoDia(abertaInfo.data, hoje)}${abertaInfo.hora ? ` às ${abertaInfo.hora}` : ""}` : undefined}
          onFechar={() => setAberta(null)}
          onAtualizar={atualizar}
        />
      )}
    </>
  );
}
