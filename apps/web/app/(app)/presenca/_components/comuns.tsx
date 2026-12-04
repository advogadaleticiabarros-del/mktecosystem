"use client";

import { useEffect, useState } from "react";
import { ExternalLink } from "lucide-react";
import { apiFetch } from "@/lib/api";
import { cn } from "@/lib/utils";
import { numero, variacao, type ErroSecao, type ProblemaOab } from "./tipos";

/* Peças da tela Google e site no caderno Satelis: números em faixa (não em cartões
   soltos), avisos com a cor do status, tabelas com cabeçalho discreto. */

/** Faixa de números: um cartão só, com divisórias entre os números. */
export function Faixa({ children, colunas = 4 }: { children: React.ReactNode; colunas?: 2 | 3 | 4 }) {
  return (
    <div
      className={cn(
        "grid grid-cols-2 overflow-hidden rounded-lg border border-line bg-surface-raised",
        colunas === 3 && "sm:grid-cols-3",
        colunas === 4 && "md:grid-cols-4",
      )}
    >
      {children}
    </div>
  );
}

/** Um número da faixa: rótulo, valor e a comparação com o período anterior, por extenso. */
export function Kpi({
  rotulo,
  valor,
  anterior,
  sufixo,
  ajuda,
  comparacao = "o período anterior",
}: {
  rotulo: string;
  valor: number | string;
  anterior?: number;
  sufixo?: string;
  ajuda?: string;
  comparacao?: string;
}) {
  const v = typeof valor === "number" && anterior !== undefined ? variacao(valor, anterior) : null;
  return (
    <div className="-ml-px -mt-px grid content-start gap-0.5 border-l border-t border-line px-4 py-4 sm:px-5" title={ajuda}>
      <span className="text-xs leading-4 text-ink-muted">{rotulo}</span>
      <b className="font-display text-2xl font-semibold leading-8 tracking-[-0.01em] tabular-nums">
        {typeof valor === "number" ? numero(valor) : valor}
        {sufixo && <span className="ml-1 font-sans text-sm font-normal text-ink-muted">{sufixo}</span>}
      </b>
      {v !== null && (
        <span className={cn("text-xs leading-4", v > 0 ? "text-positivo" : v < 0 ? "text-erro" : "text-ink-muted")}>
          {v === 0 ? `igual a ${comparacao}` : `${v > 0 ? "+" : ""}${v.toLocaleString("pt-BR")}% vs. ${comparacao}`}
        </span>
      )}
    </div>
  );
}

const TEXTO_ERRO: Record<string, string> = {
  api_desativada: "A API dessa parte não está ativada no Google Cloud.",
  reconectar: "A conexão do Google não tem permissão para essa parte. Reconecte na Visão geral marcando todas as caixas.",
  sem_acesso: "A conta Google conectada não tem acesso a isso.",
  nao_encontrado: "O Google não encontrou esse recurso.",
  falha: "O Google não respondeu como esperado.",
};

/** Aviso de status do caderno: ponto + texto sobre o fundo suave da cor. */
export function Aviso({ tom = "atencao", children }: { tom?: "atencao" | "erro" | "positivo"; children: React.ReactNode }) {
  return (
    <div
      role={tom === "erro" ? "alert" : undefined}
      className={cn(
        "grid grid-cols-[auto_minmax(0,1fr)] items-start gap-3 rounded-md px-4 py-3 text-sm leading-5 before:mt-1.5 before:size-2 before:rounded-full before:bg-current",
        tom === "atencao" && "bg-atencao-soft text-atencao",
        tom === "erro" && "bg-erro-soft text-erro",
        tom === "positivo" && "bg-positivo-soft text-positivo",
      )}
    >
      <div className="grid gap-1">{children}</div>
    </div>
  );
}

