const API_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

export async function apiFetch(path: string, options: RequestInit = {}): Promise<Response> {
  const token = typeof window !== "undefined" ? localStorage.getItem("token") : null;
  const headers = new Headers(options.headers);
  if (token) {
    headers.set("Authorization", `Bearer ${token}`);
  }
  const cliente = clienteEscolhido();
  if (cliente) headers.set("X-Cliente", cliente);
  if (options.body && !headers.has("Content-Type")) {
    headers.set("Content-Type", "application/json");
  }
  return fetch(`${API_URL}${path}`, { ...options, headers });
}

/** Cliente escolhido pela administradora no seletor do menu (vazio = o cliente do próprio login). */
export const CHAVE_CLIENTE = "orbit-cliente";

export function clienteEscolhido(): string | null {
  try {
    return typeof window !== "undefined" ? localStorage.getItem(CHAVE_CLIENTE) : null;
  } catch {
    return null;
  }
}

export async function login(email: string, password: string): Promise<void> {
  const response = await fetch(`${API_URL}/auth/login`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ email, password }),
  });
  if (!response.ok) {
    throw new Error("Credenciais inválidas");
  }
  const data = await response.json();
  localStorage.setItem("token", data.access_token);
  localStorage.removeItem(CHAVE_CLIENTE);
}
