"use client";

import { useCallback, useEffect, useState, type FormEvent } from "react";
import { useAreas } from "@/lib/cliente";
import Link from "next/link";
import { ArrowLeft, Check, Loader2, MessageSquareText, Newspaper, RefreshCw, Search, Send, Sparkles, Wand2, X } from "lucide-react";
import { apiFetch } from "@/lib/api";
import { AppShell } from "@/components/app-shell";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { cn } from "@/lib/utils";
import { BotaoBaixar, Programar } from "./programar";
import { Miniatura, PreviaAberta } from "./previa";
import { ProvaSocial } from "./prova-social";

type Campo = { nome: string; rotulo: string; limite: number; dica: string; obrigatorio: boolean };
type Estilo = { id: string; nome: string; descricao: string; tema: string; familia?: string; formato?: string; paginas?: number; tipo_peca?: string; usa_foto: boolean; campos: Campo[] };
type Fonte = { titulo: string; url: string; trecho: string; oficial?: boolean; data?: string };
type Pesquisa = {
  tema: string; resumo: string; base_legal: { lei: string; o_que_diz: string }[]; pontos: string[];
  cuidados: string[]; fontes: Fonte[]; aviso: string;
  // Desde 01/12/2026 (pesquisa funda); pesquisas antigas não têm estes campos.
  fatos?: { fato: string; url: string }[]; jurisprudencia?: { referencia: string; o_que_decide: string; url: string }[];
  novidades?: string[]; mitos?: { mito: string; verdade: string }[]; situacoes?: string[]; perguntas?: string[];
  profundidade?: { nivel: string; fatos_concretos: number; fontes: number; fontes_oficiais: number };
  // Desde 03/12/2026: primeiras frases prontas, do nicho da conta; assunto curto ("início do verão") vem "amplo".
  ganchos?: { gancho: string; angulo: string; formato: string; url: string }[]; amplo?: boolean;
};
type Foto = { url: string; autor?: string; pagina?: string; fonte?: string };
type Aviso = { nivel: string; motivo: string };
type Peca = {
  id: string; status: string;
  corpo: {
    estilo: string; textos: Record<string, string>; imagem: string; imagens?: string[]; legenda: string; primeiro_comentario: string;
    foto?: Foto | null; foco?: string; avisos: Aviso[]; pesquisa?: Pesquisa;
  };
  fotos: Foto[];
  estilo?: Estilo; // prova social: o modelo não está na lista de estilos e vem junto com a peça
};

const PROVA_SOCIAL = "Prova social";
const TRAVADOS = ["depoimento", "autor", "nota", "quando"]; // vêm do Google; o depoimento não se edita

type Assunto = { id: string; titulo: string; area: string; rotulo: string; status: string };
type Formatos = { pergunta?: string; frase?: string; carrossel?: string };
/** Estilo que cada formato sugerido pelo Jornalista usa (feed claro; carrossel no modelo oficial). */
const ESTILO_DO_FORMATO: { chave: keyof Formatos; rotulo: string; estilo: string }[] = [
  { chave: "pergunta", rotulo: "Pergunta", estilo: "manchete_papel" },
  { chave: "frase", rotulo: "Frase", estilo: "feed_frase" },
  { chave: "carrossel", rotulo: "Carrossel", estilo: "car_v2" },
];

const AREAS = ["Direito Trabalhista", "Direito Previdenciário", "Direito de Família", "Direito Constitucional", "Direito Empresarial"];
const FOCOS = [{ v: "50% 15%", r: "Topo" }, { v: "50% 40%", r: "Centro" }, { v: "50% 80%", r: "Base" }];

async function chamar<T>(path: string, init?: RequestInit): Promise<T> {
  const r = await apiFetch(path, init);
  if (r.status === 401) {
    window.location.href = "/login"; // sessão vencida ou navegador sem login: igual às outras telas
    throw new Error("Sua sessão expirou. Entre de novo.");
  }
  const corpo = await r.json().catch(() => ({}));
  if (!r.ok) throw new Error(typeof corpo.detail === "string" ? corpo.detail : "Não deu certo. Tente de novo.");
  return corpo as T;
}

/** Agrupa os estilos por família, na ordem em que a API manda (Manchete primeiro). */
function familias(estilos: Estilo[]): [string, Estilo[]][] {
  const grupos = new Map<string, Estilo[]>();
  for (const e of estilos) {
    const f = e.familia || "Outros";
    grupos.set(f, [...(grupos.get(f) ?? []), e]);
  }
  return Array.from(grupos.entries());
}

function Painel({ titulo, children, className }: { titulo?: string; children: React.ReactNode; className?: string }) {
  return (
    <Card className={cn("p-4 hover:translate-y-0", className)}>
      {titulo && <h2 className="mb-3 text-base font-semibold">{titulo}</h2>}
      {children}
    </Card>
  );
}

/* Disposição "mesa" (pedido de 02/12/2026, opção A): em tela larga (2xl) três colunas lado a lado: apuração | arte |
   edição. Em notebook (lg) a arte fica parada à esquerda e a direita vira abas (Apuração / Textos e publicar).
   No celular, uma coluna só com as mesmas abas. Cada bloco é desenhado uma vez; a grade só muda onde ele fica. */