export function AvisoSecao({ erro, nome }: { erro?: ErroSecao; nome: string }) {
  if (!erro) return null;
  return (
    <Aviso>
      <b className="font-semibold">{nome}: dados indisponíveis</b>
      <span>{TEXTO_ERRO[erro.tipo] ?? erro.mensagem}</span>
      {erro.ativar_em && (
        <a href={erro.ativar_em} target="_blank" rel="noreferrer" className="inline-flex items-center gap-1 font-medium underline underline-offset-4">
          Ativar no Google Cloud <ExternalLink className="size-3.5" />
        </a>
      )}
      {erro.tipo !== "api_desativada" && erro.tipo !== "reconectar" && <span className="text-xs opacity-80">{erro.mensagem}</span>}
    </Aviso>
  );
}

export function ListaOab({ problemas }: { problemas: ProblemaOab[] }) {
  if (!problemas.length) return null;
  const bloqueia = problemas.some((p) => p.nivel === "bloqueia");
  return (
    <Aviso tom={bloqueia ? "erro" : "atencao"}>
      <b className="font-semibold">{bloqueia ? "Regra de publicidade: corrija antes de publicar" : "Regra de publicidade: vale revisar"}</b>
      <ul className="m-0 grid list-none gap-1 p-0">
        {problemas.map((p, i) => (
          <li key={i}>
            <b className="font-medium">&ldquo;{p.trecho}&rdquo;</b> {p.motivo}
            {p.nivel === "bloqueia" && " Impede publicar."}
          </li>
        ))}
      </ul>
    </Aviso>
  );
}

