"use client";

/* Escolher a data vendo o editorial (pedido de 01/12/2026). Dia com post: a pessoa decide na hora entre colocar no
   lugar (a peça de lá fica guardada sem data) ou publicar as duas no mesmo dia, em horários diferentes. */
import { useCallback, useEffect, useState } from "react";
import { CalendarDays, Check, Download, Loader2 } from "lucide-react";
import { apiFetch } from "@/lib/api";
import { Button } from "@/components/ui/button";
import { cn } from "@/lib/utils";

type Post = { id: string; piece_id: string | null; data: string; hora: string; formato: string; titulo: string; status: string; imagem: string };
type Dia = { data: string; semana: string; previsto: Record<string, string>; posts: Post[]; feed_livre: boolean };
type Guardada = { id: string; tipo: string; imagem: string; era: string; titulo: string };
type Alvo = { id: string; rotulo: string; aprovada: boolean };

const FORA_DO_FEED = ["story", "trial", "reels"];
const br = (iso: string) => iso.split("-").reverse().slice(0, 2).join("/");

async function pedir(path: string, init?: RequestInit) {
  const r = await apiFetch(path, init);
  if (r.status === 401) { window.location.href = "/login"; throw new Error("Sua sessão expirou. Entre de novo."); }
  const corpo = await r.json().catch(() => ({}));
  if (!r.ok) {
    const d = corpo.detail;
    throw new Error(typeof d === "string" ? d : d?.mensagem ?? "Não deu certo. Tente de novo.");
  }
  return corpo;
}

/** Baixa o .zip da peça (páginas + textos.txt). O link direto não serve: a API pede o login no cabeçalho. */
export async function baixarPeca(id: string) {
  const r = await apiFetch(`/producao/${id}/baixar`);
  if (!r.ok) {
    const corpo = await r.json().catch(() => ({}));
    throw new Error(typeof corpo.detail === "string" ? corpo.detail : "Não consegui baixar.");
  }
  const nome = /filename="([^"]+)"/.exec(r.headers.get("content-disposition") ?? "")?.[1] ?? "peca.zip";
  const url = URL.createObjectURL(await r.blob());
  const a = document.createElement("a");
  a.href = url; a.download = nome; document.body.appendChild(a); a.click(); a.remove();
  setTimeout(() => URL.revokeObjectURL(url), 2000);
}

export function BotaoBaixar({ id, onErro }: { id: string; onErro: (m: string) => void }) {
  const [baixando, setBaixando] = useState(false);
  return (
    <Button variant="outline" disabled={baixando} onClick={async () => {
      setBaixando(true);
      try { await baixarPeca(id); } catch (e) { onErro((e as Error).message); } finally { setBaixando(false); }
    }}>{baixando ? <Loader2 className="h-4 w-4 animate-spin" /> : <Download />} Baixar</Button>
  );
}