type Aba = "apuracao" | "peca";

export default function CriacaoPage() {
  const [estilos, setEstilos] = useState<Estilo[]>([]);
  const [tema, setTema] = useState("");
  const [gancho, setGancho] = useState(""); // gancho escolhido na apuração: a peça abre com ele
  const [area, setArea] = useState(AREAS[0]);
  const areas = useAreas(AREAS);
  useEffect(() => {
    if (areas.length && AREAS.includes(area) && !areas.includes(area)) setArea(areas[0]);
  }, [areas, area]);
  const [pesquisa, setPesquisa] = useState<Pesquisa | null>(null);
  const [estiloId, setEstiloId] = useState("manchete_foto");
  const [peca, setPeca] = useState<Peca | null>(null);
  const [textos, setTextos] = useState<Record<string, string>>({});
  const [recentes, setRecentes] = useState<Peca[]>([]);
  const [ocupado, setOcupado] = useState<string | null>(null);
  const [erro, setErro] = useState<string | null>(null);
  const [aprovada, setAprovada] = useState(false);
  const [publicada, setPublicada] = useState(false);
  const [aviso, setAviso] = useState<string | null>(null);
  // Pauta vinda do Planejamento (/criacao?pauta=<id>): a peça fica ligada a ela
  const [assunto, setAssunto] = useState<Assunto | null>(null);
  const [formatos, setFormatos] = useState<Formatos>({});
  const [vendo, setVendo] = useState<Estilo | null>(null); // prévia aberta do modelo, antes de escolher
  // Peça aberta pelo "Pedir ajuste" da Programação (/criacao?peca=<id>): corrige aqui, com a IA, mesmo já aprovada
  const [ajustando, setAjustando] = useState(false);
  const [correcao, setCorrecao] = useState("");
  const [aba, setAba] = useState<Aba>("apuracao"); // só vale abaixo de 2xl; em tela larga as duas aparecem
  const [avaliacaoMarcada, setAvaliacaoMarcada] = useState<string | null>(null); // /criacao?avaliacao=<name>

  useEffect(() => {
    chamar<Estilo[]>("/criacao/estilos").then(setEstilos).catch((e) => setErro(e.message));
    chamar<Peca[]>("/criacao").then(setRecentes).catch(() => undefined);
    const params = new URLSearchParams(window.location.search);
    const pautaId = params.get("pauta");
    const pecaId = params.get("peca");
    setAvaliacaoMarcada(params.get("avaliacao"));
    if (pecaId) {
      chamar<Peca>(`/criacao/${pecaId}`)
        .then((p) => { abrir(p); setAjustando(true); })
        .catch((e) => setErro(e.message));
    }
    // Atalho de outras telas (ex.: E-mails): /criacao?tema=...&area=... já preenche o assunto
    const temaFora = params.get("tema");
    if (!pautaId && temaFora) {
      setTema(temaFora);
      const areaFora = params.get("area");
      if (areaFora) setArea(AREAS.find((x) => x === areaFora) ?? AREAS[0]);
    }
    if (pautaId) {
      chamar<{ assunto: Assunto; pesquisa: Pesquisa; formatos: Formatos }>(`/criacao/assuntos/${pautaId}`)
        .then(({ assunto: a, pesquisa: pq, formatos: f }) => {
          setAssunto(a); setTema(a.titulo); setPesquisa(pq); setFormatos(f ?? {});
          const chave = a.area.toLowerCase().replace(/^direito (de |do |da )?/, "").slice(0, 5);
          const daLista = chave ? AREAS.find((x) => x.toLowerCase().includes(chave)) : undefined;
          if (daLista) setArea(daLista);
          else if (a.area) setArea(a.area);
          const primeiro = ESTILO_DO_FORMATO.find((x) => f?.[x.chave]);
          if (primeiro) setEstiloId(primeiro.estilo);
        })
        .catch((e) => setErro(e.message));
    }
  }, []);

  async function rodar<T>(rotulo: string, f: () => Promise<T>): Promise<T | undefined> {
    setOcupado(rotulo); setErro(null);
    try { return await f(); } catch (e) { setErro((e as Error).message); } finally { setOcupado(null); }
  }

  function abrir(p: Peca) {
    const modelo = p.estilo;
    if (modelo) setEstilos((es) => (es.some((e) => e.id === modelo.id) ? es : [...es, modelo]));
    setPeca(p); setTextos(p.corpo.textos); setEstiloId(p.corpo.estilo); setAprovada(p.status === "aprovado" || p.status === "publicado"); setPublicada(p.status === "publicado"); setAviso(null);
    setAba("peca");
    // Peça criada pelo conector (MCP) pode trazer pesquisa só com tema e fontes: completa o que a tela lista
    if (p.corpo.pesquisa) setPesquisa({ tema: "", resumo: "", base_legal: [], pontos: [], cuidados: [], fontes: [], aviso: "", ...(p.corpo.pesquisa as Partial<Pesquisa>) });
  }

  async function pesquisar(e: FormEvent) {
    e.preventDefault();
    if (tema.trim().length < 3) return;
    const r = await rodar("pesquisar", () =>
      chamar<Pesquisa>("/criacao/pesquisar", { method: "POST", body: JSON.stringify({ tema, area }) }));
    if (r) { setPesquisa(r); setGancho(""); setAba("apuracao"); }
  }

  async function gerar() {
    const p = await rodar("gerar", () => chamar<Peca>("/criacao/rascunho", {
      method: "POST", body: JSON.stringify({ tema, area, estilo: estiloId, pesquisa, pauta_id: assunto?.id, gancho: gancho.slice(0, 300) }),
    }));
    if (p) { abrir(p); setRecentes((rs) => [p, ...rs]); }
  }

  async function produzirProvaSocial(avaliacao: string, formato: "feed" | "stories") {
    const p = await rodar("prova", () => chamar<Peca>("/criacao/prova-social", {
      method: "POST", body: JSON.stringify({ avaliacao, formato }),
    }));
    if (p) { abrir(p); setRecentes((rs) => [p, ...rs]); }
    return p;
  }

  async function redesenhar(extra: { estilo?: string; foto_url?: string; foco?: string } = {}) {
    if (!peca) return;
    const p = await rodar("redesenhar", () => chamar<Peca>(`/criacao/${peca.id}/redesenhar`, {
      method: "POST", body: JSON.stringify({ textos, ...extra }),
    }));
    if (p) abrir(p);
  }

  async function reescrever(pedido?: string) {
    if (!peca) return;
    const p = await rodar(pedido ? "corrigir" : "reescrever", () => chamar<Peca>(`/criacao/${peca.id}/reescrever`, {
      method: "POST", ...(pedido ? { body: JSON.stringify({ pedido }) } : {}),
    }));
    if (p) {
      abrir(p);
      if (pedido) {
        setCorrecao("");
        setAviso(p.status === "aprovado" ? "Corrigida. Continua na agenda, já com a arte nova."
          : "Corrigida. Ela está em Aprovar, na Programação Editorial.");
      }
    }
  }

  async function maisFotos() {
    if (!peca) return;
    const p = await rodar("fotos", () => chamar<Peca>(`/criacao/${peca.id}/mais-fotos`, { method: "POST" }));
    if (p) setPeca({ ...peca, fotos: p.fotos });
  }

  async function aprovar(): Promise<boolean> {
    if (!peca) return false;
    const ok = await rodar("aprovar", async () => {
      await chamar(`/criacao/${peca.id}/redesenhar`, { method: "POST", body: JSON.stringify({ textos }) });
      return chamar(`/content/${peca.id}`, { method: "PATCH", body: JSON.stringify({ status: "aprovado" }) });
    });
    if (ok) setAprovada(true);
    return !!ok;
  }

  /** Publica já no Instagram (pedido de 07/12/2026). Aprova antes, se ainda não estiver aprovada. */
  async function postarAgora() {
    if (!peca) return;
    if (!window.confirm("Publicar agora no Instagram? Depois de publicada, só dá para apagar pelo próprio Instagram.")) return;
    if (!aprovada && !(await aprovar())) return;
    const r = await rodar("postar", () => chamar<{ hora: string }>(`/criacao/${peca.id}/postar-agora`, { method: "POST" }));
    if (r) {
      setPublicada(true); setAprovada(true);
      setPeca({ ...peca, status: "publicado" });
      setRecentes((rs) => rs.map((x) => (x.id === peca.id ? { ...x, status: "publicado" } : x)));
      setAviso(`Publicada no Instagram agora, às ${r.hora}.`);
    }
  }

  const fecharPrevia = useCallback(() => setVendo(null), []);
  const travada = publicada || (aprovada && !ajustando); // vinda da Programação, dá para corrigir mesmo aprovada
  const estilo = estilos.find((e) => e.id === (peca?.corpo.estilo ?? estiloId));
  const bloqueios = (peca?.corpo.avisos ?? []).filter((a) => a.nivel === "bloqueia");
  const Carregando = ({ de }: { de: string }) => (ocupado === de ? <Loader2 className="h-4 w-4 animate-spin" /> : null);

  const atual = peca?.corpo.estilo ?? estiloId;

  return (
    <AppShell title="Criação" description="Do assunto à peça pronta: pesquisa com fontes, texto no estilo da marca, arte e legenda. Depois é só aprovar, e a peça entra na grade.">
      {erro && <p className="mb-4 rounded-lg border border-destructive/30 bg-destructive/10 p-3 text-sm text-destructive">{erro}</p>}

      {/* Faixa de cima: de onde veio a peça (ajuste ou pauta), assunto e estilos */}
      {(ajustando && peca) || assunto ? (
        <div className="mb-3 grid gap-2 md:grid-cols-2">
          {ajustando && peca && (
            <div className="rounded-lg border border-primary/30 bg-primary/5 p-3 text-sm">
              <p className="flex items-center gap-1.5 text-xs font-medium text-primary">
                <MessageSquareText className="h-3.5 w-3.5" /> Ajuste pedido na Programação Editorial
              </p>
              <p className="mt-1 text-xs text-muted-foreground">
                Escreva em &quot;O que corrigir&quot; e a IA refaz o texto e a arte. Foto, enquadramento e estilo se trocam
                aqui mesmo. A versão anterior fica guardada.
              </p>
              <Link href="/programacao/?visao=aprovar" className="mt-2 inline-flex items-center gap-1 text-xs text-primary hover:underline">
                <ArrowLeft className="h-3 w-3" /> Voltar à Programação Editorial
              </Link>
            </div>
          )}
          {assunto && (
            <div className="rounded-lg border border-primary/30 bg-primary/5 p-3 text-sm">
              <p className="flex items-center gap-1.5 text-xs font-medium text-primary">
                <Newspaper className="h-3.5 w-3.5" /> Pauta do Planejamento · {assunto.rotulo}
              </p>
              <p className="mt-1 font-medium">{assunto.titulo}</p>
              <p className="mt-1 text-xs text-muted-foreground">
                A apuração já está na tela, sem gastar pesquisa nova. Cada peça gerada aqui fica ligada a esta pauta.
              </p>
              <Link href="/planejamento" className="mt-2 inline-flex items-center gap-1 text-xs text-primary hover:underline">
                <ArrowLeft className="h-3 w-3" /> Voltar ao Planejamento
              </Link>
            </div>
          )}
        </div>
      ) : null}

      <ProvaSocial marcada={avaliacaoMarcada} ocupado={!!ocupado} onProduzir={produzirProvaSocial} />

      <Card className="mb-4 space-y-3 p-4 hover:translate-y-0">
        <form onSubmit={pesquisar} className="flex flex-wrap items-center gap-2">
          <Input value={tema} onChange={(e) => setTema(e.target.value)}
            placeholder="Assunto, mesmo curto. Ex.: início do verão"
            className="min-w-[220px] flex-1" aria-label="Assunto" />
          <select value={area} onChange={(e) => setArea(e.target.value)} aria-label="Área"
            className="h-8 rounded-lg border border-border bg-background px-2 text-sm">
            {(areas.includes(area) || !areas.length ? areas : [area, ...areas]).map((a) => <option key={a}>{a}</option>)}
          </select>
          <Button type="submit" variant="outline" disabled={!!ocupado || tema.trim().length < 3}>
            {ocupado === "pesquisar" ? <Loader2 className="h-4 w-4 animate-spin" /> : <Search />} Pesquisar
          </Button>
          {!peca && (
            <Button type="button" onClick={gerar} disabled={!!ocupado || tema.trim().length < 3}>
              {ocupado === "gerar" ? <Loader2 className="h-4 w-4 animate-spin" /> : <Sparkles />} Gerar peça
            </Button>
          )}
        </form>
        {ocupado === "gerar" && <p className="text-xs text-muted-foreground">Escrevendo, escolhendo a foto e desenhando. Leva uns 30 segundos.</p>}

        {/* Gancho e estilo são escolhas independentes: um não desmarca o outro (pedido de 07/12/2026) */}
        {(gancho || peca) && (
          <div className="flex flex-wrap items-center gap-x-4 gap-y-2 rounded-lg border border-primary/30 bg-primary/5 px-3 py-2 text-sm">
            <span className="text-xs font-medium text-muted-foreground">Sua escolha:</span>
            <span className="flex min-w-0 items-center gap-1">
              <span className="text-xs text-muted-foreground">Gancho</span>
              {gancho ? (
                <>
                  <b className="font-medium">{gancho}</b>
                  <button type="button" onClick={() => setGancho("")} aria-label="Tirar o gancho" title="Tirar o gancho"
                    className="rounded p-0.5 text-muted-foreground hover:bg-muted"><X className="h-3.5 w-3.5" /></button>
                </>
              ) : <span className="text-xs text-muted-foreground">nenhum (a IA escolhe)</span>}
            </span>
            <span className="flex items-center gap-1">
              <span className="text-xs text-muted-foreground">Estilo</span>
              <b className="font-medium">{estilos.find((e) => e.id === estiloId)?.nome ?? estiloId}</b>
            </span>
            {peca && (
              <Button size="xs" variant="outline" onClick={gerar} disabled={!!ocupado || tema.trim().length < 3}
                title="Cria uma peça nova com este gancho e este estilo; a atual fica guardada em Criadas recentemente">
                <Carregando de="gerar" /><Sparkles /> Gerar nova com esta escolha</Button>
            )}
          </div>
        )}

        {ESTILO_DO_FORMATO.some((x) => formatos[x.chave]) && (
          <div>
            {/* 08/12/2026: estes cartões são GANCHOS. Antes, tocar trocava o estilo (e escolher outro estilo desmarcava o
                cartão). Agora marcam só o gancho; o estilo é escolhido à parte, na faixa abaixo. */}
            <p className="mb-1.5 text-xs font-medium text-muted-foreground">
              Ganchos do Jornalista (toque para a peça abrir com ele; o estilo você escolhe abaixo, à vontade):</p>
            <div className="grid gap-2 sm:grid-cols-3">
              {ESTILO_DO_FORMATO.filter((x) => formatos[x.chave]).map((x) => {
                const texto = formatos[x.chave] ?? "";
                const escolhido = gancho === texto;
                return (
                  <button key={x.chave} type="button" aria-pressed={escolhido} disabled={!!ocupado}
                    onClick={() => setGancho(escolhido ? "" : texto)}
                    className={cn("rounded-lg border p-2.5 text-left transition-colors hover:bg-muted",
                      escolhido ? "border-primary bg-primary/5" : "border-border")}>
                    <span className="text-[11px] font-medium text-muted-foreground">
                      {escolhido && <Check className="mr-1 inline h-3 w-3 text-primary" />}{x.rotulo}</span>
                    <p className="mt-0.5 text-sm leading-snug">{texto}</p>
                  </button>
                );
              })}
            </div>
          </div>
        )}

        <div>
          <p className="mb-1.5 text-xs text-muted-foreground">
            Estilo{estilo ? <>: <b className="font-medium text-foreground">{estilo.nome}</b></> : null}. Toque na miniatura para ver o
            modelo grande; toque no nome para escolher{peca ? " (a arte é refeita no estilo novo)" : ""}.
          </p>
          {!estilos.length && (
            <p className="rounded-lg border border-dashed border-border px-4 py-6 text-center text-sm text-muted-foreground">
              Os modelos de arte deste cliente ainda não foram criados.
            </p>
          )}
          <div className="flex gap-4 overflow-x-auto pb-2">
            {familias(estilos.filter((e) => e.familia !== PROVA_SOCIAL)).map(([familia, lista]) => (
              <div key={familia} className="flex-none">
                <p className="mb-1 text-[11px] font-medium text-muted-foreground">{familia}</p>
                <div className="flex gap-2">
                  {lista.map((e) => (
                    <div key={e.id} className={cn("flex w-[84px] flex-none flex-col items-center gap-1 rounded-lg border p-1.5 transition-colors hover:bg-muted",
                      atual === e.id ? "border-primary bg-primary/5" : "border-transparent")}>
                      <Miniatura id={e.id} vertical={e.formato === "vertical"} onAbrir={() => setVendo(e)} />
                      <button type="button" onClick={() => (peca ? setVendo(e) : setEstiloId(e.id))} disabled={!!ocupado}
                        title={e.descricao} className="w-full text-center text-[11px] leading-tight">
                        {e.nome}
                      </button>
                    </div>
                  ))}
                </div>
              </div>
            ))}
          </div>
        </div>
        {vendo && (
          <PreviaAberta estilo={vendo} atual={atual === vendo.id} ocupado={!!ocupado}
            onFechar={fecharPrevia}
            onUsar={() => { const id = vendo.id; setVendo(null); setEstiloId(id); if (peca && !publicada) redesenhar({ estilo: id }); }} />
        )}
      </Card>

      {/* Mesa: arte | abas (lg); apuração | arte | edição (2xl); uma coluna no celular */}
      <div className="grid items-start gap-4 lg:grid-cols-[minmax(0,0.9fr)_minmax(0,1.2fr)] 2xl:grid-cols-[minmax(0,0.85fr)_minmax(0,1.1fr)_minmax(0,1fr)]">
        <div className="lg:sticky lg:top-4 lg:col-start-1 lg:row-span-2 lg:row-start-1 2xl:col-start-2 2xl:row-span-1">
          {peca ? (
            <Painel>
              {(peca.corpo.imagens?.length ?? 0) > 1 ? (
                <div>
                  <div className="flex snap-x gap-2 overflow-x-auto pb-2">{peca.corpo.imagens!.map((src, i) => (
                    <a key={src} href={src} target="_blank" rel="noreferrer" className="w-[80%] flex-none snap-start">
                      <img src={src} alt={`Página ${i + 1}`} className="w-full rounded-md border border-border" loading="lazy" />
                    </a>))}</div>
                  <p className="text-xs text-muted-foreground">Carrossel de {peca.corpo.imagens!.length} páginas. Arraste para ver todas; toque numa página para abrir grande.</p>
                </div>
              ) : (
                <div className={cn("mx-auto", estilo?.formato === "vertical" ? "max-w-[300px]" : "max-w-[480px]")}>
                  <img src={peca.corpo.imagem} alt={peca.corpo.textos.alt ?? "Arte gerada"} className="w-full rounded-md border border-border" />
                </div>
              )}
              {peca.corpo.avisos.length > 0 && (
                <ul className="mt-3 space-y-1 text-sm">{peca.corpo.avisos.map((a) => (
                  <li key={a.motivo} className={a.nivel === "bloqueia" ? "text-destructive" : "text-amber-600"}>{a.nivel === "bloqueia" ? "Bloqueia: " : "Atenção: "}{a.motivo}</li>))}</ul>
              )}
              {estilo?.usa_foto && (
                <div className="mt-4">
                  <div className="mb-2 flex flex-wrap items-center justify-between gap-2">
                    <span className="text-sm font-medium">Foto</span>
                    <div className="flex gap-1">{FOCOS.map((f) => (
                      <Button key={f.v} size="xs" variant={(peca.corpo.foco ?? "50% 40%") === f.v ? "default" : "outline"}
                        onClick={() => redesenhar({ foco: f.v })} disabled={!!ocupado || travada}>{f.r}</Button>))}
                      <Button size="xs" variant="outline" onClick={maisFotos} disabled={!!ocupado || travada}><Carregando de="fotos" />Mais fotos</Button></div>
                  </div>
                  <div className="grid grid-cols-4 gap-2 sm:grid-cols-6">{peca.fotos.map((f) => (
                    <button key={f.url} type="button" onClick={() => redesenhar({ foto_url: f.url })} disabled={!!ocupado || travada}
                      className={cn("aspect-[3/4] overflow-hidden rounded border-2", peca.corpo.foto?.url === f.url ? "border-primary" : "border-transparent")}>
                      <img src={f.url.includes("pexels.com") ? `${f.url}?auto=compress&w=240` : f.url} alt="" className="h-full w-full object-cover" loading="lazy" />
                    </button>))}</div>
                  {peca.corpo.foto?.autor && <p className="mt-1 text-xs text-muted-foreground">Foto: {peca.corpo.foto.autor} ({peca.corpo.foto.fonte})</p>}
                </div>
              )}
            </Painel>
          ) : (
            <Card className="flex min-h-[320px] flex-col items-center justify-center gap-3 p-5 text-center text-sm text-muted-foreground hover:translate-y-0">
              {ocupado === "gerar" ? <Loader2 className="h-5 w-5 animate-spin" /> : null}
              A arte aparece aqui depois de &quot;Gerar peça&quot;.
            </Card>
          )}
        </div>

        <div className="flex gap-1 rounded-lg border border-border bg-card p-1 lg:col-start-2 lg:row-start-1 2xl:hidden" role="tablist">
          {([["apuracao", "Apuração"], ["peca", "Textos e publicar"]] as [Aba, string][]).map(([v, r]) => (
            <button key={v} type="button" role="tab" aria-selected={aba === v} onClick={() => setAba(v)}
              className={cn("flex-1 rounded-md px-3 py-1.5 text-sm transition-colors",
                aba === v ? "bg-primary text-primary-foreground" : "text-muted-foreground hover:bg-muted")}>{r}</button>
          ))}
        </div>

        <Painel titulo="Apuração"
          className={cn(aba === "apuracao" ? "block" : "hidden", "lg:col-start-2 lg:row-start-2 2xl:col-start-1 2xl:row-start-1 2xl:block")}>
          {!pesquisa ? (
            <p className="text-sm text-muted-foreground">Escreva o assunto lá em cima, mesmo curto (ex.: início do verão), e toque em Pesquisar. Aqui aparecem ganchos prontos do seu ramo, fatos com fonte e ângulos. Também dá para gerar direto, sem pesquisa.</p>
          ) : (
            <div className="space-y-3 text-sm">
              {pesquisa.profundidade && (
                <p className={cn("text-xs", pesquisa.profundidade.nivel === "rasa" ? "text-amber-600" : "text-muted-foreground")}>
                  Pesquisa {pesquisa.profundidade.nivel}: {pesquisa.profundidade.fatos_concretos} fatos concretos com fonte,{" "}
                  {pesquisa.profundidade.fontes} fontes ({pesquisa.profundidade.fontes_oficiais} oficiais).
                </p>
              )}
              {pesquisa.aviso && <p className="text-amber-600">{pesquisa.aviso}</p>}
              {!!pesquisa.ganchos?.length && (
                <div className="rounded-lg border border-border bg-muted/40 p-3">
                  <p className="font-medium">Ganchos prontos <span className="text-xs font-normal text-muted-foreground">(toque em um para a peça abrir com ele)</span></p>
                  <ul className="mt-2 space-y-2">{pesquisa.ganchos.map((g) => {
                    const escolhido = gancho === g.gancho;
                    return (
                      <li key={g.gancho}>
                        <button type="button" aria-pressed={escolhido}
                          onClick={() => { setGancho(escolhido ? "" : g.gancho); if (!escolhido && g.angulo) setTema(g.angulo); }}
                          className={cn("w-full rounded-md border px-3 py-2 text-left hover:bg-background",
                            escolhido ? "border-primary bg-background" : "border-border")}>
                          <span className="block font-medium">{escolhido && <Check className="mr-1 inline h-3.5 w-3.5 text-primary" />}{g.gancho}</span>
                          <span className="mt-0.5 block text-xs text-muted-foreground">
                            {g.angulo}{g.formato && <> · {g.formato}</>}
                          </span>
                        </button>
                        {g.url && <a href={g.url} target="_blank" rel="noreferrer" className="ml-3 text-xs text-primary hover:underline">fonte</a>}
                      </li>);
                  })}</ul>
                  {gancho && <p className="mt-2 text-xs text-muted-foreground">Gancho escolhido. Escolha o estilo lá em cima (o gancho continua marcado) e toque em {peca ? "Gerar nova com esta escolha" : "Gerar peça"}.</p>}
                </div>
              )}
              <p>{pesquisa.resumo}</p>
              {!!pesquisa.fatos?.length && (
                <div><p className="font-medium">Fatos com fonte</p>
                  <ul className="list-disc pl-5">{pesquisa.fatos.map((f) => (
                    <li key={f.fato}>{f.fato}{f.url && <> <a href={f.url} target="_blank" rel="noreferrer" className="text-xs text-primary hover:underline">fonte</a></>}</li>))}</ul></div>
              )}
              {pesquisa.base_legal.length > 0 && (
                <div><p className="font-medium">Base legal</p>
                  <ul className="list-disc pl-5">{pesquisa.base_legal.map((b) => <li key={b.lei}><b>{b.lei}</b>: {b.o_que_diz}</li>)}</ul></div>
              )}
              {!!pesquisa.jurisprudencia?.length && (
                <div><p className="font-medium">Tribunais</p>
                  <ul className="list-disc pl-5">{pesquisa.jurisprudencia.map((j) => <li key={j.referencia}><b>{j.referencia}</b>: {j.o_que_decide}</li>)}</ul></div>
              )}
              {!!pesquisa.novidades?.length && (
                <div><p className="font-medium">Novidades</p><ul className="list-disc pl-5">{pesquisa.novidades.map((n) => <li key={n}>{n}</li>)}</ul></div>
              )}
              {!!pesquisa.mitos?.length && (
                <div><p className="font-medium">Mitos</p>
                  <ul className="list-disc pl-5">{pesquisa.mitos.map((m) => <li key={m.mito}><s>{m.mito}</s> {m.verdade}</li>)}</ul></div>
              )}
              {[{ t: "Ângulos", l: pesquisa.pontos }, { t: "Situações reais", l: pesquisa.situacoes ?? [] },
                { t: "Perguntas do público", l: pesquisa.perguntas ?? [] }].filter((g) => g.l.length > 0).map((g) => (
                <div key={g.t}><p className="font-medium">{g.t} <span className="text-xs font-normal text-muted-foreground">(clique para usar como assunto)</span></p>
                  <div className="mt-1 flex flex-wrap gap-1.5">{g.l.map((p) => (
                    <button key={p} type="button" onClick={() => setTema(p)}
                      className="rounded-full border border-border px-2.5 py-1 text-left text-xs hover:bg-muted">{p}</button>))}</div></div>
              ))}
              {pesquisa.cuidados.length > 0 && <p className="text-muted-foreground">Cuidado: {pesquisa.cuidados.join(" ")}</p>}
              {pesquisa.fontes.length > 0 && (
                <details><summary className="cursor-pointer text-muted-foreground">{pesquisa.fontes.length} {pesquisa.fontes.length === 1 ? "fonte consultada" : "fontes consultadas"}</summary>
                  <ul className="mt-1 space-y-1">{pesquisa.fontes.map((f) => (
                    <li key={f.url}><a href={f.url} target="_blank" rel="noreferrer" className="text-primary underline-offset-2 hover:underline">{f.titulo || f.url}</a>{f.oficial && <span className="ml-1 text-xs text-emerald-700">oficial</span>}{f.data && <span className="ml-1 text-xs text-muted-foreground">{f.data}</span>}</li>))}</ul>
                </details>
              )}
            </div>
          )}
        </Painel>

        <Painel titulo="Textos e publicar"
          className={cn(aba === "peca" ? "block" : "hidden", "lg:col-start-2 lg:row-start-2 2xl:col-start-3 2xl:row-start-1 2xl:block")}>
          {!(peca && estilo) ? (
            <p className="text-sm text-muted-foreground">Depois de &quot;Gerar peça&quot;, os textos da arte, a legenda e os botões de aprovar e programar ficam aqui, ao lado da arte.</p>
          ) : (
            <div className="space-y-2">
              <div className="rounded-lg border border-border bg-muted/40 p-3">
                <label className="block text-sm font-medium" htmlFor="correcao">O que corrigir?</label>
                <textarea id="correcao" value={correcao} onChange={(ev) => setCorrecao(ev.target.value)} rows={3}
                  autoFocus={ajustando} disabled={!!ocupado || travada}
                  placeholder="Ex.: título mais curto; trocar “atraso” por “falta”; legenda mais direta, sem pergunta no fim."
                  className="mt-1 w-full rounded-lg border border-border bg-background p-2 text-sm" />
                <div className="mt-2 flex flex-wrap items-center gap-2">
                  <Button onClick={() => reescrever(correcao.trim())} disabled={!!ocupado || travada || correcao.trim().length < 3}>
                    <Carregando de="corrigir" /><Wand2 /> Corrigir com a IA</Button>
                  {ocupado === "corrigir" && <span className="text-xs text-muted-foreground">Corrigindo e desenhando de novo…</span>}
                </div>
              </div>
              {estilo.familia === PROVA_SOCIAL && (
                <p className="text-xs text-muted-foreground">
                  Prova social: o depoimento sai com as palavras da pessoa, como está no Google, e não se edita. A legenda e o
                  primeiro comentário você ajusta à vontade.</p>
              )}
              {estilo.campos.map((c) => {
                const travado = estilo.familia === PROVA_SOCIAL && TRAVADOS.includes(c.nome);
                const tam = (textos[c.nome] ?? "").replace(/\*/g, "").length;
                return (
                  <label key={c.nome} className="block text-sm">
                    <span className="flex justify-between"><span>{c.rotulo}</span>
                      <span className={cn("text-xs", tam > c.limite ? "text-destructive" : "text-muted-foreground")}>{tam}/{c.limite}</span></span>
                    <Input value={textos[c.nome] ?? ""} onChange={(ev) => setTextos({ ...textos, [c.nome]: ev.target.value })} title={c.dica}
                      readOnly={travado} disabled={travado} />
                  </label>
                );
              })}
              <p className="text-xs text-muted-foreground">Palavra entre *asteriscos* sai em itálico.</p>
              <label className="block text-sm">Legenda
                <textarea value={textos.legenda ?? ""} onChange={(ev) => setTextos({ ...textos, legenda: ev.target.value })}
                  rows={7} className="mt-1 w-full rounded-lg border border-border bg-background p-2 text-sm" /></label>
              <label className="block text-sm">Primeiro comentário
                <textarea value={textos.primeiro_comentario ?? ""} onChange={(ev) => setTextos({ ...textos, primeiro_comentario: ev.target.value })}
                  rows={3} className="mt-1 w-full rounded-lg border border-border bg-background p-2 text-sm" /></label>
              <div className="flex flex-wrap gap-2">
                <Button onClick={() => redesenhar()} disabled={!!ocupado || travada}><Carregando de="redesenhar" /><RefreshCw /> Aplicar na arte</Button>
                <Button variant="outline" onClick={() => reescrever()} disabled={!!ocupado || travada}><Carregando de="reescrever" /><Wand2 /> Reescrever com a IA</Button>
              </div>

              <div className="mt-2 flex flex-wrap items-center gap-2 border-t border-border pt-4">
                <BotaoBaixar id={peca.id} onErro={setErro} />
                {estilo.tipo_peca === "capa_reels" ? (
                  <span className="text-xs text-muted-foreground">A capa não vai sozinha para o feed: baixe e use como capa do Reels na hora de publicar o vídeo.</span>
                ) : publicada ? (
                  <p className="flex items-center gap-2 text-sm text-emerald-600"><Check className="h-4 w-4" /> Publicada no Instagram.</p>
                ) : aprovada ? (
                  <>
                    <p className="flex items-center gap-2 text-sm text-emerald-600"><Check className="h-4 w-4" /> Aprovada. A peça está na grade do Instagram (veja no Calendário).</p>
                    {(estilo.tipo_peca === "estatico" || estilo.tipo_peca === "carrossel") && (
                      <Button onClick={postarAgora} disabled={!!ocupado || bloqueios.length > 0}><Carregando de="postar" /><Send /> Postar agora</Button>
                    )}
                  </>
                ) : estilo.tipo_peca === "story" ? (
                  <Button onClick={aprovar} disabled={!!ocupado || bloqueios.length > 0}><Carregando de="aprovar" /><Check /> Aprovar</Button>
                ) : (
                  <>
                    <Button onClick={postarAgora} disabled={!!ocupado || bloqueios.length > 0} title="Aprova e publica no Instagram neste momento">
                      <Carregando de="postar" /><Send /> Postar agora</Button>
                    <Button variant="ghost" onClick={aprovar} disabled={!!ocupado || bloqueios.length > 0} title="Vai para o primeiro dia sem post do feed">
                      <Carregando de="aprovar" />Aprovar no próximo dia livre</Button>
                    {bloqueios.length > 0 && <span className="text-xs text-destructive">Corrija o que bloqueia antes de aprovar.</span>}
                  </>
                )}
                <Button variant="ghost" onClick={() => { setPeca(null); setAprovada(false); setPublicada(false); setTextos({}); setAviso(null); setAba("apuracao"); }}>
                  {assunto ? "Outra peça desta pauta" : "Nova peça"}</Button>
              </div>
              {aviso && <p className="mt-2 flex items-center gap-2 text-sm text-emerald-600"><Check className="h-4 w-4" /> {aviso}</p>}
              {(estilo.tipo_peca === "estatico" || estilo.tipo_peca === "carrossel") && bloqueios.length === 0 && !publicada && (
                <Programar peca={{ id: peca.id, rotulo: "", aprovada }} aprovarDepois={aprovar} onPronto={setAviso} />
              )}
            </div>
          )}
        </Painel>
      </div>

      {recentes.length > 0 && (
        <Painel titulo="Criadas recentemente" className="mt-4">
          <div className="flex gap-2 overflow-x-auto pb-2">{recentes.map((r) => (
            <button key={r.id} type="button" onClick={() => abrir(r)}
              className={cn("w-[84px] flex-none rounded-md p-0.5 text-left", peca?.id === r.id && "ring-2 ring-primary")}>
              <img src={r.corpo.imagem} alt="" className="aspect-[3/4] w-full rounded border border-border object-cover" loading="lazy" />
              <span className="text-[11px] text-muted-foreground">{r.status}</span>
            </button>))}</div>
        </Painel>
      )}
    </AppShell>
  );
}
