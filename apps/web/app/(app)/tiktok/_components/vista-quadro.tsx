"use client";

import { useEffect, useState } from "react";
import { X } from "lucide-react";
import { Button } from "@/components/ui/button";
import { cn } from "@/lib/utils";
import { dataDe, ddmm, diaCurto, diasDesde, ha } from "../_lib/datas";
import {
  type Acoes, type EmProducao, type Envio, type NaFila, type Situacao, AcoesRascunho, Etiqueta, Legenda, Passos, atrasado, falhou, tituloCurto,
} from "./comum";

type Selecionado = { tipo: "producao"; item: EmProducao } | { tipo: "fila"; item: NaFila } | { tipo: "rascunho"; item: Envio };

const NA_FILA_VISIVEIS = 8;
const PRODUCAO_VISIVEIS = 6;

function Coluna({ titulo, n, ajuda, children }: { titulo: string; n: number; ajuda?: string; children: React.ReactNode }) {
  return (
    <section className="grid content-start gap-2 rounded-lg bg-surface-sunken p-3">
      <h2 className="flex items-center justify-between px-1 pb-1 pt-1 text-[13px] font-medium leading-4 text-ink-muted">
        {titulo}
        <span className="font-mono text-xs">{n}</span>
      </h2>
      {ajuda && <p className="-mt-1 mb-1 px-1 text-xs leading-4 text-ink-muted">{ajuda}</p>}
      {children}
    </section>
  );
}

function Cartao({ ativo, onClick, children }: { ativo: boolean; onClick: () => void; children: React.ReactNode }) {
  return (
    <button
      type="button"
      onClick={onClick}
      className={cn(
        "grid w-full gap-2 rounded-md border bg-surface-raised p-3 text-left text-[13px] leading-[18px] transition-colors",
        ativo ? "border-ink shadow-[inset_0_0_0_1px_var(--ink)]" : "border-line hover:border-line-strong",
      )}
    >
      {children}
    </button>
  );
}

function Mais({ n, aoClicar, texto }: { n: number; aoClicar: () => void; texto: string }) {
  if (n <= 0) return null;
  return (
    <button type="button" onClick={aoClicar} className="justify-self-start rounded-md px-1 py-1 text-[13px] text-ink-muted transition-colors hover:text-ink">
      {texto}
    </button>
  );
}

