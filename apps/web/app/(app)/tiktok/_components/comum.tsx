"use client";

import { useEffect, useRef, useState } from "react";
import { Check, Copy, Loader2, Play } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { cn } from "@/lib/utils";
import { ddmm, dataDe, diaCurto, diasDesde, ha } from "../_lib/datas";

export type Envio = {
  id: string;
  titulo: string;
  status: "publicado" | "no_rascunho" | "tentando" | "erro" | null;
  modo: "publico" | "rascunho" | null;
  em: string | null;
  motivo: string | null;
  legenda: string;
  video: string | null;
  data: string | null;
  horario: string | null;
};
export type NaFila = Envio & { data: string; horario: string };
export type EmProducao = {
  id: string;
  titulo: string;
  status: "para_gravar" | "para_editar";
  data_prevista: string | null;
  gancho: string | null;
  fala: string | null;
  fecho: string | null;
  palavra_chave: string | null;
  fonte: string | null;
  origem: string | null;
};
export type Situacao = {
  conectado: boolean;
  nome: string | null;
  desde: string | null;
  grade: Record<string, string>;
  fila: NaFila[];
  producao: EmProducao[];
  no_rascunho: Envio[];
  ultimos: Envio[];
};

/** O que cada visão recebe: os dados e as ações que mexem no Orbit. */
export type Acoes = {
  hoje: Date;
  publicado: (id: string) => Promise<void>;
  editarVaga: (item: NaFila) => void;
};

/** Tira o "Reels:" do começo e o código de pauta ("C1 ", "G2 ") para o título caber. */
export function tituloCurto(t: string): string {
  return t.replace(/^Reels:?\s*/i, "").replace(/^[A-Z]\d+\s/, "");
}

export function falhou(f: Envio): boolean {
  return f.status === "tentando" || f.status === "erro";
}

export function atrasado(p: EmProducao, hoje: Date): boolean {
  return !!p.data_prevista && diasDesde(p.data_prevista, hoje) > 0;
}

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

function Aviso({ tom, children }: { tom: "atencao" | "erro"; children: React.ReactNode }) {
  return (
    <div
      role={tom === "erro" ? "alert" : undefined}
      className={cn(
        "grid grid-cols-[auto_minmax(0,1fr)] items-start gap-3 rounded-md px-4 py-3 text-sm leading-5 before:mt-1.5 before:size-2 before:rounded-full before:bg-current",
        tom === "atencao" ? "bg-atencao-soft text-atencao" : "bg-erro-soft text-erro",
      )}
    >
      <span>{children}</span>
    </div>
  );
}

export function Avisos({ s, hoje }: { s: Situacao; hoje: Date }) {
  const comFalha = s.fila.find(falhou);
  const maisAntigo = s.no_rascunho[s.no_rascunho.length - 1];
  const atrasados = s.producao.filter((p) => atrasado(p, hoje));
  if (!comFalha && !maisAntigo && !atrasados.length) return null;
  return (
    <div className="grid gap-2">
      {comFalha && (
        <Aviso tom="erro">
          <b className="font-semibold">
            {comFalha.status === "erro" ? "O envio não passou depois de 3 tentativas." : `O envio de ${diaCurto(comFalha.data)}, ${comFalha.horario}, não passou.`}
          </b>{" "}
          O TikTok recusou “{tituloCurto(comFalha.titulo)}”
          {comFalha.motivo ? ` (${comFalha.motivo})` : ""}.{" "}
          {comFalha.status === "erro"
            ? "Mude a data para tentar de novo ou tire o vídeo do TikTok."
            : "O Orbit tenta de novo sozinho a cada 10 minutos, até 3 vezes."}
        </Aviso>
      )}
      {maisAntigo?.em && (
        <Aviso tom="atencao">
          <b className="font-semibold">
            {s.no_rascunho.length} {s.no_rascunho.length === 1 ? "vídeo espera" : "vídeos esperam"} você publicar pelo app.
          </b>{" "}
          O mais antigo está nos rascunhos do TikTok desde {ddmm(dataDe(maisAntigo.em))}. Enquanto não forem publicados, não
          aparecem no perfil.
        </Aviso>
      )}
      {atrasados.length > 0 && (
        <Aviso tom="atencao">
          <b className="font-semibold">
            {atrasados.length} {atrasados.length === 1 ? "vídeo da pauta passou" : "vídeos da pauta passaram"} da data prevista
          </b>{" "}
          sem gravar ou editar.
          {s.fila.length > 0 && ` A fila segue com os Reels prontos até ${ddmm(dataDe(s.fila[s.fila.length - 1].data))}.`}
        </Aviso>
      )}
    </div>
  );
}

