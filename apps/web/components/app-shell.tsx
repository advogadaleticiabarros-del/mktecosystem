"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import {
  AudioLines,
  BookOpen,
  Briefcase,
  Cake,
  CalendarDays,
  Clapperboard,
  ClipboardList,
  Gauge,
  Globe,
  LayoutGrid,
  Lightbulb,
  ScrollText,
  Link2,
  LogOut,
  Mail,
  Menu,
  PenLine,
  Settings,
  ShieldCheck,
  TrendingUp,
  Wrench,
  X,
  type LucideIcon,
} from "lucide-react";
import { cn } from "@/lib/utils";
import { SatelisProduto } from "@/components/satelis-logo";
import { SeloSatelis } from "@/components/selo-satelis";
import { SeletorCliente } from "@/components/seletor-cliente";
import { CHAVE_CLIENTE } from "@/lib/api";
import { useEu } from "@/lib/cliente";

type ItemMenu = { href: string; label: string; icon: LucideIcon; matchPrefix?: string };

// Menu em grupos, do dia a dia para a configuração. Desde 02/12/2026 a "Programação Editorial"
// reúne o Editorial, a Aprovação, o Calendário editorial e o Estúdio de criativos (os endereços antigos redirecionam).
const GRUPOS: { titulo?: string; itens: ItemMenu[] }[] = [
  {
    itens: [
      { href: "/visao-geral", label: "Visão geral", icon: LayoutGrid },
    ],
  },
  {
    titulo: "Produção",
    itens: [
      { href: "/planejamento", label: "Planejamento", icon: ClipboardList },
      { href: "/inspiracoes", label: "Inspirações", icon: Lightbulb },
      { href: "/sons", label: "Vozes e efeitos", icon: AudioLines },
      { href: "/roteiros", label: "Roteiros", icon: ScrollText },
      { href: "/criacao", label: "Criação", icon: PenLine },
      { href: "/programacao", label: "Programação Editorial", icon: CalendarDays, matchPrefix: "/programacao" },
      { href: "/caderno", label: "Caderno da marca", icon: BookOpen },
    ],
  },
  {
    titulo: "Canais",
    itens: [
      { href: "/presenca", label: "Google e site", icon: Globe },
      { href: "/paginas", label: "LPs e páginas", icon: Link2 },
      { href: "/linkedin", label: "LinkedIn", icon: Briefcase },
      { href: "/tiktok", label: "TikTok", icon: Clapperboard },
      { href: "/emails", label: "E-mails", icon: Mail },
    ],
  },
  {
    titulo: "Relacionamento",
    itens: [
      { href: "/aniversariantes", label: "Aniversariantes", icon: Cake },
    ],
  },
  {
    titulo: "Resultados",
    itens: [
      { href: "/desempenho", label: "Desempenho", icon: Gauge },
      { href: "/crescimento", label: "Crescimento", icon: TrendingUp },
    ],
  },
  {
    titulo: "Sistema",
    itens: [
      { href: "/ferramentas", label: "Ferramentas", icon: Wrench },
      { href: "/configuracoes", label: "Configurações", icon: Settings },
    ],
  },
];

function iniciais(email: string): string {
  const nome = email.split("@")[0].replace(/[^a-zA-ZÀ-ú]+/g, " ").trim();
  const partes = nome.split(" ").filter(Boolean);
  if (partes.length === 0) return "·";
  if (partes.length === 1) return partes[0].slice(0, 2).toUpperCase();
  return (partes[0][0] + partes[1][0]).toUpperCase();
}

/** Só a administradora vê: clientes, usuários, volume e horas de todos (pedido de 02/12/2026). */
const GRUPO_ADMIN: { titulo?: string; itens: ItemMenu[] } = { titulo: "Administração", itens: [{ href: "/administracao", label: "Clientes e usuários", icon: ShieldCheck }] };

function Menu_({ pathname, aoNavegar }: { pathname: string; aoNavegar?: () => void }) {
  const eu = useEu();
  const grupos = eu?.admin ? [...GRUPOS, GRUPO_ADMIN] : GRUPOS;
  return (
    <nav aria-label="Menu principal" className="grid gap-5">
      {grupos.map((grupo, i) => (
        <div key={grupo.titulo ?? i} className="grid gap-0.5">
          {grupo.titulo && (
            <p className="mb-1 px-3 text-[13px] font-medium leading-[18px] text-ink-muted">{grupo.titulo}</p>
          )}
          {grupo.itens.map((item) => {
            const ativo = item.matchPrefix ? pathname.startsWith(item.matchPrefix) : pathname === item.href;
            const Icone = item.icon;
            return (
              <Link
                key={item.href}
                href={item.href}
                onClick={aoNavegar}
                aria-current={ativo ? "page" : undefined}
                className={cn(
                  "flex h-8 items-center gap-3 rounded-md px-3 text-sm font-medium transition-colors",
                  ativo
                    ? "bg-surface-sunken text-ink"
                    : "text-ink-muted hover:bg-surface-sunken hover:text-ink",
                )}
              >
                <Icone className="size-[18px] shrink-0" strokeWidth={1.5} />
                <span className="truncate">{item.label}</span>
                {ativo && <span aria-hidden className="ml-auto size-1.5 shrink-0 rounded-full bg-[var(--brand-cobre)]" />}
              </Link>
            );
          })}
        </div>
      ))}
    </nav>
  );
}