/** Opção C: do roteiro ao publicado em colunas; detalhe numa gaveta ao clicar. */
export function VistaQuadro({ s, acoes }: { s: Situacao; acoes: Acoes }) {
  const [sel, setSel] = useState<Selecionado | null>(null);
  const [verTudo, setVerTudo] = useState<Record<string, boolean>>({});
  const gravar = s.producao.filter((p) => p.status === "para_gravar");
  const editar = s.producao.filter((p) => p.status === "para_editar");
  const publicados = s.ultimos.filter((e) => e.status === "publicado");

  useEffect(() => {
    if (!sel) return;
    const esc = (e: KeyboardEvent) => e.key === "Escape" && setSel(null);
    window.addEventListener("keydown", esc);
    return () => window.removeEventListener("keydown", esc);
  }, [sel]);

  // Se o item aberto sumiu (publicado, tirado da fila), fecha a gaveta.
  useEffect(() => {
    if (sel?.tipo === "rascunho" && !s.no_rascunho.some((r) => r.id === sel.item.id)) setSel(null);
    if (sel?.tipo === "fila" && !s.fila.some((f) => f.id === sel.item.id)) setSel(null);
  }, [s, sel]);

  const cartaoProducao = (p: EmProducao) => (
    <Cartao key={p.id} ativo={sel?.tipo === "producao" && sel.item.id === p.id} onClick={() => setSel({ tipo: "producao", item: p })}>
      <b className="text-sm font-medium leading-5">{tituloCurto(p.titulo)}</b>
      <span className="flex items-center justify-between gap-2 text-ink-muted">
        <span className="font-mono">{p.data_prevista ? diaCurto(p.data_prevista) : "sem data"}</span>
        {atrasado(p, acoes.hoje) && <Etiqueta tom="atencao">Atrasado</Etiqueta>}
      </span>
    </Cartao>
  );
  const lista = <T,>(chave: string, itens: T[], limite: number) => (verTudo[chave] ? itens : itens.slice(0, limite));

  return (
    <>
      <p className="m-0 text-[13px] text-ink-muted">Clique num cartão para ver o roteiro, a legenda ou mudar a data.</p>
      <div className="grid auto-cols-[minmax(220px,1fr)] grid-flow-col items-start gap-4 overflow-x-auto pb-2">
        <Coluna titulo="Para gravar" n={gravar.length} ajuda="Roteiro pronto, a Dra. grava na vertical">
          {lista("gravar", gravar, PRODUCAO_VISIVEIS).map(cartaoProducao)}
          <Mais n={verTudo.gravar ? 0 : gravar.length - PRODUCAO_VISIVEIS} texto={`Ver mais ${gravar.length - PRODUCAO_VISIVEIS}`} aoClicar={() => setVerTudo((v) => ({ ...v, gravar: true }))} />
        </Coluna>
        <Coluna titulo="Para editar" n={editar.length} ajuda="Corte de um Reels pronto, com gancho novo">
          {lista("editar", editar, PRODUCAO_VISIVEIS).map(cartaoProducao)}
          <Mais n={verTudo.editar ? 0 : editar.length - PRODUCAO_VISIVEIS} texto={`Ver mais ${editar.length - PRODUCAO_VISIVEIS}`} aoClicar={() => setVerTudo((v) => ({ ...v, editar: true }))} />
        </Coluna>
        <Coluna titulo="Na fila" n={s.fila.length} ajuda="Sai sozinho no horário">
          {lista("fila", s.fila, NA_FILA_VISIVEIS).map((f) => (
            <Cartao key={`${f.id}-${f.data}`} ativo={sel?.tipo === "fila" && sel.item.id === f.id} onClick={() => setSel({ tipo: "fila", item: f })}>
              <b className="text-sm font-medium leading-5">{tituloCurto(f.titulo)}</b>
              <span className="flex items-center justify-between gap-2 text-ink-muted">
                <span className="font-mono">{diaCurto(f.data)} {f.horario}</span>
                {falhou(f) && <Etiqueta tom="erro">Não enviado</Etiqueta>}
              </span>
            </Cartao>
          ))}
          <Mais
            n={verTudo.fila ? 0 : s.fila.length - NA_FILA_VISIVEIS}
            texto={`Ver mais ${s.fila.length - NA_FILA_VISIVEIS}${s.fila.length ? `, até ${ddmm(dataDe(s.fila[s.fila.length - 1].data))}` : ""}`}
            aoClicar={() => setVerTudo((v) => ({ ...v, fila: true }))}
          />
        </Coluna>
        <Coluna titulo="Esperando você no app" n={s.no_rascunho.length} ajuda="Já está nos rascunhos do TikTok">
          {s.no_rascunho.map((r) => (
            <Cartao key={r.id} ativo={sel?.tipo === "rascunho" && sel.item.id === r.id} onClick={() => setSel({ tipo: "rascunho", item: r })}>
              <b className="text-sm font-medium leading-5">{tituloCurto(r.titulo)}</b>
              {r.em && (
                <span className="flex items-center justify-between gap-2 text-ink-muted">
                  <span>{ha(r.em, acoes.hoje)}</span>
                  {diasDesde(r.em, acoes.hoje) > 14 && <Etiqueta tom="atencao">Parado</Etiqueta>}
                </span>
              )}
            </Cartao>
          ))}
          {s.no_rascunho.length === 0 && <p className="px-1 text-[13px] text-ink-muted">Nada esperando</p>}
        </Coluna>
        <Coluna titulo="Publicado" n={publicados.length}>
          {publicados.map((e) => (
            <div key={e.id} className="grid gap-1 rounded-md border border-line bg-surface-raised p-3 text-[13px] leading-[18px]">
              <b className="text-sm font-medium leading-5">{tituloCurto(e.titulo)}</b>
              {e.em && <span className="font-mono text-ink-muted">{diaCurto(e.em)}</span>}
            </div>
          ))}
          {publicados.length === 0 && <p className="px-1 text-[13px] text-ink-muted">Aparecem aqui quando você marca como publicado</p>}
        </Coluna>
      </div>

      {sel && (
        <div className="fixed inset-0 z-50" role="dialog" aria-modal="true" aria-label="Detalhe do vídeo">
          <button type="button" className="absolute inset-0 bg-[var(--brand-noite)]/30" aria-label="Fechar" onClick={() => setSel(null)} />
          <div className="absolute inset-y-0 right-0 grid w-full max-w-[440px] content-start gap-4 overflow-y-auto border-l border-line bg-surface-raised p-6 shadow-[var(--shadow-md)]">
            <div className="flex items-start justify-between gap-3">
              <div className="grid gap-0.5">
                <span className="text-[13px] font-medium text-cobre-texto">
                  {sel.tipo === "rascunho" && `Esperando você no app${sel.item.em ? ` · ${ha(sel.item.em, acoes.hoje)}` : ""}`}
                  {sel.tipo === "fila" && "Na fila do TikTok"}
                  {sel.tipo === "producao" &&
                    `${sel.item.status === "para_gravar" ? "Para a Dra. gravar" : "Corte para editar"}${sel.item.data_prevista ? ` · previsto para ${diaCurto(sel.item.data_prevista)}` : ""}`}
                </span>
                <h2 className="font-display text-[17px] font-semibold leading-6">{tituloCurto(sel.item.titulo)}</h2>
              </div>
              <Button size="icon-sm" variant="ghost" aria-label="Fechar" onClick={() => setSel(null)}>
                <X />
              </Button>
            </div>

            {sel.tipo === "rascunho" && (
              <>
                <Legenda texto={sel.item.legenda} />
                <AcoesRascunho e={sel.item} acoes={acoes} />
                <div className="grid gap-2">
                  <span className="text-[13px] font-medium text-cobre-texto">Como publicar</span>
                  <Passos />
                </div>
              </>
            )}

            {sel.tipo === "fila" && (
              <>
                <div className="grid gap-0.5 text-sm">
                  <span className="text-xs text-ink-muted">Sai em</span>
                  <span className="font-mono">{diaCurto(sel.item.data)} às {sel.item.horario}</span>
                </div>
                {falhou(sel.item) && (
                  <p className="rounded-md bg-erro-soft px-4 py-3 text-sm text-erro">
                    O TikTok recusou o vídeo{sel.item.motivo ? ` (${sel.item.motivo})` : ""}.{" "}
                    {sel.item.status === "erro" ? "Mude a data para tentar de novo." : "O Orbit tenta de novo a cada 10 minutos, até 3 vezes."}
                  </p>
                )}
                <Legenda texto={sel.item.legenda} />
                <div className="flex flex-wrap gap-2">
                  <Button size="sm" onClick={() => acoes.editarVaga(sel.item as NaFila)}>Mudar data ou tirar</Button>
                  {sel.item.video && (
                    <a href={sel.item.video} target="_blank" rel="noreferrer" className="inline-flex h-8 items-center rounded-md px-3 text-[13px] font-medium transition-colors hover:bg-surface-sunken">
                      Ver vídeo
                    </a>
                  )}
                </div>
              </>
            )}

            {sel.tipo === "producao" && (
              <dl className="grid gap-3 text-sm leading-5">
                {([["Gancho", sel.item.gancho], ["Fala", sel.item.fala], ["Fecho", sel.item.fecho], ["Trecho do Reels", sel.item.origem], ["Palavra-chave", sel.item.palavra_chave], ["Fonte", sel.item.fonte]] as const)
                  .filter(([, v]) => v)
                  .map(([k, v]) => (
                    <div key={k} className="grid gap-0.5">
                      <dt className="text-xs text-ink-muted">{k}</dt>
                      <dd className="m-0">{v}</dd>
                    </div>
                  ))}
              </dl>
            )}
          </div>
        </div>
      )}
    </>
  );
}
