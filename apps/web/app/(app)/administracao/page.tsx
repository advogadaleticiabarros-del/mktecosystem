"use client";

import { useCallback, useEffect, useState } from "react";
import { ChevronLeft, ChevronRight, Copy, KeyRound, Loader2, Plus, Trash2 } from "lucide-react";
import { apiFetch } from "@/lib/api";
import { useEu } from "@/lib/cliente";
import { AppShell } from "@/components/app-shell";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { cn } from "@/lib/utils";

// Painel da administradora (pedido da Jessica, 02/12/2026): todos os clientes e usuários, volume de trabalho e horas
// do mês. Rotas em apps/api/app/routers/admin.py. As horas "no Orbit" contam janelas de 5 minutos com uso do painel ou
// do Claude pelo MCP; o trabalho feito fora do Orbit entra em "Lançar horas".

type Usuario = { id: string; nome: string; email: string; role: string; ultimo_acesso: string | null; horas_no_mes: number };
type Lancamento = { id: string; data: string; minutos: number; descricao: string; quem: string };
type Cliente = {
  id: string;
  nome: string;
  slug: string;
  nicho: string;
  ativo: boolean;
  ultimo_acesso: string | null;
  usuarios: Usuario[];
  visitantes: { nome: string; horas_no_mes: number }[];
  volume: {
    pautas: number;
    pecas: number;
    pecas_por_tipo: Record<string, number>;
    publicacoes: number;
    publicacoes_por_canal: Record<string, number>;
    emails: number;
  };
  horas: { painel: number; claude: number; lancadas: number; total: number };
  lancamentos: Lancamento[];
};
type Resumo = {
  mes: string;
  nichos: string[];
  clientes: Cliente[];
  totais: { clientes: number; ativos: number; usuarios: number; pecas: number; publicacoes: number; pautas: number; emails: number; horas: number };
};
type Historico = { mes: string; clientes: Record<string, { nome: string; pecas: number; publicacoes: number; horas: number }> }[];

const RAMOS: Record<string, string> = { juridico: "Advocacia", estetica: "Estética", software: "Software" };
const MESES = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"];

function nomeMes(mes: string, longo = false): string {
  const [a, m] = mes.split("-").map(Number);
  if (!longo) return `${MESES[m - 1]}/${String(a).slice(2)}`;
  const nome = new Date(a, m - 1, 1).toLocaleDateString("pt-BR", { month: "long" });
  return `${nome[0].toUpperCase()}${nome.slice(1)} de ${a}`;
}

function mudarMes(mes: string, passo: number): string {
  const [a, m] = mes.split("-").map(Number);
  const d = new Date(a, m - 1 + passo, 1);
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}`;
}

function mesAtual(): string {
  const d = new Date();
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}`;
}

function horas(h: number): string {
  if (!h) return "0 h";
  const inteiras = Math.floor(h);
  const min = Math.round((h - inteiras) * 60);
  if (!inteiras) return `${min} min`;
  return min ? `${inteiras} h ${min} min` : `${inteiras} h`;
}

function quando(iso: string | null): string {
  if (!iso) return "nunca entrou";
  const d = new Date(iso);
  const dias = Math.floor((Date.now() - d.getTime()) / 86_400_000);
  if (dias <= 0) return `hoje, ${d.toLocaleTimeString("pt-BR", { hour: "2-digit", minute: "2-digit" })}`;
  if (dias === 1) return "ontem";
  if (dias < 30) return `há ${dias} dias`;
  return d.toLocaleDateString("pt-BR");
}

async function erroDe(r: Response): Promise<string> {
  try {
    const j = await r.json();
    if (typeof j.detail === "string") return j.detail;
    if (Array.isArray(j.detail)) return "Confira os campos: " + j.detail.map((d: { loc: string[] }) => d.loc.at(-1)).join(", ");
  } catch {
    /* sem corpo */
  }
  return `Não deu certo (erro ${r.status}).`;
}

const rotulo = "text-[13px] leading-5 text-ink-muted";
const selectCls =
  "h-10 rounded-md border border-input bg-surface-raised px-2 text-[15px] text-ink outline-none focus-visible:border-[var(--focus)]";

