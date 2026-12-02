# Programação Editorial (02/12/2026)

## Pedido
Refatorar o Estúdio de criativos. Das 3 opções, ela gostou da B (semana visual) e da A (caixa de decisão): "o que acha
de juntar o calendário aí também, para não precisar de dois módulos?". Nome escolhido: "Programação Editorial".
Maquete aprovada ("pode"): https://claude.ai/artifact/2M7d3J7KmgU4YL8PfD2z5A (com a Aprovação dentro).

## Feito
- Módulo novo `apps/web/app/(app)/programacao/`: `page.tsx` (abas e painel), `dados.ts`, `agendamento.tsx`,
  `semana.tsx`, `aprovar.tsx`, `mes.tsx`, `acervo.tsx`, `detalhe.tsx` e `perfil.tsx` (movido de `calendario/`).
- `/aprovacao`, `/calendario` e `/criativos` viraram redirecionamentos que mantêm `?pautaId=` e `?status=`.
- Menu (`components/app-shell.tsx`): os três itens viraram "Programação Editorial". Links da Visão geral, do
  Planejamento e de E-mails apontam direto para a vista certa.
- Nenhuma mudança na API: usa `/content`, `/pautas`, `/calendario`, `/producao/editorial` e `/producao/{id}/programar`.

## Verificado
- `tsc --noEmit` e `npm run build` sem erros.
- Painel servido localmente com respostas da API simuladas (Playwright, 1440 px e 390 px): as vistas Semana, Aprovar,
  Mês e Acervo e o painel lateral renderizam; não houve erro no console; `/aprovacao/?pautaId=` e
  `/criativos/?status=` redirecionam com os filtros.
- Não verificado: tela com dados reais logada (o acesso à VPS para gerar login de teste foi negado); aprovar, pedir
  ajuste e mudar data de verdade; vista Perfil com dados.

## Decisões e porquês
- Painel da peça único (`DetalhePeca`) para todas as vistas, para não haver três jeitos de aprovar.
- "Mudar data" reaproveita o `Programar` da Criação (já trata dia ocupado: substituir ou publicar junto).
- A vista fica no endereço (`?visao=`) para os links antigos e da Visão geral caírem no lugar certo.

## Pendente
- Publicada na VPS em 02/12/2026 (`6d62272`), junto com a Visão geral, com o ok da Jessica. Backup:
  `/root/backup-orbit-web-20261202-131129`.
- Depois de publicado: conferir logada com os dados reais.

## Próxima sessão
Com o ok: deploy do painel (só web; a API não mudou), conforme `deploy/vps/README.md`. Fazer backup de
`/var/www/orbit-web` antes. Depois, abrir `/programacao/` logada. Skill: `contexto-orbit`.
