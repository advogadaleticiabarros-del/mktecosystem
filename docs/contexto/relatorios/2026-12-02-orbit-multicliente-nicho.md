# Orbit para Rafaela Diniz e ProSystem: fase 1 (nicho fora do código)

## Pedido
Jessica: cadastrar a Rafaela Diniz (estética) e a ProSystem Sistemas (ERP para farmácias e padarias) no Orbit,
"cada um com seu estilo lá dentro, cada um com seus motores de produção" e "são nichos diferentes, se atente a isso".

## Feito
- `apps/api/app/nicho.py`: o que muda por ramo (`juridico`, `estetica`, `software`) num módulo só, escolhido por
  `Tenant.nicho`. Cobre as regras do prompt, a pesquisa (buscas e sites oficiais), a conferência que bloqueia a
  aprovação e a redação do Jornalista. `TenantConfig.regras_compliance` soma frases do cliente.
- A Criação (`criacao/estudio.py`, `criacao/pesquisa.py`, `routers/criacao.py`, incluindo `/criacao/guia` do MCP) e o
  Jornalista (`services/jornalista.py`) usam o nicho do cliente.
- Testes em `apps/api/tests/test_nicho.py`; estado em `docs/CONTEXTO_PROJETO.md` (seção "Orbit com outros clientes").

## Verificado
- `pytest`: 459 passaram (452 antigos + 7 novos). A Letícia tem as mesmas regras e conferência de antes (teste).
- **Não verificado:** produção. Nada foi publicado na VPS e nenhum cliente foi cadastrado no banco.

## Decisões e porquês
- Decisões da Jessica: o Orbit assume a publicação das duas (os publicadores antigos param só quando o Orbit delas
  estiver aprovado, para não postar em dobro); a administradora troca de cliente por um seletor no menu; os e-mails
  que ela mandou são logins de cliente.
- Ramo desconhecido cai no jurídico, para nada mudar para a Letícia.
- Clientes novos entram com `ativo=False`, porque o agendador roda o Jornalista, a newsletter e o radar para todo
  tenant ativo.
- Na estética, preço não bloqueia (promoções da Rafa) e procedimento injetável bloqueia (Lei 13.643/2018, alerta
  regulatório do projeto dela). Na ProSystem, "24 horas" bloqueia (caderno de marca).

## Pendente
- **Jessica:** dizer qual e-mail será o login de administradora.
- Fase 2: cadastrar os dois clientes desativados (marca e voz dos cadernos de marca), o papel de administradora e o
  seletor de cliente; depois publicar na VPS.
- Fase 3: estilos próprios de cada cliente na Criação (o catálogo hoje é global e todo da Letícia).
- Fase 4: ligar os robôs e a publicação e desligar `EDITORIAL/publicador.py` (Rafa) e `instagram/publicar.mjs`
  (ProSystem).
- Ainda jurídicos: `/content/gerar`, e-mails e newsletter, Google, LinkedIn, blog e datas editoriais.

## Próxima sessão
Com o e-mail de administradora em mãos: fase 2, usando as skills `codebase-design` e `tdd`. Começar por
`User.role` (`admin`) e um cabeçalho de cliente escolhido em `core/deps.py`, e um seed por cliente parecido com
`seed/seed_leticia.py`.

## Continuação (mesmo dia): fase 2
- **Pedido:** login de administradora com o e-mail pessoal da Jessica (<REMOVIDO>), ProSystem com o próprio e-mail;
  as senhas são geradas e guardadas só no computador dela, e ela pediu para abrir o arquivo no fim.
- **Feito (commit `6c53ce3`):**
  - papel `admin` com troca de cliente pelo cabeçalho `X-Cliente` e `GET /auth/eu`;
  - seletor de cliente no menu do painel;
  - `app/seed/seed_clientes.py`, com marca, voz e regras da Rafa e da ProSystem tiradas dos cadernos de marca.
