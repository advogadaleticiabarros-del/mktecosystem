"use client";

import { useState } from "react";
import Link from "next/link";
import { BarChart3, Briefcase, Camera, Clapperboard, Loader2, Mail, MapPin, type LucideIcon } from "lucide-react";
import { apiFetch } from "@/lib/api";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { type Conexao, type Resumo, numero } from "./tipos";

const API = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

/** Leva para o login da plataforma (OAuth); a API volta para o painel depois. */
function conectar(caminho: string) {
  const token = localStorage.getItem("token") ?? "";
  window.location.href = `${API}/integracoes/${caminho}/iniciar?token=${encodeURIComponent(token)}`;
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
 * Um canal por linha, nas mesmas colunas: nome e conta | números | situação | ações.
 * No celular as colunas viram blocos empilhados na mesma ordem.
 */
function Cartao({
  nome,
  icone: Icone,
  ligado,
  situacao,
  conta,
  metricas = [],
  children,
}: {
  nome: string;
  icone: LucideIcon;
  ligado: boolean;
  situacao?: string;
  conta: string;
  metricas?: [string, string][];
  children: React.ReactNode;
}) {
  return (
    <li className="grid gap-3 border-t border-line py-4 first:border-t-0 first:pt-0 last:pb-0 lg:grid-cols-[minmax(0,1.1fr)_minmax(0,1.3fr)_128px_minmax(0,1.2fr)] lg:items-center lg:gap-6">
      <div className="grid min-w-0 grid-cols-[18px_minmax(0,1fr)] items-center gap-x-3 gap-y-0.5">
        <Icone className="size-[18px] text-ink-muted" strokeWidth={1.5} />
        <span className="text-sm font-medium leading-5">{nome}</span>
        <span className="col-start-2 truncate text-[13px] leading-5 text-ink-muted" title={conta}>{conta}</span>
      </div>
      <div className="flex flex-wrap gap-x-6 gap-y-1 pl-[30px] lg:pl-0">
        {metricas.map(([v, r]) => (
          <span key={r} className="inline-flex items-baseline gap-1.5 text-[13px] text-ink-muted">
            <span className="font-display text-base font-medium tabular-nums text-ink">{v}</span>
            {r}
          </span>
        ))}
      </div>
      <div className="pl-[30px] lg:pl-0"><Situacao ligado={ligado} texto={situacao} /></div>
      <div className="flex flex-wrap items-center gap-x-4 gap-y-2 pl-[30px] lg:justify-end lg:pl-0">{children}</div>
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
    <ul className="m-0 grid list-none p-0">
      <Cartao
        nome="Instagram"
        icone={Camera}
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
          <div className="grid w-full max-w-[420px] gap-2 lg:justify-self-end">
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
        icone={MapPin}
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

      <Cartao nome="LinkedIn" icone={Briefcase} ligado={!!li} conta={li ? li.nome_conta : "Posts com aprovação antes de sair"}>
        {li && <Link href="/linkedin" className={linkCls}>Abrir fila</Link>}
        <button type="button" className={li ? linkSecCls : linkCls} onClick={() => conectar("linkedin")} title="A conexão do LinkedIn vale 60 dias; reconectar renova o prazo">
          {li ? "Reconectar" : "Conectar"}
        </button>
        {li && <Desconectar aoConfirmar={() => desconectar("linkedin", "linkedin")} />}
      </Cartao>

      <Cartao
        nome="TikTok"
        icone={Clapperboard}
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
        icone={BarChart3}
        ligado={!!gb}
        situacao={gb ? "Pelo Google" : "Não conectado"}
        conta="Acessos do site, posição no Google e visitas vindas de IAs"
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
