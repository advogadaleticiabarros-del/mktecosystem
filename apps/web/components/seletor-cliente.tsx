"use client";

import { useEffect, useState } from "react";
import { CHAVE_CLIENTE } from "@/lib/api";
import { buscarEu } from "@/lib/cliente";

type Cliente = { id: string; nome: string; slug: string; nicho: string; ativo: boolean };
type Eu = { admin: boolean; cliente: Cliente; clientes: Cliente[] };

/** Só aparece para a administradora: escolhe com qual cliente o painel inteiro trabalha.
 *  A escolha vai no cabeçalho X-Cliente de todo pedido (lib/api.ts) e a página recarrega. */
export function SeletorCliente() {
  const [eu, setEu] = useState<Eu | null>(null);

  useEffect(() => {
    let vivo = true;
    buscarEu()
      .then(async (r) => {
        if (r.status === 404) {
          // cliente guardado não existe mais: volta para o cliente do próprio login
          try {
            localStorage.removeItem(CHAVE_CLIENTE);
          } catch {
            /* sem armazenamento */
          }
          window.location.reload();
          return;
        }
        if (r.ok && vivo) setEu(await r.json());
      })
      .catch(() => {});
    return () => {
      vivo = false;
    };
  }, []);

  if (!eu?.admin) return null;

  function trocar(id: string) {
    try {
      localStorage.setItem(CHAVE_CLIENTE, id);
    } catch {
      /* sem armazenamento */
    }
    window.location.reload();
  }

  return (
    <label className="flex flex-col gap-1.5 px-1">
      <span className="text-[11px] font-medium text-ink-muted">Cliente</span>
      <select
        value={eu.cliente.id}
        onChange={(e) => trocar(e.target.value)}
        className="h-9 w-full rounded-md border border-line bg-surface-raised px-2 text-[13px] text-ink outline-none transition-colors hover:bg-surface-sunken focus-visible:ring-2 focus-visible:ring-[var(--brand-cobre)]"
      >
        {eu.clientes.map((c) => (
          <option key={c.id} value={c.id}>
            {c.nome}
            {c.ativo ? "" : " (em preparação)"}
          </option>
        ))}
      </select>
    </label>
  );
}
