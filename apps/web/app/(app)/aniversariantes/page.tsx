"use client";

import { useEffect, useMemo, useState } from "react";
import { Check, ClipboardPaste, Copy, Mail, MessageCircle, Pencil, Plus, Search, Trash2 } from "lucide-react";
import { AppShell } from "@/components/app-shell";
import { Badge } from "@/components/ui/badge";
import { Button, buttonVariants } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { apiFetch } from "@/lib/api";
import { useEu } from "@/lib/cliente";
import {
  CATEGORIAS,
  dataCurta,
  faixas,
  linkWhatsApp,
  mensagemSugerida,
  quando,
  rotuloCategoria,
  rotuloCompleta,
  type Aniversariante,
  type Categoria,
} from "@/lib/aniversarios";

/* Aniversariantes da conta (pedido da Jessica, 09/12/2026): equipe, empresa (fundação), clientes e parceiros.
   Cada cliente do Orbit vê só os seus; os dados ficam no banco da conta, nunca no repositório. */

type Formulario = {
  nome: string;
  categoria: Categoria;
  data: string; // dd/mm ou dd/mm/aaaa
  telefone: string;
  email: string;
  observacao: string;
};

const VAZIO: Formulario = { nome: "", categoria: "equipe", data: "", telefone: "", email: "", observacao: "" };

const MODELO_LOTE = `# Uma pessoa por linha:  Nome | categoria | dd/mm/aaaa | telefone ou e-mail | observação
# Categorias: equipe, empresa, cliente, parceiro, outro. O ano é opcional.
Ana Souza | equipe | 12/03/1990 | (27) 99999-1111 | gosta de chocolate
Empresa Exemplo | empresa | 05/08/2015`;

function lerData(texto: string): { dia: number; mes: number; ano: number | null } | null {
  const m = texto.trim().match(/^(\d{1,2})\s*[/.-]\s*(\d{1,2})(?:\s*[/.-]\s*(\d{4}))?$/);
  if (!m) return null;
  return { dia: Number(m[1]), mes: Number(m[2]), ano: m[3] ? Number(m[3]) : null };
}

const campo =
  "w-full rounded-md border border-input bg-surface-raised px-3 py-2 text-sm text-foreground outline-none focus-visible:border-[var(--focus)] focus-visible:shadow-[0_0_0_3px_var(--cobre-suave)]";