- **Verificado:** `pytest` com 464 testes passando (3 novos em `tests/test_clientes.py`), `tsc` sem erro e
  `npm run build` ok.
- **Não verificado:** produção. A publicação na VPS foi barrada pelo sistema de permissões por falta de
  autorização explícita. Nada foi publicado e o cadastro não foi rodado.
- **Próximo passo, com o ok da Jessica:**
  - na VPS, `git pull`, `docker compose up -d --build api` e o build do painel copiado para `/var/www/orbit-web`;
  - rodar `python -m app.seed.seed_clientes` no contêiner da API, com as variáveis do arquivo de senhas;
  - entrar com o login de administradora e conferir o seletor.

## Publicação (mesmo dia, com o ok da Jessica: "pode colocar no ar")
- VPS em `852d01b`: API reconstruída (`docker compose up -d --build api`), painel gerado e copiado para
  `/var/www/orbit-web`, `/health` 200.
- `seed_clientes` rodado no contêiner com as variáveis lidas do arquivo de senhas local (arquivo temporário apagado).
  Criou `rafaela-diniz` e `prosystem` desativados, com login, e a administradora.
- **Conferido pela API pública:**
  - a administradora vê os 3 clientes e troca entre eles: `/criacao/guia` devolve `estetica`, `software` e
    `juridico` com a marca de cada um;
  - a Rafa vê só a própria conta e recebe 403 ao pedir a da Letícia;
  - o login da ProSystem entra na própria conta.
- **Não conferido:** o seletor visto no navegador, só pela API.
- **Próximo:** fase 3, os estilos próprios de cada cliente na Criação.

## Correção (mesmo dia): "cada usuário deve entrar vazio", "mantenha o da Dra. Letícia"
- **Diagnóstico:** a API já filtrava os dados por cliente; com o login da Rafa, todas as rotas vieram vazias. O que
  aparecia da Letícia era global ou fixo no código:
  - o catálogo de estilos de arte;
  - as datas comemorativas jurídicas;
  - o Caderno da marca, montado a partir dos docs;
  - a Auditoria do perfil dela;
  - as áreas fixas na Criação, no Planejamento e nos E-mails.
- **Feito (commit `1794aff`):**
  - `estilos_do_nicho` (os estilos de hoje são do ramo `juridico`), e a API recusa estilo de outro ramo;
  - `datas_do_periodo(..., juridico=False)` mostra só os feriados;
  - `SoDaLeticia` mostra aviso nas outras contas;
  - `useAreas` usa as áreas do cadastro (`/auth/eu`), e a Criação avisa quando o cliente ainda não tem modelos.
- **Verificado:** `pytest` com 466 testes passando e `tsc` e `npm run build` ok.
- **Ainda não está no ar:** a publicação na VPS foi barrada de novo pelo sistema de permissões e espera o ok da Jessica.
- **Ainda com o jeito da Letícia, sem dados dela:** textos que citam "a Dra." no TikTok, LinkedIn e Google, e a checagem
  da OAB nessas telas, que ficam vazias até cada canal ser conectado.

## Um projeto do Claude por cliente (mesmo dia)
- **Pedido:** "Você nunca deve misturar o projeto da Letícia com nenhum dos outros dois" (regra guardada na memória
  `nunca-misturar-clientes`) e "como passo isso para o Claude conectar no Orbit e colocar tudo das marcas lá dentro?".
  Resposta: "Pode fazer tudo".
- **Mistura encontrada:** no perfil conta-2, o MCP `orbit` estava no escopo de usuário com o login da Letícia, ou seja,
  em todos os projetos. O `obsidian-leticia` estava no escopo de usuário nos dois perfis.
