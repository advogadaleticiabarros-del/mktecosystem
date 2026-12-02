"use client";

import { useEffect, useState } from "react";
import { useAreas } from "@/lib/cliente";
import Link from "next/link";
import { ArrowRight, ExternalLink, Loader2, Plus, RefreshCw, Search, X } from "lucide-react";
import { apiFetch } from "@/lib/api";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { cn } from "@/lib/utils";

export type Fonte = { nome: string; url: string; data: string | null };
export type Apuracao = {
  gancho?: string;
  fatos?: string;
  o_que_muda?: string;
  prazo?: string | null;
  local_es?: boolean;
  formatos?: { carrossel?: string; frase?: string; pergunta?: string };
  fontes?: Fonte[];
  verificacao?: { nivel: "oficial" | "confirmada" | "fonte_unica"; texto: string };
  pedido?: string | null;
};
export type Pauta = {
  id: string;
  titulo: string;
  angulo: string;
  area: string;
  origem: string;
  fonte: string;
  status: string;
  conteudo_bruto: string | null;
  data_editorial: string | null;
  criado_em: string;
  apuracao: Apuracao | null;
  relevancia: number | null;
  urgencia: "alta" | "media" | "baixa" | null;
};

/** O que a tela passa para as duas formas de ver. */
export type Acoes = {
  abrir: (p: Pauta) => void;
  mudarStatus: (p: Pauta, status: string) => Promise<void>;
  gerar: (p: Pauta) => Promise<void>;
};

export const AREAS = ["Trabalhista", "Família", "Previdenciário", "Consumidor"];

/** "trabalhista" e "Trabalhista" contam como a mesma área; "civel" vira "Cível". */
export function areaDe(p: Pauta): string {
  const a = (p.area || "Geral").trim();
  if (/^c[ií]vel$/i.test(a)) return "Cível";
  return a[0].toUpperCase() + a.slice(1).toLowerCase();
}

export const ORIGEM: Record<string, string> = {
  jornalista: "Jornalista do Orbit",
  referencia: "Referências importadas",
  manual: "Criadas à mão",
  radar: "Radar jurídico",
  criacao: "Criação",
};
export function origemDe(p: Pauta): string {
  const chave = p.origem.split("_")[0];
  return ORIGEM[chave] ?? "Outras";
}

export function quando(iso: string) {
  return new Date(iso).toLocaleDateString("pt-BR", { day: "2-digit", month: "2-digit" });
}

export function ordenar(lista: Pauta[]) {
  return [...lista].sort((a, b) => (b.relevancia ?? -1) - (a.relevancia ?? -1) || b.criado_em.localeCompare(a.criado_em));
}

function EtiquetaBase({ tom, children, title }: { tom?: "positivo" | "atencao" | "erro"; children: React.ReactNode; title?: string }) {
  return (
    <span
      title={title}
      className={cn(
        "inline-flex h-6 w-fit shrink-0 items-center gap-1.5 whitespace-nowrap rounded-full px-2.5 text-xs font-medium before:size-1.5 before:rounded-full before:bg-current",
        tom === "positivo" && "bg-positivo-soft text-positivo",
        tom === "atencao" && "bg-atencao-soft text-atencao",
        tom === "erro" && "bg-erro-soft text-erro",
        !tom && "bg-surface-sunken text-ink-muted",
      )}
    >
      {children}
    </span>
  );
}

export function Selo({ p }: { p: Pauta }) {
  const v = p.apuracao?.verificacao;
  if (!v) return <EtiquetaBase>{p.origem.startsWith("manual") ? "Pauta manual" : "Sem verificação"}</EtiquetaBase>;
  const cfg = { oficial: ["Fonte oficial", "positivo"], confirmada: ["Confirmada", "positivo"], fonte_unica: ["Fonte única", "atencao"] } as const;
  const [rotulo, tom] = cfg[v.nivel];
  return <EtiquetaBase tom={tom} title={v.texto}>{rotulo}</EtiquetaBase>;
}

export function Urgencia({ u }: { u: Pauta["urgencia"] }) {
  if (!u) return null;
  const [cor, rotulo] = { alta: ["bg-erro", "Urgente"], media: ["bg-atencao", "Esta semana"], baixa: ["bg-line-strong", "Sem pressa"] }[u];
  return (
    <span className="inline-flex items-center gap-1.5 text-xs text-ink-muted">
      <span className={cn("size-[7px] rounded-full", cor)} /> {rotulo}
    </span>
  );
}

export function Relevancia({ valor }: { valor: number | null }) {
  if (valor === null) return null;
  return (
    <span className="inline-flex items-center gap-1.5" title={`Relevância ${valor} de 100`}>
      <span className="h-1 w-11 overflow-hidden rounded-full bg-surface-sunken">
        <span className="block h-full rounded-full bg-ink-muted" style={{ width: `${valor}%` }} />
      </span>
      <span className="font-mono text-[11px] tabular-nums text-ink-muted">{valor}</span>
    </span>
  );
}

