"use client";

import { createContext, useContext, useEffect, useState } from "react";

/** Aparência do painel (caderno Satelis): o escuro segue o aparelho, a não ser que a pessoa escolha. */
export type Aparencia = "sistema" | "claro" | "escuro";

const OPCOES: Aparencia[] = ["sistema", "claro", "escuro"];
const STORAGE_KEY = "satelis-aparencia";

type ThemeContextValue = {
  aparencia: Aparencia;
  setAparencia: (aparencia: Aparencia) => void;
};

const ThemeContext = createContext<ThemeContextValue | null>(null);

function lerSalva(): Aparencia {
  try {
    const salva = window.localStorage.getItem(STORAGE_KEY);
    return OPCOES.includes(salva as Aparencia) ? (salva as Aparencia) : "sistema";
  } catch {
    return "sistema";
  }
}

function aplicar(aparencia: Aparencia) {
  const raiz = document.documentElement;
  if (aparencia === "sistema") raiz.removeAttribute("data-theme");
  else raiz.setAttribute("data-theme", aparencia === "escuro" ? "dark" : "light");
}

export function ThemeProvider({ children }: { children: React.ReactNode }) {
  const [aparencia, setEstado] = useState<Aparencia>("sistema");

  useEffect(() => {
    setEstado(lerSalva());
  }, []);

  function setAparencia(nova: Aparencia) {
    setEstado(nova);
    aplicar(nova);
    try {
      window.localStorage.setItem(STORAGE_KEY, nova);
    } catch {
      /* navegador sem armazenamento: vale só nesta visita */
    }
  }

  return (
    <ThemeContext.Provider value={{ aparencia, setAparencia }}>{children}</ThemeContext.Provider>
  );
}

export function useTheme(): ThemeContextValue {
  const context = useContext(ThemeContext);
  if (context === null) {
    throw new Error("useTheme deve ser usado dentro de um ThemeProvider");
  }
  return context;
}

/** Script que roda antes da página aparecer, para não piscar o tema errado. */
export const SCRIPT_APARENCIA = `
(function () {
  try {
    var a = localStorage.getItem("${STORAGE_KEY}");
    if (a === "claro") document.documentElement.setAttribute("data-theme", "light");
    else if (a === "escuro") document.documentElement.setAttribute("data-theme", "dark");
  } catch (e) {}
})();
`;
