# Criação: disposição "mesa" (02/12/2026)

## Pedidos
- "Me dê disposições diferentes dessa tela" (`/criacao/`).
- "Qual dessas telas é mais produtiva?" → indiquei a A (três colunas), virando a D (arte fixa com abas) em tela menor.
- "Mude para ela então."

## Feito
- Artifact com a tela atual e 4 alternativas desenhadas: https://claude.ai/artifact/YAfUw8UEdZ5xgcsoEQfEm9
- `apps/web/app/(app)/criacao/page.tsx` reorganizada (mesmas funções e chamadas à API, só muda onde cada coisa fica):
  - topo: avisos de ajuste/pauta, assunto + área + Pesquisar + Gerar peça numa linha, sugestões do Jornalista e a
    faixa de estilos (miniatura abre a prévia; nome escolhe, ou abre a prévia se a peça já existe);
  - tela larga (2xl, ≥1536 px): Apuração | arte parada (com avisos e foto) | Textos e publicar (corrigir com a IA,
    campos, legenda, comentário, baixar, aprovar, programar);
  - notebook (lg): arte parada à esquerda, abas Apuração / Textos e publicar à direita;
  - celular: uma coluna, arte primeiro, depois as abas;
  - "Criadas recentemente" virou tira no pé; a peça aberta fica marcada.
  - Abrir/gerar peça vai para a aba Textos; pesquisar ou "Nova peça" volta para Apuração.
- Conferido: `tsc` sem erro, `npm run build` ok, prints em 1920, 1366 e 400 px com dados de exemplo (sem rolagem
  lateral, sem erro no console).

## Falta
- Publicar o painel na VPS (só com o "pode publicar" da Jessica).
- Conferir logada com uma peça real.
