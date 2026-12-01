"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { Eye, EyeOff } from "lucide-react";
import { login } from "@/lib/api";
import { SatelisProduto } from "@/components/satelis-logo";

// Tela de marca do caderno Satelis (tema Linho): frase em Cormorant com a palavra
// de destaque em itálico cobre e as órbitas no rodapé. Tela pública: texto genérico,
// sem nome de cliente.

const CAMPO =
  "h-10 w-full border-0 border-b border-line-strong bg-transparent px-0 text-[15px] text-ink outline-none transition-[border-color] duration-150 placeholder:text-ink-muted focus-visible:border-b-2 focus-visible:border-[var(--focus)] focus-visible:outline-none";

function Orbitas() {
  return (
    <div className="pointer-events-none absolute inset-x-0 bottom-0 h-[200px] sm:h-[260px]" aria-hidden="true">
      <Arcos />
      {/* o satélite fica fora do SVG esticado para continuar redondo */}
      <span className="absolute left-[62.9%] top-[37.7%] size-3 -translate-x-1/2 -translate-y-1/2 rounded-full bg-[var(--cobre)]" />
    </div>
  );
}

function Arcos() {
  return (
    <svg
      className="absolute inset-0 h-full w-full"
      viewBox="0 0 1100 260"
      preserveAspectRatio="none"
      aria-hidden="true"
    >
      {[0, 1, 2, 3, 4].map((i) => (
        <path
          key={i}
          d={`M${40 + i * 24} 262 Q${560 + i * 10} ${30 + i * 14} 1100 ${120 + i * 12}`}
          fill="none"
          stroke="var(--cobre)"
          strokeWidth={1.25}
          opacity={0.85}
          vectorEffect="non-scaling-stroke"
        />
      ))}
    </svg>
  );
}

export default function LoginPage() {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [mostrarSenha, setMostrarSenha] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);
  const router = useRouter();

  async function handleSubmit(event: React.FormEvent) {
    event.preventDefault();
    setError(null);
    setLoading(true);
    try {
      await login(email, password);
      try {
        localStorage.setItem("satelis-email", email.trim().toLowerCase());
      } catch {
        /* sem armazenamento */
      }
      router.push("/planejamento");
    } catch {
      setError("E-mail ou senha não conferem. Confira e tente de novo.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <main
      data-theme="linho"
      className="relative flex min-h-dvh flex-col overflow-hidden bg-surface px-4 pb-48 pt-6 text-ink sm:px-8 sm:pb-64 lg:px-16 lg:pt-12"
    >
      <div className="relative z-10 flex items-center justify-between gap-4 text-xs text-ink-muted">
        <SatelisProduto altura={24} />
        <span className="hidden sm:inline">
          Desenvolvido por <b className="font-medium text-ink">Satelis</b>
        </span>
      </div>

      <div className="relative z-10 mx-auto mt-12 grid w-full max-w-[1100px] flex-1 items-start gap-12 sm:mt-16 lg:mt-24 lg:grid-cols-[1fr_320px] lg:gap-16">
        <div>
          <h1 className="font-editorial text-[44px] font-medium leading-[48px] tracking-[-0.01em] sm:text-[64px] sm:leading-[66px]">
            Cada marca
            <br />
            na sua <em className="text-cobre-texto">órbita</em>
          </h1>
          <p className="mt-6 max-w-[40ch] text-[15px] leading-[22px] text-ink-muted">
            O conteúdo de cada cliente gira em torno da própria voz, das próprias regras e do próprio calendário, do
            tema ao post no ar.
          </p>
        </div>

        <form onSubmit={handleSubmit} className="grid gap-6" noValidate={false}>
          <h2 className="font-editorial text-[34px] font-medium leading-10">Entrar</h2>

          <div className="grid gap-2">
            <label htmlFor="email" className="text-[11px] font-medium leading-[14px] text-cobre-texto">
              E-mail
            </label>
            <input
              id="email"
              type="email"
              autoComplete="email"
              placeholder="seu@email.com"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              required
              className={CAMPO}
            />
          </div>

          <div className="grid gap-2">
            <label htmlFor="senha" className="text-[11px] font-medium leading-[14px] text-cobre-texto">
              Senha
            </label>
            <div className="relative">
              <input
                id="senha"
                type={mostrarSenha ? "text" : "password"}
                autoComplete="current-password"
                placeholder="Sua senha"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                required
                className={`${CAMPO} pr-10`}
              />
              <button
                type="button"
                onClick={() => setMostrarSenha((v) => !v)}
                className="absolute right-0 top-1/2 grid size-8 -translate-y-1/2 place-items-center rounded-md text-ink-muted transition-colors hover:text-ink"
                aria-label={mostrarSenha ? "Ocultar senha" : "Mostrar senha"}
              >
                {mostrarSenha ? <EyeOff className="size-4" strokeWidth={1.5} /> : <Eye className="size-4" strokeWidth={1.5} />}
              </button>
            </div>
          </div>

          {error && (
            <p role="alert" className="text-[13px] leading-[18px] text-erro">
              {error}
            </p>
          )}

          <div className="flex items-center justify-between gap-4 text-xs text-ink-muted">
            <span>Acesso por convite</span>
            <button
              type="submit"
              disabled={loading}
              className="inline-flex h-10 items-center justify-center rounded-full bg-[var(--action)] px-6 text-sm font-medium text-[var(--on-action)] transition-[background-color,transform] duration-150 hover:bg-[var(--action-hover)] active:scale-[0.98] disabled:opacity-45"
            >
              {loading ? "Entrando" : "Entrar"}
            </button>
          </div>
        </form>
      </div>

      <p className="relative z-10 mt-12 text-xs text-ink-muted sm:hidden">
        Desenvolvido por <b className="font-medium text-ink">Satelis</b>
      </p>

      <Orbitas />
    </main>
  );
}