export function Resumo({ s, hoje }: { s: Situacao; hoje: Date }) {
  const maisAntigo = s.no_rascunho[s.no_rascunho.length - 1];
  const ultimaFila = s.fila[s.fila.length - 1];
  const itens = [
    {
      n: s.no_rascunho.length,
      rotulo: maisAntigo?.em ? `esperando você no app, o mais antigo ${ha(maisAntigo.em, hoje)}` : "esperando você no app",
    },
    { n: s.fila.length, rotulo: ultimaFila ? `na fila, até ${diaCurto(ultimaFila.data)}` : "na fila" },
    { n: s.producao.filter((p) => p.status === "para_gravar").length, rotulo: "roteiros para a Dra. gravar" },
    { n: s.producao.filter((p) => p.status === "para_editar").length, rotulo: "cortes para editar" },
  ];
  return (
    <div className="grid grid-cols-2 rounded-lg border border-line bg-surface-raised shadow-[var(--shadow-sm)] md:grid-cols-[1.3fr_1fr_1fr_1fr]">
      {itens.map((i, n) => (
        <div
          key={i.rotulo}
          className={cn(
            "grid gap-0.5 px-6 py-4",
            n > 0 && "md:border-l md:border-line",
            n % 2 === 1 && "border-l border-line",
            n >= 2 && "border-t border-line md:border-t-0",
          )}
        >
          <b className="font-display text-[28px] font-semibold leading-8 tracking-[-0.01em] tabular-nums">{i.n}</b>
          <span className="text-xs leading-4 text-ink-muted">{i.rotulo}</span>
        </div>
      ))}
    </div>
  );
}

export function Passos() {
  return (
    <ol className="grid gap-2 [counter-reset:passo]">
      {[
        "Abra a notificação do TikTok no celular. O vídeo está nos rascunhos.",
        "Toque em Adicionar som → Sons comerciais → Em alta e escolha um que combine.",
        "Baixe o som para 10% a 15%. A voz da Dra. fica em 100%.",
        "Cole a legenda e publique. Depois, marque aqui como publicado.",
      ].map((t) => (
        <li
          key={t}
          className="grid grid-cols-[22px_minmax(0,1fr)] gap-2.5 text-sm leading-5 [counter-increment:passo] before:grid before:size-[22px] before:place-items-center before:rounded-full before:border before:border-line-strong before:font-mono before:text-xs before:text-ink-muted before:content-[counter(passo)]"
        >
          {t}
        </li>
      ))}
    </ol>
  );
}

export function BotaoCopiar({ texto, rotulo = "Copiar legenda" }: { texto: string; rotulo?: string }) {
  const [copiado, setCopiado] = useState(false);
  async function copiar() {
    try {
      await navigator.clipboard.writeText(texto);
      setCopiado(true);
      setTimeout(() => setCopiado(false), 2500);
    } catch {
      setCopiado(false);
    }
  }
  return (
    <Button size="sm" variant="outline" onClick={copiar}>
      {copiado ? <Check /> : <Copy />} {copiado ? "Copiada" : rotulo}
    </Button>
  );
}

/** Ações de um rascunho: copiar legenda, ver o vídeo e avisar que publicou. */
export function AcoesRascunho({ e, acoes, compacto = false }: { e: Envio; acoes: Acoes; compacto?: boolean }) {
  const [ocupado, setOcupado] = useState(false);
  return (
    <div className="flex flex-wrap gap-2">
      <BotaoCopiar texto={e.legenda} />
      {e.video && (
        <a
          href={e.video}
          target="_blank"
          rel="noreferrer"
          className="inline-flex h-8 items-center gap-1.5 rounded-md px-3 text-[13px] font-medium text-foreground transition-colors hover:bg-surface-sunken [&_svg]:size-4"
        >
          <Play /> Ver vídeo
        </a>
      )}
      <Button
        size="sm"
        variant={compacto ? "ghost" : "default"}
        disabled={ocupado}
        onClick={async () => {
          setOcupado(true);
          await acoes.publicado(e.id);
          setOcupado(false);
        }}
      >
        {ocupado ? <Loader2 className="animate-spin" /> : <Check />} {compacto ? "Publiquei" : "Já publiquei no TikTok"}
      </Button>
    </div>
  );
}