export function Programar({ peca, aprovarDepois, onPronto }: {
  peca: Alvo;
  aprovarDepois: () => Promise<boolean>; // aprova a peça aberta (salva os textos e muda o status)
  onPronto: (msg: string) => void;
}) {
  const [dias, setDias] = useState<Dia[]>([]);
  const [quantos, setQuantos] = useState(28);
  const [guardadas, setGuardadas] = useState<Guardada[]>([]);
  const [alvo, setAlvo] = useState<Alvo>(peca);
  const [dia, setDia] = useState<Dia | null>(null);
  const [hora, setHora] = useState("12:00");
  const [modo, setModo] = useState<"substituir" | "junto">("substituir");
  const [ocupado, setOcupado] = useState(false);
  const [erro, setErro] = useState<string | null>(null);

  const carregar = useCallback(async () => {
    const [e, g] = await Promise.all([pedir(`/producao/editorial?dias=${quantos}`), pedir("/producao/sem-data")]);
    setDias(e.dias); setGuardadas(g);
  }, [quantos]);
  useEffect(() => { carregar().catch((e) => setErro(e.message)); }, [carregar]);
  // eslint-disable-next-line react-hooks/exhaustive-deps -- segue a peça aberta pelo id (o objeto é novo a cada render)
  useEffect(() => { setAlvo(peca); setDia(null); }, [peca.id, peca.aprovada]);

  const doFeed = (dia?.posts ?? []).filter((p) => !FORA_DO_FEED.includes(p.formato) && p.piece_id !== alvo.id);
  const conflito = doFeed.length > 0;
  const mesmoHorario = conflito && modo === "junto" && doFeed.some((p) => p.hora === hora);

  async function confirmar() {
    if (!dia) return;
    setOcupado(true); setErro(null);
    try {
      const r = await pedir(`/producao/${alvo.id}/programar`, {
        method: "POST", body: JSON.stringify({ data: dia.data, hora, se_ocupado: conflito ? modo : null }),
      });
      if (alvo.id === peca.id && !peca.aprovada && !(await aprovarDepois())) return;
      const extra = r.guardadas?.length ? ` "${r.guardadas.join('", "')}" ficou guardada sem data (veja abaixo).` : "";
      onPronto(`Programada para ${br(dia.data)} às ${hora}.${extra}`);
      setDia(null); setAlvo(peca);
      await carregar();
    } catch (e) { setErro((e as Error).message); } finally { setOcupado(false); }
  }

  return (
    <div className="mt-4 space-y-3 border-t border-border pt-4">
      <h3 className="flex items-center gap-2 text-sm font-semibold"><CalendarDays className="h-4 w-4" />
        {alvo.id === peca.id ? (peca.aprovada ? "Mudar a data" : "Quando publicar") : `Nova data para: ${alvo.rotulo}`}</h3>
      {alvo.id !== peca.id && <Button size="xs" variant="ghost" onClick={() => { setAlvo(peca); setDia(null); }}>Voltar para a peça aberta</Button>}
      <p className="text-xs text-muted-foreground">O editorial dos próximos dias: o previsto na grade e o que já está programado. Toque no dia.</p>

      <div className="grid max-h-[420px] grid-cols-2 gap-1.5 overflow-y-auto pr-1 sm:grid-cols-3">
        {dias.map((d) => (
          <button key={d.data} type="button" onClick={() => setDia(d)}
            className={cn("rounded-lg border p-2 text-left text-xs transition-colors hover:bg-muted",
              dia?.data === d.data ? "border-primary bg-primary/5" : "border-border")}>
            <div className="flex items-center justify-between font-medium">
              <span>{d.semana} {br(d.data)}</span>
              {d.feed_livre && <span className="rounded bg-emerald-100 px-1 text-[10px] text-emerald-800">livre</span>}
            </div>
            {Object.entries(d.previsto).map(([h, o]) => <p key={h} className="text-[10px] text-muted-foreground">grade {h}: {o}</p>)}
            {d.posts.map((p) => (
              <div key={p.id} className="mt-1 flex items-center gap-1.5">
                {p.imagem ? <img src={p.imagem} alt="" className="h-8 w-6 flex-none rounded-sm object-cover" loading="lazy" />
                  : <span className="h-8 w-6 flex-none rounded-sm bg-muted" />}
                <span className="line-clamp-2 leading-tight">{p.hora} {p.formato}{p.status === "pausado" ? " (pausado)" : ""} · {p.titulo}</span>
              </div>))}
          </button>))}
      </div>
      {quantos < 92 && <Button size="xs" variant="outline" onClick={() => setQuantos((q) => Math.min(q + 28, 92))}>Ver mais 4 semanas</Button>}

      {dia && (
        <div className="space-y-2 rounded-lg border border-border p-3 text-sm">
          <p className="font-medium">{dia.semana} {br(dia.data)}</p>
          {conflito && (
            <div className="space-y-1.5">
              <p className="text-amber-700">Esse dia já tem post: {doFeed.map((p) => `${p.hora} ${p.titulo}`).join("; ")}.</p>
              <label className="flex items-start gap-2"><input type="radio" checked={modo === "substituir"} onChange={() => setModo("substituir")} className="mt-1" />
                <span>Colocar esta no lugar. A peça de lá fica guardada sem data, para você escolher outro dia depois.</span></label>
              <label className="flex items-start gap-2"><input type="radio" checked={modo === "junto"} onChange={() => setModo("junto")} className="mt-1" />
                <span>Publicar as duas nesse dia, em horários diferentes.</span></label>
            </div>
          )}
          <label className="flex items-center gap-2">Horário
            <input type="time" value={hora} onChange={(e) => setHora(e.target.value)}
              className="h-8 rounded-lg border border-border bg-background px-2" /></label>
          {mesmoHorario && <p className="text-xs text-destructive">Já tem post às {hora}. Escolha outro horário para publicar junto.</p>}
          <Button onClick={confirmar} disabled={ocupado || !hora || mesmoHorario}>
            {ocupado ? <Loader2 className="h-4 w-4 animate-spin" /> : <Check />}
            {alvo.id === peca.id && !peca.aprovada ? "Aprovar" : "Programar"} para {br(dia.data)} às {hora}
          </Button>
        </div>
      )}
      {erro && <p className="text-sm text-destructive">{erro}</p>}

      {guardadas.length > 0 && (
        <div>
          <p className="text-sm font-medium">Guardadas sem data ({guardadas.length})</p>
          <div className="mt-1 space-y-1">{guardadas.map((g) => (
            <div key={g.id} className="flex items-center gap-2 text-xs">
              {g.imagem ? <img src={g.imagem} alt="" className="h-10 w-8 rounded-sm object-cover" loading="lazy" /> : <span className="h-10 w-8 rounded-sm bg-muted" />}
              <span className="flex-1">{g.titulo}{g.era && <span className="text-muted-foreground"> · estava em {br(g.era)}</span>}</span>
              <Button size="xs" variant="outline" onClick={() => { setAlvo({ id: g.id, rotulo: g.titulo, aprovada: true }); setDia(null); }}>Escolher data</Button>
            </div>))}</div>
        </div>
      )}
    </div>
  );
}
