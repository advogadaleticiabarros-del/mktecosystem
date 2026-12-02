# Editorial unificado na Programação Editorial (02/12/2026)

## Pedido
"Nós temos duas seções iguais, Editorial e Programação editorial; vamos unificar. Eu gosto muito da Programação
Editorial, vamos deixar apenas ela."

## Feito
- Menu (`components/app-shell.tsx`): sai o item "Editorial"; fica só "Programação Editorial".
- O que só o Editorial fazia foi para o painel da peça da Programação (`app/(app)/programacao/detalhe.tsx`):
  - **legenda** e **primeiro comentário** editáveis ali mesmo (salvam ao sair do campo, com botão de copiar e aviso
    "Salvo" / "Não salvou. Tentar de novo"). Peças do tipo `legenda` antigo guardam o texto em `texto`.
    O primeiro comentário aparece para carrossel, frase, pergunta, estático e Reels. Peça publicada fica só leitura;
    artigo não mostra a caixa (tem o "Ler o artigo").
  - **"Marcar como postado"** nas peças aprovadas, para quando a Dra. postou à mão fora do Orbit.
  - Funções novas em `lib/pecas.ts`: `salvarTextoPeca` (troca uma chave do corpo, mantendo o resto, porque o PATCH
    substitui o corpo inteiro) e `marcarPostadaPeca`.
- `/editorial` e `/editorial/dia` viraram redirecionamentos para `/programacao/?visao=semana` (atalho no celular e
  links antigos continuam valendo).
- Removidos o grupo `app/(editorial)` (layout de aplicativo de celular, CSS, componentes) e
  `public/editorial-manifest.json`. O `uploadMidia`, usado pela tela Google e site, mudou para `lib/midia.ts`.

## Verificado
- `npm run build` sem erros.
- Build servido localmente, com a API simulada (Playwright, 1440 px):
  - `/editorial/` leva a `/programacao/?visao=semana`;
  - o menu não tem mais o Editorial;
  - editar a legenda e sair do campo manda um PATCH com o corpo inteiro, só com a legenda trocada, e mostra "Salvo";
  - nenhum erro na página.
- Não verificado: com dados reais e logada (depois da publicação).

## Não mexido
`visao-geral/_components/canais.tsx` e `marcas.tsx` têm mudanças de outra sessão, fora deste commit.

## No ar
Publicado em 02/12/2026 junto com a Programação mais leve (`c301df8`). Backup do painel:
`/root/backup-orbit-web-20261202-141333`.
