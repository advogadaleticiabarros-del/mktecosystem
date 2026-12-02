"use client";

/* A peça aberta: a mesma em todas as vistas. Na vista Aprovar ela fica na página; nas outras abre no painel ao lado
   (PainelLateral), sem sair do lugar. Aprovar, pedir ajuste, mudar a data (o editorial de criacao/programar.tsx),
   baixar, legenda e primeiro comentário. */
import { useEffect, useState } from "react";
import { createPortal } from "react-dom";
import { CalendarDays, Check, ChevronLeft, ChevronRight, Download, Loader2, MessageSquareText, X } from "lucide-react";
import { aprovarPeca, pedirAlteracaoPeca } from "@/lib/pecas";
import { Badge } from "@/components/ui/badge";
import { Button, buttonVariants } from "@/components/ui/button";
import { cn } from "@/lib/utils";
import { BotaoBaixar, Programar } from "../criacao/programar";
import { TIPOS, midia, quando, rotuloStatus, titulo, type Pauta, type Peca } from "./dados";

type Props = {
  peca: Peca;
  pautas: Record<string, Pauta>;
  onAtualizar: (p: Peca) => void;
  /** Chamado depois de aprovar; a vista Aprovar usa para ir à próxima. */
  onAprovada?: (p: Peca) => void;
  rotuloAprovar?: string;
  /** Depois de mudar a data: relê as peças e o calendário. */
  onDataMudou?: () => void;
};

export function DetalhePeca({ peca, pautas, onAtualizar, onAprovada, rotuloAprovar = "Aprovar", onDataMudou }: Props) {
  const [slide, setSlide] = useState(0);
  const [escrevendo, setEscrevendo] = useState(false);
  const [mudandoData, setMudandoData] = useState(false);
  const [pedido, setPedido] = useState("");
  const [salvando, setSalvando] = useState(false);
  const [erro, setErro] = useState<string | null>(null);
  const [aviso, setAviso] = useState<string | null>(null);

  useEffect(() => {
    setSlide(0);
    setEscrevendo(false);
    setMudandoData(false);
    setPedido("");
    setErro(null);
    setAviso(null);
  }, [peca.id]);

  const m = midia(peca);
  const imagens = m.tipo === "imagens" ? m.urls : [];
  const legenda = String(peca.corpo.legenda ?? peca.corpo.texto ?? "");
  const comentario = String(peca.corpo.primeiro_comentario ?? "");
  const ajuste = peca.corpo.pedido_alteracao as { texto?: string } | undefined;
  const html = typeof peca.corpo.html === "string" ? peca.corpo.html : null;
  const aberta = peca.status === "rascunho" || peca.status === "ajuste";

  async function aprovar(): Promise<boolean> {
    setSalvando(true);
    setErro(null);
    try {
      const p = await aprovarPeca<Peca>(peca.id);
      onAtualizar(p);
      onAprovada?.(p);
      return true;
    } catch {
      setErro("Não foi possível aprovar. Tente de novo.");
      return false;
    } finally {
      setSalvando(false);
    }
  }

  async function pedirAjuste() {
    setSalvando(true);
    setErro(null);
    try {
      onAtualizar(await pedirAlteracaoPeca<Peca>(peca.id, peca.corpo, pedido));
      setEscrevendo(false);
      setPedido("");
    } catch {
      setErro("Não foi possível enviar o pedido. Tente de novo.");
    } finally {
      setSalvando(false);
    }
  }

  return (
    <div className="flex flex-col gap-4">
      <div>
        <div className="flex flex-wrap items-center gap-1.5">
          <Badge variant="secondary">{TIPOS[peca.tipo] ?? peca.tipo}</Badge>
          <Badge variant={aberta ? "outline" : "default"}>{rotuloStatus(peca)}</Badge>
          <span className="text-sm text-muted-foreground">{quando(peca)}</span>
        </div>
        <h3 className="mt-2 font-display text-lg font-semibold leading-snug">{titulo(peca, pautas)}</h3>
      </div>

      {m.tipo === "video" && (
        <video
          key={m.url}
          src={m.url}
          controls
          playsInline
          preload="metadata"
          className="mx-auto max-h-[60vh] w-auto rounded-xl bg-black"
          style={{ aspectRatio: "9 / 16" }}
        />
      )}
      {imagens.length > 0 && (
        <div>
          {/* eslint-disable-next-line @next/next/no-img-element */}
          <img
            src={imagens[slide]}
            alt={`${TIPOS[peca.tipo] ?? peca.tipo} ${slide + 1}`}
            className="mx-auto max-h-[70vh] w-auto max-w-full rounded-xl border border-border bg-muted object-contain"
            style={{ aspectRatio: "4 / 5" }}
          />
          {imagens.length > 1 && (
            <div className="mt-2 flex items-center justify-center gap-3">
              <Button variant="outline" size="icon-sm" disabled={slide === 0} onClick={() => setSlide((s) => s - 1)} aria-label="Página anterior">
                <ChevronLeft />
              </Button>
              <span className="text-xs text-muted-foreground tabular-nums">
                {slide + 1} / {imagens.length}
              </span>
              <Button
                variant="outline"
                size="icon-sm"
                disabled={slide === imagens.length - 1}
                onClick={() => setSlide((s) => s + 1)}
                aria-label="Próxima página"
              >
                <ChevronRight />
              </Button>
            </div>
          )}
        </div>
      )}

      {peca.status === "ajuste" && ajuste?.texto && (
        <p className="rounded-lg border border-amber-300 bg-amber-50 p-3 text-sm text-amber-950">
          <span className="font-semibold">Ajuste pedido:</span> “{ajuste.texto}”
        </p>
      )}

      {peca.status !== "publicado" &&
        (escrevendo ? (
          <div className="flex flex-col gap-2">
            <textarea
              autoFocus
              rows={3}
              value={pedido}
              onChange={(e) => setPedido(e.target.value)}
              placeholder="O que você quer ajustar? Ex.: trocar a foto, mudar o título, cortar um trecho do vídeo."
              className="w-full rounded-md border border-border bg-background p-3 text-sm outline-none focus:border-primary"
            />
            <div className="flex gap-2">
              <Button variant="outline" className="flex-1" disabled={salvando} onClick={() => setEscrevendo(false)}>
                Cancelar
              </Button>
              <Button className="flex-1" disabled={salvando || !pedido.trim()} onClick={pedirAjuste}>
                {salvando && <Loader2 className="animate-spin" />}
                Enviar pedido de ajuste
              </Button>
            </div>
          </div>
        ) : (
          <div className="flex flex-wrap gap-2">
            {aberta && (
              <Button disabled={salvando} onClick={aprovar} className="flex-1">
                {salvando ? <Loader2 className="animate-spin" /> : <Check />}
                {rotuloAprovar}
              </Button>
            )}
            <Button variant="outline" disabled={salvando} onClick={() => setEscrevendo(true)}>
              <MessageSquareText /> Pedir ajuste
            </Button>
            <Button variant={mudandoData ? "secondary" : "outline"} onClick={() => setMudandoData((v) => !v)}>
              <CalendarDays /> {peca.status === "aprovado" ? "Mudar data" : "Escolher data"}
            </Button>
            {imagens.length > 0 && <BotaoBaixar id={peca.id} onErro={setErro} />}
            {m.tipo === "video" && (
              <a href={m.url} download className={buttonVariants({ variant: "outline" })}>
                <Download /> Baixar
              </a>
            )}
          </div>
        ))}
      {erro && <p className="text-sm text-destructive">{erro}</p>}
      {aviso && <p className="text-sm text-primary">{aviso}</p>}

      {mudandoData && peca.status !== "publicado" && (
        <Programar
          peca={{ id: peca.id, rotulo: titulo(peca, pautas), aprovada: peca.status === "aprovado" }}
          aprovarDepois={aprovar}
          onPronto={(msg) => {
            setAviso(msg);
            setMudandoData(false);
            onDataMudou?.();
          }}
        />
      )}

      {html && (
        <details className="rounded-lg bg-muted/40 p-3">
          <summary className="cursor-pointer text-sm font-semibold">Ler o artigo</summary>
          {/* HTML do próprio artigo (escrito por nós e salvo no Orbit), para revisar antes de publicar */}
          <div
            className="mt-3 space-y-3 text-sm text-muted-foreground [&_h2]:pt-2 [&_h2]:font-display [&_h2]:text-base [&_h2]:font-semibold [&_h2]:text-foreground [&_h3]:font-semibold [&_h3]:text-foreground [&_strong]:text-foreground [&_table]:w-full [&_td]:border [&_td]:border-border [&_td]:p-2 [&_th]:border [&_th]:border-border [&_th]:p-2 [&_th]:text-left [&_ul]:list-disc [&_ul]:pl-5"
            dangerouslySetInnerHTML={{ __html: html }}
          />
        </details>
      )}
      {legenda && <Bloco titulo="Legenda" texto={legenda} />}
      {comentario && <Bloco titulo="Primeiro comentário" texto={comentario} />}
    </div>
  );
}