/** Senha gerada: aparece uma vez só, com botão de copiar. */
function SenhaNova({ quem, senha, fechar }: { quem: string; senha: string; fechar: () => void }) {
  const [copiada, setCopiada] = useState(false);
  return (
    <div role="status" className="grid gap-3 rounded-xl border border-[var(--brand-cobre)] bg-surface-raised p-5">
      <p className="m-0 text-sm">
        Senha de <strong className="font-medium">{quem}</strong>. Ela aparece só agora: copie e guarde no arquivo de senhas antes de fechar.
      </p>
      <div className="flex flex-wrap items-center gap-2">
        <code className="rounded-md bg-surface-sunken px-3 py-2 font-mono text-[15px]">{senha}</code>
        <Button
          variant="outline"
          size="sm"
          onClick={() => navigator.clipboard.writeText(senha).then(() => setCopiada(true))}
        >
          <Copy /> {copiada ? "Copiada" : "Copiar"}
        </Button>
        <Button variant="ghost" size="sm" onClick={fechar}>
          Fechar
        </Button>
      </div>
    </div>
  );
}

function Faixa({ itens }: { itens: { rotulo: string; valor: string; detalhe?: string }[] }) {
  return (
    <section aria-label="Números do mês" className="grid grid-cols-2 overflow-hidden rounded-xl border border-line bg-surface-raised xl:grid-cols-4">
      {itens.map((n) => (
        <div key={n.rotulo} className="-ml-px -mt-px grid content-start gap-1 border-l border-t border-line px-5 py-5 sm:px-6">
          <span className={rotulo}>{n.rotulo}</span>
          <span className="font-display text-[28px] font-medium leading-9 tracking-[-0.02em] tabular-nums">{n.valor}</span>
          <span className="text-xs leading-4 text-ink-muted">{n.detalhe ?? " "}</span>
        </div>
      ))}
    </section>
  );
}

