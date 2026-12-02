import { Redireciona } from "@/components/redireciona";

// Desde 02/12/2026 esta tela é a vista "aprovar" da Programação Editorial; o endereço antigo continua valendo.
export default function Pagina() {
  return <Redireciona para="/programacao/" visao="aprovar" />;
}
