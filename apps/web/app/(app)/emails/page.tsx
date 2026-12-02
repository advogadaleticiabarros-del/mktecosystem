"use client";

import { useCallback, useEffect, useMemo, useState, type FormEvent, type ReactNode } from "react";
import { useAreas } from "@/lib/cliente";
import Link from "next/link";
import { useRouter } from "next/navigation";
import {
  Archive,
  ArrowRight,
  CheckCircle2,
  FileText,
  Image as ImageIcon,
  Loader2,
  Mail,
  Sparkles,
  Users,
} from "lucide-react";
import { apiFetch } from "@/lib/api";
import { AppShell } from "@/components/app-shell";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { cn } from "@/lib/utils";

type Campaign = {
  id: string;
  tipo: string;
  assunto: string;
  corpo_html: string;
  corpo_texto: string;
  status: string;
  criado_em: string;
};

type Contact = {
  id: string;
  nome: string;
  email: string;
  origem: string;
  status: string;
  welcome_step: number;
  criado_em: string;
};

type Peca = { id: string; pauta_id: string; tipo: string; status: string; criado_em: string; corpo: { titulo?: string } };

const TIPO_LABEL: Record<string, string> = {
  boas_vindas_1: "Boas-vindas · 1º e-mail (na hora)",
  boas_vindas_2: "Boas-vindas · 2º e-mail (dia 2)",
  boas_vindas_3: "Boas-vindas · 3º e-mail (dia 5)",
  newsletter: "Newsletter semanal",
};

const STATUS: Record<string, { rotulo: string; cls: string }> = {
  rascunho: { rotulo: "Rascunho", cls: "bg-amber-500/15 text-amber-700 dark:text-amber-400" },
  aprovado: { rotulo: "Aprovado", cls: "bg-primary/10 text-primary" },
  enviado: { rotulo: "Enviado", cls: "bg-emerald-500/15 text-emerald-700 dark:text-emerald-400" },
};

const ABAS = [
  { chave: "rascunho", rotulo: "Para revisar" },
  { chave: "aprovado", rotulo: "Aprovados" },
  { chave: "enviado", rotulo: "Enviados" },
] as const;

const AREAS = ["Direito Trabalhista", "Direito Previdenciário", "Direito de Família", "Direito Constitucional", "Direito Empresarial"];

const SETE_DIAS = 7 * 24 * 60 * 60 * 1000;

async function chamar<T>(path: string, init?: RequestInit): Promise<T> {
  const r = await apiFetch(path, init);
  if (r.status === 401) {
    window.location.href = "/login";
    throw new Error("Sua sessão expirou. Entre de novo.");
  }
  const corpo = await r.json().catch(() => ({}));
  if (!r.ok) throw new Error(typeof corpo.detail === "string" ? corpo.detail : "Não deu certo. Tente de novo.");
  return corpo as T;
}

function quando(iso: string) {
  return new Date(iso).toLocaleDateString("pt-BR", { day: "2-digit", month: "2-digit" });
}

/** Cartão de uma ação do bloco "Criar". */
function Acao({ icone, titulo, texto, children }: { icone: ReactNode; titulo: string; texto: ReactNode; children: ReactNode }) {
  return (
    <Card className="flex flex-col gap-3 p-5 hover:translate-y-0">
      <div className="flex items-center gap-2.5">
        <span className="flex h-8 w-8 items-center justify-center rounded-lg bg-accent text-accent-foreground">{icone}</span>
        <h3 className="font-sans text-base font-medium">{titulo}</h3>
      </div>
      <p className="text-sm text-muted-foreground">{texto}</p>
      <div className="mt-auto space-y-2">{children}</div>
    </Card>
  );
}

function SeletorArea({ valor, onChange }: { valor: string; onChange: (v: string) => void }) {
  const areas = useAreas(AREAS);
  useEffect(() => {
    if (areas.length && AREAS.includes(valor) && !areas.includes(valor)) onChange(areas[0]);
  }, [areas, valor, onChange]);
  return (
    <select value={valor} onChange={(e) => onChange(e.target.value)}
      className="h-8 w-full rounded-lg border border-border bg-background px-2 text-sm">
      {areas.map((a) => <option key={a}>{a}</option>)}
    </select>
  );
}

