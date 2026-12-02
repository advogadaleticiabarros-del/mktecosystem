"use client";

import { SLUG_LETICIA, useEu } from "@/lib/cliente";

/** Conteúdo feito para a Dra. Letícia (caderno da marca, auditoria do perfil dela). Em outro cliente, a tela abre
 *  vazia com um aviso; enquanto não sabe quem é o cliente, não mostra nada. */
export function SoDaLeticia({ oQue, children }: { oQue: string; children: React.ReactNode }) {
  const eu = useEu();
  if (!eu) return null;
  if (eu.cliente.slug === SLUG_LETICIA) return <>{children}</>;
  return (
    <div className="mx-auto max-w-xl rounded-lg border border-dashed border-line px-6 py-12 text-center">
      <p className="text-[15px] font-medium text-ink">{oQue} de {eu.cliente.nome} ainda não foi montado.</p>
      <p className="mt-2 text-[13px] text-ink-muted">Ele aparece aqui quando estiver pronto.</p>
    </div>
  );
}
