"use client";

import { useEffect, useRef, useState } from "react";
import { animate, motion, useInView, useReducedMotion } from "framer-motion";
import { numero } from "./tipos";

// Movimento da Visão geral (skills animate e choreograph, Emil Kowalski):
// - uma entrada por bloco, só na primeira vez que aparece (é a tela de abertura, vista poucas vezes ao dia);
// - ease-out forte (--ease-out), nada acima de 600 ms, só transform e opacity;
// - com "reduzir movimento" no aparelho, tudo aparece pronto, sem deslocamento.

export const EASE_OUT = [0.23, 1, 0.32, 1] as const;

/** Bloco que sobe 8px e aparece quando entra na tela (uma vez). */
export function Revelar({ children, atraso = 0, className }: { children: React.ReactNode; atraso?: number; className?: string }) {
  const reduzir = useReducedMotion();
  if (reduzir) return <div className={className}>{children}</div>;
  return (
    <motion.div
      className={className}
      initial={{ opacity: 0, y: 8 }}
      whileInView={{ opacity: 1, y: 0 }}
      viewport={{ once: true, margin: "0px 0px -60px 0px" }}
      transition={{ duration: 0.5, ease: EASE_OUT, delay: atraso }}
    >
      {children}
    </motion.div>
  );
}

/** Número que conta de 0 até o valor quando aparece; o texto final é sempre o número real. */
export function Contador({ valor, className }: { valor: number; className?: string }) {
  const ref = useRef<HTMLSpanElement>(null);
  const visivel = useInView(ref, { once: true });
  const reduzir = useReducedMotion();
  const [mostrado, setMostrado] = useState(reduzir ? valor : 0);

  useEffect(() => {
    if (reduzir) return setMostrado(valor);
    if (!visivel) return;
    const controle = animate(0, valor, {
      duration: valor > 50 ? 0.9 : 0.6,
      ease: EASE_OUT,
      onUpdate: (v) => setMostrado(Math.round(v)),
    });
    return () => controle.stop();
  }, [valor, visivel, reduzir]);

  return (
    <span ref={ref} className={className} aria-label={numero(valor)}>
      {numero(mostrado)}
    </span>
  );
}

/** true depois que o elemento aparece na tela (para gráficos que crescem uma vez). */
export function useApareceu<T extends Element>() {
  const ref = useRef<T>(null);
  const visivel = useInView(ref, { once: true, margin: "0px 0px -40px 0px" });
  const reduzir = useReducedMotion();
  return { ref, ativo: visivel || !!reduzir, reduzir: !!reduzir };
}
