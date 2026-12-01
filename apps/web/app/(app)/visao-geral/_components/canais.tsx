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

const linkCls = "text-[13px] font-medium underline decoration-line-strong underline-offset-4 transition-colors hover:decoration-ink";
const linkSecCls = "text-[13px] text-ink-muted underline decoration-line underline-offset-4 transition-colors hover:text-ink";

function Situacao({ ligado, texto }: { ligado: boolean; texto?: string }) {
  return (
    <span
      className={
        "inline-flex h-6 shrink-0 items-center gap-1.5 rounded-full px-2.5 text-xs font-medium before:size-1.5 before:rounded-full before:bg-current " +
        (ligado ? "bg-positivo-soft text-positivo" : "bg-surface-sunken text-ink-muted")
      }
    >
      {texto ?? (ligado ? "Conectado" : "Não conectado")}
    </span>
  );
}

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
    <div className="grid content-start gap-3 rounded-xl border border-line bg-surface-raised p-5 shadow-[var(--shadow-sm)] transition-[transform,box-shadow] duration-200 ease-[var(--ease-out)] hover:-translate-y-0.5 hover:shadow-[var(--shadow-md)] motion-reduce:transition-none motion-reduce:hover:translate-y-0">
      <div className="flex items-center justify-between gap-2">
        <b className="flex items-center gap-2 font-display text-[15px] font-semibold leading-[22px]">
          <Icone className="size-[18px] text-ink-muted" strokeWidth={1.5} />
          {nome}
        </b>
        <Situacao ligado={ligado} texto={situacao} />
      </div>
      <span className="truncate text-[13px] leading-[18px] text-ink-muted" title={conta}>{conta}</span>
      {metricas.length > 0 && (
        <div className="grid grid-cols-[repeat(auto-fit,minmax(72px,1fr))] gap-3 border-t border-line pt-3">
          {metricas.map(([v, r]) => (
            <div key={r} className="grid gap-0.5">
              <b className="font-display text-xl font-semibold leading-[26px] tabular-nums">{v}</b>
              <span className="text-xs leading-4 text-ink-muted">{r}</span>
            </div>
          ))}
        </div>
      )}
      <div className="flex flex-wrap items-center gap-x-4 gap-y-2">{children}</div>
    </div>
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
    <div className="grid grid-cols-[repeat(auto-fill,minmax(300px,1fr))] gap-4">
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
    </div>
  );
}
