import { clienteEscolhido } from "@/lib/api";

/** Envia uma imagem para o Orbit e devolve o endereço público. */
export async function uploadMidia(arquivo: File): Promise<{ url: string; arquivo: string }> {
  const form = new FormData();
  form.append("arquivo", arquivo);
  // Não usar apiFetch aqui: ele força Content-Type: application/json quando há body, o que quebraria o
  // multipart/form-data (o navegador precisa definir o boundary sozinho). Repetimos só a parte de auth do apiFetch.
  const token = typeof window !== "undefined" ? localStorage.getItem("token") : null;
  const apiUrl = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";
  const resp = await fetch(`${apiUrl}/media/upload`, {
    method: "POST",
    headers: {
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
      ...(clienteEscolhido() ? { "X-Cliente": clienteEscolhido() as string } : {}),
    },
    body: form,
  });
  if (!resp.ok) throw new Error("Não foi possível enviar a imagem");
  return resp.json();
}
