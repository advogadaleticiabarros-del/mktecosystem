"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { CalendarClock, ExternalLink, ImagePlus, Loader2, Plus, Quote, Send, Star, Trash2 } from "lucide-react";
import { apiFetch } from "@/lib/api";
import { uploadMidia } from "@/lib/midia";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { cn } from "@/lib/utils";
import { Aviso, AvisoSecao, Campo, Etiqueta, ListaOab, Secao, TextoComOab, classeSelect } from "./comuns";
import { dataCurta, lerErro, type Avaliacao, type Painel, type PostOrbit, type ProblemaOab } from "./tipos";

export function useAcao() {
  const [ocupado, setOcupado] = useState<string | null>(null);
  const [mensagem, setMensagem] = useState<{ tipo: "ok" | "erro"; texto: string; problemas?: ProblemaOab[] } | null>(null);
  async function rodar(nome: string, fn: () => Promise<Response>, sucesso: string, depois?: (r: Response) => Promise<void> | void) {
    setOcupado(nome);
    setMensagem(null);
    try {
      const resp = await fn();
      if (!resp.ok) {
        const erro = await lerErro(resp);
        setMensagem({ tipo: "erro", texto: erro.mensagem, problemas: erro.problemas });
        return;
      }
      await depois?.(resp);
      setMensagem({ tipo: "ok", texto: sucesso });
    } catch {
      setMensagem({ tipo: "erro", texto: "Sem conexão com o Orbit agora. Confira a internet e tente de novo." });
    } finally {
      setOcupado(null);
    }
  }
  return { ocupado, mensagem, rodar, setMensagem };
}

export function Mensagem({ m }: { m: ReturnType<typeof useAcao>["mensagem"] }) {
  if (!m) return null;
  return (
    <div className="grid gap-2" aria-live="polite">
      <Aviso tom={m.tipo === "ok" ? "positivo" : "erro"}>{m.texto}</Aviso>
      {m.problemas && <ListaOab problemas={m.problemas} />}
    </div>
  );
}

export const bloqueia = (p: ProblemaOab[]) => p.some((x) => x.nivel === "bloqueia");

/** Botão de arquivo com cara de botão secundário (o input fica escondido). */
export function EnviarArquivo({ rotulo, ocupado, aoEscolher }: { rotulo: string; ocupado?: boolean; aoEscolher: (f: File) => void }) {
  return (
    <label className="inline-flex h-10 cursor-pointer items-center gap-2 rounded-md border border-line-strong bg-surface-raised px-4 text-sm font-medium transition-colors hover:bg-surface-sunken focus-within:outline-2 focus-within:outline-offset-2 focus-within:outline-[var(--focus)]">
      {ocupado ? <Loader2 className="size-4 animate-spin" /> : <ImagePlus className="size-4" strokeWidth={1.5} />}
      {rotulo}
      <input type="file" accept="image/jpeg,image/png" className="sr-only" onChange={(e) => e.target.files?.[0] && aoEscolher(e.target.files[0])} />
    </label>
  );
}

/* ------------------------------------------------------------------ Avaliações */

function Estrelas({ nota }: { nota: number }) {
  return (
    <span className="inline-flex items-center gap-0.5" aria-label={`Nota ${nota} de 5`} title={`Nota ${nota} de 5`}>
      {Array.from({ length: 5 }).map((_, i) => (
        <Star key={i} className={cn("size-3.5", i < nota ? "fill-current text-ink" : "text-line-strong")} strokeWidth={1.5} />
      ))}
    </span>
  );
}

