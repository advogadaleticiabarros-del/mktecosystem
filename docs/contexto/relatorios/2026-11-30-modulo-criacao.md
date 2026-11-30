# Módulo Criação: gerar conteúdo pelo painel (30/11/2026)

## Pedido
A Jessica quer fazer pelo painel do Orbit tudo o que hoje faz pelo Claude: "os estilos, o design system, colocar os
assuntos, pesquisar os assuntos". Primeiro para ela e a Dra. Letícia. Durante a tarefa ela pediu também: "não mude os
módulos que estão lá, crie um para criação", "use as linguagens que ficará mais leve e aplicável" e, sobre a IA,
"se vai gastar mais eu não quero" (fica a Gemini). Perguntou ainda sobre um MCP do Orbit "que roda junto com o Claude".

## Feito
- Commit `5c7eed1`: módulo novo `apps/api/app/criacao/`, rota `apps/api/app/routers/criacao.py`, tela
  `apps/web/app/(app)/criacao/page.tsx`, testes `apps/api/tests/test_criacao.py`. Ligação mínima em `app/main.py` e
  `components/app-shell.tsx`. Resumo do funcionamento em `docs/CONTEXTO_PROJETO.md`, seção "Módulo Criação".
- 5 estilos com campos e limites: Manchete foto, Manchete papel, Palavra de Ouro, Verbete e Papel e Ouro.
- Fontes EB Garamond, Inter e Playfair (licença OFL) copiadas do editor de artes, só o conjunto `latin`.

## Verificado
- `pytest tests/test_criacao.py`: 9 testes passaram. A suíte inteira da API: 410 passaram.
- `tsc --noEmit` e `npm run build` do painel: compilam, e a rota `/criacao` foi gerada.
- Os 5 estilos foram desenhados localmente pelo Playwright com fotos do banco e conferidos a olho (grade parecida com
  as peças originais).
- **Não verificado:** a geração real com Gemini, Tavily e Pexels. As chaves só existem na VPS, e o deploy na VPS foi
  bloqueado pela trava de segurança do Claude, esperando o ok da Jessica. O painel no ar ainda não tem a tela.

## Decisões e porquês
- Claude por API foi recusado por custo. A assinatura do Claude não pode alimentar o painel, porque é de uso pessoal.
  O caminho sem custo para usar o Claude é o MCP (próximo passo).
- Estilos como modelos de campos: os scripts em `producao/estilos/` são um desenho por peça e não serviam ao painel.
  Eles ficaram intactos.
- A aprovação reaproveita o `PATCH /content/{id}`, que já agenda e publica a peça `estatico` com `corpo.imagem`.
- Arte nova a cada redesenho, com a anterior guardada em `versoes_anteriores` (regra "material pronto nunca some").

## Pendente
- **Jessica:** autorizar o deploy na VPS. Comandos: `cd /home/orbit-src && git pull && cd deploy/vps && docker compose
  up -d --build api` e depois `cd /home/orbit-src/apps/web && npm run build && cp -r out/* /var/www/orbit-web/`.
  A VPS tem `apps/web/package-lock.json` alterado localmente, que não conflita com estes commits.
- Depois do deploy: gerar uma peça de teste de cada estilo no painel e conferir a foto e a quebra de linha.
- **A Dra.:** revisar a base legal das peças, que a IA escreve com base na pesquisa.
- MCP do Orbit, carrossel e Flagrante na Criação, editor de artes online.

## Próxima sessão
Com o ok, fazer o deploy e uma peça de teste em `/criacao`. Depois, desenhar o MCP sobre o `Estudio`
(`app/criacao/estudio.py`), usando as skills `codebase-design`, `tdd` e `contexto-orbit`.
