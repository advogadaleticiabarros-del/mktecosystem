import { SatelisLogo } from "@/components/satelis-logo";

// Assinatura "Desenvolvido por Satelis" no pé das telas (pedido da Jessica, 22/12/2026).
export function SeloSatelis({ className = "" }: { className?: string }) {
  return (
    <a
      href="https://satelis.tech"
      target="_blank"
      rel="noopener"
      className={"inline-flex items-center gap-1.5 rounded px-1.5 py-1 text-xs text-ink-muted opacity-90 hover:opacity-100 focus-visible:opacity-100 " + className}
    >
      Desenvolvido por <SatelisLogo className="block h-4 w-auto text-ink" />
    </a>
  );
}
