"use client";

function textoPuroDoHtml(html: string): string {
  if (typeof window === "undefined") return html;
  const container = document.createElement("div");
  container.innerHTML = html;
  return container.textContent?.trim() ?? "";
}

export function ArtigoLeitura({ html, titulo }: { html: string; titulo?: string }) {
  const texto = textoPuroDoHtml(html);

  return (
    <div>
      {titulo && (
        <div className="font-display" style={{ fontSize: 17, fontWeight: 600, lineHeight: "24px", marginTop: 16, marginBottom: 8 }}>
          {titulo}
        </div>
      )}
      <div
        style={{
          fontSize: 15,
          lineHeight: 1.6,
          color: "var(--foreground)",
          whiteSpace: "pre-wrap",
        }}
      >
        {texto || "Texto do artigo ainda não disponível."}
      </div>
    </div>
  );
}
