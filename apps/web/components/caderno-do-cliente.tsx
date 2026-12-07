"use client";

import { useEu } from "@/lib/cliente";

/** Mostra o caderno do cliente logado. Os HTMLs vêm pré-renderizados do servidor, indexados pelo slug. */
export function CadernoDoCliente({ cadernos }: { cadernos: Record<string, { caderno: string; editorial: string }> }) {
  const eu = useEu();
  if (!eu) return null;
  const c = cadernos[eu.cliente.slug];
  if (!c) return (
    <div className="mx-auto max-w-xl rounded-lg border border-dashed border-line px-6 py-12 text-center">
      <p className="text-[15px] font-medium text-ink">O caderno da marca de {eu.cliente.nome} ainda não foi montado.</p>
      <p className="mt-2 text-[13px] text-ink-muted">Ele aparece aqui quando estiver pronto.</p>
    </div>
  );
  return (
    <>
      {c.editorial ? (
        <>
          <nav className="mb-6 flex flex-wrap gap-2 text-sm">
            <a href="#caderno" className="rounded-full border px-4 py-1.5 hover:bg-muted">Caderno</a>
            <a href="#editorial" className="rounded-full border px-4 py-1.5 hover:bg-muted">Editorial do feed</a>
          </nav>
          <article id="caderno" className="caderno" dangerouslySetInnerHTML={{ __html: c.caderno }} />
          <hr className="my-12" />
          <article id="editorial" className="caderno" dangerouslySetInnerHTML={{ __html: c.editorial }} />
        </>
      ) : (
        <article className="caderno" dangerouslySetInnerHTML={{ __html: c.caderno }} />
      )}
    </>
  );
}