function CartaoAvaliacao({ a, aoResponder }: { a: Avaliacao; aoResponder: () => Promise<void> }) {
  const [texto, setTexto] = useState("");
  const [oab, setOab] = useState<ProblemaOab[]>([]);
  const acao = useAcao();
  const urgente = !a.resposta && a.nota <= 3;
  return (
    <li className="grid gap-3 p-4 sm:px-6 sm:py-5">
      <div className="flex flex-wrap items-center justify-between gap-x-3 gap-y-1">
        <span className="flex items-center gap-2">
          <b className="text-sm font-medium">{a.autor}</b>
          {urgente && <Etiqueta tom="erro">Nota baixa sem resposta</Etiqueta>}
        </span>
        <span className="flex items-center gap-3">
          <span className="font-mono text-xs text-ink-muted">{dataCurta(a.criada_em)}</span>
          <Estrelas nota={a.nota} />
        </span>
      </div>
      {a.comentario && <p className="m-0 max-w-[75ch] text-sm leading-5">{a.comentario}</p>}
      {a.nota >= 4 && a.comentario.trim() && (
        <Link href={`/criacao?avaliacao=${encodeURIComponent(a.name)}`}
          className="inline-flex w-fit items-center gap-1.5 text-[13px] font-medium underline decoration-line-strong underline-offset-4 hover:decoration-ink">
          <Quote className="size-3.5" /> Produzir prova social
        </Link>
      )}
      {a.resposta ? (
        <div className="grid gap-1 rounded-md bg-surface-sunken px-4 py-3 text-sm leading-5">
          <span className="text-xs text-ink-muted">Resposta publicada</span>
          <span>{a.resposta}</span>
        </div>
      ) : (
        <div className="grid gap-2">
          <TextoComOab valor={texto} aoMudar={setTexto} linhas={3} contexto="resposta_avaliacao" aoConferir={setOab} placeholder="Resposta pública" />
          <div className="flex flex-wrap gap-2">
            <Button
              size="sm"
              variant="outline"
              disabled={!!acao.ocupado}
              onClick={() =>
                acao.rodar(
                  "sugerir",
                  () => apiFetch("/presenca/avaliacoes/sugerir", { method: "POST", body: JSON.stringify({ autor: a.autor, nota: a.nota, comentario: a.comentario }) }),
                  "Sugestão pronta. Revise antes de publicar.",
                  async (r) => setTexto((await r.json()).texto),
                )
              }
            >
              {acao.ocupado === "sugerir" && <Loader2 className="animate-spin" />} Sugerir resposta
            </Button>
            <Button
              size="sm"
              disabled={!!acao.ocupado || !texto.trim() || bloqueia(oab)}
              onClick={() => acao.rodar("responder", () => apiFetch("/presenca/avaliacoes/responder", { method: "POST", body: JSON.stringify({ name: a.name, texto }) }), "Resposta publicada no Google.", aoResponder)}
            >
              {acao.ocupado === "responder" ? <Loader2 className="animate-spin" /> : <Send />} Publicar resposta
            </Button>
          </div>
          <Mensagem m={acao.mensagem} />
        </div>
      )}
    </li>
  );
}

export function AbaAvaliacoes({ painel, recarregar }: { painel: Painel; recarregar: () => Promise<void> }) {
  const av = painel.avaliacoes;
  const [filtro, setFiltro] = useState<"sem_resposta" | "todas">((av?.sem_resposta ?? 0) > 0 ? "sem_resposta" : "todas");
  if (!av) return <AvisoSecao erro={painel.erros.avaliacoes} nome="Avaliações" />;
  const lista = filtro === "sem_resposta" ? av.lista.filter((a) => !a.resposta) : av.lista;
  return (
    <div className="grid gap-4">
      <div className="grid grid-cols-2 overflow-hidden rounded-lg border border-line bg-surface-raised md:grid-cols-4">
        {(
          [
            [av.media ? av.media.toLocaleString("pt-BR", { minimumFractionDigits: 1 }) : "—", "nota média no Google"],
            [String(av.total), "avaliações no total"],
            [String(av.ultimos_30d), "nos últimos 30 dias"],
            [String(av.sem_resposta), "sem resposta"],
          ] as const
        ).map(([v, r]) => (
          <div key={r} className="-ml-px -mt-px grid gap-0.5 border-l border-t border-line px-4 py-4 sm:px-5">
            <b className="font-display text-2xl font-semibold leading-8 tabular-nums">{v}</b>
            <span className="text-xs leading-4 text-ink-muted">{r}</span>
          </div>
        ))}
      </div>

      <div className="flex flex-wrap items-center justify-between gap-3">
        <div role="tablist" aria-label="Filtro" className="inline-flex rounded-md border border-line bg-surface-raised p-1">
          {(
            [
              ["sem_resposta", `Sem resposta`, av.sem_resposta],
              ["todas", "Todas", av.total],
            ] as const
          ).map(([id, rotulo, n]) => (
            <button
              key={id}
              type="button"
              role="tab"
              aria-selected={filtro === id}
              onClick={() => setFiltro(id)}
              className={cn("inline-flex h-8 items-center gap-2 rounded-sm px-3 text-sm font-medium transition-colors", filtro === id ? "bg-surface-sunken text-ink" : "text-ink-muted hover:text-ink")}
            >
              {rotulo} <span className="font-mono text-xs text-ink-muted">{n}</span>
            </button>
          ))}
        </div>
        {painel.perfil?.link_avaliar && (
          <a className="text-[13px] font-medium underline decoration-line-strong underline-offset-4 hover:decoration-ink" href={painel.perfil.link_avaliar} target="_blank" rel="noreferrer">
            Link para pedir avaliação
          </a>
        )}
      </div>

      {!lista.length ? (
        <div className="rounded-lg border border-dashed border-line-strong px-6 py-8 text-center text-sm text-ink-muted">Todas as avaliações estão respondidas.</div>
      ) : (
        <ul className="m-0 grid list-none divide-y divide-line rounded-lg border border-line bg-surface-raised p-0 shadow-[var(--shadow-sm)]">
          {lista.map((a) => <CartaoAvaliacao key={a.name} a={a} aoResponder={recarregar} />)}
        </ul>
      )}
    </div>
  );
}

