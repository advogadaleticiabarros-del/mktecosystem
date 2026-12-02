"use client";

/* A peça aberta: a mesma em todas as vistas. Na vista Aprovar ela fica na página; nas outras abre no painel ao lado
   (PainelLateral), sem sair do lugar. Aprovar, pedir ajuste, mudar a data (o editorial de criacao/programar.tsx),
   baixar, editar a legenda e o primeiro comentário e marcar como postada (o que era do Editorial, unificado aqui).
   Pedir ajuste de peça feita na Criação abre a Criação, onde ela escreve a correção e a IA refaz (02/12/2026);
   Reprovar tira da agenda e guarda em Reprovadas, sem apagar. */
import { useEffect, useRef, useState } from "react";
import { createPortal } from "react-dom";
import { CalendarDays, Check, CheckCheck, ChevronLeft, ChevronRight, Copy, Download, Loader2, MessageSquareText, Undo2, X, XCircle } from "lucide-react";
import { useRouter } from "next/navigation";
import { aprovarPeca, marcarPostadaPeca, pedirAlteracaoPeca, reprovarPeca, salvarTextoPeca, voltarParaAprovarPeca } from "@/lib/pecas";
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
  const router = useRouter();
  const [slide, setSlide] = useState(0);
  const [escrevendo, setEscrevendo] = useState(false);
  const [reprovando, setReprovando] = useState(false);
  const [motivo, setMotivo] = useState("");
  const [mudandoData, setMudandoData] = useState(false);
  const [pedido, setPedido] = useState("");
  const [salvando, setSalvando] = useState(false);
  const [erro, setErro] = useState<string | null>(null);
  const [aviso, setAviso] = useState<string | null>(null);

  useEffect(() => {
    setSlide(0);
    setEscrevendo(false);
    setReprovando(false);
    setMotivo("");
    setMudandoData(false);
    setPedido("");
    setErro(null);
    setAviso(null);
  }, [peca.id]);

  const m = midia(peca);
  const imagens = m.tipo === "imagens" ? m.urls : [];
  const chaveLegenda = peca.tipo === "legenda" ? "texto" : "legenda";
  const legenda = String(peca.corpo[chaveLegenda] ?? peca.corpo.legenda ?? "");
  const comentario = String(peca.corpo.primeiro_comentario ?? "");
  const ajuste = peca.corpo.pedido_alteracao as { texto?: string } | undefined;
  const html = typeof peca.corpo.html === "string" ? peca.corpo.html : null;
  const aberta = peca.status === "rascunho" || peca.status === "ajuste";
  const reprovada = peca.status === "rejeitado";
  const reprovacao = peca.corpo.reprovacao as { texto?: string } | undefined;
  // Peça feita na Criação se corrige lá, com a IA; as outras (Reels editados, peças de fora) seguem com o pedido escrito.
  const daCriacao = peca.corpo.origem === "criacao" && typeof peca.corpo.estilo === "string";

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

  async function marcarPostada() {
    setSalvando(true);
    setErro(null);
    try {
      onAtualizar(await marcarPostadaPeca<Peca>(peca.id));
    } catch {
      setErro("Não foi possível marcar como postada. Tente de novo.");
    } finally {
      setSalvando(false);
    }
  }

  async function salvarTexto(chave: string, texto: string) {
    onAtualizar(await salvarTextoPeca<Peca>(peca.id, peca.corpo, chave, texto));
  }

  async function reprovar() {
    setSalvando(true);
    setErro(null);
    try {
      onAtualizar(await reprovarPeca<Peca>(peca.id, peca.corpo, motivo));
      setReprovando(false);
      setMotivo("");
    } catch {
      setErro("Não foi possível reprovar. Tente de novo.");
    } finally {
      setSalvando(false);
    }
  }

  async function desfazerReprovacao() {
    setSalvando(true);
    setErro(null);
    try {
      onAtualizar(await voltarParaAprovarPeca<Peca>(peca.id));
    } catch {
      setErro("Não foi possível devolver para aprovação. Tente de novo.");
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
        <h3 className="mt-2 font-sans text-lg font-medium leading-snug">{titulo(peca, pautas)}</h3>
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

      {reprovada && (
        <div className="flex flex-wrap items-center justify-between gap-3 rounded-lg border border-border bg-muted/50 p-3 text-sm">
          <p>
            <span className="font-semibold">Reprovada.</span> Fora da agenda, guardada aqui.
            {reprovacao?.texto && <span className="text-muted-foreground"> Motivo: “{reprovacao.texto}”</span>}
          </p>
          <Button variant="outline" size="sm" disabled={salvando} onClick={desfazerReprovacao}>
            <Undo2 /> Voltar para aprovação
          </Button>
        </div>
      )}

      {peca.status !== "publicado" && !reprovada &&
        (reprovando ? (
          <div className="flex flex-col gap-2">
            <p className="text-sm">Reprovar esta peça? Ela sai da agenda e fica guardada em Reprovadas (nada é apagado).</p>
            <textarea
              autoFocus
              rows={2}
              value={motivo}
              onChange={(e) => setMotivo(e.target.value)}
              placeholder="Por quê? (opcional) Ex.: tema fora do momento, já falamos disso."
              className="w-full rounded-md border border-border bg-background p-3 text-sm outline-none focus:border-primary"
            />
            <div className="flex gap-2">
              <Button variant="outline" className="flex-1" disabled={salvando} onClick={() => setReprovando(false)}>
                Cancelar
              </Button>
              <Button variant="destructive" className="flex-1" disabled={salvando} onClick={reprovar}>
                {salvando ? <Loader2 className="animate-spin" /> : <XCircle />}
                Reprovar
              </Button>
            </div>
          </div>
        ) : escrevendo ? (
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
            {daCriacao ? (
              <Button variant="outline" onClick={() => router.push(`/criacao/?peca=${peca.id}`)}
                title="Abre a peça na Criação: escreva a correção e a IA refaz ali mesmo">
                <MessageSquareText /> Pedir ajuste
              </Button>
            ) : (
              <Button variant="outline" disabled={salvando} onClick={() => setEscrevendo(true)}>
                <MessageSquareText /> Pedir ajuste
              </Button>
            )}
            <Button variant={mudandoData ? "secondary" : "outline"} onClick={() => setMudandoData((v) => !v)}>
              <CalendarDays /> {peca.status === "aprovado" ? "Mudar data" : "Escolher data"}
            </Button>
            {peca.status === "aprovado" && (
              <Button variant="outline" disabled={salvando} onClick={marcarPostada} title="Para quando você postou à mão, fora do Orbit">
                <CheckCheck /> Marcar como postado
              </Button>
            )}
            {imagens.length > 0 && <BotaoBaixar id={peca.id} onErro={setErro} />}
            <Button variant="ghost" disabled={salvando} onClick={() => setReprovando(true)} className="text-destructive hover:text-destructive">
              <XCircle /> Reprovar
            </Button>
            {m.tipo === "video" && (
              <a href={m.url} download className={buttonVariants({ variant: "outline" })}>
                <Download /> Baixar
              </a>
            )}
          </div>
        ))}
      {erro && <p className="text-sm text-destructive">{erro}</p>}
      {aviso && <p className="text-sm text-primary">{aviso}</p>}

      {mudandoData && peca.status !== "publicado" && !reprovada && (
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
      {peca.status === "publicado" || reprovada ? (
        <>
          {legenda && <Bloco titulo="Legenda" texto={legenda} />}
          {comentario && <Bloco titulo="Primeiro comentário" texto={comentario} />}
        </>
      ) : (
        !html && (
          <>
            <TextoEditavel key={`${peca.id}-l`} titulo="Legenda" valor={legenda} onSalvar={(t) => salvarTexto(chaveLegenda, t)} />
            {(comentario || COM_COMENTARIO.includes(peca.tipo)) && (
              <TextoEditavel key={`${peca.id}-c`} titulo="Primeiro comentário" valor={comentario} onSalvar={(t) => salvarTexto("primeiro_comentario", t)} />
            )}
          </>
        )
      )}
    </div>
  );
}

// Peças que viram post no feed levam o primeiro comentário do próprio perfil (docs/MANUAL_CONTEUDO_REDES.md).
const COM_COMENTARIO = ["carrossel", "frase", "pergunta", "estatico", "reels"];

/** Texto que se edita ali mesmo: salva ao sair do campo; copiar leva o texto como está. */
function TextoEditavel({ titulo: t, valor, onSalvar }: { titulo: string; valor: string; onSalvar: (texto: string) => Promise<void> }) {
  const [texto, setTexto] = useState(valor);
  const [estado, setEstado] = useState<"" | "salvando" | "salvo" | "erro" | "copiado">("");
  const tempo = useRef<ReturnType<typeof setTimeout> | null>(null);
  useEffect(() => () => void (tempo.current && clearTimeout(tempo.current)), []);

  function avisar(e: typeof estado) {
    setEstado(e);
    if (tempo.current) clearTimeout(tempo.current);
    if (e === "salvo" || e === "copiado") tempo.current = setTimeout(() => setEstado(""), 1800);
  }

  async function salvar() {
    if (texto === valor) return;
    avisar("salvando");
    try {
      await onSalvar(texto);
      avisar("salvo");
    } catch {
      avisar("erro");
    }
  }

  async function copiar() {
    try {
      await navigator.clipboard.writeText(texto);
      avisar("copiado");
    } catch {
      /* fora de HTTPS o navegador não deixa copiar; o painel roda sempre em HTTPS */
    }
  }

  return (
    <div>
      <div className="mb-1 flex items-center justify-between gap-2">
        <label className="text-sm font-semibold" htmlFor={`texto-${t}`}>{t}</label>
        <span className="flex items-center gap-2 text-xs text-muted-foreground" aria-live="polite">
          {estado === "salvando" && "Salvando…"}
          {estado === "salvo" && "Salvo"}
          {estado === "copiado" && "Copiado"}
          {estado === "erro" && (
            <button type="button" onClick={salvar} className="text-destructive underline-offset-2 hover:underline">
              Não salvou. Tentar de novo
            </button>
          )}
          <Button variant="ghost" size="icon-sm" onClick={copiar} disabled={!texto} aria-label={`Copiar ${t.toLowerCase()}`}>
            {estado === "copiado" ? <Check /> : <Copy />}
          </Button>
        </span>
      </div>
      <textarea
        id={`texto-${t}`}
        value={texto}
        onChange={(e) => setTexto(e.target.value)}
        onBlur={salvar}
        rows={Math.min(14, Math.max(3, texto.split("\n").length + 1))}
        placeholder={`${t} ainda não escrita`}
        className="w-full resize-y rounded-md border border-border bg-background p-3 text-sm leading-relaxed text-foreground outline-none focus:border-primary"
      />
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
