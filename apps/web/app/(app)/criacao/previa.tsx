"use client";

/* Prévia do modelo antes de gerar (pedido de 01/12/2026: "para não fazer imagens à toa"). O Orbit desenha cada
   modelo uma vez com o texto e a foto de exemplo e guarda; a tela só mostra. A miniatura carrega quando aparece. */
import { useEffect, useRef, useState } from "react";
import { createPortal } from "react-dom";
import { Check, ChevronLeft, ChevronRight, Loader2, X } from "lucide-react";
import { apiFetch } from "@/lib/api";
import { Button } from "@/components/ui/button";
import { cn } from "@/lib/utils";

export type Previa = { imagem: string; imagens?: string[] };

const guardadas = new Map<string, Promise<Previa>>();

function buscarPrevia(id: string): Promise<Previa> {
  let p = guardadas.get(id);
  if (!p) {
    p = apiFetch(`/criacao/estilos/${id}/previa`).then(async (r) => {
      if (!r.ok) throw new Error("Prévia indisponível");
      return (await r.json()) as Previa;
    });
    p.catch(() => guardadas.delete(id)); // deixa tentar de novo depois
    guardadas.set(id, p);
  }
  return p;
}

/** Busca a prévia quando o elemento aparece na tela (família fechada não carrega nada). */
function usePrevia(id: string, ativo = true) {
  const ref = useRef<HTMLDivElement>(null);
  const [previa, setPrevia] = useState<Previa | null>(null);
  const [falhou, setFalhou] = useState(false);
  useEffect(() => {
    const el = ref.current;
    if (!el || !ativo) return;
    let vivo = true;
    const obs = new IntersectionObserver((itens) => {
      if (!itens.some((i) => i.isIntersecting)) return;
      obs.disconnect();
      buscarPrevia(id).then((p) => vivo && setPrevia(p)).catch(() => vivo && setFalhou(true));
    }, { rootMargin: "200px" });
    obs.observe(el);
    return () => { vivo = false; obs.disconnect(); };
  }, [id, ativo]);
  return { ref, previa, falhou };
}

export function Miniatura({ id, vertical, onAbrir }: { id: string; vertical?: boolean; onAbrir: () => void }) {
  const { ref, previa, falhou } = usePrevia(id);
  return (
    <div ref={ref} role="button" tabIndex={0} aria-label="Ver prévia do modelo"
      onClick={(ev) => { ev.stopPropagation(); onAbrir(); }}
      onKeyDown={(ev) => { if (ev.key === "Enter" || ev.key === " ") { ev.preventDefault(); ev.stopPropagation(); onAbrir(); } }}
      className={cn("relative shrink-0 overflow-hidden rounded-md border border-border bg-surface-sunken",
        vertical ? "h-[96px] w-[54px]" : "h-[96px] w-[72px]")}>
      {previa ? (
        // eslint-disable-next-line @next/next/no-img-element
        <img src={previa.imagem} alt="" loading="lazy" className="h-full w-full object-cover" />
      ) : (
        <span className="grid h-full w-full place-items-center text-[10px] text-muted-foreground">
          {falhou ? "sem prévia" : <Loader2 className="h-4 w-4 animate-spin" />}
        </span>
      )}
    </div>
  );
}

type Alvo = { id: string; nome: string; descricao: string; formato?: string };

export function PreviaAberta({ estilo, atual, ocupado, onUsar, onFechar }: {
  estilo: Alvo; atual: boolean; ocupado: boolean; onUsar: () => void; onFechar: () => void;
}) {
  const [previa, setPrevia] = useState<Previa | null>(null);
  const [falhou, setFalhou] = useState(false);
  const [pagina, setPagina] = useState(0);

  useEffect(() => {
    setPrevia(null); setFalhou(false); setPagina(0);
    let vivo = true;
    buscarPrevia(estilo.id).then((p) => vivo && setPrevia(p)).catch(() => vivo && setFalhou(true));
    const tecla = (ev: KeyboardEvent) => { if (ev.key === "Escape") onFechar(); };
    window.addEventListener("keydown", tecla);
    return () => { vivo = false; window.removeEventListener("keydown", tecla); };
  }, [estilo.id, onFechar]);

  const paginas = previa?.imagens ?? (previa ? [previa.imagem] : []);
  const vertical = estilo.formato === "vertical";

  // Portal: o cartão do passo tem transform/opacidade, que prenderiam a janela dentro dele
  return createPortal(
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/60 p-4" role="dialog" aria-modal="true"
      aria-label={`Prévia: ${estilo.nome}`} onClick={onFechar}>
      <div className="flex max-h-full w-full max-w-md flex-col gap-3 overflow-auto rounded-xl bg-surface p-4 shadow-xl"
        onClick={(ev) => ev.stopPropagation()}>
        <div className="flex items-start justify-between gap-2">
          <div>
            <h3 className="text-sm font-semibold">{estilo.nome}</h3>
            <p className="mt-0.5 text-xs text-muted-foreground">{estilo.descricao}</p>
          </div>
          <button type="button" onClick={onFechar} aria-label="Fechar" className="rounded p-1 hover:bg-muted"><X className="h-4 w-4" /></button>
        </div>

        <div className={cn("relative mx-auto w-full overflow-hidden rounded-lg border border-border bg-surface-sunken",
          vertical ? "aspect-[9/16] max-w-[260px]" : "aspect-[3/4]")}>
          {paginas.length > 0 ? (
            // eslint-disable-next-line @next/next/no-img-element
            <img src={paginas[pagina]} alt={`Exemplo do modelo ${estilo.nome}`} className="h-full w-full object-cover" />
          ) : (
            <div className="grid h-full place-items-center p-6 text-center text-xs text-muted-foreground">
              {falhou ? "Não deu para mostrar a prévia agora." : (
                <span className="flex flex-col items-center gap-2"><Loader2 className="h-5 w-5 animate-spin" />
                  Desenhando o exemplo (só na primeira vez, leva alguns segundos).</span>
              )}
            </div>
          )}
          {paginas.length > 1 && (
            <>
              <button type="button" aria-label="Página anterior" disabled={pagina === 0} onClick={() => setPagina((p) => p - 1)}
                className="absolute left-2 top-1/2 -translate-y-1/2 rounded-full bg-black/50 p-1.5 text-white disabled:opacity-30">
                <ChevronLeft className="h-4 w-4" /></button>
              <button type="button" aria-label="Próxima página" disabled={pagina === paginas.length - 1} onClick={() => setPagina((p) => p + 1)}
                className="absolute right-2 top-1/2 -translate-y-1/2 rounded-full bg-black/50 p-1.5 text-white disabled:opacity-30">
                <ChevronRight className="h-4 w-4" /></button>
              <span className="absolute bottom-2 left-1/2 -translate-x-1/2 rounded bg-black/50 px-2 text-[11px] text-white">
                {pagina + 1} de {paginas.length}</span>
            </>
          )}
        </div>
        <p className="text-[11px] text-muted-foreground">Texto e foto de exemplo. A sua peça sai com o texto e a foto do tema.</p>

        <div className="flex gap-2">
          <Button onClick={onUsar} disabled={ocupado || atual} className="flex-1">
            <Check /> {atual ? "Este é o modelo escolhido" : "Usar este modelo"}
          </Button>
          <Button variant="outline" onClick={onFechar}>Voltar</Button>
        </div>
      </div>
    </div>,
    document.body,
  );
}
