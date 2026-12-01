import type { Metadata, Viewport } from "next";
import "./editorial.css";

export const metadata: Metadata = {
  title: "Editorial · Satelis Conteúdo",
  manifest: "/editorial-manifest.json",
  appleWebApp: {
    capable: true,
    statusBarStyle: "default",
    title: "Editorial",
  },
  icons: {
    apple: "/apple-touch-icon.png",
  },
};

export const viewport: Viewport = {
  themeColor: [
    { media: "(prefers-color-scheme: light)", color: "#f2f1ef" },
    { media: "(prefers-color-scheme: dark)", color: "#141217" },
  ],
  viewportFit: "cover",
};

export default function EditorialLayout({ children }: { children: React.ReactNode }) {
  return <div className="editorial-root">{children}</div>;
}