- **Feito:**
  - Commit `8db2658`, no ar: `GET`/`PUT /marca` grava só no cliente do login. O MCP ganhou `ORBIT_CREDENCIAIS`
    (arquivo de login por projeto) e as ferramentas `orbit_ver_marca`, `orbit_salvar_marca` e `orbit_enviar_imagem`.
    Junto foi ao ar a correção `1794aff` (cliente novo entra vazio).
  - MCP por projeto, no escopo local e nos dois perfis, com as grafias `C:` e `c:`:
    - `mktecosystem` → `leticia.env` + `obsidian-leticia`;
    - `CRMLRTICIA` → `obsidian-leticia`;
    - pasta da Rafa → `rafa.env`;
    - `mkt reuniao 1` → `prosystem.env`.
  - Os dois foram tirados do escopo de usuário. Backups: `~/.claude.json.bak-20261202-mcp` e
    `~/.claude-conta-2/.claude.json.bak-20261202-mcp`.
  - `~/.orbit/mcp.env` virou `mcp.env.antigo-leticia`: um conector sem arquivo de login dá erro em vez de entrar
    como Letícia.
  - Nota no CLAUDE.md da Rafa (`6d7af7d`) e da ProSystem (`2f236e1`; a cópia local estava 33 commits atrás e foi
    atualizada antes do envio).
- **Verificado em produção:**
  - `leticia.env` entra em `leticia-barros` (74 estilos), `rafa.env` em `rafaela-diniz` (0 estilos, áreas da
    estética) e `prosystem.env` em `prosystem` (0 estilos);
  - as datas da Rafa são só feriados;
  - `pytest`: API com 467 testes e MCP com 11 passando.
- **Pendente:**
  - a Jessica abrir o Claude na pasta da Rafa e na da ProSystem (sessão nova) e pedir para subir a marca;
  - depois, a fase 3 (estilos de arte de cada cliente).

## Painel da administradora (mesmo dia)
- **Pedido:** "Quero um painel para administrar todos os usuários - tudo que eu precisar, medir volume de trabalho
  mensal, horas gastas etc." (outra sessão tinha dito que o Orbit não tem painel web; tem, faltava a tela de
  administração).
- **Feito:** tela `/administracao` e rotas `/admin/*` (ver `docs/CONTEXTO_PROJETO.md`, seção "Orbit com outros
  clientes"): clientes (criar, renomear, ramo, ligar/desligar), usuários (criar com senha gerada, papel, senha nova,
  apagar), volume e horas do mês por cliente e por pessoa, tabela dos últimos 6 meses e horas lançadas à mão.
  Horas medidas por janelas de 5 min com uso (painel ou Claude pelo MCP, que agora se identifica como `orbit-mcp`).
- **Decisões:** horas automáticas medem só o tempo com o Orbit em uso; o resto entra lançado. A navegação da
  administradora no próprio painel não conta. A troca pelo seletor conta no cliente escolhido ("visitantes").
  Senhas aparecem uma vez só na tela e não ficam guardadas no Orbit.
- **Verificado:** `pytest` da API com 471 testes passando (4 novos em `tests/test_admin.py`), MCP com 11, `tsc` e
  `npm run build` sem erro. Não verificado: a tela no navegador e a migração no MySQL da VPS (falta publicar).
- **Achado:** havia mudanças não salvas de outra sessão (`PATCH /auth/clientes/{id}` em `routers/auth.py` e
  `configuracoes/_components/clientes-admin.tsx`) com um botão de ligar cliente. Não entraram no commit; o painel novo
  cobre isso.
- **No ar (ok da Jessica, "Pode subir"):** API com a migração `c7e9a1b3d5f7` aplicada no Postgres da VPS e painel
  web com `/administracao`. Conferido em produção: login da Rafa recebe 403 em `/admin/resumo`; administradora vê os
  3 clientes (Letícia ligada; Rafa e ProSystem em preparação) e o histórico de 6 meses; um pedido de teste com
  User-Agent `orbit-mcp` contou 5 min "pelo Claude" na Rafa (o registro de teste foi apagado depois).
- **Pendente:** as horas só contam a partir de 02/12/2026 (antes não havia registro). Não conferido: a tela aberta no
  navegador (só a resposta 200 da página).
