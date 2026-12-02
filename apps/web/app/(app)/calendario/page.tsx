import { Redireciona } from "@/components/redireciona";

// Desde 02/12/2026 esta tela é a vista "mes" da Programação Editorial; o endereço antigo continua valendo.
export default function Pagina() {
  return <Redireciona para="/programacao/" visao="mes" />;
}
