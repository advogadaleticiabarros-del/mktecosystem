# Inspirações: catálogo de estilos de vídeo por cliente (14/12/2026)

## Pedido
Seção "Inspirações" no Orbit, com prévia em vídeo e pedido para copiar e mandar à edição, como na página "Estilos de
Reels" da ProSystem. Definições da Jessica: um catálogo por cliente; o botão copia nome + descrição completa; prévia só
com login; quem cadastra é o Claude, a partir dos links que ela manda **todo dia**.

## Feito
- API: `models/inspiracao.py`, migração `f3b5d7e9a1c4`, `routers/inspiracoes.py`.
- Painel: `app/(app)/inspiracoes/page.tsx`, `lib/inspiracoes.ts`, item no menu Produção.
- MCP: `orbit_listar_inspiracoes`, `orbit_salvar_inspiracao`, `orbit_apagar_inspiracao`.

## Verificado
- API: 546 testes passando, com isolamento entre clientes e prévia recusada sem login. MCP: 12 testes. `npm run build` ok.
- Tela aberta no navegador (computador e celular) com os 12 estilos da ProSystem e API simulada: prévias, filtro e cópia.
- **Publicado em 14/12/2026** (`ee59e26`, com a prova social e as regras de foto, ok da Jessica): migração rodou, 12 estilos
  na conta da ProSystem, 0 nas outras; tela aberta logada em produção com as 12 prévias tocando e a cópia funcionando.
  Backup: `/root/orbit-backups/antes-inspiracoes-20261214-2339*`.
- **Não verificado:** uso real da prova social e das regras de foto em produção (a tela Criação só foi aberta).

## Decisões e porquês
- Prévia no banco, e não em `/media`, que abre sem login (vídeos de outros perfis).
- Mais novas primeiro, porque entram inspirações todo dia.
- Ficaram de fora: cadastro pela tela e o bloco de dicas de dinamismo da página original.

## Pendente
- Jessica: fechar e abrir o Claude, para o conector mostrar as ferramentas novas.

## Próxima sessão
Gravar a próxima inspiração pela ferramenta `orbit_salvar_inspiracao`; criar uma prova social e uma peça com foto. Skills: `contexto-orbit`, `relatorio-final`.