export function Legenda({ texto, className }: { texto: string; className?: string }) {
  return (
    <p className={cn("max-h-56 overflow-y-auto whitespace-pre-line rounded-md bg-surface-sunken px-4 py-3 text-sm leading-[21px]", className)}>
      {texto}
    </p>
  );
}

/** Janela para mudar a data/horário de um vídeo da fila ou tirá-lo do TikTok. */
export function EditarVaga({
  item,
  aoFechar,
  aoSalvar,
}: {
  item: NaFila;
  aoFechar: () => void;
  aoSalvar: (vaga: { data: string | null; horario?: string }) => Promise<void>;
}) {
  const [data, setData] = useState(item.data);
  const [horario, setHorario] = useState(item.horario);
  const [ocupado, setOcupado] = useState<"salvar" | "tirar" | null>(null);
  const [confirmarTirar, setConfirmarTirar] = useState(false);
  const primeiro = useRef<HTMLInputElement>(null);

  useEffect(() => {
    primeiro.current?.focus();
    const esc = (e: KeyboardEvent) => e.key === "Escape" && aoFechar();
    window.addEventListener("keydown", esc);
    return () => window.removeEventListener("keydown", esc);
  }, [aoFechar]);

  async function enviar(vaga: { data: string | null; horario?: string }, qual: "salvar" | "tirar") {
    setOcupado(qual);
    await aoSalvar(vaga);
    setOcupado(null);
  }

  return (
    <div className="fixed inset-0 z-50 grid place-items-center p-4" role="dialog" aria-modal="true" aria-labelledby="editar-vaga-titulo">
      <button type="button" className="absolute inset-0 bg-[var(--brand-noite)]/40" aria-label="Fechar" onClick={aoFechar} />
      <div className="relative grid w-full max-w-md gap-5 rounded-lg border border-line bg-surface-raised p-6 shadow-[var(--shadow-md)]">
        <div className="grid gap-1">
          <span className="text-[13px] font-medium text-cobre-texto">Na fila do TikTok</span>
          <h2 id="editar-vaga-titulo" className="font-display text-[17px] font-semibold leading-6">
            {tituloCurto(item.titulo)}
          </h2>
        </div>
        <div className="grid grid-cols-2 gap-3">
          <label className="grid gap-2 text-[13px] font-medium">
            Data
            <Input ref={primeiro} type="date" value={data} onChange={(e) => setData(e.target.value)} />
          </label>
          <label className="grid gap-2 text-[13px] font-medium">
            Horário
            <Input type="time" value={horario} onChange={(e) => setHorario(e.target.value)} />
          </label>
        </div>
        {confirmarTirar ? (
          <div className="grid gap-3 rounded-md bg-erro-soft p-3 text-sm text-erro">
            <span>O vídeo sai do TikTok e não volta para a fila sozinho.</span>
            <div className="flex gap-2">
              <Button size="sm" variant="destructive" disabled={!!ocupado} onClick={() => enviar({ data: null }, "tirar")}>
                {ocupado === "tirar" && <Loader2 className="animate-spin" />} Tirar do TikTok
              </Button>
              <Button size="sm" variant="ghost" onClick={() => setConfirmarTirar(false)}>
                Manter na fila
              </Button>
            </div>
          </div>
        ) : (
          <div className="flex flex-wrap items-center justify-between gap-2">
            <Button size="sm" variant="ghost" className="text-erro" onClick={() => setConfirmarTirar(true)}>
              Tirar do TikTok
            </Button>
            <div className="flex gap-2">
              <Button size="sm" variant="outline" onClick={aoFechar}>
                Cancelar
              </Button>
              <Button size="sm" disabled={!!ocupado || !data || !horario} onClick={() => enviar({ data, horario }, "salvar")}>
                {ocupado === "salvar" ? <Loader2 className="animate-spin" /> : <Check />} Salvar data
              </Button>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}

export function Vazio({ children }: { children: React.ReactNode }) {
  return <div className="rounded-lg border border-dashed border-line-strong px-6 py-8 text-center text-sm text-ink-muted">{children}</div>;
}

export function diaDoItem(f: NaFila) {
  return f.data;
}
