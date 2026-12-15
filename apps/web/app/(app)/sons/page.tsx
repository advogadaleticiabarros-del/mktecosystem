"use client";

import { useEffect, useRef, useState } from "react";
import { Check, Copy, ExternalLink, Play, Square } from "lucide-react";
import { AppShell } from "@/components/app-shell";
import { Button } from "@/components/ui/button";
import { apiFetch } from "@/lib/api";
import { useEu } from "@/lib/cliente";
import { porCategoria, textoDoPedido, type Som } from "@/lib/sons";

/* Vozes e efeitos: a biblioteca de áudio da conta, para ouvir e pedir na edição (pedido da Jessica, 15/12/2026).
   Quem cadastra é o Claude do projeto de cada cliente, pelo conector; cada conta vê só a própria biblioteca. */

export default function SonsPage() {
  const eu = useEu();
  const [sons, setSons] = useState<Som[] | null>(null);
  const [erro, setErro] = useState("");
  const [tocando, setTocando] = useState("");
  const [copiado, setCopiado] = useState("");
  const player = useRef<HTMLAudioElement | null>(null);
  const baixados = useRef(new Map<string, string>());

  useEffect(() => {
    if (!eu) return;
    let vivo = true;
    apiFetch("/sons")
      .then(async (r) => {
        if (!r.ok) throw new Error(String(r.status));
        const lista = await r.json();
        if (vivo) setSons(lista);
      })
      .catch(() => vivo && setErro("Não consegui carregar a biblioteca deste cliente."));
    const urls = baixados.current;
    return () => {
      vivo = false;
      player.current?.pause();
      urls.forEach((u) => URL.revokeObjectURL(u));
      urls.clear();
    };
  }, [eu]);

  // O áudio só abre com login, e <audio src> não manda o token: baixa na primeira vez e toca da memória.
  async function ouvir(s: Som) {
    setErro("");
    player.current?.pause();
    if (tocando === s.codigo) return setTocando("");
    try {
      let url = baixados.current.get(s.codigo);
      if (!url) {
        const r = await apiFetch(`/sons/${encodeURIComponent(s.codigo)}/audio`);
        if (!r.ok) throw new Error(String(r.status));
        url = URL.createObjectURL(await r.blob());
        baixados.current.set(s.codigo, url);
      }
      const audio = new Audio(url);
      audio.onended = () => setTocando((atual) => (atual === s.codigo ? "" : atual));
      player.current = audio;
      setTocando(s.codigo);
      await audio.play();
    } catch {
      setTocando("");
      setErro(`Não consegui tocar "${s.nome}". Este navegador pode não abrir esse formato.`);
    }
  }

  async function copiar(s: Som) {
    try {
      await navigator.clipboard.writeText(textoDoPedido(s));
      setCopiado(s.codigo);
      setTimeout(() => setCopiado((atual) => (atual === s.codigo ? "" : atual)), 2000);
    } catch {
      setErro("O navegador não deixou copiar.");
    }
  }

  const vozes = sons?.filter((s) => s.tipo === "voz") ?? [];
  const efeitos = porCategoria(sons?.filter((s) => s.tipo === "efeito") ?? []);

  function Linha({ s }: { s: Som }) {
    const toca = tocando === s.codigo;
    return (
      <li className="flex items-start gap-3 rounded-lg border border-line bg-surface-raised px-4 py-3">
        <Button
          size="icon"
          variant={toca ? "default" : "outline"}
          onClick={() => ouvir(s)}
          disabled={!s.tem_audio}
          aria-label={toca ? `Parar ${s.nome}` : `Ouvir ${s.nome}`}
          title={s.tem_audio ? undefined : "Sem áudio"}
        >
          {toca ? <Square strokeWidth={1.5} /> : <Play strokeWidth={1.5} />}
        </Button>
        <div className="min-w-0 flex-1 text-sm">
          <p className="font-medium text-ink">{s.nome}</p>
          {s.quando_usar && <p className="text-ink-muted">{s.quando_usar}</p>}
          <p className="mt-1 text-[12px] text-ink-muted">
            {[s.codigo, s.credito, s.licenca].filter(Boolean).join(" · ")}
            {s.fonte && (
              <a href={s.fonte} target="_blank" rel="noopener noreferrer" className="ml-1.5 inline-flex items-center gap-1 text-cobre-texto hover:underline">
                fonte <ExternalLink className="size-3" strokeWidth={1.5} />
              </a>
            )}
          </p>
        </div>
        <Button size="sm" variant="ghost" onClick={() => copiar(s)} aria-label={`Copiar pedido de ${s.nome}`}>
          {copiado === s.codigo ? <Check data-icon="inline-start" strokeWidth={1.5} /> : <Copy data-icon="inline-start" strokeWidth={1.5} />}
          <span aria-live="polite">{copiado === s.codigo ? "Copiado" : "Copiar"}</span>
        </Button>
      </li>
    );
  }

  return (
    <AppShell title="Vozes e efeitos" description="A biblioteca de áudio dos vídeos: ouça, copie o pedido e mande para a edição.">
      {erro && <p role="alert" className="mb-4 rounded-md bg-erro-soft px-4 py-3 text-sm text-erro">{erro}</p>}

      {sons?.length === 0 && (
        <div className="mx-auto max-w-xl rounded-lg border border-dashed border-line px-6 py-12 text-center">
          <p className="text-[15px] font-medium text-ink">Nenhuma voz ou efeito cadastrado para {eu?.cliente.nome}.</p>
          <p className="mt-2 text-[13px] text-ink-muted">Peça ao Claude, no projeto deste cliente, para montar a biblioteca.</p>
        </div>
      )}

      {sons && sons.length > 0 && (
        <div className="grid gap-8">
          {vozes.length > 0 && (
            <section className="grid gap-3">
              <h2 className="font-display text-lg font-semibold text-ink">
                Vozes <span className="text-sm font-normal text-ink-muted">{vozes.length}</span>
              </h2>
              <ul className="grid gap-2 lg:grid-cols-3">{vozes.map((s) => <Linha key={s.codigo} s={s} />)}</ul>
            </section>
          )}
          {efeitos.map(({ categoria, sons: lista }) => (
            <section key={categoria} className="grid gap-3">
              <h2 className="font-display text-lg font-semibold text-ink">
                {categoria} <span className="text-sm font-normal text-ink-muted">{lista.length}</span>
              </h2>
              <ul className="grid gap-2 lg:grid-cols-2 2xl:grid-cols-3">{lista.map((s) => <Linha key={s.codigo} s={s} />)}</ul>
            </section>
          ))}
        </div>
      )}
    </AppShell>
  );
}
