"use client";

import { Download, X } from "lucide-react";
import { midiaDaPeca } from "@/lib/pecas";
import { atualizarPeca } from "../_lib/editorial-api";
import { TIPO_LABEL, imagensDaPeca, legendaDaPeca, type ContentPieceEditorial } from "../_lib/types";
import { AprovacaoAcoes } from "./aprovacao-acoes";
import { ArtigoLeitura } from "./artigo-leitura";
import { ImageCarousel } from "./image-carousel";
import { LegendaEditor } from "./legenda-editor";
import { StatusToggle } from "./status-toggle";
import { EtiquetaStatus } from "./peca-midia";

const TIPOS_COM_PRIMEIRO_COMENTARIO = ["carrossel", "frase", "pergunta", "estatico", "reels"];

export function PecaViewerSheet({
  peca,
  titulo,
  quando,
  onFechar,
  onAtualizar,
}: {
  peca: ContentPieceEditorial;
  titulo?: string;
  quando?: string;
  onFechar: () => void;
  onAtualizar: (peca: ContentPieceEditorial) => void;
}) {
  const imagens = imagensDaPeca(peca);
  const midia = midiaDaPeca(peca.corpo as Record<string, unknown>);
  const legendaAtual = legendaDaPeca(peca);
  const ehArtigo = peca.tipo === "artigo";
  // Peças que viram post no feed levam o primeiro comentário do próprio perfil,
  // publicado junto pelo Orbit (docs/MANUAL_CONTEUDO_REDES.md).
  const temPrimeiroComentario = TIPOS_COM_PRIMEIRO_COMENTARIO.includes(peca.tipo);
  const primeiroComentario = String((peca.corpo as Record<string, unknown>).primeiro_comentario ?? "");
  const corpoArtigo = ehArtigo ? (peca.corpo as { html?: string; titulo?: string }) : null;

  async function salvarLegenda(novaLegenda: string) {
    // Peças do tipo "legenda" (legado) guardam o texto em `texto`; todas as
    // outras usam `legenda`. Preserva o restante do corpo (slides, imagens
    // etc.) já que o PATCH substitui o objeto inteiro.
    const chave = peca.tipo === "legenda" ? "texto" : "legenda";
    const corpoAtualizado = { ...peca.corpo, [chave]: novaLegenda } as Record<string, unknown>;
    const atualizado = await atualizarPeca(peca.id, { corpo: corpoAtualizado });
    onAtualizar(atualizado);
  }

  async function salvarPrimeiroComentario(texto: string) {
    const corpoAtualizado = { ...peca.corpo, primeiro_comentario: texto } as Record<string, unknown>;
    const atualizado = await atualizarPeca(peca.id, { corpo: corpoAtualizado });
    onAtualizar(atualizado);
  }

  async function marcarPostado() {
    const atualizado = await atualizarPeca(peca.id, { status: "publicado" });
    onAtualizar(atualizado);
  }

  return (
    <div className="editorial-sheet-backdrop" onClick={onFechar}>
      <div className="editorial-sheet" role="dialog" aria-modal="true" aria-label={titulo ?? TIPO_LABEL[peca.tipo]} onClick={(e) => e.stopPropagation()}>
        <div className="editorial-sheet-handle" />
        <div className="editorial-sheet-cab">
          <div className="grid min-w-0 gap-1">
            <h2 className="font-display text-[17px] font-semibold leading-6">{titulo ?? TIPO_LABEL[peca.tipo]}</h2>
            <p className="m-0 text-xs text-ink-muted">
              {TIPO_LABEL[peca.tipo] ?? peca.tipo}
              {quando && ` · ${quando}`}
            </p>
            <EtiquetaStatus status={peca.status} />
          </div>
          <button type="button" onClick={onFechar} className="grid size-8 shrink-0 place-items-center rounded-full bg-surface-sunken text-ink" aria-label="Fechar">
            <X size={16} />
          </button>
        </div>

        <div className="editorial-sheet-scroll">
          {midia.tipo === "video" ? (
            <>
              <video
                src={midia.url}
                controls
                playsInline
                preload="metadata"
                style={{ width: "100%", maxHeight: "70vh", borderRadius: 10, background: "var(--brand-noite)", aspectRatio: "9 / 16" }}
              />
              <div className="editorial-action-row">
                <a className="editorial-button" data-variant="secondary" href={midia.url} download>
                  <Download size={16} />
                  Baixar vídeo
                </a>
              </div>
            </>
          ) : imagens.length > 0 ? (
            <>
              <ImageCarousel imagens={imagens} alt={TIPO_LABEL[peca.tipo]} />
              <div className="editorial-action-row">
                <a
                  className="editorial-button"
                  data-variant="secondary"
                  href={imagens[0]}
                  download
                >
                  <Download size={16} />
                  Baixar imagem
                </a>
              </div>
            </>
          ) : (
            <div className="editorial-vazio" style={{ padding: "24px 0" }}>
              Sem imagem gerada para esta peça ainda.
            </div>
          )}

          <AprovacaoAcoes peca={peca} onAtualizar={onAtualizar} />

          {ehArtigo ? (
            <ArtigoLeitura html={corpoArtigo?.html ?? ""} titulo={corpoArtigo?.titulo} />
          ) : (
            <div style={{ marginTop: 16 }}>
              <div className="text-[13px] font-medium">Legenda</div>
              <LegendaEditor legendaInicial={legendaAtual} onSalvar={salvarLegenda} />
            </div>
          )}

          {temPrimeiroComentario && (
            <div style={{ marginTop: 16 }}>
              <div className="text-[13px] font-medium">Primeiro comentário</div>
              <LegendaEditor
                legendaInicial={primeiroComentario}
                onSalvar={salvarPrimeiroComentario}
                placeholder="Base legal + pergunta de conversa. O Orbit publica logo depois do post."
                rotuloCopiar="Copiar comentário"
              />
            </div>
          )}

          <div className="editorial-action-row">
            <StatusToggle status={peca.status} onMarcarPostado={marcarPostado} />
          </div>
        </div>
      </div>
    </div>
  );
}
