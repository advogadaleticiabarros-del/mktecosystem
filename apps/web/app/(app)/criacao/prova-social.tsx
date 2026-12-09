"use client";

/* Prova social (pedido de 09/12/2026): avaliações de 4 e 5 estrelas do Google viram peça de feed ou de Stories,
   nas cores e fontes da conta. O texto vem do Google pelo servidor; aqui só se escolhe a avaliação e o formato. */
import { useEffect, useState } from "react";
import Link from "next/link";
import { Loader2, Quote, Star } from "lucide-react";
import { apiFetch } from "@/lib/api";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { cn } from "@/lib/utils";

type AvaliacaoProva = { name: string; autor: string; nota: number; comentario: string; criada_em: string | null };
type Lista = { avaliacoes: AvaliacaoProva[]; atualizado_em: string | null; bloqueada: boolean; motivo: string };

export function ProvaSocial<P>({ marcada, ocupado, onProduzir }: {
  marcada: string | null; // /criacao?avaliacao=<name>: veio do botão da tela Google e site
  ocupado: boolean;
  onProduzir: (avaliacao: string, formato: "feed" | "stories") => Promise<P | undefined>;
}) {
  const [lista, setLista] = useState<Lista | null>(null);
  const [aberto, setAberto] = useState(!!marcada);
  const [fazendo, setFazendo] = useState<string | null>(null);
  const [todas, setTodas] = useState(false);

  useEffect(() => {
    apiFetch("/criacao/prova-social/avaliacoes")
      .then((r) => (r.ok ? r.json() : null))
      .then((d: Lista | null) => setLista(d))
      .catch(() => setLista(null));
  }, []);

  if (!lista) return null;
  const ordenadas = marcada
    ? [...lista.avaliacoes].sort((a, b) => Number(b.name === marcada) - Number(a.name === marcada))
    : lista.avaliacoes;
  const visiveis = todas ? ordenadas : ordenadas.slice(0, 6);

  async function produzir(name: string, formato: "feed" | "stories") {
    setFazendo(`${name}|${formato}`);
    try { await onProduzir(name, formato); } finally { setFazendo(null); }
  }

  return (
    <Card className="mb-4 p-4 hover:translate-y-0">
      <button type="button" onClick={() => setAberto(!aberto)} aria-expanded={aberto}
        className="flex w-full flex-wrap items-center justify-between gap-2 text-left">
        <span className="flex items-center gap-2 text-base font-semibold"><Quote className="h-4 w-4" /> Prova social</span>
        <span className="text-xs text-muted-foreground">
          {lista.avaliacoes.length} {lista.avaliacoes.length === 1 ? "avaliação boa" : "avaliações boas"} no Google · {aberto ? "fechar" : "abrir"}
        </span>
      </button>
      {aberto && (
        <div className="mt-3 space-y-3">
          <p className="text-xs text-muted-foreground">
            Escolha uma avaliação de 4 ou 5 estrelas e o formato. A arte sai nas cores e fontes da marca, com as palavras
            da pessoa (nome curto, ex.: &quot;Mariana S.&quot;), e a legenda vem pronta para revisar.
          </p>
          {lista.bloqueada && (
            <p className="rounded-lg border border-destructive/30 bg-destructive/10 p-3 text-sm text-destructive">
              {lista.motivo} Dá para gerar e ver a arte, mas a aprovação e a publicação ficam travadas.
            </p>
          )}
          {!lista.avaliacoes.length ? (
            <p className="rounded-lg border border-dashed border-border px-4 py-6 text-center text-sm text-muted-foreground">
              Nenhuma avaliação de 4 ou 5 estrelas com texto no último painel do Google.{" "}
              <Link href="/presenca#avaliacoes" className="text-primary hover:underline">Abrir Google e site</Link>
            </p>
          ) : (
            <ul className="grid gap-2 md:grid-cols-2 2xl:grid-cols-3">
              {visiveis.map((a) => (
                <li key={a.name} className={cn("flex flex-col gap-2 rounded-lg border p-3 text-sm",
                  a.name === marcada ? "border-primary bg-primary/5" : "border-border")}>
                  <div className="flex items-center justify-between gap-2">
                    <b className="font-medium">{a.autor}</b>
                    <span className="inline-flex gap-0.5" aria-label={`Nota ${a.nota} de 5`}>
                      {Array.from({ length: 5 }).map((_, i) => (
                        <Star key={i} className={cn("h-3 w-3", i < a.nota ? "fill-current" : "text-muted-foreground/40")} />))}
                    </span>
                  </div>
                  <p className="line-clamp-4 text-muted-foreground">{a.comentario}</p>
                  <div className="mt-auto flex gap-2">
                    {(["feed", "stories"] as const).map((f) => (
                      <Button key={f} size="xs" variant={f === "feed" ? "default" : "outline"} disabled={ocupado || !!fazendo}
                        onClick={() => produzir(a.name, f)}>
                        {fazendo === `${a.name}|${f}` && <Loader2 className="animate-spin" />}
                        {f === "feed" ? "Produzir para o feed" : "Produzir para Stories"}
                      </Button>
                    ))}
                  </div>
                </li>
              ))}
            </ul>
          )}
          {ordenadas.length > 6 && (
            <button type="button" onClick={() => setTodas(!todas)} className="text-xs text-primary hover:underline">
              {todas ? "Mostrar menos" : `Ver todas (${ordenadas.length})`}</button>
          )}
          {fazendo && <p className="text-xs text-muted-foreground">Escrevendo a legenda e desenhando. Leva uns 20 segundos.</p>}
        </div>
      )}
    </Card>
  );
}