export function Meta({ p }: { p: Pauta }) {
  return (
    <span className="flex flex-wrap items-center gap-x-2 gap-y-1 text-xs text-ink-muted">
      <span>{areaDe(p)}</span>
      <Urgencia u={p.urgencia} />
      {p.apuracao?.local_es && <span>Espírito Santo</span>}
      <span className="ml-auto font-mono">{quando(p.criado_em)}</span>
    </span>
  );
}

const PASSOS_APURACAO = [
  "Buscando notícias no Google Notícias e na Tavily",
  "Juntando matérias que falam do mesmo fato",
  "Conferindo quantos veículos confirmam cada fato",
  "Escrevendo as pautas na voz do escritório",
];

export function Jornalista({
  pautas,
  onApurar,
  apurando,
  compacto = false,
}: {
  pautas: Pauta[];
  onApurar: (foco?: string) => void;
  apurando: boolean;
  compacto?: boolean;
}) {
  const [foco, setFoco] = useState("");
  const [passo, setPasso] = useState(0);
  useEffect(() => {
    if (!apurando) return setPasso(0);
    const t = setInterval(() => setPasso((p) => Math.min(p + 1, PASSOS_APURACAO.length - 1)), 9000);
    return () => clearInterval(t);
  }, [apurando]);

  const doJornalista = pautas.filter((p) => p.origem.startsWith("jornalista"));
  const ultima = doJornalista.reduce<string | null>((a, p) => (!a || p.criado_em > a ? p.criado_em : a), null);
  const ultimaTexto = ultima
    ? new Date(ultima).toLocaleString("pt-BR", { day: "2-digit", month: "2-digit", hour: "2-digit", minute: "2-digit" }).replace(",", " às")
    : null;

  return (
    <section
      className={cn(
        "grid gap-5 rounded-lg border border-line bg-surface-raised p-4 shadow-[var(--shadow-sm)] sm:px-6 sm:py-5",
        !compacto && "lg:grid-cols-[minmax(0,1fr)_minmax(0,1.1fr)] lg:items-end",
      )}
    >
      <div className="grid gap-1">
        <h2 className="font-sans text-[17px] font-medium leading-6">Jornalista do Orbit</h2>
        <p className="m-0 max-w-[60ch] text-sm leading-5 text-ink-muted">
          Todo dia às 7h40 ele lê as notícias das suas áreas, confere em quantos veículos cada fato saiu e entrega as pautas com fontes.
          {ultimaTexto ? ` Última ronda: ${ultimaTexto}.` : " A primeira ronda acontece amanhã às 7h40, ou agora pelo botão."}
        </p>
      </div>
      <div className="grid gap-3">
        <form
          className="grid gap-2"
          onSubmit={(e) => {
            e.preventDefault();
            if (foco.trim()) onApurar(foco.trim());
          }}
        >
          <label htmlFor="foco" className="text-[13px] font-medium leading-[18px]">Peça uma pauta sobre um assunto</label>
          <div className="flex flex-wrap gap-2">
            <div className="relative min-w-[200px] flex-1">
              <Search className="pointer-events-none absolute left-3 top-1/2 size-4 -translate-y-1/2 text-ink-muted" strokeWidth={1.5} />
              <Input id="foco" value={foco} onChange={(e) => setFoco(e.target.value)} placeholder="Ex.: estabilidade da gestante, pensão em atraso" className="pl-9" disabled={apurando} />
            </div>
            <Button type="submit" disabled={apurando || !foco.trim()}>Apurar</Button>
            <Button type="button" variant="outline" onClick={() => onApurar()} disabled={apurando}>
              {apurando ? <Loader2 className="animate-spin" /> : <RefreshCw />} Fazer a ronda agora
            </Button>
          </div>
        </form>
        {apurando && (
          <span className="text-[13px] text-ink-muted" aria-live="polite">
            {PASSOS_APURACAO[passo]}. Leva cerca de 1 minuto.
          </span>
        )}
      </div>
    </section>
  );
}

