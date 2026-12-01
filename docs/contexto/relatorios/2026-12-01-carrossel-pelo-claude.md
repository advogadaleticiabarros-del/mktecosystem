# Carrossel produzido pelo Claude (MCP do Orbit) — 01/12/2026

**Pedido:** "e a produção de carrossel?" (Jessica, logo depois do deploy dos 74 estilos).

## Situação encontrada
- Painel (Criação): carrossel já completo, com todas as páginas lado a lado, fotos do miolo escolhidas
  sozinhas e agendamento como carrossel. A publicação (`midia_instagram` → `publicar_carrossel`) usa `corpo.imagens`.
- MCP (Claude escrevendo): só mostrava a página 1 e não havia como mandar as fotos do miolo; `/criacao/montar`
  desenhava o miolo sem foto, e o ajuste seguinte também.

## O que mudou
- `POST /criacao/montar` aceita `fotos_extras` (até 4 URLs), desenha o miolo com elas e as guarda em
  `fotos_opcoes`, para que `redesenhar`/`reescrever` usem as mesmas fotos.
- MCP `orbit_criar_peca` ganhou `fotos_miolo`; o resumo lista as N páginas e a prévia é uma prancha numerada com
  todas as páginas (`_prancha`), também em `orbit_ajustar_peca` e `orbit_ver_peca`.
- Testes: 1 novo na API (`test_criacao_formatos.py`), 1 novo no MCP. 424 + 9 passando.

## Pendências
- Publicado na VPS em 01/12/2026 com o ok da Jessica ("pode publicar"): backup `/root/orbit-backups/orbit-antes-carrossel-mcp-20261201.dump`, API reconstruída, /health 200. O MCP vale depois de reabrir o Claude.
- Retrato real da Dra. (`identidade_visual.marca.retrato`) para o fecho dos carrosséis.
