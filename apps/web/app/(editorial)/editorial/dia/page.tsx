"use client";

import { useEffect } from "react";
import { useRouter } from "next/navigation";

// O Editorial agora mostra os dias numa tela só (faixa de dias ou feed).
// Este endereço antigo (/editorial/dia?id=...) continua funcionando e leva para lá.
export default function DiaAntigo() {
  const router = useRouter();
  useEffect(() => {
    router.replace("/editorial");
  }, [router]);
  return <p className="editorial-vazio">Abrindo o editorial</p>;
}
