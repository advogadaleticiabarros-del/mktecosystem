"use client";

import { useEu } from "@/lib/cliente";

/** Mostra o children quando o slug do cliente logado bate com o informado. */
export function SeCliente({ slug, children }: { slug: string; children: React.ReactNode }) {
  const eu = useEu();
  if (!eu) return null;
  if (eu.cliente.slug !== slug) return null;
  return <>{children}</>;
}

/** Placeholder para clientes sem caderno montado. */
export function CadernoVazio() {
  const eu = useEu();
  if (!eu) return null;
  return (
    <div className="mx-auto max-w-xl rounded-lg border border-dashed border-line px-6 py-12 text-center">
      <p className="text-[15px] font-medium text-ink">O caderno da marca de {eu.cliente.nome} ainda não foi montado.</p>
      <p className="mt-2 text-[13px] text-ink-muted">Ele aparece aqui quando estiver pronto.</p>
    </div>
  );
}
