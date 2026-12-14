"use client";

import { useEffect, useState } from "react";
import { Check, Copy, ExternalLink } from "lucide-react";
import { AppShell } from "@/components/app-shell";
import { Button } from "@/components/ui/button";
import { apiFetch } from "@/lib/api";
import { useEu } from "@/lib/cliente";
import { FILTROS, FUNDO, textoDoPedido, type Inspiracao } from "@/lib/inspiracoes";
import { cn } from "@/lib/utils";

/* Inspirações: estilos de vídeo com prévia e pedido pronto para copiar (pedido da Jessica, 14/12/2026).
   Quem cadastra é o Claude do projeto de cada cliente, pelo conector; cada conta vê só o próprio catálogo. */

/** A prévia só abre com login, e <video src> não manda o token: o vídeo é baixado e tocado da memória. */
function Previa({ item }: { item: Inspiracao }) {
  const [src, setSrc] = useState("");
  const [falhou, setFalhou] = useState(false);
  const [parado, setParado] = useState(false);

  useEffect(() => {
    setParado(window.matchMedia("(prefers-reduced-motion: reduce)").matches);
    if (!item.tem_previa) return;
    let vivo = true;
    let url = "";
    apiFetch(`/inspiracoes/${item.codigo}/previa`)
      .then(async (r) => {
        if (!r.ok) throw new Error(String(r.status));
        const video = await r.blob();
        if (!vivo) return;
        url = URL.createObjectURL(video);
        setSrc(url);
      })
      .catch(() => vivo && setFalhou(true));
    return () => {
      vivo = false;
      if (url) URL.revokeObjectURL(url);
    };
  }, [item.codigo, item.tem_previa]);

  const moldura = "aspect-[9/16] w-full max-w-[200px] rounded-md bg-surface-sunken";
  if (!src) {
    return (
      <div className={cn(moldura, "grid place-items-center px-3 text-center text-[13px] text-ink-muted")}>
        {falhou ? "Não consegui abrir a prévia." : item.tem_previa ? "Carregando…" : "Sem prévia"}
      </div>
    );
  }
  return (
    <video
      src={src}
      muted
      loop
      playsInline
      controls
      autoPlay={!parado}
      className={cn(moldura, "object-cover")}
      aria-label={`Prévia do estilo ${item.nome}`}
    />
  );
}

export default function InspiracoesPage() {
  const eu = useEu();
  const [itens, setItens] = useState<Inspiracao[] | null>(null);
  const [erro, setErro] = useState("");
  const [filtro, setFiltro] = useState("todos");
  const [copiado, setCopiado] = useState("");

  useEffect(() => {
    if (!eu) return;
    let vivo = true;
    apiFetch("/inspiracoes")
      .then(async (r) => {
        if (!r.ok) throw new Error(String(r.status));
        const lista = await r.json();
        if (vivo) setItens(lista);
      })
      .catch(() => vivo && setErro("Não consegui carregar as inspirações deste cliente."));
    return () => {
      vivo = false;
    };
  }, [eu]);

  async function copiar(item: Inspiracao) {
    setErro("");
    try {
      await navigator.clipboard.writeText(textoDoPedido(item, eu?.cliente.nome ?? "a marca"));
      setCopiado(item.codigo);
      setTimeout(() => setCopiado((atual) => (atual === item.codigo ? "" : atual)), 2000);
    } catch {
      setErro("O navegador não deixou copiar. Libere a área de transferência e tente de novo.");
    }
  }

  const visiveis = itens?.filter(FILTROS.find((f) => f.id === filtro)!.passa) ?? [];

  return (
    <AppShell
      title="Inspirações"
      description="Escolha um estilo, copie o pedido, complete com o assunto e mande para a edição."
    >
      {erro && <p role="alert" className="mb-4 rounded-md bg-erro-soft px-4 py-3 text-sm text-erro">{erro}</p>}

      {itens?.length === 0 && (
        <div className="mx-auto max-w-xl rounded-lg border border-dashed border-line px-6 py-12 text-center">
          <p className="text-[15px] font-medium text-ink">Nenhuma inspiração cadastrada para {eu?.cliente.nome}.</p>
          <p className="mt-2 text-[13px] text-ink-muted">
            Mande o link de um vídeo ao Claude no projeto deste cliente e peça para colocar nas Inspirações.
          </p>
        </div>
      )}

      {itens && itens.length > 0 && (
        <div className="grid gap-6">
          <div className="flex flex-wrap gap-2" role="group" aria-label="Filtrar estilos">
            {FILTROS.map((f) => (
              <Button
                key={f.id}
                variant={filtro === f.id ? "default" : "outline"}
                aria-pressed={filtro === f.id}
                onClick={() => setFiltro(f.id)}
              >
                {f.rotulo}
              </Button>
            ))}
          </div>

          {visiveis.length === 0 && <p className="text-sm text-ink-muted">Nenhum estilo com este filtro.</p>}

          <ul className="grid gap-4 xl:grid-cols-2">
            {visiveis.map((item) => (
              <li
                key={item.codigo}
                className="grid gap-4 rounded-lg border border-line bg-surface-raised p-4 sm:grid-cols-[180px_minmax(0,1fr)]"
              >
                <Previa item={item} />
                <div className="flex min-w-0 flex-col gap-3 text-sm text-ink">
                  <div>
                    <h2 className="font-display text-lg font-semibold">{item.nome}</h2>
                    <p className="text-[13px] text-ink-muted">
                      {[item.filma ? "com pessoa filmada" : "sem filmagem", FUNDO[item.fundo], item.autor].filter(Boolean).join(" · ")}
                    </p>
                  </div>
                  <p className="font-medium">{item.resumo}</p>
                  {item.tracos.length > 0 && (
                    <ul className="grid list-disc gap-1 pl-5 text-ink-muted">
                      {item.tracos.map((t) => (
                        <li key={t}>{t}</li>
                      ))}
                    </ul>
                  )}
                  {item.adaptacao && (
                    <p>
                      <strong className="font-semibold">Para {eu?.cliente.nome}:</strong> {item.adaptacao}
                    </p>
                  )}
                  {item.cuidado && (
                    <p className="rounded-md bg-surface-sunken px-3 py-2">
                      <strong className="font-semibold">Cuidado:</strong> {item.cuidado}
                    </p>
                  )}
                  <div className="mt-auto flex flex-wrap items-center gap-4 pt-1">
                    <Button onClick={() => copiar(item)}>
                      {copiado === item.codigo ? (
                        <Check data-icon="inline-start" strokeWidth={1.5} />
                      ) : (
                        <Copy data-icon="inline-start" strokeWidth={1.5} />
                      )}
                      <span aria-live="polite">{copiado === item.codigo ? "Copiado" : "Copiar pedido"}</span>
                    </Button>
                    {item.link && (
                      <a
                        href={item.link}
                        target="_blank"
                        rel="noopener noreferrer"
                        className="inline-flex items-center gap-1.5 text-[13px] text-cobre-texto hover:underline"
                      >
                        Ver original
                        <ExternalLink className="size-3.5" strokeWidth={1.5} />
                      </a>
                    )}
                  </div>
                </div>
              </li>
            ))}
          </ul>
        </div>
      )}
    </AppShell>
  );
}
