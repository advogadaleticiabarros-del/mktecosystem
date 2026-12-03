"use client";

import { useState } from "react";
import Link from "next/link";
import { Loader2, Mail, type LucideIcon } from "lucide-react";
import { LogoGoogle, LogoInstagram, LogoLinkedIn, LogoSearchConsole, LogoTikTok } from "./marcas";
import { apiFetch, clienteEscolhido } from "@/lib/api";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { type Conexao, type Resumo, numero } from "./tipos";

const API = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

/**
 * Leva para o login da plataforma (OAuth); a API volta para o painel depois. Manda o cliente aberto na tela: sem
 * ele, a conexão feita pela administradora caía na conta do próprio login.
 */
function conectar(caminho: string) {
  const token = localStorage.getItem("token") ?? "";
  const cliente = clienteEscolhido();
  const extra = cliente ? `&cliente=${encodeURIComponent(cliente)}` : "";
  window.location.href = `${API}/integracoes/${caminho}/iniciar?token=${encodeURIComponent(token)}${extra}`;
}

const linkCls = "text-[13px] font-medium underline decoration-line-strong underline-offset-4 transition-colors duration-150 hover:decoration-ink";
const linkSecCls = "text-[13px] text-ink-muted underline decoration-line underline-offset-4 transition-colors duration-150 hover:text-ink";

/** Situação do canal em texto com ponto: sem pílula, o verde só marca o que está ligado. */
function Situacao({ ligado, texto }: { ligado: boolean; texto?: string }) {
  return (
    <span className={"inline-flex items-center gap-1.5 text-xs leading-4 " + (ligado ? "text-positivo" : "text-ink-muted")}>
      <span className={"size-1.5 rounded-full " + (ligado ? "bg-positivo" : "bg-line-strong")} />
      {texto ?? (ligado ? "Conectado" : "Não conectado")}
    </span>
  );
}

/**
 * Um cartão por canal, 3 por linha no computador (6 canais = 2 linhas cheias). Todos com a mesma altura:
 * nome e situação no topo, conta, números (ou o que falta) e as ações sempre no pé do cartão.
 */
function Cartao({
  nome,
  icone: Icone,
  ligado,
  situacao,
  conta,
  metricas = [],
  vazio,
  children,
}: {
  nome: string;
  icone: LucideIcon;
  ligado: boolean;
  situacao?: string;
  conta: string;
  metricas?: [string, string][];
  /** frase curta no lugar dos números, quando o canal não tem números para mostrar */
  vazio?: string;
  children: React.ReactNode;
}) {
  return (
    <li className="grid min-w-0 grid-rows-[auto_auto_1fr_auto] gap-4 rounded-xl border border-line bg-surface-raised p-5 sm:p-6">
      <div className="grid gap-1">
        <div className="flex items-center justify-between gap-3">
          <span className="inline-flex min-w-0 items-center gap-2.5 text-[15px] font-medium leading-6">
            <Icone className={"size-5 shrink-0 " + (ligado ? "text-ink" : "text-ink-muted opacity-50")} strokeWidth={1.5} />
            {nome}
          </span>
          <Situacao ligado={ligado} texto={situacao} />
        </div>
        <span className="truncate text-[13px] leading-5 text-ink-muted" title={conta}>{conta}</span>
      </div>
      <div className="border-t border-line" />
      {metricas.length > 0 ? (
        <div className="grid grid-cols-3 gap-4">
          {metricas.map(([v, r]) => (
            <div key={r} className="grid content-start gap-0.5">
              <span className="font-display text-2xl font-medium leading-8 tracking-[-0.02em] tabular-nums">{v}</span>
              <span className="text-xs leading-4 text-ink-muted">{r}</span>
            </div>
          ))}
        </div>
      ) : (
        <p className="m-0 text-[13px] leading-5 text-ink-muted">{vazio ?? ""}</p>
      )}
      <div className="flex flex-wrap items-center gap-x-4 gap-y-2">{children}</div>
    </li>
  );
}

