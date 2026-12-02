# Visão geral mais elegante e com movimento (01/12/2026)

## Pedido
"Vamos deixar mais elegante a Visão geral, é a primeira tela que eu vejo ao abrir; dá para ficar mais bonito, mais
fluido, com mais movimentos e coisas visuais sem poluir. Pesquise como tirar a cara de IA e procure skills.sh que
ajudem junto com o que já estamos usando." Veio com uma imagem de referência (papel quente, título serifado, cartões
de número com minigráfico, agenda em linha do tempo, rosca por etapa).

## Pesquisa (skills.sh)
- Já instaladas e presentes no ranking: frontend-design, web-design-guidelines, emil-design-eng, impeccable, hallmark.
- Instaladas agora em `.claude/skills/` (MIT, Emil Kowalski, com o arquivo LICENSE em cada pasta): `animate`,
  `choreograph`, `review-animations` e `find-animation-opportunities`. São só texto, sem scripts.
- Recusada: `design-taste-frontend` (leonxlnx/taste-skill). É voltada a sites de vitrine (fotos, cenas, uma seção
  por tela) e traz um gancho que roda `node scripts/gate.mjs` ao fim de cada resposta.
- Regras aplicadas contra a cara de IA:
  - uma cor de destaque só (cobre);
  - nada de texto em degradê, brilho ou emoji;
  - números reais, sem tendências inventadas;
  - espaçamento uniforme;
  - movimento com propósito: entrada única, ease-out forte, curta, desligada em "reduzir movimento".

## O que mudou
- `apps/web/app/(app)/visao-geral/page.tsx` e `_components/agenda.tsx`, `producao.tsx` e `canais.tsx` (hover), além do
  novo `_components/movimento.tsx`.
- `apps/web/app/globals.css`: tokens `--ease-out` e `--ease-in-out`.
- A informação e os links são os mesmos da versão anterior. Nenhuma rota da API mudou.

## Como foi conferido
- `tsc` e `npm run build` passaram.
- Prints com Playwright no computador (1440), no celular (390) e no escuro, com a resposta da API simulada no
  navegador (números da imagem de referência, no formato real de `/dashboard/resumo`). Sem erros na página.

## Pendente
- Nada. Publicado na VPS em 02/12/2026 a pedido da Jessica ("PODE PUBLICAR"), commit `16ff595`; backup do painel anterior em `/root/backup-orbit-web-20261202-113831`.
- Se ela quiser os minigráficos nos outros números: a API precisa guardar o histórico diário de seguidores, alcance e
  Google.
