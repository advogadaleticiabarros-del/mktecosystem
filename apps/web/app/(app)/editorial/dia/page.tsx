import { Redireciona } from "@/components/redireciona";

// O dia do Editorial antigo cai na semana da Programação Editorial.
export default function Pagina() {
  return <Redireciona para="/programacao/" visao="semana" />;
}
