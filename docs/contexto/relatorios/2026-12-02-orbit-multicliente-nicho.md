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