export function Detalhe({ pauta, acoes }: { pauta: Pauta; acoes: Acoes }) {
  const a = pauta.apuracao;
  const formatos = a?.formatos ?? {};
  const [ocupado, setOcupado] = useState<string | null>(null);
  const rodar = async (nome: string, fn: () => Promise<void>) => {
    setOcupado(nome);
    try {
      await fn();
    } finally {
      setOcupado(null);
    }
  };
  // Quantas peças já saíram desta pauta (vem do commit 8f3c361: pauta vira peça na Criação)
  const [pecas, setPecas] = useState<{ status: string }[] | null>(null);
  useEffect(() => {
    let vivo = true;
    setPecas(null);
    apiFetch(`/content?pauta_id=${pauta.id}`)
      .then((r) => (r.ok ? r.json() : []))
      .then((l: { status: string }[]) => vivo && setPecas(l))
      .catch(() => vivo && setPecas([]));
    return () => {
      vivo = false;
    };
  }, [pauta.id]);
  const aprovadas = pecas?.filter((p) => p.status === "aprovado" || p.status === "publicado").length ?? 0;
  const blocos = [
    ["Pergunta", formatos.pergunta],
    ["Frase", formatos.frase],
    ["Carrossel", formatos.carrossel],
  ].filter(([, t]) => t) as [string, string][];

  return (
    <div className="grid">
      <div className="grid gap-5 p-4 sm:p-6">
        <div className="grid gap-2.5">
          <Meta p={pauta} />
          <h2 className="font-display text-[22px] font-semibold leading-[30px] tracking-[-0.01em] text-balance">{pauta.titulo}</h2>
          {a?.gancho && <p className="m-0 text-[15px] leading-[22px] text-ink-muted">{a.gancho}</p>}
          {a?.prazo && (
            <p className="m-0 grid grid-cols-[auto_minmax(0,1fr)] gap-3 rounded-md bg-erro-soft px-4 py-3 text-sm text-erro before:mt-1.5 before:size-2 before:rounded-full before:bg-current">
              <span><b className="font-semibold">Prazo:</b> {a.prazo}</span>
            </p>
          )}
        </div>
        {a ? (
          <>
            {a.fatos && (
              <section className="grid gap-1.5">
                <h3 className="text-[13px] font-medium text-cobre-texto">O que aconteceu</h3>
                <p className="m-0 max-w-[72ch] text-sm leading-[21px]">{a.fatos}</p>
              </section>
            )}
            {a.o_que_muda && (
              <section className="grid gap-1.5">
                <h3 className="text-[13px] font-medium text-cobre-texto">O que muda para a cliente</h3>
                <p className="m-0 max-w-[72ch] text-sm leading-[21px]">{a.o_que_muda}</p>
              </section>
            )}
            {blocos.length > 0 && (
              <section className="grid gap-2">
                <h3 className="text-[13px] font-medium text-cobre-texto">Como pode virar editorial</h3>
                <div className="grid gap-2 sm:grid-cols-[repeat(auto-fit,minmax(170px,1fr))]">
                  {blocos.map(([r, t]) => (
                    <div key={r} className="rounded-md bg-surface-sunken px-3 py-2.5 text-[13px] leading-[19px]">
                      <span className="block text-[11px] text-ink-muted">{r}</span>
                      {t}
                    </div>
                  ))}
                </div>
              </section>
            )}
            <section className="grid gap-2">
              <div className="flex items-center justify-between gap-3">
                <h3 className="text-[13px] font-medium text-cobre-texto">Fontes · {a.fontes?.length ?? 0}</h3>
                <Selo p={pauta} />
              </div>
              {a.verificacao?.texto && <p className="m-0 text-[13px] text-ink-muted">{a.verificacao.texto}</p>}
              {!!a.fontes?.length && (
                <ul className="m-0 grid list-none divide-y divide-line rounded-md border border-line p-0">
                  {a.fontes.map((f) => (
                    <li key={f.url}>
                      <a href={f.url} target="_blank" rel="noreferrer" className="flex items-center justify-between gap-3 px-3 py-2.5 text-sm transition-colors hover:bg-surface-sunken">
                        <span className="font-medium">{f.nome}</span>
                        <span className="flex items-center gap-2 text-xs text-ink-muted">
                          {f.data && <span className="font-mono">{quando(f.data + "T12:00:00")}</span>}
                          <ExternalLink className="size-3.5" />
                        </span>
                      </a>
                    </li>
                  ))}
                </ul>
              )}
            </section>
          </>
        ) : (
          <section className="grid gap-1.5">
            <h3 className="text-[13px] font-medium text-cobre-texto">Material da pauta</h3>
            <p className="m-0 whitespace-pre-line text-sm leading-[21px] text-ink-muted">{pauta.conteudo_bruto || "Pauta criada à mão, sem material de apoio."}</p>
          </section>
        )}
      </div>
      <div className="flex flex-wrap items-center gap-2 border-t border-line bg-surface-sunken/60 px-4 py-3 sm:px-6">
        <Button disabled={!!ocupado} onClick={() => rodar("gerar", () => acoes.gerar(pauta))}>
          {ocupado === "gerar" && <Loader2 className="animate-spin" />}
          {pecas?.length ? "Produzir outra peça" : "Produzir conteúdo"}
        </Button>
        {!!pecas?.length && (
          <Link
            href={`/programacao/?visao=aprovar&pautaId=${pauta.id}`}
            className="inline-flex h-10 items-center gap-1.5 rounded-md px-3 text-sm font-medium transition-colors hover:bg-surface-sunken"
          >
            {pecas.length} {pecas.length === 1 ? "peça" : "peças"}
            {aprovadas > 0 && <span className="text-ink-muted">· {aprovadas} {aprovadas > 1 ? "aprovadas" : "aprovada"}</span>}
            <ArrowRight className="size-4" />
          </Link>
        )}
        {pauta.status !== "guardada" && pauta.status !== "em_producao" && (
          <Button variant="outline" disabled={!!ocupado} onClick={() => rodar("guardar", () => acoes.mudarStatus(pauta, "guardada"))}>Guardar para depois</Button>
        )}
        {pauta.status === "guardada" && (
          <Button variant="outline" disabled={!!ocupado} onClick={() => rodar("voltar", () => acoes.mudarStatus(pauta, "sugerida"))}>Voltar para novas</Button>
        )}
        {pauta.status !== "em_producao" && (
          <Button variant="ghost" className="text-ink-muted" disabled={!!ocupado} onClick={() => rodar("descartar", () => acoes.mudarStatus(pauta, "descartada"))}>Descartar</Button>
        )}
      </div>
    </div>
  );
}