function Desconectar({ aoConfirmar }: { aoConfirmar: () => Promise<void> }) {
  const [confirmar, setConfirmar] = useState(false);
  const [ocupado, setOcupado] = useState(false);
  if (!confirmar)
    return (
      <button type="button" className={linkSecCls} onClick={() => setConfirmar(true)}>
        Desconectar
      </button>
    );
  return (
    <span className="flex flex-wrap items-center gap-2 text-[13px] text-erro">
      Desconectar mesmo?
      <Button
        size="xs"
        variant="destructive"
        disabled={ocupado}
        onClick={async () => {
          setOcupado(true);
          await aoConfirmar();
          setOcupado(false);
          setConfirmar(false);
        }}
      >
        {ocupado && <Loader2 className="animate-spin" />} Sim, desconectar
      </Button>
      <Button size="xs" variant="ghost" onClick={() => setConfirmar(false)}>Manter</Button>
    </span>
  );
}

export function Canais({
  resumo,
  conexoes,
  setConexoes,
  tiktok,
}: {
  resumo: Resumo;
  conexoes: Conexao[];
  setConexoes: React.Dispatch<React.SetStateAction<Conexao[]>>;
  tiktok: { fila: number; rascunhos: number } | null;
}) {
  const ativa = (p: string) => conexoes.find((c) => c.plataforma === p && c.status === "ativo");
  const ig = ativa("instagram"), gb = ativa("google_business"), li = ativa("linkedin"), tt = ativa("tiktok");
  const [colarToken, setColarToken] = useState(false);
  const [token, setToken] = useState("");
  const [enviando, setEnviando] = useState(false);
  const [erro, setErro] = useState<string | null>(null);

  async function desconectar(caminho: string, plataforma: string) {
    await apiFetch(`/integracoes/${caminho}`, { method: "DELETE" });
    setConexoes((prev) => prev.filter((c) => c.plataforma !== plataforma));
  }

  async function conectarComToken() {
    setEnviando(true);
    setErro(null);
    try {
      const r = await apiFetch("/integracoes/instagram/token", { method: "POST", body: JSON.stringify({ access_token: token.trim() }) });
      if (!r.ok) {
        const corpo = await r.json().catch(() => null);
        setErro(corpo?.detail ?? "O Instagram não aceitou esse token. Confira se é o token do usuário do sistema.");
        return;
      }
      const nova = await r.json();
      setConexoes((prev) => [...prev.filter((c) => c.plataforma !== "instagram"), nova]);
      setColarToken(false);
      setToken("");
    } finally {
      setEnviando(false);
    }
  }

  return (
    <ul className="m-0 grid list-none gap-4 p-0 md:grid-cols-2 xl:grid-cols-3">
      <Cartao
        nome="Instagram"
        icone={LogoInstagram}
        ligado={!!ig}
        conta={ig ? `@${ig.nome_conta}` : "Seguidores, alcance e melhores posts"}
        metricas={ig && resumo.instagram ? [[numero(resumo.instagram.seguidores), "seguidores"], [numero(resumo.instagram.alcance_7d), "alcance em 7 dias"]] : []}
      >
        {ig ? (
          <>
            <Link href="/crescimento" className={linkCls}>Ver crescimento</Link>
            <Desconectar aoConfirmar={() => desconectar("instagram", "instagram")} />
          </>
        ) : (
          <>
            <button type="button" className={linkCls} onClick={() => conectar("instagram")}>Conectar</button>
            <button type="button" className={linkSecCls} onClick={() => setColarToken((v) => !v)}>{colarToken ? "Cancelar" : "Colar token"}</button>
          </>
        )}
        {colarToken && !ig && (
          <div className="grid w-full gap-2">
            <Input placeholder="Token do usuário do sistema (EAA…)" value={token} onChange={(e) => setToken(e.target.value)} />
            <Button size="sm" className="justify-self-start" disabled={enviando || !token.trim()} onClick={conectarComToken}>
              {enviando && <Loader2 className="animate-spin" />} {enviando ? "Conectando" : "Conectar com o token"}
            </Button>
            {erro && <p className="m-0 text-[13px] text-erro">{erro}</p>}
          </div>
        )}
      </Cartao>

      <Cartao
        nome="Perfil no Google"
        icone={LogoGoogle}
        ligado={!!gb}
        conta={gb ? gb.nome_conta : "Buscas, ligações e pedidos de rota"}
        metricas={
          gb && resumo.google_business
            ? [[numero(resumo.google_business.buscas), "buscas em 30 dias"], [numero(resumo.google_business.pedidos_rota), "rotas"], [numero(resumo.google_business.chamadas), "ligações"]]
            : []
        }
      >
        {gb && <Link href="/presenca" className={linkCls}>Abrir Google e site</Link>}
        <button type="button" className={gb ? linkSecCls : linkCls} onClick={() => conectar("google-business")} title="Pede de novo as permissões do Google (Perfil, Analytics e Search Console)">
          {gb ? "Reconectar" : "Conectar"}
        </button>
        {gb && <Desconectar aoConfirmar={() => desconectar("google-business", "google_business")} />}
      </Cartao>

      <Cartao nome="LinkedIn" icone={LogoLinkedIn} ligado={!!li} conta={li ? li.nome_conta : "Posts com aprovação antes de sair"}
        vazio={li ? "Posts da página saem pela fila, com aprovação antes. A conexão vale 60 dias." : undefined}>
        {li && <Link href="/linkedin" className={linkCls}>Abrir fila</Link>}
        <button type="button" className={li ? linkSecCls : linkCls} onClick={() => conectar("linkedin")} title="A conexão do LinkedIn vale 60 dias; reconectar renova o prazo">
          {li ? "Reconectar" : "Conectar"}
        </button>
        {li && <Desconectar aoConfirmar={() => desconectar("linkedin", "linkedin")} />}
      </Cartao>

      <Cartao
        nome="TikTok"
        icone={LogoTikTok}
        ligado={!!tt}
        conta={tt ? tt.nome_conta : "Agenda própria do TikTok"}
        metricas={tt && tiktok ? [[numero(tiktok.fila), "na fila"], [numero(tiktok.rascunhos), "esperando você"]] : []}
      >
        {tt && <Link href="/tiktok" className={linkCls}>Abrir TikTok</Link>}
        <button type="button" className={tt ? linkSecCls : linkCls} onClick={() => conectar("tiktok")}>
          {tt ? "Reconectar" : "Conectar"}
        </button>
        {tt && <Desconectar aoConfirmar={() => desconectar("tiktok", "tiktok")} />}
      </Cartao>

      <Cartao
        nome="Site e Search Console"
        icone={LogoSearchConsole}
        ligado={!!gb}
        situacao={gb ? "Pelo Google" : "Não conectado"}
        conta="Acessos do site, posição no Google e visitas vindas de IAs"
        vazio={gb ? "Usa a mesma conexão do Perfil no Google." : "Conecte o Perfil no Google para ver os dados do site."}
      >
        <Link href="/presenca#site" className={linkCls}>Abrir Google e site</Link>
      </Cartao>

      <Cartao
        nome="E-mail"
        icone={Mail}
        ligado={resumo.contatos_ativos > 0}
        situacao={resumo.contatos_ativos > 0 ? "Em uso" : "Sem lista"}
        conta={resumo.contatos_ativos > 0 ? "Lista de contatos e envios" : "Nenhum contato na lista ainda"}
        metricas={resumo.contatos_ativos > 0 ? [[numero(resumo.contatos_ativos), "contatos ativos"], [numero(resumo.emails_enviados), "e-mails entregues"]] : []}
      >
        <Link href="/emails" className={linkCls}>Abrir E-mails</Link>
      </Cartao>
    </ul>
  );
}
