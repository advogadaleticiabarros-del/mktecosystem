# Módulo Criação e MCP do Orbit (30/11/2026)

## Pedido
A Jessica quer fazer pelo painel do Orbit tudo o que hoje faz pelo Claude: "os estilos, o design system, colocar os
assuntos, pesquisar os assuntos". Primeiro para ela e a Dra. Letícia. Durante a tarefa ela pediu também: "não mude os
módulos que estão lá, crie um para criação", "use as linguagens que ficará mais leve e aplicável" e, sobre a IA,
"se vai gastar mais eu não quero" (fica a Gemini). Depois: "pode publicar e vamos para o MCP", sobre a ideia dela de
um MCP do Orbit "que roda junto com o Claude".

## Feito
- `5c7eed1`: módulo novo `apps/api/app/criacao/` (estilos, arte, núcleo `Estudio`, 5 modelos HTML e fontes OFL
  locais), rota `apps/api/app/routers/criacao.py`, tela `/criacao`, testes. Ligação mínima em `app/main.py` e
  `components/app-shell.tsx`.
- `d1340b2`, `6210c45`: MCP em `apps/mcp-orbit/` (8 ferramentas) e as rotas `GET /criacao/guia` e
  `POST /criacao/montar`. O prompt da Criação parou de copiar o exemplo do estilo.
- O MCP foi registrado como `orbit` nos perfis `.claude` e `.claude-conta-2`, e criei o modelo
  `C:\Users\prosy\.orbit\mcp.env` com o login em branco.
- Resumo em `docs/CONTEXTO_PROJETO.md`, seção "Módulo Criação".

## Verificado
- Testes: 411 da API (11 deles da Criação) e 8 do MCP passaram. O painel passou no `tsc` e no `build`.
- Deploy na VPS com a autorização da Jessica: API com health 200 e `/criacao` copiada para `/var/www/orbit-web`.
- Teste real na produção pela rota: a peça foi criada em 19 s, e os 5 estilos foram desenhados e conferidos a olho.
  - A cota da Gemini estava esgotada (erro 429), e a geração usou a reserva OpenAI.
  - O Tavily respondeu 432 (limite do plano), e a pesquisa saiu sem fontes, com aviso na tela.
- Teste real do MCP na produção, com um token temporário que não foi gravado em lugar nenhum:
  - guia e prancha de fotos funcionaram;
  - foi criada a peça `e93df2e6-fa41-42fd-bde2-75384403b3e7` (Palavra de Ouro, "ATRASO não é justa causa.", texto do
    Claude), que está em rascunho e **não foi aprovada**;
  - o enquadramento foi ajustado com `orbit_ajustar_peca`.
- `claude mcp list` mostra `orbit` conectado.
- **Não verificado:** o login do MCP com e-mail e senha, porque o `mcp.env` está vazio esperando a Jessica.

## Decisões e porquês
- Claude por API foi recusado por custo. A assinatura entra pelo MCP, que roda no computador de quem usa (uso
  pessoal). O painel continua com a Gemini.
- MCP local (stdio) em vez de remoto: mais simples e sem expor login na internet. O remoto fica para quando a Dra.
  quiser usar no Claude dela.
- `orbit_aprovar_peca` recusa a aprovação se houver aviso que bloqueia, e as instruções dizem que só se aprova com
  pedido explícito, porque aprovar publica sozinho.
- Os estilos viraram modelos com campos. Os scripts de `producao/estilos/` ficaram intactos.

## Pendente
- **Jessica:** preencher `C:\Users\prosy\.orbit\mcp.env` (e-mail e senha do painel) e abrir uma sessão nova do
  Claude para o MCP aparecer.
- **Jessica:** decidir sobre as cotas. A Gemini está esgotada e cai na OpenAI, que é paga e já estava configurada como
  reserva. O Tavily está no limite. Pelo MCP nada disso importa, porque o Claude escreve e pesquisa.
- **Jessica e a Dra.:** a peça de teste `e93df2e6…` pode ser aprovada ou ignorada.
- Próximos passos: carrossel e Flagrante na Criação, editor de artes online e MCP remoto.

## Próxima sessão
Com o `mcp.env` preenchido, pedir ao Claude: "use o orbit para criar uma peça sobre <tema>", e conferir que o login
funciona. Skills: `codebase-design`, `tdd`, `contexto-orbit`.