/** Pesquisa o tema (com fontes) e escreve só o artigo do blog, que vai para a Aprovação. */
function ArtigoBlog({ onPronto }: { onPronto: () => void }) {
  const [tema, setTema] = useState("");
  const [area, setArea] = useState(AREAS[0]);
  const [etapa, setEtapa] = useState<"pesquisando" | "escrevendo" | null>(null);
  const [erro, setErro] = useState<string | null>(null);
  const [pronto, setPronto] = useState<{ pautaId: string; titulo: string } | null>(null);

  async function escrever(e: FormEvent) {
    e.preventDefault();
    if (tema.trim().length < 3) return;
    setErro(null); setPronto(null);
    try {
      setEtapa("pesquisando");
      const { pauta_id } = await chamar<{ pauta_id: string }>("/criacao/pesquisar", {
        method: "POST", body: JSON.stringify({ tema: tema.trim(), area }),
      });
      setEtapa("escrevendo");
      const [artigo] = await chamar<Peca[]>("/content/gerar", {
        method: "POST", body: JSON.stringify({ pauta_id, tipos: ["artigo"] }),
      });
      setPronto({ pautaId: pauta_id, titulo: artigo?.corpo.titulo ?? tema });
      setTema("");
      onPronto();
    } catch (err) {
      setErro((err as Error).message);
    } finally {
      setEtapa(null);
    }
  }

  return (
    <Acao icone={<FileText className="h-4 w-4" />} titulo="Artigo para o blog"
      texto="Pesquisa o tema com fontes e escreve o artigo na voz da Dra. Aprovado, vai para o blog e entra na newsletter da semana.">
      <form onSubmit={escrever} className="space-y-2">
        <Input value={tema} onChange={(e) => setTema(e.target.value)} placeholder="Ex.: atraso dá justa causa?" disabled={!!etapa} />
        <SeletorArea valor={area} onChange={setArea} />
        <Button type="submit" className="w-full" disabled={!!etapa || tema.trim().length < 3}>
          {etapa ? <Loader2 className="h-4 w-4 animate-spin" /> : <FileText className="h-4 w-4" />}
          {etapa === "pesquisando" ? "Pesquisando fontes…" : etapa === "escrevendo" ? "Escrevendo o artigo…" : "Pesquisar e escrever"}
        </Button>
      </form>
      {etapa && <p className="text-xs text-muted-foreground">Leva cerca de 1 minuto.</p>}
      {erro && <p className="text-xs text-destructive">{erro}</p>}
      {pronto && (
        <Link href={`/programacao/?visao=aprovar&pautaId=${pronto.pautaId}`}
          className="flex items-center justify-between gap-2 rounded-lg bg-emerald-500/10 px-3 py-2 text-sm text-emerald-700 hover:bg-emerald-500/15 dark:text-emerald-400">
          <span className="flex items-center gap-1.5"><CheckCircle2 className="h-4 w-4 shrink-0" /> Pronto: revisar “{pronto.titulo}”</span>
          <ArrowRight className="h-4 w-4 shrink-0" />
        </Link>
      )}
    </Acao>
  );
}

/** Leva o tema para a Criação, que pesquisa, escreve e desenha a peça do Instagram. */
function PecaInstagram() {
  const router = useRouter();
  const [tema, setTema] = useState("");
  const [area, setArea] = useState(AREAS[0]);
  return (
    <Acao icone={<ImageIcon className="h-4 w-4" />} titulo="Peça para o Instagram"
      texto="Abre a Criação com o tema: pesquisa, texto no estilo da marca, arte e legenda. Bom para divulgar o mesmo assunto do e-mail.">
      <form className="space-y-2" onSubmit={(e) => {
        e.preventDefault();
        if (tema.trim().length < 3) return;
        router.push(`/criacao?tema=${encodeURIComponent(tema.trim())}&area=${encodeURIComponent(area)}`);
      }}>
        <Input value={tema} onChange={(e) => setTema(e.target.value)} placeholder="Ex.: pensão atrasada" />
        <SeletorArea valor={area} onChange={setArea} />
        <Button type="submit" variant="outline" className="w-full" disabled={tema.trim().length < 3}>
          Abrir na Criação <ArrowRight className="h-4 w-4" />
        </Button>
      </form>
    </Acao>
  );
}

