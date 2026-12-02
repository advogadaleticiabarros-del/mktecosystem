"use client";

/* Programação Editorial (pedido de 02/12/2026): um módulo só no lugar de Aprovação, Calendário editorial e
   Estúdio de criativos. Este arquivo guarda o que todas as vistas usam: a peça, como ler a mídia e a data dela,
   em que fila ela está, e o carregamento único das peças e pautas (usePecas). */
import { useCallback, useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { apiFetch } from "@/lib/api";
import { STATUS_PECA, midiaDaPeca, type Midia } from "@/lib/pecas";

export type Peca = {
  id: string;
  pauta_id: string;
  tipo: string;
  status: string;
  criado_em: string;
  corpo: Record<string, unknown>;
};
export type Pauta = { id: string; titulo: string; area: string };
export type Programacao = { data?: string; hora?: string };

export const TIPOS: Record<string, string> = {
  carrossel: "Carrossel",
  pergunta: "Pergunta",
  frase: "Frase",
  estatico: "Estático",
  stories: "Stories",
  reels: "Reels",
  artigo: "Artigo do blog",
  legenda: "Legenda",
  jornal: "Jornal",
};

export const SEMANA = ["dom", "seg", "ter", "qua", "qui", "sex", "sáb"];

export function midia(p: Peca): Midia {
  return midiaDaPeca(p.corpo);
}

export function capa(p: Peca): string | null {
  const m = midia(p);
  return m.tipo === "imagens" ? m.urls[0] : null;
}

export function programacao(p: Peca): Programacao {
  return (p.corpo.programacao as Programacao | undefined) ?? {};
}

export function reserva(p: Peca): { motivo?: string } | null {
  return (p.corpo.reserva as { motivo?: string } | undefined) ?? (p.corpo.sem_data ? { motivo: "sem data" } : null);
}

/** Rascunho antigo, gerado pela IA sem arte nem data: não entra na fila de aprovação. */
export function antigo(p: Peca): boolean {
  return p.status === "rascunho" && !programacao(p).data && midia(p).tipo === "nenhuma" && typeof p.corpo.html !== "string";
}

/** O que espera decisão dela: para aprovar ou com alteração pedida. */
export function esperando(p: Peca): boolean {
  return (p.status === "rascunho" || p.status === "ajuste") && !antigo(p);
}

export function rotuloStatus(p: Peca): string {
  if (p.status === "aprovado" && reserva(p)) return "Reserva";
  if (p.status === "aprovado" && programacao(p).data) return "Agendado";
  return STATUS_PECA[p.status] ?? p.status;
}

export function titulo(p: Peca, pautas: Record<string, Pauta>): string {
  const proprio = p.corpo.titulo ?? p.corpo.texto_overlay;
  return pautas[p.pauta_id]?.titulo ?? (typeof proprio === "string" ? proprio : TIPOS[p.tipo] ?? p.tipo);
}

export const br = (iso: string) => iso.split("-").reverse().slice(0, 2).join("/");

export function quando(p: Peca): string {
  const { data, hora } = programacao(p);
  if (data) {
    const [a, m, d] = data.split("-").map(Number);
    const texto = `${SEMANA[new Date(a, m - 1, d).getDay()]} ${br(data)}${hora ? ` · ${hora}` : ""}`;
    return p.status === "publicado" ? `Publicado ${texto}` : texto;
  }
  if (reserva(p)) return "Guardada sem data";
  if (p.status === "publicado") return "Publicado";
  return "Sem data";
}

/** Ordem de leitura: data combinada; sem data vai para o fim. */
export function chaveData(p: Peca): string {
  const { data, hora } = programacao(p);
  return data ? `${data} ${hora ?? ""}` : `9999 ${p.criado_em}`;
}

// Datas locais em ISO (aaaa-mm-dd), sem fuso: o calendário é do Brasil.
export function isoLocal(d: Date): string {
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`;
}
export function deIso(iso: string): Date {
  const [a, m, d] = iso.split("-").map(Number);
  return new Date(a, m - 1, d);
}
export function somarDias(iso: string, n: number): string {
  const d = deIso(iso);
  d.setDate(d.getDate() + n);
  return isoLocal(d);
}
export function segundaDa(iso: string): string {
  const d = deIso(iso);
  return somarDias(iso, -((d.getDay() + 6) % 7));
}

/** Carrega as peças e os títulos das pautas (só id, título e área) uma vez para todas as vistas; `atualizar` troca a peça que mudou. */
export function usePecas() {
  const router = useRouter();
  const [pecas, setPecas] = useState<Peca[] | null>(null);
  const [pautas, setPautas] = useState<Record<string, Pauta>>({});
  const [erro, setErro] = useState<string | null>(null);

  const recarregar = useCallback(async () => {
    try {
      const [r1, r2] = await Promise.all([apiFetch("/content"), apiFetch("/pautas/titulos")]);
      if (r1.status === 401) {
        router.push("/login");
        return;
      }
      if (!r1.ok) throw new Error();
      setPecas(await r1.json());
      if (r2.ok) {
        const lista: Pauta[] = await r2.json();
        setPautas(Object.fromEntries(lista.map((p) => [p.id, p])));
      }
      setErro(null);
    } catch {
      setErro("Não foi possível carregar as peças. Tente de novo.");
    }
  }, [router]);

  useEffect(() => {
    recarregar();
  }, [recarregar]);

  const atualizar = useCallback((p: Peca) => {
    setPecas((lista) => (lista ?? []).map((x) => (x.id === p.id ? p : x)));
  }, []);

  return { pecas, pautas, erro, atualizar, recarregar };
}
