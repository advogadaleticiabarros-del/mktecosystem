"use client";

import { useEffect, useState } from "react";
import { apiFetch } from "@/lib/api";

/** O cliente em uso no painel (o do login ou o escolhido pela administradora). */
export type ClienteEmUso = { id: string; nome: string; slug: string; nicho: string; ativo: boolean; areas: string[] };
export type Eu = { nome: string; email: string; admin: boolean; cliente: ClienteEmUso; clientes: Omit<ClienteEmUso, "areas">[] };

/** Telas feitas para a Dra. Letícia (caderno, auditoria do perfil dela) só aparecem na conta dela. */
export const SLUG_LETICIA = "leticia-barros";

let pedido: Promise<Response> | null = null;

/** Um pedido só por carregamento de página, dividido entre todos os componentes que perguntam. */
export function buscarEu(): Promise<Response> {
  pedido ??= apiFetch("/auth/eu");
  return pedido.then((r) => r.clone());
}

export function useEu(): Eu | null {
  const [eu, setEu] = useState<Eu | null>(null);
  useEffect(() => {
    let vivo = true;
    buscarEu()
      .then(async (r) => {
        if (r.ok && vivo) setEu(await r.json());
      })
      .catch(() => {});
    return () => {
      vivo = false;
    };
  }, []);
  return eu;
}

/** Áreas de conteúdo do cliente. Na advocacia continua a lista de sempre (`padrao`); nos outros ramos vêm do
 *  cadastro do cliente. Enquanto não carregou, devolve lista vazia para não mostrar áreas de outro cliente. */
export function useAreas(padrao: string[]): string[] {
  const eu = useEu();
  if (!eu) return [];
  if (eu.cliente.nicho === "juridico") return padrao;
  return eu.cliente.areas.length ? eu.cliente.areas : ["Geral"];
}