function Conta() {
  const router = useRouter();
  const [email, setEmail] = useState("");

  useEffect(() => {
    try {
      setEmail(localStorage.getItem("satelis-email") ?? "");
    } catch {
      /* sem armazenamento */
    }
  }, []);

  function sair() {
    try {
      localStorage.removeItem("token");
      localStorage.removeItem("satelis-email");
      localStorage.removeItem(CHAVE_CLIENTE);
    } catch {
      /* sem armazenamento */
    }
    router.replace("/login");
  }

  return (
    <div className="flex items-center gap-3 border-t border-line pt-4">
      <span className="grid size-8 shrink-0 place-items-center rounded-full bg-[var(--brand-areia)] font-display text-xs font-semibold text-[var(--brand-noite)]">
        {email ? iniciais(email) : "·"}
      </span>
      <span className="min-w-0 flex-1 truncate text-[13px] text-ink-muted" title={email}>
        {email || "Conta"}
      </span>
      <button
        type="button"
        onClick={sair}
        className="grid size-8 shrink-0 place-items-center rounded-md text-ink-muted transition-colors hover:bg-surface-sunken hover:text-ink"
        aria-label="Sair"
        title="Sair"
      >
        <LogOut className="size-4" strokeWidth={1.5} />
      </button>
    </div>
  );
}

export function AppShell({
  title,
  description,
  headerActions,
  children,
}: {
  title: string;
  description?: string;
  headerActions?: React.ReactNode;
  children: React.ReactNode;
}) {
  // Com trailingSlash o endereço pode vir como "/tiktok/" no build e "/tiktok" no navegador;
  // sem normalizar, o item ativo muda entre os dois e o React acusa diferença (erro #418).
  const pathname = (usePathname() ?? "").replace(/\/+$/, "") || "/";
  const [menuAberto, setMenuAberto] = useState(false);

  useEffect(() => {
    setMenuAberto(false);
  }, [pathname]);

  return (
    <div className="min-h-screen bg-background text-foreground lg:grid lg:grid-cols-[232px_minmax(0,1fr)]">
      {/* Menu fixo no computador */}
      <aside className="sticky top-0 hidden h-screen flex-col gap-8 border-r border-line bg-surface-raised px-4 py-6 lg:flex">
        <Link href="/visao-geral" className="px-3" aria-label="Satelis Conteúdo, visão geral">
          <SatelisProduto altura={20} />
        </Link>
        <div className="-mx-1 min-h-0 flex-1 overflow-y-auto px-1">
          <Menu_ pathname={pathname} />
        </div>
        <SeletorCliente />
        <Conta />
      </aside>

      {/* Barra do topo no celular */}
      <div className="sticky top-0 z-30 flex h-14 items-center justify-between border-b border-line bg-surface-raised px-4 lg:hidden">
        <Link href="/visao-geral" aria-label="Satelis Conteúdo, visão geral">
          <SatelisProduto altura={18} />
        </Link>
        <button
          type="button"
          onClick={() => setMenuAberto(true)}
          className="grid size-10 place-items-center rounded-md text-ink transition-colors hover:bg-surface-sunken"
          aria-label="Abrir menu"
          aria-expanded={menuAberto}
        >
          <Menu className="size-5" strokeWidth={1.5} />
        </button>
      </div>

      {menuAberto && (
        <div className="fixed inset-0 z-40 lg:hidden" role="dialog" aria-modal="true" aria-label="Menu">
          <button
            type="button"
            className="absolute inset-0 bg-[var(--brand-noite)]/40"
            aria-label="Fechar menu"
            onClick={() => setMenuAberto(false)}
          />
          <div className="absolute inset-y-0 left-0 flex w-[280px] max-w-[85vw] flex-col gap-6 bg-surface-raised px-4 py-4 shadow-[var(--shadow-md)]">
            <div className="flex items-center justify-between px-3">
              <SatelisProduto altura={18} />
              <button
                type="button"
                onClick={() => setMenuAberto(false)}
                className="grid size-10 place-items-center rounded-md text-ink-muted transition-colors hover:bg-surface-sunken hover:text-ink"
                aria-label="Fechar menu"
              >
                <X className="size-5" strokeWidth={1.5} />
              </button>
            </div>
            <div className="min-h-0 flex-1 overflow-y-auto">
              <Menu_ pathname={pathname} aoNavegar={() => setMenuAberto(false)} />
            </div>
            <SeletorCliente />
            <Conta />
          </div>
        </div>
      )}

      <div className="flex min-w-0 flex-col">
        <header className="flex flex-col gap-4 border-b border-line px-4 py-6 sm:flex-row sm:items-end sm:justify-between lg:px-8">
          <div className="min-w-0">
            <h1 className="font-display text-[28px] font-semibold leading-9 tracking-[-0.015em] text-ink">{title}</h1>
            {description && <p className="mt-1 max-w-[70ch] text-[15px] leading-[22px] text-ink-muted">{description}</p>}
          </div>
          {headerActions && <div className="flex shrink-0 flex-wrap items-center gap-2">{headerActions}</div>}
        </header>
        <main className="w-full max-w-[1440px] flex-1 px-4 py-6 lg:px-8 lg:py-8">{children}</main>
        <SeloSatelis className="mx-auto mb-4 print:hidden" />
      </div>
    </div>
  );
}
