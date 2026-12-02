"use client";

import { useEffect } from "react";
import { useRouter } from "next/navigation";

/** Endereço antigo que virou uma vista de outro módulo: leva para lá mantendo os filtros do endereço (?pautaId=, ?status=). */
export function Redireciona({ para, visao }: { para: string; visao: string }) {
  const router = useRouter();
  useEffect(() => {
    const q = new URLSearchParams(window.location.search);
    q.set("visao", visao);
    router.replace(`${para}?${q}`);
  }, [router, para, visao]);
  return <p className="p-8 text-sm text-muted-foreground">Abrindo a Programação Editorial…</p>;
}
