# Criação: "Pedir ajuste" deixava a tela em branco (15/12/2026)

## O que aconteceu
Ao abrir `/criacao/?peca=6c36355b-...` (carrossel de rentabilidade da farmácia, conta ProSystem), a tela mostrava
"Application error: a client-side exception".

## Causa
Peças criadas pelo conector (MCP) gravam `corpo.pesquisa` só com `tema` e `fontes`. A tela lia
`pesquisa.base_legal.length`, `pesquisa.pontos`, `pesquisa.cuidados` sem conferir se existiam e quebrava.

## Correção
`apps/web/app/(app)/criacao/page.tsx`, função `abrir`: completa a pesquisa com listas vazias antes de mostrar.
Vale para todas as peças antigas, sem mexer no banco. Commit 253f50f.

## Publicação
Painel estático: na VPS, `git pull` em `/home/orbit-src`, `npm run build` em `apps/web` e cópia de `out/` para
`/var/www/orbit-web/`.
