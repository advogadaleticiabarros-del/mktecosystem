# Planejamento com duas formas de ver

## Pedido
- "depois essa, me dê 3 versões https://orbit.advogadaleticiabarros.com.br/planejamento/". As versões estão no
  artifact https://claude.ai/artifact/5YLoC1EeCUScmqvnEB5zKb.
- Escolha: "deixe 2 opções para mim, C PRINCIPAL E B SECUNDÁRIO".

## Feito
- `apps/web/app/(app)/planejamento/page.tsx` ganhou a troca **Painel / Quadro** no cabeçalho, salva no navegador.
- Componentes em `_components/`:
  - `comum.tsx`: tipos, Jornalista, detalhe, gaveta e criar pauta;
  - `vista-painel.tsx`: a opção C;
  - `vista-quadro.tsx`: a opção B.
- Áreas com nomes diferentes passam a contar juntas ("trabalhista" e "Trabalhista"; "civel" vira "Cível").
- As ações continuam as mesmas: apurar, fazer a ronda, aprovar e revisar, guardar, descartar, voltar para novas e
  criar pauta.

## Verificado
- `tsc` e `npm run build` passaram.
- Fotos com Playwright, usando as 833 pautas reais de 01/12 (lidas no container): Painel no computador e no celular,
  gaveta aberta e Quadro. Sem erros no console.
- **Não verificado:** os botões que gravam (aprovar, guardar, descartar, criar, apurar), para não mexer nas pautas
  reais.

## Cuidado: outra sessão mexeu na mesma tela
- `8f3c361` (outra sessão, já publicado) trocou "Aprovar e revisar" por **"Produzir conteúdo"**, que leva para a
  Criação com a pauta (`/criacao?pauta=<id>`), e passou a mostrar "N peças · N aprovadas", com link para a Aprovação.
  A reescrita foi feita sobre a versão anterior; depois do commit, isso foi trazido para `comum.tsx` e `page.tsx`.

## Publicado
- Com o ok da Jessica ("pode"): push `a6f8a75` e rebuild do painel na VPS. `/planejamento/` respondeu 200.

## Pendente
- As próximas telas do redesenho.