function CardCampanha({ campaign, onSalvar, onEditar }: {
  campaign: Campaign;
  onSalvar: (patch: Partial<Campaign>) => void;
  onEditar: (patch: Partial<Campaign>) => void;
}) {
  const enviado = campaign.status === "enviado";
  const st = STATUS[campaign.status] ?? { rotulo: campaign.status, cls: "bg-muted text-muted-foreground" };
  return (
    <Card className="flex flex-col gap-3 p-5 hover:translate-y-0">
      <div className="flex items-start justify-between gap-3">
        <p className="text-xs font-medium text-primary">{TIPO_LABEL[campaign.tipo] ?? campaign.tipo}</p>
        <span className={cn("rounded-full px-2 py-0.5 text-[11px] font-medium", st.cls)}>{st.rotulo}</span>
      </div>
      <label className="block text-xs text-muted-foreground">
        Assunto
        <Input className="mt-1" value={campaign.assunto} disabled={enviado}
          onChange={(e) => onEditar({ assunto: e.target.value })}
          onBlur={() => onSalvar({ assunto: campaign.assunto })} />
      </label>
      <details className="group rounded-lg bg-muted/40 p-3" open={campaign.status === "rascunho"}>
        <summary className="cursor-pointer text-xs font-semibold text-foreground">Texto do e-mail</summary>
        <textarea value={campaign.corpo_texto} disabled={enviado} rows={8}
          className="mt-2 w-full rounded-md border border-border bg-background p-3 text-sm leading-relaxed"
          onChange={(e) => onEditar({ corpo_texto: e.target.value })}
          onBlur={() => onSalvar({ corpo_texto: campaign.corpo_texto })} />
      </details>
      <div className="mt-auto flex flex-wrap items-center justify-between gap-2">
        <span className="font-mono text-[11px] text-muted-foreground">{quando(campaign.criado_em)}</span>
        {campaign.status === "rascunho" && (
          <div className="flex gap-1">
            <Button size="sm" variant="ghost" className="text-muted-foreground" onClick={() => onSalvar({ status: "arquivado" })}>
              <Archive className="h-4 w-4" /> Arquivar
            </Button>
            <Button size="sm" onClick={() => onSalvar({ status: "aprovado" })}>
              <CheckCircle2 className="h-4 w-4" /> Aprovar
            </Button>
          </div>
        )}
        {campaign.status === "aprovado" && (
          <span className="flex items-center gap-1.5 text-xs text-primary">
            <CheckCircle2 className="h-3.5 w-3.5" />
            {campaign.tipo === "newsletter" ? "Na fila de envio" : "Ativo na sequência"}
          </span>
        )}
      </div>
    </Card>
  );
}