/* ------------------------------------------------------------------ Posts */

const BOTOES = [
  { valor: "", rotulo: "Sem botão" },
  { valor: "LEARN_MORE", rotulo: "Saiba mais" },
  { valor: "BOOK", rotulo: "Agendar" },
  { valor: "CALL", rotulo: "Ligar" },
];
const STATUS_POST: Record<PostOrbit["status"], { rotulo: string; tom?: "positivo" | "atencao" | "erro" }> = {
  rascunho: { rotulo: "Rascunho" },
  aprovado: { rotulo: "Agendado", tom: "atencao" },
  publicado: { rotulo: "Publicado", tom: "positivo" },
  erro: { rotulo: "Erro", tom: "erro" },
};

function paraDatetimeLocal(iso?: string) {
  const d = iso ? new Date(iso) : new Date(Date.now() + 60 * 60 * 1000);
  const p = (n: number) => String(n).padStart(2, "0");
  return `${d.getFullYear()}-${p(d.getMonth() + 1)}-${p(d.getDate())}T${p(d.getHours())}:${p(d.getMinutes())}`;
}

function quando(iso: string) {
  return new Date(iso).toLocaleString("pt-BR", { day: "2-digit", month: "2-digit", hour: "2-digit", minute: "2-digit" }).replace(",", " às");
}

