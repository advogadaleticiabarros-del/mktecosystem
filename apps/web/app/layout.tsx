import "./globals.css";
import type { Metadata, Viewport } from "next";
import { Cormorant_Garamond, Libre_Caslon_Text, Libre_Franklin } from "next/font/google";
import { cn } from "@/lib/utils";
import { SCRIPT_APARENCIA, ThemeProvider } from "@/components/theme-provider";

// Tipografia do painel, padrão "Imprensa clássica" escolhido pela Jessica em 02/12/2026 para todas as telas:
// Libre Franklin na interface inteira (títulos, textos, números e horários, com algarismos tabulares) e
// Libre Caslon Text nas frases editoriais. A Cormorant Garamond fica só no logotipo (marca Satelis).
// Saíram Sora, Instrument Sans e IBM Plex Mono (do kit Satelis), que a impeccable lista como escolhas típicas de IA.
const franklin = Libre_Franklin({ subsets: ["latin"], variable: "--font-franklin", weight: ["400", "500", "600"] });
const caslon = Libre_Caslon_Text({ subsets: ["latin"], variable: "--font-editorial", weight: ["400", "700"], style: ["normal", "italic"] });
const cormorant = Cormorant_Garamond({ subsets: ["latin"], variable: "--font-marca", weight: ["500"] });

export const metadata: Metadata = {
  title: "Satelis Conteúdo",
  description: "Do tema ao post no ar",
  icons: {
    icon: [
      { url: "/favicon.ico", sizes: "any" },
      { url: "/favicon.svg", type: "image/svg+xml" },
    ],
    apple: "/apple-touch-icon.png",
  },
};

export const viewport: Viewport = {
  themeColor: [
    { media: "(prefers-color-scheme: light)", color: "#f2f1ef" },
    { media: "(prefers-color-scheme: dark)", color: "#141217" },
  ],
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html
      lang="pt-BR"
      suppressHydrationWarning
      className={cn("font-sans", franklin.variable, caslon.variable, cormorant.variable)}
    >
      <head>
        <script dangerouslySetInnerHTML={{ __html: SCRIPT_APARENCIA }} />
      </head>
      <body>
        <ThemeProvider>{children}</ThemeProvider>
      </body>
    </html>
  );
}
