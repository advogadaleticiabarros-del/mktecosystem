import "./globals.css";
import type { Metadata, Viewport } from "next";
import { Cormorant_Garamond, IBM_Plex_Mono, Instrument_Sans, Sora } from "next/font/google";
import { cn } from "@/lib/utils";
import { SCRIPT_APARENCIA, ThemeProvider } from "@/components/theme-provider";

// Tipografia do caderno Satelis: Sora nos títulos, Instrument Sans no texto,
// IBM Plex Mono nos números e Cormorant Garamond só em telas de marca (login).
const sora = Sora({ subsets: ["latin"], variable: "--font-display", weight: ["400", "500", "600"] });
const instrumentSans = Instrument_Sans({ subsets: ["latin"], variable: "--font-sans", weight: ["400", "500", "600"] });
const plexMono = IBM_Plex_Mono({ subsets: ["latin"], variable: "--font-mono", weight: ["400", "500"] });
const cormorant = Cormorant_Garamond({
  subsets: ["latin"],
  variable: "--font-editorial",
  weight: ["500"],
  style: ["normal", "italic"],
});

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
      className={cn("font-sans", sora.variable, instrumentSans.variable, plexMono.variable, cormorant.variable)}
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