export function AbaPosts({ painel, recarregar }: { painel: Painel; recarregar: () => Promise<void> }) {
  const [posts, setPosts] = useState<PostOrbit[] | null>(null);
  const [tema, setTema] = useState("");
  const [texto, setTexto] = useState("");
  const [oab, setOab] = useState<ProblemaOab[]>([]);
  const [botao, setBotao] = useState("LEARN_MORE");
  const [link, setLink] = useState(painel.dominio ? `https://${painel.dominio}/blog/` : "");
  const [imagem, setImagem] = useState<string | null>(null);
  const [enviandoImagem, setEnviandoImagem] = useState(false);
  const [dataHora, setDataHora] = useState(paraDatetimeLocal());
  const [apagando, setApagando] = useState<string | null>(null);
  const [verPublicados, setVerPublicados] = useState(false);
  const [verTodosGoogle, setVerTodosGoogle] = useState(false);
  const acao = useAcao();
  const aPublicar = (posts ?? []).filter((p) => p.status !== "publicado").sort((a, b) => a.publicar_em.localeCompare(b.publicar_em));
  const publicados = (posts ?? []).filter((p) => p.status === "publicado");

  async function carregar() {
    const resp = await apiFetch("/presenca/posts");
    if (resp.ok) setPosts(await resp.json());
  }
  useEffect(() => {
    carregar();
  }, []);

  function salvar(status: "rascunho" | "aprovado") {
    const corpo = { texto, botao: botao || null, link: botao && botao !== "CALL" ? link : null, imagem_url: imagem, publicar_em: new Date(dataHora).toISOString(), status };
    return acao.rodar(
      "salvar",
      () => apiFetch("/presenca/posts", { method: "POST", body: JSON.stringify(corpo) }),
      status === "aprovado" ? "Post agendado. O Orbit publica no Google no horário marcado." : "Rascunho salvo.",
      async () => {
        setTexto("");
        setTema("");
        setImagem(null);
        await carregar();
      },
    );
  }

  return (
    <div className="grid gap-6">
      <Secao titulo="Novo post no Google" descricao="O post aparece no Perfil, na Busca e no Maps. Todo texto passa pela checagem das regras de publicidade do ramo">
        <div className="grid gap-2 sm:grid-cols-[minmax(0,1fr)_auto] sm:items-end">
          <Campo rotulo="Tema" htmlFor="tema-post">
            <Input id="tema-post" value={tema} onChange={(e) => setTema(e.target.value)} placeholder="Ex.: estabilidade da gestante no contrato de experiência" />
          </Campo>
          <Button
            variant="outline"
            disabled={tema.trim().length < 3 || !!acao.ocupado}
            onClick={() =>
              acao.rodar("sugerir", () => apiFetch("/presenca/posts/sugerir", { method: "POST", body: JSON.stringify({ tema }) }), "Texto pronto. Revise antes de agendar.", async (r) =>
                setTexto((await r.json()).texto),
              )
            }
          >
            {acao.ocupado === "sugerir" && <Loader2 className="animate-spin" />} Escrever o texto
          </Button>
        </div>
        <Campo rotulo="Texto do post" htmlFor="texto-post">
          <TextoComOab id="texto-post" valor={texto} aoMudar={setTexto} linhas={7} limite={1500} aoConferir={setOab} placeholder="O que o post diz" />
        </Campo>
        <div className="grid gap-3 md:grid-cols-[11rem_minmax(0,1fr)_15rem]">
          <Campo rotulo="Botão" htmlFor="botao-post">
            <select id="botao-post" value={botao} onChange={(e) => setBotao(e.target.value)} className={classeSelect}>
              {BOTOES.map((b) => <option key={b.valor} value={b.valor}>{b.rotulo}</option>)}
            </select>
          </Campo>
          <Campo rotulo="Link do botão" htmlFor="link-post">
            <Input id="link-post" value={link} onChange={(e) => setLink(e.target.value)} disabled={!botao || botao === "CALL"} />
          </Campo>
          <Campo rotulo="Publicar em" htmlFor="quando-post">
            <Input id="quando-post" type="datetime-local" value={dataHora} onChange={(e) => setDataHora(e.target.value)} />
          </Campo>
        </div>
        <div className="flex flex-wrap items-center gap-3">
          <EnviarArquivo
            rotulo={imagem ? "Trocar imagem" : "Imagem, opcional"}
            ocupado={enviandoImagem}
            aoEscolher={async (f) => {
              setEnviandoImagem(true);
              try {
                setImagem((await uploadMidia(f)).url);
              } finally {
                setEnviandoImagem(false);
              }
            }}
          />
          {imagem && (
            // eslint-disable-next-line @next/next/no-img-element
            <img src={imagem} alt="Imagem do post" className="size-12 rounded-md object-cover" />
          )}
          <div className="flex w-full flex-wrap gap-2 sm:ml-auto sm:w-auto">
            <Button variant="outline" disabled={texto.trim().length < 10 || !!acao.ocupado} onClick={() => salvar("rascunho")}>Salvar rascunho</Button>
            <Button disabled={texto.trim().length < 10 || texto.length > 1500 || bloqueia(oab) || !!acao.ocupado} onClick={() => salvar("aprovado")}>
              <CalendarClock /> Aprovar e agendar
            </Button>
          </div>
        </div>
        <Mensagem m={acao.mensagem} />
      </Secao>

      <Secao
        titulo="Fila do Orbit"
        descricao={posts ? `${aPublicar.length} para publicar · ${publicados.length} já publicados pelo Orbit` : "Rascunhos, agendados e publicados pelo Orbit"}
      >
        {!posts?.length ? (
          <p className="m-0 text-sm text-ink-muted">Nenhum post ainda.</p>
        ) : (
          <>
          {aPublicar.length === 0 && <p className="m-0 text-sm text-ink-muted">Nada esperando para sair. Os publicados estão logo abaixo.</p>}
          <ul className="-mx-4 m-0 grid list-none divide-y divide-line p-0 sm:-mx-6">
            {(verPublicados ? [...aPublicar, ...publicados] : aPublicar).map((p) => (
              <li key={p.id} className="grid gap-2 px-4 py-4 sm:px-6">
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <Etiqueta tom={STATUS_POST[p.status].tom}>{STATUS_POST[p.status].rotulo}</Etiqueta>
                  <span className="font-mono text-xs text-ink-muted">{quando(p.publicar_em)}</span>
                </div>
                <p className="m-0 line-clamp-4 max-w-[75ch] whitespace-pre-line text-sm leading-5">{p.texto}</p>
                {p.erro && <p className="m-0 text-[13px] text-erro">{p.erro}</p>}
                <ListaOab problemas={p.problemas} />
                <div className="flex flex-wrap items-center gap-2">
                  {p.link_publicado && (
                    <a href={p.link_publicado} target="_blank" rel="noreferrer" className="inline-flex h-7 items-center gap-1 rounded-md px-2 text-xs font-medium transition-colors hover:bg-surface-sunken [&_svg]:size-3.5">
                      <ExternalLink /> Ver no Google
                    </a>
                  )}
                  {(p.status === "rascunho" || p.status === "erro") && (
                    <Button
                      size="xs"
                      variant="outline"
                      disabled={!!acao.ocupado || bloqueia(p.problemas)}
                      onClick={() =>
                        acao.rodar(
                          `apr-${p.id}`,
                          () =>
                            apiFetch(`/presenca/posts/${p.id}`, {
                              method: "PUT",
                              body: JSON.stringify({
                                texto: p.texto,
                                botao: p.botao,
                                link: p.link,
                                imagem_url: p.imagem_url,
                                publicar_em: new Date(p.publicar_em) < new Date() ? new Date(Date.now() + 10 * 60 * 1000).toISOString() : p.publicar_em,
                                status: "aprovado",
                              }),
                            }),
                          "Post aprovado. O Orbit publica no horário marcado.",
                          carregar,
                        )
                      }
                    >
                      <CalendarClock /> Aprovar e agendar
                    </Button>
                  )}
                  {p.status !== "publicado" && (
                    <Button
                      size="xs"
                      disabled={!!acao.ocupado || bloqueia(p.problemas)}
                      onClick={() => acao.rodar(`pub-${p.id}`, () => apiFetch(`/presenca/posts/${p.id}/publicar-agora`, { method: "POST" }), "Publicado no Google.", async () => {
                        await carregar();
                        await recarregar();
                      })}
                    >
                      <Send /> Publicar agora
                    </Button>
                  )}
                  {apagando === p.id ? (
                    <span className="flex flex-wrap items-center gap-2 text-xs text-erro">
                      {p.status === "publicado" ? "Apagar também do Google?" : "Apagar este post?"}
                      <Button
                        size="xs"
                        variant="destructive"
                        disabled={!!acao.ocupado}
                        onClick={() => acao.rodar(`del-${p.id}`, () => apiFetch(`/presenca/posts/${p.id}`, { method: "DELETE" }), "Post apagado.", async () => {
                          setApagando(null);
                          await carregar();
                        })}
                      >
                        Sim, apagar
                      </Button>
                      <Button size="xs" variant="ghost" onClick={() => setApagando(null)}>Manter</Button>
                    </span>
                  ) : (
                    <Button size="xs" variant="ghost" disabled={!!acao.ocupado} onClick={() => setApagando(p.id)}>
                      <Trash2 /> Apagar
                    </Button>
                  )}
                </div>
              </li>
            ))}
          </ul>
          {publicados.length > 0 && (
            <button type="button" onClick={() => setVerPublicados((v) => !v)} className="justify-self-start text-[13px] font-medium underline decoration-line-strong underline-offset-4 hover:decoration-ink">
              {verPublicados ? "Esconder os publicados" : `Ver os ${publicados.length} publicados`}
            </button>
          )}
          </>
        )}
      </Secao>

      <Secao titulo="Posts que já estão no Google" descricao={painel.posts ? `${painel.posts.total} posts, ${painel.posts.ultimos_30d} nos últimos 30 dias` : undefined}>
        <AvisoSecao erro={painel.erros.posts} nome="Posts" />
        <ul className="-mx-4 m-0 grid list-none divide-y divide-line p-0 sm:-mx-6">
          {(verTodosGoogle ? painel.posts?.lista : painel.posts?.lista.slice(0, 6))?.map((p) => (
            <li key={p.name} className="grid grid-cols-[auto_minmax(0,1fr)] gap-3 px-4 py-3 sm:px-6">
              {p.imagem ? (
                // eslint-disable-next-line @next/next/no-img-element
                <img src={p.imagem} alt="" loading="lazy" className="size-16 rounded-md object-cover" />
              ) : (
                <span className="size-16 rounded-md bg-surface-sunken" />
              )}
              <div className="grid min-w-0 content-start gap-1">
                <span className="flex flex-wrap items-center gap-2 text-xs text-ink-muted">
                  <span className="font-mono">{dataCurta(p.criado_em)}</span>
                  {p.estado === "LIVE" ? <Etiqueta tom="positivo">No ar</Etiqueta> : <Etiqueta>{p.estado}</Etiqueta>}
                </span>
                <p className="m-0 line-clamp-3 text-sm leading-5">{p.texto}</p>
                {p.link && (
                  <a href={p.link} target="_blank" rel="noreferrer" className="justify-self-start text-xs font-medium underline decoration-line-strong underline-offset-4 hover:decoration-ink">
                    Ver no Google
                  </a>
                )}
              </div>
            </li>
          ))}
        </ul>
        {!verTodosGoogle && (painel.posts?.lista.length ?? 0) > 6 && (
          <button type="button" onClick={() => setVerTodosGoogle(true)} className="justify-self-start text-[13px] font-medium underline decoration-line-strong underline-offset-4 hover:decoration-ink">
            Ver mais {(painel.posts?.lista.length ?? 0) - 6}
          </button>
        )}
      </Secao>
    </div>
  );
}