export default function EmailsPage() {
  const [campaigns, setCampaigns] = useState<Campaign[] | null>(null);
  const [contacts, setContacts] = useState<Contact[]>([]);
  const [artigos, setArtigos] = useState<Peca[]>([]);
  const [gerando, setGerando] = useState<"boas-vindas" | "newsletter" | null>(null);
  const [erro, setErro] = useState<string | null>(null);
  const [aba, setAba] = useState<string>("rascunho");
  const [todosContatos, setTodosContatos] = useState(false);

  const carregar = useCallback(async () => {
    try {
      const [c, ct, a] = await Promise.all([
        chamar<Campaign[]>("/email/campaigns"),
        chamar<Contact[]>("/email/contacts"),
        chamar<Peca[]>("/content?tipo=artigo"),
      ]);
      setCampaigns(c); setContacts(ct); setArtigos(a);
    } catch (e) {
      setErro((e as Error).message);
    }
  }, []);

  useEffect(() => { carregar(); }, [carregar]);

  async function gerar(tipo: "boas-vindas" | "newsletter") {
    setGerando(tipo); setErro(null);
    try {
      await chamar(`/email/campaigns/gerar-${tipo}`, { method: "POST" });
      await carregar();
      setAba("rascunho");
    } catch (e) {
      setErro((e as Error).message);
    } finally {
      setGerando(null);
    }
  }

  async function salvar(campaign: Campaign, patch: Partial<Campaign>) {
    try {
      const updated = await chamar<Campaign>(`/email/campaigns/${campaign.id}`, { method: "PATCH", body: JSON.stringify(patch) });
      setCampaigns((prev) => (prev ?? []).flatMap((c) => (c.id !== campaign.id ? [c] : updated.status === "arquivado" ? [] : [updated])));
    } catch (e) {
      setErro((e as Error).message);
    }
  }

  function editar(id: string, patch: Partial<Campaign>) {
    setCampaigns((prev) => (prev ?? []).map((c) => (c.id === id ? { ...c, ...patch } : c)));
  }

  const ativos = contacts.filter((c) => c.status === "ativo").length;
  // Mesmo critério da newsletter: artigos aprovados ou publicados criados nos últimos 7 dias
  const artigosDaSemana = artigos.filter(
    (a) => (a.status === "aprovado" || a.status === "publicado") && Date.now() - new Date(a.criado_em).getTime() < SETE_DIAS,
  ).length;
  const artigosEmRevisao = artigos.filter((a) => a.status === "rascunho" || a.status === "ajuste").length;
  const temSequencia = (campaigns ?? []).some((c) => c.tipo.startsWith("boas_vindas"));

  const contagem = useMemo(() => {
    const n: Record<string, number> = {};
    for (const c of campaigns ?? []) n[c.status] = (n[c.status] ?? 0) + 1;
    return n;
  }, [campaigns]);

  const daAba = (campaigns ?? []).filter((c) => c.status === aba);
  const grupos = [
    { titulo: "Newsletters", lista: daAba.filter((c) => c.tipo === "newsletter") },
    { titulo: "Sequência de boas-vindas", lista: daAba.filter((c) => c.tipo.startsWith("boas_vindas")).sort((a, b) => a.tipo.localeCompare(b.tipo)) },
    { titulo: "Outros", lista: daAba.filter((c) => c.tipo !== "newsletter" && !c.tipo.startsWith("boas_vindas")) },
  ].filter((g) => g.lista.length > 0);

  return (
    <AppShell
      title="E-mails"
      description="Newsletter, boas-vindas e o que alimenta os dois: artigos do blog e peças do Instagram. Nada sai sem a sua aprovação."
      headerActions={
        <a href="#contatos" className="flex items-center gap-2 rounded-md border border-border px-3 py-1.5 text-sm text-muted-foreground hover:text-foreground">
          <Users className="h-4 w-4 text-primary" />
          {ativos} {ativos === 1 ? "contato ativo" : "contatos ativos"}
        </a>
      }
    >
      <div className="space-y-8">
        {erro && <p className="rounded-lg bg-destructive/10 px-4 py-3 text-sm text-destructive">{erro}</p>}

        <section>
          <h2 className="mb-3 font-sans text-lg font-medium">Criar</h2>
          <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-4">
            <ArtigoBlog onPronto={carregar} />
            <PecaInstagram />
            <Acao icone={<Mail className="h-4 w-4" />} titulo="Newsletter da semana"
              texto={<>Junta os artigos aprovados nos últimos 7 dias num e-mail só.{" "}
                <span className={artigosDaSemana ? "text-foreground" : "text-amber-700 dark:text-amber-400"}>
                  {artigosDaSemana === 0 ? "Nenhum artigo aprovado nesta semana ainda." :
                    `${artigosDaSemana} ${artigosDaSemana === 1 ? "artigo pronto" : "artigos prontos"} para entrar.`}
                </span>
                {artigosEmRevisao > 0 && <> <Link href="/programacao/?visao=aprovar" className="text-primary hover:underline">{artigosEmRevisao} em revisão</Link>.</>}
              </>}>
              <Button className="w-full" variant="outline" onClick={() => gerar("newsletter")} disabled={gerando !== null || artigosDaSemana === 0}>
                {gerando === "newsletter" ? <Loader2 className="h-4 w-4 animate-spin" /> : <Mail className="h-4 w-4" />}
                {gerando === "newsletter" ? "Montando…" : "Montar newsletter"}
              </Button>
            </Acao>
            <Acao icone={<Sparkles className="h-4 w-4" />} titulo="Boas-vindas"
              texto={<>Três e-mails para quem deixa o contato no site: na hora, no dia 2 e no dia 5.{" "}
                {temSequencia && <span className="text-foreground">A sequência já existe; gerar cria uma versão nova para revisar.</span>}</>}>
              <Button className="w-full" variant="outline" onClick={() => gerar("boas-vindas")} disabled={gerando !== null}>
                {gerando === "boas-vindas" ? <Loader2 className="h-4 w-4 animate-spin" /> : <Sparkles className="h-4 w-4" />}
                {gerando === "boas-vindas" ? "Escrevendo…" : temSequencia ? "Gerar versão nova" : "Gerar sequência"}
              </Button>
            </Acao>
          </div>
        </section>

        <section>
          <div className="mb-3 flex flex-wrap items-center justify-between gap-3">
            <h2 className="font-sans text-lg font-medium">Campanhas</h2>
            <div className="flex flex-wrap gap-1 rounded-lg bg-muted p-1" role="tablist">
              {ABAS.map((a) => (
                <button key={a.chave} role="tab" aria-selected={aba === a.chave} onClick={() => setAba(a.chave)}
                  className={cn("rounded-md px-3 py-1.5 text-sm font-medium transition-colors focus-visible:outline-2 focus-visible:outline-primary",
                    aba === a.chave ? "bg-card text-foreground shadow-sm" : "text-muted-foreground hover:text-foreground")}>
                  {a.rotulo}
                  <span className="ml-1.5 font-mono text-xs text-muted-foreground">{contagem[a.chave] ?? 0}</span>
                </button>
              ))}
            </div>
          </div>
          {!campaigns ? (
            <div className="flex justify-center py-16"><Loader2 className="h-6 w-6 animate-spin text-muted-foreground" /></div>
          ) : grupos.length === 0 ? (
            <div className="rounded-xl border border-dashed p-8 text-center text-sm text-muted-foreground">
              {aba === "rascunho" ? "Nada para revisar. Monte a newsletter ou gere as boas-vindas no bloco Criar." :
                aba === "aprovado" ? "Nenhum e-mail aprovado esperando envio." : "Nenhum e-mail enviado ainda."}
            </div>
          ) : (
            <div className="space-y-6">
              {grupos.map((g) => (
                <div key={g.titulo}>
                  <h3 className="mb-2 text-xs font-semibold text-muted-foreground">{g.titulo}</h3>
                  <div className="grid gap-4 lg:grid-cols-2 xl:grid-cols-3">
                    {g.lista.map((c) => (
                      <CardCampanha key={c.id} campaign={c} onSalvar={(p) => salvar(c, p)} onEditar={(p) => editar(c.id, p)} />
                    ))}
                  </div>
                </div>
              ))}
            </div>
          )}
        </section>

        <section id="contatos" className="scroll-mt-6">
          <h2 className="mb-3 font-sans text-lg font-medium">
            Contatos <span className="font-mono text-sm font-normal text-muted-foreground">{contacts.length}</span>
          </h2>
          {contacts.length === 0 ? (
            <div className="rounded-xl border border-dashed p-8 text-center text-sm text-muted-foreground">
              Ninguém deixou o contato ainda. Os cadastros das páginas do site aparecem aqui.
            </div>
          ) : (
            <Card className="gap-0 overflow-hidden p-0 hover:translate-y-0">
              <div className="overflow-x-auto">
                <table className="w-full text-sm">
                  <thead className="bg-muted/50 text-left text-xs text-muted-foreground">
                    <tr>
                      <th className="px-4 py-2 font-medium">Nome</th>
                      <th className="px-4 py-2 font-medium">E-mail</th>
                      <th className="hidden px-4 py-2 font-medium sm:table-cell">Origem</th>
                      <th className="hidden px-4 py-2 font-medium md:table-cell">Boas-vindas</th>
                      <th className="hidden px-4 py-2 font-medium sm:table-cell">Desde</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y">
                    {(todosContatos ? contacts : contacts.slice(0, 8)).map((c) => (
                      <tr key={c.id} className={c.status !== "ativo" ? "text-muted-foreground" : undefined}>
                        <td className="px-4 py-2.5 font-medium">{c.nome}{c.status !== "ativo" && <span className="ml-1.5 text-xs font-normal">({c.status})</span>}</td>
                        <td className="max-w-[180px] truncate px-4 py-2.5 sm:max-w-none">{c.email}</td>
                        <td className="hidden px-4 py-2.5 text-muted-foreground sm:table-cell">{c.origem}</td>
                        <td className="hidden px-4 py-2.5 text-muted-foreground md:table-cell">{c.welcome_step} de 3</td>
                        <td className="hidden px-4 py-2.5 font-mono text-xs text-muted-foreground sm:table-cell">{quando(c.criado_em)}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
              {contacts.length > 8 && (
                <button onClick={() => setTodosContatos((v) => !v)} className="w-full border-t py-2.5 text-sm text-primary hover:bg-muted/40">
                  {todosContatos ? "Mostrar menos" : `Ver todos os ${contacts.length}`}
                </button>
              )}
            </Card>
          )}
        </section>
      </div>
    </AppShell>
  );
}
