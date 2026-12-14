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
- **Não verificado:** produção.

## Decisões e porquês
- Prévia no banco, e não em `/media`, que abre sem login (vídeos de outros perfis).
- Mais novas primeiro, porque entram inspirações todo dia.
- Ficaram de fora: cadastro pela tela e o bloco de dicas de dinamismo da página original.

## Pendente
- Deploy na VPS: ela está em `50fb3e0`; o `git pull` leva junto a prova social (`7eabd9a`) e as regras de foto
  (`63225f5`), que esperam o ok da Jessica.
- Depois do deploy: carregar os 12 estilos na conta da ProSystem (`Documents\referencias-reels\pagina\carregar_orbit.py`,
  só no computador da Jessica) e reabrir o Claude para o conector mostrar as ferramentas novas.

## Próxima sessão
Com o ok: backup do banco, deploy da API e do web, carga e conferência logada. Skills: `contexto-orbit`, `relatorio-final`.