function Bloco({ titulo: t, texto }: { titulo: string; texto: string }) {
  return (
    <div>
      <p className="mb-1 text-sm font-semibold">{t}</p>
      <p className="whitespace-pre-line text-sm text-muted-foreground">{texto}</p>
    </div>
  );
}

/** O painel que abre ao lado, por cima da vista; Esc ou clique fora fecha. */
export function PainelLateral({ peca, onFechar, ...resto }: Omit<Props, "peca"> & { peca: Peca | null; onFechar: () => void }) {
  useEffect(() => {
    if (!peca) return;
    const tecla = (e: KeyboardEvent) => e.key === "Escape" && onFechar();
    window.addEventListener("keydown", tecla);
    return () => window.removeEventListener("keydown", tecla);
  }, [peca, onFechar]);

  if (!peca || typeof document === "undefined") return null;
  return createPortal(
    <div className="fixed inset-0 z-50 flex justify-end bg-black/40" onClick={onFechar}>
      <aside
        role="dialog"
        aria-label="Peça"
        className={cn(
          "h-full w-full max-w-[480px] overflow-y-auto bg-card p-5 shadow-xl",
          "animate-in slide-in-from-right duration-200",
        )}
        onClick={(e) => e.stopPropagation()}
      >
        <div className="mb-2 flex justify-end">
          <Button variant="ghost" size="icon-sm" onClick={onFechar} aria-label="Fechar">
            <X />
          </Button>
        </div>
        <DetalhePeca peca={peca} {...resto} />
      </aside>
    </div>,
    document.body,
  );
}