/** Detalhe da pauta numa gaveta à direita (tela cheia no celular). */
export function Gaveta({ pauta, acoes, aoFechar }: { pauta: Pauta; acoes: Acoes; aoFechar: () => void }) {
  useEffect(() => {
    const esc = (e: KeyboardEvent) => e.key === "Escape" && aoFechar();
    window.addEventListener("keydown", esc);
    return () => window.removeEventListener("keydown", esc);
  }, [aoFechar]);
  return (
    <div className="fixed inset-0 z-50" role="dialog" aria-modal="true" aria-label={pauta.titulo}>
      <button type="button" className="absolute inset-0 bg-[var(--brand-noite)]/30" aria-label="Fechar" onClick={aoFechar} />
      <div className="absolute inset-y-0 right-0 grid w-full max-w-[600px] grid-rows-[auto_minmax(0,1fr)] border-l border-line bg-surface-raised shadow-[var(--shadow-md)]">
        <div className="flex justify-end px-3 pt-3">
          <Button size="icon-sm" variant="ghost" aria-label="Fechar" onClick={aoFechar}><X /></Button>
        </div>
        <div className="overflow-y-auto">
          <Detalhe pauta={pauta} acoes={acoes} />
        </div>
      </div>
    </div>
  );
}

export function NovaPauta({ onCriada }: { onCriada: () => void }) {
  const [aberto, setAberto] = useState(false);
  const [titulo, setTitulo] = useState("");
  const [area, setArea] = useState("Trabalhista");
  const areas = useAreas(AREAS);
  useEffect(() => {
    if (areas.length && AREAS.includes(area) && !areas.includes(area)) setArea(areas[0]);
  }, [areas, area]);

  const [angulo, setAngulo] = useState("direitos");
  const [salvando, setSalvando] = useState(false);
  const select = "h-10 rounded-md border border-line-strong bg-surface-raised px-3 text-[15px] text-ink";
  if (!aberto) {
    return (
      <Button variant="outline" onClick={() => setAberto(true)}>
        <Plus /> Criar pauta própria
      </Button>
    );
  }
  return (
    <form
      className="flex w-full flex-wrap items-center gap-2 rounded-lg border border-line bg-surface-raised p-3"
      onSubmit={async (e) => {
        e.preventDefault();
        setSalvando(true);
        try {
          await apiFetch("/pautas", { method: "POST", body: JSON.stringify({ titulo, area, angulo }) });
          setTitulo("");
          setAberto(false);
          onCriada();
        } finally {
          setSalvando(false);
        }
      }}
    >
      <Input aria-label="Tema da pauta" placeholder="Tema da pauta" value={titulo} onChange={(e) => setTitulo(e.target.value)} required autoFocus className="min-w-[220px] flex-1" />
      <select aria-label="Área" value={area} onChange={(e) => setArea(e.target.value)} className={select}>
        {areas.map((a) => <option key={a}>{a}</option>)}
      </select>
      <select aria-label="Ângulo" value={angulo} onChange={(e) => setAngulo(e.target.value)} className={select}>
        <option value="direitos">Ângulo: direitos</option>
        <option value="sinceridade">Ângulo: cautela</option>
      </select>
      <Button type="submit" disabled={salvando}>{salvando && <Loader2 className="animate-spin" />} Criar</Button>
      <Button type="button" variant="ghost" onClick={() => setAberto(false)}>Cancelar</Button>
    </form>
  );
}