/** Caixa de texto que confere as regras de publicidade do ramo do cliente (OAB, estética...) enquanto a pessoa digita. */
export function TextoComOab({
  valor,
  aoMudar,
  linhas = 5,
  limite,
  contexto = "geral",
  placeholder,
  aoConferir,
  id,
}: {
  valor: string;
  aoMudar: (v: string) => void;
  linhas?: number;
  limite?: number;
  contexto?: "geral" | "resposta_avaliacao";
  placeholder?: string;
  aoConferir?: (problemas: ProblemaOab[]) => void;
  id?: string;
}) {
  const [problemas, setProblemas] = useState<ProblemaOab[]>([]);

  useEffect(() => {
    if (!valor.trim()) {
      setProblemas([]);
      aoConferir?.([]);
      return;
    }
    const t = setTimeout(async () => {
      const resp = await apiFetch("/presenca/conferir-oab", { method: "POST", body: JSON.stringify({ texto: valor, contexto }) });
      if (resp.ok) {
        const dados = (await resp.json()).problemas as ProblemaOab[];
        setProblemas(dados);
        aoConferir?.(dados);
      }
    }, 500);
    return () => clearTimeout(t);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [valor, contexto]);

  return (
    <div className="grid gap-2">
      <textarea
        id={id}
        value={valor}
        onChange={(e) => aoMudar(e.target.value)}
        rows={linhas}
        placeholder={placeholder}
        className="w-full rounded-md border border-line-strong bg-surface-raised px-3 py-2.5 text-[15px] leading-[22px] text-ink outline-none transition-[border-color,box-shadow] placeholder:text-ink-muted focus-visible:border-[var(--focus)] focus-visible:shadow-[0_0_0_3px_var(--cobre-suave)]"
      />
      {limite && (
        <p className={cn("m-0 text-right font-mono text-xs tabular-nums", valor.length > limite ? "text-erro" : "text-ink-muted")}>
          {numero(valor.length)} de {numero(limite)}
        </p>
      )}
      <ListaOab problemas={problemas} />
    </div>
  );
}

export function Tabela({
  colunas,
  linhas: todas,
  vazio = "Sem dados ainda.",
  inicial,
}: {
  colunas: { rotulo: string; alinhar?: "direita" }[];
  linhas: React.ReactNode[][];
  vazio?: string;
  /** Mostra só as primeiras N linhas, com um botão para ver o resto. */
  inicial?: number;
}) {
  const [tudo, setTudo] = useState(false);
  if (!todas.length) return <p className="m-0 text-sm text-ink-muted">{vazio}</p>;
  const linhas = inicial && !tudo ? todas.slice(0, inicial) : todas;
  const escondidas = todas.length - linhas.length;
  return (
    <div className="grid gap-3">
    <div className="-mx-4 overflow-x-auto px-4 sm:-mx-6 sm:px-6">
      <table className="w-full min-w-[480px] border-collapse text-sm">
        <thead>
          <tr>
            {colunas.map((c) => (
              <th
                key={c.rotulo}
                className={cn("border-b border-line px-3 pb-2.5 text-left text-xs font-medium text-ink-muted first:pl-0 last:pr-0", c.alinhar === "direita" && "text-right")}
              >
                {c.rotulo}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {linhas.map((l, i) => (
            <tr key={i} className="transition-colors hover:bg-surface-sunken/60">
              {l.map((celula, j) => (
                <td
                  key={j}
                  className={cn(
                    "border-b border-line px-3 py-2.5 align-top first:pl-0 last:pr-0",
                    i === linhas.length - 1 && "border-b-0",
                    colunas[j]?.alinhar === "direita" && "text-right font-mono text-[13px] tabular-nums",
                  )}
                >
                  {celula}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
      {escondidas > 0 && (
        <button type="button" onClick={() => setTudo(true)} className="justify-self-start text-[13px] font-medium underline decoration-line-strong underline-offset-4 hover:decoration-ink">
          Ver mais {escondidas}
        </button>
      )}
    </div>
  );
}

export function Secao({
  titulo,
  descricao,
  children,
  acoes,
  className,
}: {
  titulo: string;
  descricao?: string;
  children: React.ReactNode;
  acoes?: React.ReactNode;
  className?: string;
}) {
  return (
    <section className={cn("grid min-w-0 content-start gap-4 rounded-lg border border-line bg-surface-raised p-4 shadow-[var(--shadow-sm)] sm:px-6 sm:py-5", className)}>
      <div className="flex flex-wrap items-start justify-between gap-3">
        <div className="grid min-w-0 gap-1">
          <h2 className="font-sans text-[17px] font-medium leading-6">{titulo}</h2>
          {descricao && <p className="m-0 max-w-[70ch] text-sm leading-5 text-ink-muted">{descricao}</p>}
        </div>
        {acoes && <div className="flex flex-wrap items-center gap-2">{acoes}</div>}
      </div>
      {children}
    </section>
  );
}

/** Campo com rótulo em cima, no padrão do caderno. */
export function Campo({ rotulo, ajuda, htmlFor, children, className }: { rotulo: string; ajuda?: string; htmlFor?: string; children: React.ReactNode; className?: string }) {
  return (
    <div className={cn("grid content-start gap-2", className)}>
      <label htmlFor={htmlFor} className="text-[13px] font-medium leading-[18px]">{rotulo}</label>
      {children}
      {ajuda && <span className="text-xs leading-4 text-ink-muted">{ajuda}</span>}
    </div>
  );
}

export const classeSelect =
  "h-10 w-full rounded-md border border-line-strong bg-surface-raised px-3 text-[15px] text-ink outline-none transition-[border-color,box-shadow] focus-visible:border-[var(--focus)] focus-visible:shadow-[0_0_0_3px_var(--cobre-suave)]";

/** Etiqueta de status com palavra (caderno: status sempre com palavra). */
export function Etiqueta({ tom, children }: { tom?: "positivo" | "atencao" | "erro" | "marca"; children: React.ReactNode }) {
  return (
    <span
      className={cn(
        "inline-flex h-6 shrink-0 items-center gap-1.5 whitespace-nowrap rounded-full px-2.5 text-xs font-medium before:size-1.5 before:rounded-full before:bg-current",
        tom === "positivo" && "bg-positivo-soft text-positivo",
        tom === "atencao" && "bg-atencao-soft text-atencao",
        tom === "erro" && "bg-erro-soft text-erro",
        tom === "marca" && "bg-cobre-suave text-cobre-texto",
        !tom && "bg-surface-sunken text-ink-muted",
      )}
    >
      {children}
    </span>
  );
}