/** Tabela mês a mês: uma linha por cliente, uma coluna por mês, com barra das horas. */
function MesAMes({ historico }: { historico: Historico }) {
  const slugs = Array.from(new Set(historico.flatMap((m) => Object.keys(m.clientes))));
  const maior = Math.max(1, ...historico.flatMap((m) => Object.values(m.clientes).map((c) => c.horas)));
  return (
    <section className="grid gap-4 rounded-xl border border-line bg-surface-raised p-5 sm:p-6">
      <header className="flex flex-wrap items-baseline justify-between gap-2">
        <h2 className="m-0 text-base font-medium">Mês a mês</h2>
        <span className={rotulo}>horas · peças · publicações</span>
      </header>
      <div className="-mx-5 overflow-x-auto px-5 sm:-mx-6 sm:px-6">
        <table className="w-full min-w-[640px] border-collapse text-[13px] tabular-nums">
          <thead>
            <tr className="text-left text-ink-muted">
              <th className="py-2 pr-4 font-medium">Cliente</th>
              {historico.map((m) => (
                <th key={m.mes} className="px-2 py-2 font-medium">
                  {nomeMes(m.mes)}
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {slugs.map((slug) => (
              <tr key={slug} className="border-t border-line align-top">
                <td className="py-3 pr-4 text-sm font-medium">{historico.find((m) => m.clientes[slug])?.clientes[slug].nome}</td>
                {historico.map((m) => {
                  const c = m.clientes[slug];
                  return (
                    <td key={m.mes} className="px-2 py-3">
                      {c ? (
                        <div className="grid gap-1.5">
                          <span className="text-ink">{horas(c.horas)}</span>
                          <span aria-hidden className="h-1 rounded-full bg-surface-sunken">
                            <span className="block h-1 rounded-full bg-[var(--brand-cobre)]" style={{ width: `${(c.horas / maior) * 100}%` }} />
                          </span>
                          <span className="text-ink-muted">
                            {c.pecas} peças · {c.publicacoes} publ.
                          </span>
                        </div>
                      ) : (
                        <span className="text-ink-muted">—</span>
                      )}
                    </td>
                  );
                })}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </section>
  );
}

function CartaoCliente({
  c,
  nichos,
  mes,
  recarregar,
  mostrarSenha,
}: {
  c: Cliente;
  nichos: string[];
  mes: string;
  recarregar: () => void;
  mostrarSenha: (quem: string, senha: string) => void;
}) {
  const [erro, setErro] = useState("");
  const [ocupado, setOcupado] = useState(false);
  const [editando, setEditando] = useState(false);
  const [nome, setNome] = useState(c.nome);
  const [nicho, setNicho] = useState(c.nicho);
  const [novoUsuario, setNovoUsuario] = useState({ nome: "", email: "", role: "owner" });
  const [abrirUsuario, setAbrirUsuario] = useState(false);
  const [abrirHoras, setAbrirHoras] = useState(false);
  const [lanc, setLanc] = useState({ data: `${mes}-01`, horas: "1", descricao: "" });

  async function pedir(caminho: string, metodo: string, corpo?: unknown): Promise<Response | null> {
    setErro("");
    setOcupado(true);
    try {
      const r = await apiFetch(caminho, { method: metodo, body: corpo === undefined ? undefined : JSON.stringify(corpo) });
      if (!r.ok) {
        setErro(await erroDe(r));
        return null;
      }
      return r;
    } catch {
      setErro("Sem conexão com o Orbit.");
      return null;
    } finally {
      setOcupado(false);
    }
  }

  async function ligar() {
    const aviso = c.ativo
      ? `Desligar ${c.nome}? Os robôs automáticos (pautas, newsletter, radar) param para este cliente. O login continua funcionando.`
      : `Ligar ${c.nome}? Os robôs automáticos (pautas, newsletter, radar) passam a rodar para este cliente todos os dias.`;
    if (!window.confirm(aviso)) return;
    if (await pedir(`/admin/clientes/${c.id}`, "PATCH", { ativo: !c.ativo })) recarregar();
  }

  async function salvarCliente() {
    if (await pedir(`/admin/clientes/${c.id}`, "PATCH", { nome, nicho })) {
      setEditando(false);
      recarregar();
    }
  }

  async function criarUsuario(e: React.FormEvent) {
    e.preventDefault();
    const r = await pedir("/admin/usuarios", "POST", { cliente_id: c.id, ...novoUsuario });
    if (r) {
      const j = await r.json();
      mostrarSenha(`${j.usuario.nome} (${j.usuario.email})`, j.senha);
      setNovoUsuario({ nome: "", email: "", role: "owner" });
      setAbrirUsuario(false);
      recarregar();
    }
  }

  async function novaSenha(u: Usuario) {
    if (!window.confirm(`Gerar senha nova para ${u.nome}? A senha atual deixa de funcionar na hora.`)) return;
    const r = await pedir(`/admin/usuarios/${u.id}/nova-senha`, "POST");
    if (r) mostrarSenha(`${u.nome} (${u.email})`, (await r.json()).senha);
  }

  async function mudarPapel(u: Usuario, role: string) {
    if (await pedir(`/admin/usuarios/${u.id}`, "PATCH", { role })) recarregar();
  }

  async function apagar(u: Usuario) {
    if (!window.confirm(`Apagar o usuário ${u.nome} (${u.email})? Ele deixa de entrar no Orbit. O material do cliente fica.`)) return;
    if (await pedir(`/admin/usuarios/${u.id}`, "DELETE")) recarregar();
  }

  async function lancarHoras(e: React.FormEvent) {
    e.preventDefault();
    const minutos = Math.round(parseFloat(lanc.horas.replace(",", ".")) * 60);
    if (!minutos || minutos <= 0) return setErro("Informe as horas (ex.: 1,5).");
    if (await pedir("/admin/horas", "POST", { cliente_id: c.id, data: lanc.data, minutos, descricao: lanc.descricao })) {
      setLanc({ ...lanc, horas: "1", descricao: "" });
      setAbrirHoras(false);
      recarregar();
    }
  }

  async function apagarHoras(l: Lancamento) {
    if (!window.confirm(`Apagar o lançamento "${l.descricao}"?`)) return;
    if (await pedir(`/admin/horas/${l.id}`, "DELETE")) recarregar();
  }

  const tipos = Object.entries(c.volume.pecas_por_tipo);
  const canais = Object.entries(c.volume.publicacoes_por_canal);

  return (
    <section className="grid gap-6 rounded-xl border border-line bg-surface-raised p-5 sm:p-6">
      <header className="flex flex-wrap items-start justify-between gap-4">
        {editando ? (
          <div className="flex flex-wrap items-end gap-2">
            <label className="grid gap-1">
              <span className={rotulo}>Nome</span>
              <Input value={nome} onChange={(e) => setNome(e.target.value)} className="w-64" />
            </label>
            <label className="grid gap-1">
              <span className={rotulo}>Ramo</span>
              <select value={nicho} onChange={(e) => setNicho(e.target.value)} className={selectCls}>
                {nichos.map((n) => (
                  <option key={n} value={n}>
                    {RAMOS[n] ?? n}
                  </option>
                ))}
              </select>
            </label>
            <Button onClick={salvarCliente} disabled={ocupado}>
              Salvar
            </Button>
            <Button variant="ghost" onClick={() => setEditando(false)}>
              Cancelar
            </Button>
          </div>
        ) : (
          <div className="grid gap-1">
            <h2 className="m-0 text-lg font-medium leading-7">{c.nome}</h2>
            <p className={cn(rotulo, "m-0")}>
              {RAMOS[c.nicho] ?? c.nicho} · último uso {quando(c.ultimo_acesso)}
            </p>
          </div>
        )}
        <div className="flex flex-wrap items-center gap-2">
          <span
            className={cn(
              "rounded-full px-2.5 py-1 text-xs font-medium",
              c.ativo ? "bg-[var(--cobre-suave)] text-cobre-texto" : "bg-surface-sunken text-ink-muted",
            )}
          >
            {c.ativo ? "Ligado" : "Em preparação"}
          </span>
          {!editando && (
            <Button variant="ghost" size="sm" onClick={() => setEditando(true)}>
              Editar
            </Button>
          )}
          <Button variant="outline" size="sm" onClick={ligar} disabled={ocupado}>
            {c.ativo ? "Desligar" : "Ligar"}
          </Button>
        </div>
      </header>

      {erro && (
        <p role="alert" className="m-0 rounded-md bg-erro-soft px-3 py-2 text-sm text-erro">
          {erro}
        </p>
      )}

      <div className="grid gap-6 lg:grid-cols-2">
        <div className="grid content-start gap-3">
          <h3 className="m-0 text-sm font-medium">Volume no mês</h3>
          <dl className="m-0 grid grid-cols-2 gap-x-6 gap-y-3 text-sm sm:grid-cols-4">
            {[
              ["Pautas", c.volume.pautas],
              ["Peças", c.volume.pecas],
              ["Publicações", c.volume.publicacoes],
              ["E-mails", c.volume.emails],
            ].map(([r, v]) => (
              <div key={r as string} className="grid gap-0.5">
                <dt className={rotulo}>{r}</dt>
                <dd className="m-0 text-xl font-medium tabular-nums">{v}</dd>
              </div>
            ))}
          </dl>
          {(tipos.length > 0 || canais.length > 0) && (
            <p className={cn(rotulo, "m-0")}>
              {tipos.map(([t, n]) => `${n} ${t}`).join(" · ")}
              {tipos.length > 0 && canais.length > 0 && " — "}
              {canais.map(([t, n]) => `${n} no ${t}`).join(" · ")}
            </p>
          )}
        </div>

        <div className="grid content-start gap-3">
          <h3 className="m-0 text-sm font-medium">Horas no mês: {horas(c.horas.total)}</h3>
          <dl className="m-0 grid grid-cols-3 gap-x-6 gap-y-3 text-sm">
            {[
              ["No painel", c.horas.painel],
              ["Pelo Claude", c.horas.claude],
              ["Lançadas", c.horas.lancadas],
            ].map(([r, v]) => (
              <div key={r as string} className="grid gap-0.5">
                <dt className={rotulo}>{r}</dt>
                <dd className="m-0 text-xl font-medium tabular-nums">{horas(v as number)}</dd>
              </div>
            ))}
          </dl>
          {c.visitantes.length > 0 && (
            <p className={cn(rotulo, "m-0")}>
              Inclui {c.visitantes.map((v) => `${v.nome} (${horas(v.horas_no_mes)})`).join(", ")} trabalhando pelo seletor de cliente.
            </p>
          )}
        </div>
      </div>

      <div className="grid gap-3">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <h3 className="m-0 text-sm font-medium">Usuários ({c.usuarios.length})</h3>
          <Button variant="outline" size="sm" onClick={() => setAbrirUsuario((v) => !v)}>
            <Plus /> Usuário
          </Button>
        </div>
        {abrirUsuario && (
          <form onSubmit={criarUsuario} className="flex flex-wrap items-end gap-2 rounded-lg bg-surface-sunken p-3">
            <label className="grid gap-1">
              <span className={rotulo}>Nome</span>
              <Input required value={novoUsuario.nome} onChange={(e) => setNovoUsuario({ ...novoUsuario, nome: e.target.value })} className="w-48" />
            </label>
            <label className="grid gap-1">
              <span className={rotulo}>E-mail de login</span>
              <Input required type="email" value={novoUsuario.email} onChange={(e) => setNovoUsuario({ ...novoUsuario, email: e.target.value })} className="w-64" />
            </label>
            <label className="grid gap-1">
              <span className={rotulo}>Papel</span>
              <select value={novoUsuario.role} onChange={(e) => setNovoUsuario({ ...novoUsuario, role: e.target.value })} className={selectCls}>
                <option value="owner">Cliente</option>
                <option value="admin">Administradora</option>
              </select>
            </label>
            <Button type="submit" disabled={ocupado}>
              Criar e gerar senha
            </Button>
          </form>
        )}
        {c.usuarios.length === 0 ? (
          <p className={cn(rotulo, "m-0")}>Nenhum usuário neste cliente.</p>
        ) : (
          <ul className="m-0 grid list-none divide-y divide-line p-0">
            {c.usuarios.map((u) => (
              <li key={u.id} className="flex flex-wrap items-center justify-between gap-3 py-3">
                <div className="grid min-w-0 gap-0.5">
                  <span className="truncate text-sm font-medium">{u.nome}</span>
                  <span className={cn(rotulo, "truncate")}>
                    {u.email} · {quando(u.ultimo_acesso)} · {horas(u.horas_no_mes)} no mês
                  </span>
                </div>
                <div className="flex flex-wrap items-center gap-1.5">
                  <select
                    aria-label={`Papel de ${u.nome}`}
                    value={u.role}
                    onChange={(e) => mudarPapel(u, e.target.value)}
                    className={cn(selectCls, "h-8 text-[13px]")}
                  >
                    <option value="owner">Cliente</option>
                    <option value="admin">Administradora</option>
                  </select>
                  <Button variant="ghost" size="sm" onClick={() => novaSenha(u)} disabled={ocupado}>
                    <KeyRound /> Nova senha
                  </Button>
                  <Button variant="ghost" size="icon-sm" aria-label={`Apagar ${u.nome}`} onClick={() => apagar(u)} disabled={ocupado}>
                    <Trash2 />
                  </Button>
                </div>
              </li>
            ))}
          </ul>
        )}
      </div>

      <div className="grid gap-3">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <h3 className="m-0 text-sm font-medium">Horas fora do Orbit</h3>
          <Button variant="outline" size="sm" onClick={() => setAbrirHoras((v) => !v)}>
            <Plus /> Lançar horas
          </Button>
        </div>
        {abrirHoras && (
          <form onSubmit={lancarHoras} className="flex flex-wrap items-end gap-2 rounded-lg bg-surface-sunken p-3">
            <label className="grid gap-1">
              <span className={rotulo}>Dia</span>
              <Input required type="date" value={lanc.data} onChange={(e) => setLanc({ ...lanc, data: e.target.value })} className="w-40" />
            </label>
            <label className="grid gap-1">
              <span className={rotulo}>Horas</span>
              <Input required inputMode="decimal" value={lanc.horas} onChange={(e) => setLanc({ ...lanc, horas: e.target.value })} className="w-20" />
            </label>
            <label className="grid flex-1 gap-1">
              <span className={rotulo}>O que foi feito</span>
              <Input
                required
                minLength={2}
                placeholder="Ex.: reunião de pauta, gravação, edição de Reels"
                value={lanc.descricao}
                onChange={(e) => setLanc({ ...lanc, descricao: e.target.value })}
                className="min-w-56"
              />
            </label>
            <Button type="submit" disabled={ocupado}>
              Lançar
            </Button>
          </form>
        )}
        {c.lancamentos.length === 0 ? (
          <p className={cn(rotulo, "m-0")}>Nada lançado neste mês.</p>
        ) : (
          <ul className="m-0 grid list-none divide-y divide-line p-0">
            {c.lancamentos.map((l) => (
              <li key={l.id} className="flex items-center justify-between gap-3 py-2 text-sm">
                <span className="min-w-0">
                  <span className="tabular-nums text-ink-muted">{l.data.split("-").reverse().slice(0, 2).join("/")}</span> · {l.descricao}{" "}
                  <span className="text-ink-muted">({l.quem})</span>
                </span>
                <span className="flex shrink-0 items-center gap-1">
                  <span className="tabular-nums">{horas(l.minutos / 60)}</span>
                  <Button variant="ghost" size="icon-sm" aria-label={`Apagar lançamento ${l.descricao}`} onClick={() => apagarHoras(l)} disabled={ocupado}>
                    <Trash2 />
                  </Button>
                </span>
              </li>
            ))}
          </ul>
        )}
      </div>
    </section>
  );
}

function ClienteNovo({ nichos, aoCriar }: { nichos: string[]; aoCriar: () => void }) {
  const [nome, setNome] = useState("");
  const [nicho, setNicho] = useState(nichos[0] ?? "juridico");
  const [erro, setErro] = useState("");
  async function criar(e: React.FormEvent) {
    e.preventDefault();
    setErro("");
    const r = await apiFetch("/admin/clientes", { method: "POST", body: JSON.stringify({ nome, nicho }) });
    if (!r.ok) return setErro(await erroDe(r));
    setNome("");
    aoCriar();
  }
  return (
    <form onSubmit={criar} className="grid gap-3 rounded-xl border border-line bg-surface-raised p-5 sm:p-6">
      <h2 className="m-0 text-base font-medium">Cliente novo</h2>
      <p className={cn(rotulo, "m-0")}>Entra vazio e em preparação: nada de outro cliente vai junto, e os robôs automáticos só rodam depois que você ligar.</p>
      <div className="flex flex-wrap items-end gap-2">
        <label className="grid gap-1">
          <span className={rotulo}>Nome</span>
          <Input required minLength={2} value={nome} onChange={(e) => setNome(e.target.value)} className="w-72" />
        </label>
        <label className="grid gap-1">
          <span className={rotulo}>Ramo</span>
          <select value={nicho} onChange={(e) => setNicho(e.target.value)} className={selectCls}>
            {nichos.map((n) => (
              <option key={n} value={n}>
                {RAMOS[n] ?? n}
              </option>
            ))}
          </select>
        </label>
        <Button type="submit">Criar cliente</Button>
      </div>
      {erro && (
        <p role="alert" className="m-0 text-sm text-erro">
          {erro}
        </p>
      )}
    </form>
  );
}

export default function AdministracaoPage() {
  const eu = useEu();
  const [mes, setMes] = useState(mesAtual);
  const [resumo, setResumo] = useState<Resumo | null>(null);
  const [historico, setHistorico] = useState<Historico>([]);
  const [falhou, setFalhou] = useState("");
  const [senha, setSenha] = useState<{ quem: string; senha: string } | null>(null);
  const [mostrarNovo, setMostrarNovo] = useState(false);

  const carregar = useCallback(() => {
    setFalhou("");
    apiFetch(`/admin/resumo?mes=${mes}`)
      .then(async (r) => {
        if (!r.ok) throw new Error(await erroDe(r));
        setResumo(await r.json());
      })
      .catch((e: Error) => setFalhou(e.message));
    apiFetch("/admin/historico?meses=6")
      .then(async (r) => r.ok && setHistorico(await r.json()))
      .catch(() => {});
  }, [mes]);

  useEffect(() => {
    if (eu?.admin) carregar();
  }, [eu, carregar]);

  if (eu && !eu.admin) {
    return (
      <AppShell title="Administração">
        <p className="text-sm text-ink-muted">Esta tela é só da administradora.</p>
      </AppShell>
    );
  }

  const t = resumo?.totais;
  const naoEhAgora = mes !== mesAtual();

  return (
    <AppShell
      title="Clientes e usuários"
      description="Todos os clientes do Orbit: quem entra, o que foi produzido e quanto tempo levou."
      headerActions={
        <div className="flex items-center gap-1">
          <Button variant="ghost" size="icon-sm" aria-label="Mês anterior" onClick={() => setMes((m) => mudarMes(m, -1))}>
            <ChevronLeft />
          </Button>
          <span className="min-w-36 text-center text-sm font-medium tabular-nums">{nomeMes(mes, true)}</span>
          <Button variant="ghost" size="icon-sm" aria-label="Mês seguinte" disabled={!naoEhAgora} onClick={() => setMes((m) => mudarMes(m, 1))}>
            <ChevronRight />
          </Button>
        </div>
      }
    >
      <div className="grid gap-6">
        {senha && <SenhaNova quem={senha.quem} senha={senha.senha} fechar={() => setSenha(null)} />}
        {falhou && (
          <p role="alert" className="m-0 rounded-md bg-erro-soft px-3 py-2 text-sm text-erro">
            {falhou}
          </p>
        )}
        {!resumo && !falhou && (
          <p className="flex items-center gap-2 text-sm text-ink-muted">
            <Loader2 className="size-4 animate-spin" /> Carregando…
          </p>
        )}
        {resumo && t && (
          <>
            <Faixa
              itens={[
                { rotulo: "Clientes", valor: `${t.ativos} de ${t.clientes}`, detalhe: "ligados" },
                { rotulo: "Peças criadas", valor: String(t.pecas), detalhe: `${t.pautas} pautas` },
                { rotulo: "Publicações", valor: String(t.publicacoes), detalhe: `${t.emails} e-mails enviados` },
                { rotulo: "Horas de trabalho", valor: horas(t.horas), detalhe: `${t.usuarios} usuários` },
              ]}
            />
            {historico.length > 0 && <MesAMes historico={historico} />}
            <div className="flex justify-end">
              <Button variant="outline" onClick={() => setMostrarNovo((v) => !v)}>
                <Plus /> Cliente novo
              </Button>
            </div>
            {mostrarNovo && (
              <ClienteNovo
                nichos={resumo.nichos}
                aoCriar={() => {
                  setMostrarNovo(false);
                  carregar();
                }}
              />
            )}
            {resumo.clientes.map((c) => (
              <CartaoCliente
                key={`${c.id}-${resumo.mes}`}
                c={c}
                nichos={resumo.nichos}
                mes={resumo.mes}
                recarregar={carregar}
                mostrarSenha={(quem, s) => {
                  setSenha({ quem, senha: s });
                  window.scrollTo({ top: 0, behavior: "smooth" });
                }}
              />
            ))}
            <p className="m-0 text-xs leading-5 text-ink-muted">
              Horas no painel e pelo Claude: cada janela de 5 minutos com algum uso do Orbit conta 5 minutos (a sua navegação aqui nesta
              tela não conta). O trabalho feito fora do Orbit entra em “Lançar horas”. Publicações contam o que foi ao ar no mês pela
              agenda do Orbit, no Google e no LinkedIn.
            </p>
          </>
        )}
      </div>
    </AppShell>
  );
}