export default function AniversariantesPage() {
  const eu = useEu();
  const conta = eu?.cliente.nome ?? "";
  const [lista, setLista] = useState<Aniversariante[] | null>(null);
  const [erro, setErro] = useState("");
  const [aviso, setAviso] = useState("");
  const [busca, setBusca] = useState("");
  const [filtro, setFiltro] = useState<Categoria | "todas">("todas");
  const [modo, setModo] = useState<"lista" | "form" | "lote">("lista");
  const [editandoId, setEditandoId] = useState<string | null>(null);
  const [form, setForm] = useState<Formulario>(VAZIO);
  const [lote, setLote] = useState("");
  const [salvando, setSalvando] = useState(false);
  const [copiado, setCopiado] = useState<string | null>(null);

  async function carregar() {
    try {
      const r = await apiFetch("/aniversariantes");
      if (!r.ok) throw new Error(String(r.status));
      setLista(await r.json());
    } catch {
      setErro("Não consegui carregar os aniversariantes deste cliente.");
    }
  }

  useEffect(() => {
    if (!eu) return;
    setLista(null);
    setErro("");
    carregar();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [eu]);

  const contagem = useMemo(() => {
    const c: Record<string, number> = { todas: lista?.length ?? 0 };
    for (const p of lista ?? []) c[p.categoria] = (c[p.categoria] ?? 0) + 1;
    return c;
  }, [lista]);

  const grupos = useMemo(() => {
    if (!lista) return [];
    const q = busca.trim().toLowerCase();
    const filtrada = lista.filter(
      (p) =>
        (filtro === "todas" || p.categoria === filtro) &&
        (!q || `${p.nome} ${p.observacao} ${p.email} ${p.telefone}`.toLowerCase().includes(q)),
    );
    return faixas(filtrada);
  }, [lista, busca, filtro]);

  const hojeQtd = lista?.filter((p) => p.dias === 0).length ?? 0;
  const semanaQtd = lista?.filter((p) => p.dias <= 7).length ?? 0;

  function novo() {
    setEditandoId(null);
    setForm(VAZIO);
    setErro("");
    setModo("form");
  }

  function editar(p: Aniversariante) {
    setEditandoId(p.id);
    setForm({
      nome: p.nome,
      categoria: p.categoria,
      data: `${String(p.dia).padStart(2, "0")}/${String(p.mes).padStart(2, "0")}${p.ano ? `/${p.ano}` : ""}`,
      telefone: p.telefone,
      email: p.email,
      observacao: p.observacao,
    });
    setErro("");
    setModo("form");
  }

  async function salvar() {
    const data = lerData(form.data);
    if (!form.nome.trim()) return setErro("Escreva o nome.");
    if (!data) return setErro("Escreva a data como dd/mm ou dd/mm/aaaa.");
    setSalvando(true);
    setErro("");
    try {
      const corpo = JSON.stringify({ ...form, nome: form.nome.trim(), ...data });
      const r = await apiFetch(editandoId ? `/aniversariantes/${editandoId}` : "/aniversariantes", {
        method: editandoId ? "PUT" : "POST",
        body: corpo,
      });
      if (r.status === 422) throw new Error("data");
      if (!r.ok) throw new Error(String(r.status));
      await carregar();
      setModo("lista");
      setAviso(editandoId ? "Alteração salva." : `${form.nome.trim()} entrou na lista.`);
    } catch (e) {
      setErro(e instanceof Error && e.message === "data" ? "Essa data não existe. Confira dia e mês." : "Não consegui salvar. Tente de novo.");
    } finally {
      setSalvando(false);
    }
  }

  async function importar() {
    setSalvando(true);
    setErro("");
    try {
      const r = await apiFetch("/aniversariantes/importar", { method: "POST", body: JSON.stringify({ texto: lote }) });
      if (!r.ok) throw new Error(String(r.status));
      const res: { criados: number; repetidos: number; erros: string[] } = await r.json();
      await carregar();
      const partes = [`${res.criados} ${res.criados === 1 ? "pessoa entrou" : "pessoas entraram"} na lista`];
      if (res.repetidos) partes.push(`${res.repetidos} já estava${res.repetidos === 1 ? "" : "m"} cadastrada${res.repetidos === 1 ? "" : "s"}`);
      if (res.erros.length) {
        setErro(`Linhas que não entraram:\n${res.erros.join("\n")}`);
        setLote(res.erros.map((e) => e.replace(/^Linha \d+: [^(]*\((.*)\)$/, "$1")).join("\n"));
      } else {
        setLote("");
        setModo("lista");
      }
      setAviso(partes.join("; ") + ".");
    } catch {
      setErro("Não consegui importar a lista. Tente de novo.");
    } finally {
      setSalvando(false);
    }
  }

  async function apagar(p: Aniversariante) {
    if (!window.confirm(`Tirar ${p.nome} da lista de aniversariantes?`)) return;
    const r = await apiFetch(`/aniversariantes/${p.id}`, { method: "DELETE" });
    if (r.ok) {
      setLista((l) => l?.filter((x) => x.id !== p.id) ?? null);
      setAviso(`${p.nome} saiu da lista.`);
    } else setErro("Não consegui apagar. Tente de novo.");
  }

  async function copiar(p: Aniversariante) {
    try {
      await navigator.clipboard.writeText(mensagemSugerida(p, conta));
      setCopiado(p.id);
      setTimeout(() => setCopiado((c) => (c === p.id ? null : c)), 2000);
    } catch {
      setErro("O navegador não deixou copiar.");
    }
  }

  return (
    <AppShell
      title="Aniversariantes"
      description={eu ? `Equipe, empresas, clientes e parceiros de ${conta}: quem faz aniversário e uma mensagem pronta.` : undefined}
      headerActions={
        modo === "lista" && lista ? (
          <div className="flex gap-2">
            <Button variant="outline" onClick={() => { setLote(""); setErro(""); setModo("lote"); }}>
              <ClipboardPaste data-icon="inline-start" strokeWidth={1.5} />
              Colar lista
            </Button>
            <Button onClick={novo}>
              <Plus data-icon="inline-start" strokeWidth={1.5} />
              Adicionar
            </Button>
          </div>
        ) : undefined
      }
    >
      {erro && <p className="mb-4 whitespace-pre-line rounded-md bg-erro-soft px-4 py-3 text-sm text-erro">{erro}</p>}
      {aviso && modo === "lista" && (
        <p className="mb-4 rounded-md bg-positivo-soft px-4 py-3 text-sm text-positivo">{aviso}</p>
      )}

      {modo === "form" && (
        <div className="grid max-w-2xl gap-4">
          <h2 className="font-display text-lg font-semibold text-ink">{editandoId ? "Editar aniversariante" : "Novo aniversariante"}</h2>
          <div className="grid gap-4 sm:grid-cols-2">
            <label className="grid gap-1.5 sm:col-span-2">
              <span className="text-sm font-medium text-ink">Nome</span>
              <Input value={form.nome} onChange={(e) => setForm({ ...form, nome: e.target.value })} placeholder="Nome da pessoa ou da empresa" autoFocus />
            </label>
            <label className="grid gap-1.5">
              <span className="text-sm font-medium text-ink">Categoria</span>
              <select value={form.categoria} onChange={(e) => setForm({ ...form, categoria: e.target.value as Categoria })} className={`${campo} h-10`}>
                {CATEGORIAS.map((c) => (
                  <option key={c.id} value={c.id}>{c.rotulo}</option>
                ))}
              </select>
            </label>
            <label className="grid gap-1.5">
              <span className="text-sm font-medium text-ink">{form.categoria === "empresa" ? "Data de fundação" : "Data de aniversário"}</span>
              <Input value={form.data} onChange={(e) => setForm({ ...form, data: e.target.value })} placeholder="dd/mm ou dd/mm/aaaa" inputMode="numeric" />
            </label>
            <label className="grid gap-1.5">
              <span className="text-sm font-medium text-ink">WhatsApp ou telefone</span>
              <Input value={form.telefone} onChange={(e) => setForm({ ...form, telefone: e.target.value })} placeholder="(27) 99999-0000" inputMode="tel" />
            </label>
            <label className="grid gap-1.5">
              <span className="text-sm font-medium text-ink">E-mail</span>
              <Input value={form.email} onChange={(e) => setForm({ ...form, email: e.target.value })} placeholder="opcional" inputMode="email" />
            </label>
            <label className="grid gap-1.5 sm:col-span-2">
              <span className="text-sm font-medium text-ink">Observação</span>
              <Input value={form.observacao} onChange={(e) => setForm({ ...form, observacao: e.target.value })} placeholder="Ex.: prefere ligação, gosta de flores" />
            </label>
          </div>
          <p className="text-[13px] text-ink-muted">Sem o ano, a lista mostra só o dia; com o ano, mostra quantos anos completa.</p>
          <div className="flex gap-2">
            <Button onClick={salvar} disabled={salvando}>{salvando ? "Salvando…" : "Salvar"}</Button>
            <Button variant="ghost" onClick={() => { setModo("lista"); setErro(""); }} disabled={salvando}>Cancelar</Button>
          </div>
        </div>
      )}

      {modo === "lote" && (
        <div className="grid max-w-3xl gap-4">
          <label className="grid gap-1.5">
            <span className="text-sm font-medium text-ink">Colar uma lista</span>
            <span className="text-[13px] text-ink-muted">
              Uma pessoa por linha: <code>Nome | categoria | dd/mm/aaaa | telefone ou e-mail | observação</code>. Quem já está na lista não entra de novo.
            </span>
            <textarea
              value={lote}
              onChange={(e) => setLote(e.target.value)}
              placeholder={MODELO_LOTE}
              rows={14}
              spellCheck={false}
              className={`${campo} font-mono text-[13px] leading-5`}
            />
          </label>
          <div className="flex gap-2">
            <Button onClick={importar} disabled={salvando || !lote.trim()}>{salvando ? "Importando…" : "Importar"}</Button>
            <Button variant="ghost" onClick={() => { setModo("lista"); setErro(""); }} disabled={salvando}>Voltar</Button>
          </div>
        </div>
      )}

      {modo === "lista" && lista && lista.length === 0 && (
        <div className="mx-auto max-w-xl rounded-lg border border-dashed border-line px-6 py-12 text-center">
          <p className="text-[15px] font-medium text-ink">Nenhum aniversariante cadastrado para {conta}.</p>
          <p className="mt-2 text-[13px] text-ink-muted">Adicione um por um ou cole a lista inteira de uma vez (equipe, empresas, clientes).</p>
        </div>
      )}

      {modo === "lista" && lista && lista.length > 0 && (
        <div className="grid gap-8">
          <p className="text-[15px] text-ink">
            {hojeQtd > 0 ? (
              <><strong className="font-semibold">{hojeQtd} {hojeQtd === 1 ? "aniversariante" : "aniversariantes"} hoje.</strong>{" "}</>
            ) : (
              "Ninguém faz aniversário hoje. "
            )}
            <span className="text-ink-muted">{semanaQtd} nos próximos 7 dias.</span>
          </p>

          <div className="flex flex-col gap-3 lg:flex-row lg:items-center lg:justify-between">
            <div className="flex flex-wrap gap-1.5" role="group" aria-label="Filtrar por categoria">
              {[{ id: "todas" as const, plural: "Todos" }, ...CATEGORIAS].map((c) => {
                const n = contagem[c.id] ?? 0;
                if (c.id !== "todas" && n === 0) return null;
                const ativo = filtro === c.id;
                return (
                  <Button key={c.id} size="sm" variant={ativo ? "default" : "outline"} aria-pressed={ativo} onClick={() => setFiltro(c.id)}>
                    {c.plural} <span className={ativo ? "opacity-80" : "text-ink-muted"}>{n}</span>
                  </Button>
                );
              })}
            </div>
            <div className="relative w-full max-w-sm">
              <Search className="pointer-events-none absolute left-3 top-1/2 size-4 -translate-y-1/2 text-ink-muted" strokeWidth={1.5} />
              <Input value={busca} onChange={(e) => setBusca(e.target.value)} placeholder="Procurar nome" className="pl-9" aria-label="Procurar aniversariante" />
            </div>
          </div>

          {grupos.length === 0 && <p className="text-sm text-ink-muted">Ninguém com esse filtro.</p>}

          {grupos.map((g) => (
            <section key={g.titulo} className="grid gap-3">
              <h2 className="font-display text-lg font-semibold text-ink">
                {g.titulo} <span className="text-sm font-normal text-ink-muted">{g.itens.length}</span>
              </h2>
              <ul className="grid gap-2 lg:grid-cols-2">
                {g.itens.map((p) => {
                  const msg = mensagemSugerida(p, conta);
                  const zap = p.telefone ? linkWhatsApp(p.telefone, msg) : null;
                  const extra = rotuloCompleta(p);
                  const hoje = p.dias === 0;
                  return (
                    <li
                      key={p.id}
                      className={`flex items-start gap-4 rounded-lg border px-4 py-3 ${hoje ? "border-[var(--cobre)] bg-cobre-suave" : "border-line bg-surface-raised"}`}
                    >
                      <div className="grid w-12 shrink-0 place-items-center rounded-md border border-line bg-surface px-1 py-1.5 text-center">
                        <span className="font-display text-xl font-semibold leading-none text-ink">{p.dia}</span>
                        <span className="text-[12px] uppercase text-ink-muted">{dataCurta(p.dia, p.mes).split(" ")[1]}</span>
                      </div>
                      <div className="min-w-0 flex-1">
                        <div className="flex flex-wrap items-center gap-2">
                          <span className="truncate text-[15px] font-medium text-ink">{p.nome}</span>
                          <Badge variant={hoje ? "marca" : "default"}>{rotuloCategoria(p.categoria)}</Badge>
                        </div>
                        <p className="text-[13px] text-ink-muted">
                          {quando(p.dias)}
                          {extra && ` · ${extra}`}
                          {p.telefone && ` · ${p.telefone}`}
                        </p>
                        {p.observacao && <p className="mt-1 text-[13px] text-ink-muted">{p.observacao}</p>}
                        <div className="mt-2 flex flex-wrap gap-1">
                          <Button size="xs" variant="outline" onClick={() => copiar(p)}>
                            {copiado === p.id ? <Check data-icon="inline-start" /> : <Copy data-icon="inline-start" strokeWidth={1.5} />}
                            {copiado === p.id ? "Copiada" : "Copiar mensagem"}
                          </Button>
                          {zap && (
                            <a href={zap} target="_blank" rel="noopener noreferrer" className={buttonVariants({ size: "xs", variant: "outline" })}>
                              <MessageCircle data-icon="inline-start" strokeWidth={1.5} />
                              WhatsApp
                            </a>
                          )}
                          {p.email && (
                            <a
                              href={`mailto:${p.email}?subject=${encodeURIComponent("Feliz aniversário!")}&body=${encodeURIComponent(msg)}`}
                              className={buttonVariants({ size: "xs", variant: "outline" })}
                            >
                              <Mail data-icon="inline-start" strokeWidth={1.5} />
                              E-mail
                            </a>
                          )}
                          <Button size="icon-xs" variant="ghost" onClick={() => editar(p)} aria-label={`Editar ${p.nome}`}>
                            <Pencil strokeWidth={1.5} />
                          </Button>
                          <Button size="icon-xs" variant="ghost" onClick={() => apagar(p)} aria-label={`Apagar ${p.nome}`}>
                            <Trash2 strokeWidth={1.5} />
                          </Button>
                        </div>
                      </div>
                    </li>
                  );
                })}
              </ul>
            </section>
          ))}
        </div>
      )}
    </AppShell>
  );
}
