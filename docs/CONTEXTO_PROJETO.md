# Orbit — Contexto Vivo do Projeto

> Este arquivo é a "consciência" do projeto: o que existe, o que está em andamento,
> o que falta. Deve ser atualizado ao final de toda mudança/implementação relevante
> (ver `.claude/skills/contexto-orbit/SKILL.md`). Última atualização: **2026-12-02** (painel no design system Satelis; Desempenho refeito; ver seção no fim). Anterior: **2026-11-05**
> (skill `leticia-linkedin` com verificador `conferir_post.py`, a partir do Hat Tip LinkedIn OS; primeira revisão em
> `producao/linkedin/revisao-2026-11-05-fila-10-a-19-nov.md`, sem mudar a fila, com correções esperando a Jessica;
> 04/11: pesquisa de vocabulário de design premium em `docs/PESQUISA_VOCABULARIO_DESIGN_PREMIUM.md`:
> só referência, não muda nenhuma regra; contradições entre documentos na seção 4 esperam decisão;
> novos estilos visuais **Palavra de Ouro** (`docs/ESTILO_PALAVRA_DE_OURO.md`), **Verbete** (`docs/ESTILO_VERBETE.md`) e
> **Papel e Ouro** (`docs/ESTILO_PAPEL_E_OURO.md`), aprovados pela Jessica, sem peça publicada; 05/11: estilo **Manchete**
> (`docs/ESTILO_MANCHETE.md`), também aprovado pela Jessica, com 13 peças e nada publicado).

- **Next.js atualizado por segurança (23/12/2026):** `apps/web` de 15.5.20 para 15.5.31 (3 falhas críticas do `npm audit` corrigidas; o site é exportado estático, então o risco real era baixo). Build conferido.
- **Rodapé "Desenvolvido por Satelis" (22/12/2026):** `apps/web/components/selo-satelis.tsx` (logo do `satelis-logo.tsx`, segue o tema) no pé do `app-shell.tsx` e no topo da entrada (`app/login`). Pedido da Jessica: todo sistema dela sai com a assinatura e o logotipo da Satelis.

## O que é o Orbit

"The Marketing Operating System" — SaaS de marketing multi-tenant. Tenant 0 (único
cliente real hoje) é a **Advogada Letícia Barros** (Vitória/ES, direito trabalhista/
previdenciário/família). O sistema automatiza: pesquisa de pautas jurídicas → geração
de conteúdo (artigo de blog, carrossel, legenda, stories) via IA → aprovação humana →
agendamento automático → publicação automática (Instagram + blog real) → coleta de
métricas (Instagram, Google Meu Negócio) → e-mail marketing → "cérebro" que aprende
com edições anteriores.

## Stack

- **Backend** (`apps/api`): FastAPI + SQLAlchemy 2.0 async + Alembic + PostgreSQL.
  IA: Gemini 2.5 Flash (`google-genai`, geração de conteúdo) + Groq/Llama 3.3 70B
  (triagem rápida). Playwright renderiza imagens (criativos/capas) server-side.
  APScheduler roda jobs recorrentes in-process.
- **Frontend** (`apps/web`): Next.js 15 App Router, **export estático puro**
  (`output: "export"`, sem servidor Node rodando — é servido como arquivo estático
  via `npx serve`). Tailwind v4 + shadcn/ui. `framer-motion` para animação.
- **Deploy**: **VPS Hostinger** (migrado do Railway em 28/08/2026 — ver
  `deploy/vps/README.md` pro runbook completo). VPS `srv1921337.hstgr.cloud`
  (IP `179.199.128.68`, Ubuntu 24.04), a mesma máquina que já roda o CRM
  jurídico da Letícia (Node em `/home/crma`, porta 3001, MySQL local) —
  isolados via Docker, sem tocar no que já existia. Código em
  `/home/orbit-src` (git clone deste repo).
  - `db`: container `postgres:16`, volume próprio `vps_orbit_pgdata`.
  - `api`: container buildado de `apps/api/Dockerfile`, só `127.0.0.1:8010`
    (nunca exposto direto), atrás do nginx.
  - `web`: **sem container** — `apps/web` é buildado (`npm run build`, Node já
    presente na VPS pro CRM) e os arquivos estáticos de `out/` são copiados
    pra `/var/www/orbit-web`, servido direto pelo nginx.
  - nginx: dois server blocks novos em `/etc/nginx/sites-available/`
    (`orbit-web`, `orbit-api`), sem tocar no bloco existente do CRM (`crm`).
  - Domínios: `orbit.advogadaleticiabarros.com.br` (painel) e
    `api.orbit.advogadaleticiabarros.com.br` (API) — DNS gerenciado numa
    conta Hostinger **diferente** da conta dona da VPS (confuso à primeira
    vista: painel do domínio ≠ painel da VPS, apesar de ambos serem
    Hostinger).
  - Redeploy: `cd /home/orbit-src && git pull && cd deploy/vps && docker
    compose up -d --build`. Rebuild do web: `cd apps/web && npm run build &&
    cp -r out/* /var/www/orbit-web/`.
  - **Disco da VPS (16/10/2026):** cada `--build` deixa cache de build do Docker.
    Em 16/10 eram 55 GB, e o disco da VPS (que também roda o CRM jurídico)
    chegou a 81%. Foi limpo com `docker builder prune -f` (ficou em 27%).
    - **Prevenção:** o crontab do root roda `docker builder prune -f --filter
      until=168h` todo domingo às 4h (log em `/var/log/docker-builder-prune.log`),
      e o CRM avisa quando o disco passa de 85%.
    - **30/10/2026:** a prevenção não bastou. O cache voltou a 44,6 GB (112
      entradas, todas com menos de 7 dias), e o disco chegou a 90%. Foi limpo com
      `docker builder prune -af` (ficou em 47%). A troca proposta para o cron é
      `0 4 * * * docker builder prune -f --max-used-space 5GB` (diário, teto de
      5 GB; Docker 29.7 aceita a opção), **aplicada em 30/10** com o ok da Jessica
      (substituiu a linha de domingo). Relatório: `docs/contexto/relatorios/2026-10-30-disco-vps-cache-docker.md`.
    - **Depois da limpeza:** o primeiro `--build` refaz o cache e demora uns
      minutos a mais.
    - **Cuidado:** os `.tar` em `/tmp` (capas, reels, `pxv*`, `subir*`) são
      conteúdo copiado para o servidor, não pacotes de atualização. Foram
      mantidos (1,8 GB); só apagar com o ok da Jessica.
  - **Banco começou zerado, não migrado do Railway** — o Postgres do Railway
    (`Postgres-AXnQ`) estava fora do ar na hora da migração (conexão TCP
    abria mas o servidor fechava sem responder ao handshake do Postgres,
    junto com `orbit-api`/`orbit-web` mostrando "Service is offline" no
    painel — o ambiente inteiro do Railway parecia derrubado, possivelmente
    ligado a um "Security patch scheduled — CVE-2026-15741" que apareceu no
    card do Postgres). Decisão explícita da usuária: sem dado de produção
    relevante acumulado (app ainda recente), não valia a pena investigar o
    Railway só pra recuperar o dump — seed rodado do zero
    (`python -m app.seed.seed_leticia`, tenant `leticia-barros`, login
    `leticia@advogadaleticiabarros.com.br`).
  - **Pendência ativa: DNS não propagou** — os registros A criados apontam
    certo pro IP da VPS no painel, mas consultas externas (`dns.google`,
    `cloudflare-dns.com`) continuam voltando um pool de IPs de hospedagem
    compartilhada da Hostinger pra `orbit.advogadaleticiabarros.com.br`
    (TTL 60, IPs diferentes a cada consulta — cheira a algo sobrescrevendo,
    não só demora de propagação) e `NXDOMAIN` pra
    `api.orbit.advogadaleticiabarros.com.br`. Tudo já validado funcionando
    *dentro* da VPS via `curl -H "Host: ..." http://127.0.0.1/` (nginx→api e
    nginx→estático ambos OK) — só falta a internet enxergar o domínio certo.
    Sem isso, o `certbot` (HTTPS) também não roda, porque a validação dele
    depende do domínio resolver pro IP certo. Próximo passo: usuária abrir
    chamado com o suporte da Hostinger (conta do domínio) perguntando por
    que um registro A criado manualmente não sai do ar.
  - **Chaves a rotacionar quando der** (ficaram visíveis numa sessão de
    terminal/chat durante a migração): senha root da VPS (trocar em
    hPanel → VPS → "Redefinir senha"), e as chaves que estavam no `.env`
    antigo do Railway (`JWT_SECRET`, `GEMINI_API_KEY`, `ENCRYPTION_KEY`,
    `GOOGLE_CLIENT_SECRET`, `GROQ_API_KEY`, `META_APP_SECRET`,
    `RESEND_API_KEY`, `RESEND_WEBHOOK_SECRET`, `TAVILY_API_KEY`, senha do
    SFTP do blog) — não é urgente (baixo risco prático), mas fica registrado.
- **Site principal na VPS (16/11/2026):**
  - **Arquivos:** `/home/siteleticia/domains/advogadaleticiabarros.com.br/public_html`, servidos pelo nginx com a
    configuração `deploy/vps/nginx-site-leticia.conf`, que reproduz o `.htaccess` antigo.
  - **Publicação:** usuário `siteleticia`, só SFTP e preso na própria pasta. A senha fica em
    `/root/segredos/site-leticia.env`.
  - **Orbit e scripts:** já publicam na VPS. O `.env` do Orbit aponta `BLOG_SFTP_*` para a VPS. Backup do `.env`
    anterior em `/root/segredos/orbit-env-antes-site-vps-20261116.env`; credenciais antigas da Hostinger em
    `/root/segredos/hostinger-sftp-antigo.env`.
  - **Pastas fora do ar:** `agents/`, `mcps/`, `squads/` e `_expxagents/` respondem 404.
  - **No ar pela VPS desde 16/11/2026:**
    - DNS: A `@` e `www` → `179.199.128.68`, sem AAAA; a CDN da Hostinger está desligada e não volta sozinha.
    - HTTPS: Let's Encrypt, com renovação automática pelo `certbot.timer`.
    - A hospedagem compartilhada da Hostinger fica de reserva até a Jessica decidir cancelar. O domínio continua
      registrado na Hostinger.
  - Relatório: `docs/contexto/relatorios/2026-11-16-site-na-vps.md`.
- **Novo visual do site, no estilo da Bio (16/11/2026, só prévia, nada no ar):**
  - Pedido: "bonito como o link da Bio, fácil de encontrar no Google", sem perder posição.
  - Prévias Clara e Escura da home em `producao/site/prototipo-home-2026-11-16/`; comparação com 8 concorrentes da Grande Vitória em `comparativo.html`.
  - A Jessica escolhe a versão e decide a troca do H1 antes de publicar.
  - Calculadoras novas, ainda não publicadas:
    - páginas `lp/calculadora-rescisao.html` e `lp/calculadora-licenca-maternidade.html`, geradas por `lp/_gerar_calculadoras.py`;
    - cálculos em `lp/js/calculo-rescisao.js` e `calculo-licenca.js`, com testes em node.
  - Pesquisa das próximas ferramentas: `docs/PESQUISA_FERRAMENTAS_SITE.md`. A primeira é a nova jornada da EC 141, que vale a partir de 16/12.
  - Relatório: `docs/contexto/relatorios/2026-11-16-prototipo-site-claro.md`.
- **Blog público (até 16/11/2026, histórico):** (site separado, NÃO é o Orbit): `advogadaleticiabarros.com.br/blog/`,
  HTML estático hospedado na Hostinger, publicado via SFTP (host `147.93.38.211`,
  porta `65002`, usuário `u528898188`, caminho
  `/home/u528898188/domains/advogadaleticiabarros.com.br/public_html/blog/`).
  Credenciais salvas em `deploy/vps/.env` na VPS (antes: env vars do serviço
  `orbit-api` no Railway, hoje desativado).
- **Formulários do site principal corrigidos (04/09/2026)**: `index.html` e
  `contato.html` tinham `<form action="https://formspree.io/f/xrerejoa">` —
  nunca chegavam no CRM, e quando o Formspree falhava o lead se perdia sem
  nenhuma cópia. Os dois usam o mesmo `js/pages.js` compartilhado; trocado
  o `action` do Formspree por um `fetch()` direto pro
  `POST https://crm.advogadaleticiabarros.com.br/api/public/lead` (mesmo
  endpoint que as landing pages em `lp/` já usavam corretamente — CORS já
  liberado lá pra esse domínio). Publicado via SFTP (mesmas credenciais do
  blog acima, caminho `public_html/` em vez de `public_html/blog/`).
  Backups dos 3 arquivos originais ficaram só na sessão que fez a correção,
  não versionados aqui — se precisar reverter, puxar de novo via SFTP e
  comparar com o histórico do painel da Hostinger, se houver.

## O que está pronto e em produção

### Backend — módulos completos
- **Auth**: login, troca de senha, JWT.
- **Pautas**: Radar Jurídico automático diário (web search, ver seção própria) + geração manual, com IA.
- **Content**: geração de 4 tipos de peça por pauta (artigo, carrossel, legenda,
  stories) via Gemini, com "lições de edições anteriores" injetadas no prompt
  (o "cérebro" — `app/services/cerebro.py` / `MarketingMemory`).
- **Aprovação → Agendamento automático**: aprovar uma peça cria um `ScheduledPost`
  na próxima vaga livre do playbook (11:00/17:00, começando amanhã) — 
  `app/services/agenda.py`.
- **Publicador de Instagram**: hourly job publica carrosséis aprovados e agendados
  via Graph API (só `formato="carrossel"` — legenda/stories ainda não têm publicador
  próprio, ver Pendências). Conexão via OAuth **ou** token manual de System User
  (OAuth quebrado por exigir Business Verification do Meta sem atalho de dev-mode).
- **Blog por cliente (09/12/2026, pedido da Jessica: cada cliente é um ecossistema separado):** o publicador só publica no blog do próprio cliente. `canais.blog_publicacao = {"tipo": "wordpress", "site": "https://..."}` publica no WordPress pela rota `POST /wp-json/psb/v1/artigos` do plugin do cliente (ProSystem: plugin "ProSystem Blog" 1.4.0, mesmo visual do blog no ar), com a chave `wordpress` do cliente ("usuário senha-de-aplicativo") e o artigo pronto em `corpo.wordpress` (item do manifest do `blog/_gerador/wp_pacote.py` da ProSystem + `capa_url`). `canais.blog = true` continua sendo o SFTP do `.env` (só a Letícia). Cliente sem nenhum dos dois não publica. O Bing é avisado com o site do cliente. Pendente: `validar_bing` e o `llms.txt` ainda usam o site da Letícia.
- **Publicador de Blog** (novo, 22/07): hourly job publica artigos aprovados e
  agendados no blog real via SFTP — gera HTML fiel ao design do site, capa simples
  dourado/preto (Playwright), atualiza `index.html` (2 grades) e `sitemap.xml` de
  forma idempotente. `app/services/blog_publisher.py` + `blog_slug.py` +
  `blog_index_editor.py` + `render_artigo_blog.py` +
  `app/integrations/publish/sftp_client.py`.
- **Instagram**: métricas diárias (seguidores, alcance), conexão OAuth + manual.
- **Google Meu Negócio**: métricas diárias (buscas, chamadas, rotas, visualizações),
  avaliações (listar + responder), triagem de urgência via Groq.
  **API aprovada pelo Google em 22/10/2026** (projeto Cloud 462973861302, cota 300/min).
  Na mesma data: avaliações passaram para a API v4 (`mybusiness.googleapis.com/v4/accounts/{a}/locations/{l}/reviews`;
  a v1 Business Information não tem avaliações), métricas passaram a enviar período completo (últimos 30 dias até
  ontem; antes só mandava o ano e o Google recusava) e "visualizações" = impressões no Maps (antes ficava sempre 0).
  `.env` da VPS já tem `GOOGLE_CLIENT_ID/SECRET` e `GOOGLE_REDIRECT_URI` de produção. Conectado em 22/10/2026
  (perfil `locations/12522032530123494694`, conta `accounts/107896560314349568974`).
- **Tela "Google e site" (`/presenca`, 22/10/2026)**: substitui a antiga tela Avaliações (que redireciona). Abas
  Resumo, Melhorias, Perfil, Avaliações, Posts, Buscas, Site e IAs. Backend em módulos fundos:
  `integrations/social/google_api.py` (HTTP + erros classificados: api_desativada/reconectar/sem_acesso),
  `services/presenca_google.py` (`coletar_painel`: cada seção falha sozinha), `services/checagem_site.py`
  (lê o site por **SFTP**: a hospedagem tem anti-robô que barra Python/httpx, mas deixa GPTBot/ClaudeBot/Googlebot
  passarem), `services/diagnostico_presenca.py` (regras puras → melhorias com `chave` estável; status em
  `recomendacoes_status`), `services/gestao_google.py` (escritas: post, resposta, perfil, foto, botão, sitemap;
  tudo passa por `services/conformidade_oab.py`), `services/central_google.py` (token + coleta + jobs).
  Painel salvo em `social_metrics` tipo `google_painel` (diário às 06h UTC junto das métricas, e pelo botão
  "Atualizar agora"). Posts do Google em `google_posts` (rascunho → aprovado → publicado pelo job de 5 em 5 min).
  OAuth pede `business.manage`, `analytics.readonly` e `webmasters` (sitemap reenviado a cada coleta).
  **APIs ativas no Cloud** (projeto 462973861302, "orbit-mkt"): Account Management, Business Information,
  Performance, My Business v4 (avaliações/posts/fotos), Verifications, Place Actions, Notifications, Analytics Data,
  Analytics Admin, Search Console, PageSpeed. Q&A foi descontinuada pelo Google (03/11/2025).
  Respostas a avaliações: IA escreve, ela aprova (sigilo profissional; decisão de 22/10/2026).
- **E-mail marketing**: campanhas com geração IA, captura pública de contatos,
  descadastro com token HMAC, worker de envio com cadência/teto diário/idempotência,
  webhook Resend (bounce/reclamação via Svix).
- **Dashboard**: `GET /dashboard/resumo` agrega tudo pra Visão Geral.
- **Dicas de desempenho**: IA cruza produção/aprovação/edição/e-mail e devolve
  recomendações (`app/services/insights.py`). **Desde 01/12/2026** os números saem da
  agenda: publicadas de fato na janela (com blog), fila futura com ritmo por dia,
  atrasadas por formato, newsletters enviadas/rascunho; correções da cliente só entram
  se o `"em"` do texto cair na janela (marketing_memory não tem data própria e o `id` é
  uuid4, então o antigo `order by id` trazia correções aleatórias e velhas). Antes, a IA
  via "208 pendentes = gargalo" e pedia "menos dourado" por um pedido de outubro.
- **Captura da newsletter (01/12/2026)**: `CORS_ORIGINS` da VPS não tinha o domínio do
  site, então `POST /public/contacts` era barrado no navegador desde sempre (0 contatos;
  3 newsletters "enviadas" para ninguém). Incluídos `https://advogadaleticiabarros.com.br`
  e `www` no `.env` da VPS (cópia em `.env.bak-20261201-cors`). Formulários de atendimento
  das LPs vão para o CRM jurídico (`crm.../api/public/lead`) e funcionam; não contam aqui.

### Frontend — 9 telas do grupo `(app)` + login
`visao-geral`, `planejamento`, `aprovacao` (via query `?pautaId=`), `calendario`,
`criativos`, `emails`, `configuracoes`, `avaliacoes`. (`resumo-diario` foi removida
em 08/10/2026: só listava as pautas das últimas 24h, o que a aba "Novas" do
Planejamento já faz; a rota redireciona para `/planejamento`.) Layout comum via `AppShell` (`components/app-shell.tsx`).

**Revolução visual — Fase 1** (concluída e no ar em 22/07/2026):
- 4 temas de cor trocáveis: dourado (default), esmeralda, azul, violeta —
  via `[data-theme]` + `ThemeProvider` (`components/theme-provider.tsx`) +
  `localStorage`. Seletor temporário no rodapé da sidebar
  (`components/theme-switcher.tsx`) — o seletor definitivo vai pra tela de
  Configurações na Fase 2.
- Tipografia: Chakra Petch (display) + Inter (corpo, sem mudança) + JetBrains Mono
  (dados/timestamps) — trocado de Space Grotesk, considerado clichê de "cara de IA".
- Motion: `components/motion/stagger-list.tsx` (entrada em sequência),
  `components/motion/count-up.tsx` (números contando), `app/(app)/template.tsx`
  (transição de rota). Tudo respeita `prefers-reduced-motion`.
- `AmbientGlow` (blob orbital do login) ampliado — pedido explícito da usuária, que
  disse ser a única parte que gostava do visual antigo.
- Aplicado por completo em: `AppShell`, Login, Visão Geral. **As outras 7 telas
  ainda estão no estilo visual antigo** (isso é a Fase 2, ver Pendências).
- Logo novo (22/07): `public/logo/elemento-a.png` (anel orbital 3D dourado,
  fundo preto sólido sem alpha) substituindo o círculo+ponto simples no `AppShell`
  — usa `mix-blend-screen` via CSS pra dissolver o fundo preto contra o fundo escuro
  do app (confirmado com simulação de blend antes de aplicar). **Só funciona sobre
  fundo escuro** — `mix-blend-screen` lava a imagem inteira pra branco sobre fundo
  claro, por isso o Login (agora claro, ver abaixo) usa um mark SVG simples
  (`LogoMark` inline em `app/login/page.tsx`), não esse PNG.
- **Tema claro é agora o padrão de TODO o app (22/07)**, não só o login — a usuária
  pediu explicitamente ("quero o SaaS inteiro mudado com esse tema, faça isso
  agora"). Implementado como um **5º preset no sistema de tokens** já existente
  (`[data-theme="claro"]` em `globals.css`, promovido a default no `ThemeProvider`,
  no script anti-flash do `layout.tsx`, e no fallback do `<html>`) — os 4 temas
  escuros (dourado/esmeralda/azul/violeta) continuam existindo e selecionáveis no
  `ThemeSwitcher` (5 bolinhas agora), só não são mais o default. Como todo
  componente compartilhado (`Card`, `Button`, `Input`, `AppShell`) já consumia os
  tokens CSS (`var(--background)`, `var(--card)`, etc.) em vez de cor fixa, as 9
  telas herdaram o tema claro automaticamente — **não foi necessário reescrever
  cada página individualmente**, só o `globals.css` + provider + switcher.
  Confirmado visualmente (Playwright) em login, visão geral e configurações.
  - O logo do `AppShell` (PNG `elemento-a.png` com `mix-blend-screen`, que só
    funciona sobre fundo escuro — vira invisível/lavado sobre fundo claro) foi
    trocado pelo mesmo mark em SVG do login (`components/logo-mark.tsx`,
    compartilhado). O PNG `public/logo/elemento-a.png` ficou sem uso no momento;
    pode servir pra algo mais no futuro (ex.: favicon, splash) mas hoje não é
    referenciado em nenhum lugar do código.
  - Micromovimento padrão adicionado ao componente `Card` compartilhado
    (`components/ui/card.tsx`): leve elevação + glow na cor do tema ativo no
    hover. Aplica em todas as telas automaticamente, sem editar página por página
    — foi a resposta ao pedido de "inclua micromovimentos, tire a cara de IA" na
    escala de tempo disponível.
  - **`AmbientGlow` (blob orbital) precisou sair de dentro de uma seção com
    `overflow-hidden`** — os anéis externos (até 720px de diâmetro) eram cortados
    numa linha reta na borda da coluna esquerda do login. Corrigido movendo o
    componente pra ser filho direto de `<main>` (cobre as duas colunas, anéis
    sangram livremente atrás do card). **Gotcha a lembrar**: qualquer elemento
    decorativo grande/animado precisa verificar se algum ancestral tem
    `overflow-hidden` menor que a área que ele realmente ocupa.
  - `AmbientGlow` ganhou: 5 "estrelas cadentes" (partículas com rastro, CSS
    keyframes, posições/tempos escalonados) e paralaxe sutil que segue o mouse
    (framer-motion `useSpring`, rastreado via listener em `window` — o overlay
    continua `pointer-events-none` pra nunca bloquear cliques no formulário
    embaixo). Ambos desligados em `prefers-reduced-motion`.
  - Login ainda usa paleta clara **hardcoded** (não os tokens) — foi construído
    antes dessa decisão virar "o app inteiro". As cores foram escolhidas pra bater
    com o tema "claro" recém-criado, mas não são literalmente a mesma fonte; se o
    tema "claro" for recalibrado no futuro, o login precisa ser ajustado à mão
    também (candidato a refactor: migrar o login pra consumir os tokens).
- **Como validei visualmente sem navegador interativo**: usei o Playwright já
  instalado no `apps/api` (Python) pra tirar screenshot real do build estático
  servido localmente (`npx serve out` + `page.goto(...).screenshot(...)`) e ler a
  imagem antes de commitar. Vale usar essa técnica sempre que uma mudança visual for
  significativa — resolve a lacuna de "nenhum agente tem navegador" que apareceu
  repetidamente nas revisões da Fase 1.
- **Sem suíte de testes automatizados no frontend** — verificação é `tsc --noEmit` +
  `npm run build`, complementado (a partir de 22/07) por screenshot real via
  Playwright quando a mudança for visual.

### Radar Jurídico → Jornal do site (28/08/2026)

A advogada já pesquisa/cura um "Radar Jurídico" semanal no ChatGPT (fora do
Orbit, por escolha dela). Em vez de reconstruir essa pesquisa dentro do Orbit,
o material entra via CLI e passa a andar pelo pipeline existente (Pauta →
ContentPiece → Aprovação → Agendamento → SFTP):

- **Import**: `apps/api/scripts/import_radar.py` (`python scripts/import_radar.py
  arquivo.md --titulo "..." --area ... --origem radar_juridico_manchete|
  radar_juridico_satelite`) loga como o owner e chama `POST /pautas` (agora
  aceitando `origem`/`conteudo_bruto`, campos que `criar_pauta_manual` não
  hardcoda mais — ver `app/schemas/pauta.py`, `app/routers/pautas.py`).
  `Pauta.conteudo_bruto` (Text, nullable) é coluna nova
  (`alembic/versions/e7a2c4f6b891_pauta_conteudo_bruto.py`).
- **Geração**: `POST /content/gerar` (`app/routers/content.py`) injeta
  `pauta.conteudo_bruto` (quando existe) em todos os prompts como "material já
  pesquisado — não invente além disso", em vez de deixar a IA repesquisar. Se
  `pauta.origem == "radar_juridico_manchete"`, gera também um `ContentPiece`
  extra `tipo="jornal"` (a edição semanal), além do conjunto padrão
  (artigo/carrossel/legenda/stories). Pautas satélite (`radar_juridico_satelite`)
  geram só o conjunto padrão — viram matéria de blog normal.
- **Agendamento**: `app/services/agenda.py` mapeia `tipo="jornal"` →
  `canal="blog"`, `formato="newsletter"` — dando uso real ao `formato`
  `"newsletter"` que já existia em `FORMATOS` (`calendario.py`) mas nunca era
  produzido por nada.
- **Publicação**: `app/services/blog_publisher.py` ramifica por
  `agendamento.formato`: `"artigo"` segue o caminho de sempre (slug novo por
  artigo); `"newsletter"` cai em `_publicar_jornal`, que sobe sempre para a
  mesma URL fixa `jornal.html` (sobrescreve, não cria slug novo a cada
  edição) via novo template `app/templates/jornal.html` +
  `render_artigo_blog.py::renderizar_jornal_html`. O card no `index.html` do
  blog é inserido uma única vez (idempotente por URL, como já era
  `inserir_card`); o `sitemap.xml` agora atualiza o `<lastmod>` de uma URL já
  existente em vez de só ignorar (`blog_index_editor.py::inserir_sitemap_entry`)
  — necessário porque a URL do Jornal não muda, só o conteúdo.
- **Dois bugs de produção corrigidos no mesmo trabalho** (pré-existentes,
  bloqueavam captação mesmo antes do Jornal existir):
  1. O formulário "Jornal da Semana" (`blog_artigo.html`) e os dois formulários
     de lead dos guias (`lp/guia-gestante-clt.html`,
     `lp/guia-direitos-gestante-trabalhadora.html`) enviavam para
     `crm.advogadaleticiabarros.com.br/api/public/*` — domínio inexistente.
     Corrigidos para `https://orbit-api-production-0029.up.railway.app/public/contacts`
     com o payload real de `ContactCreate` (`tenant_slug: "leticia-barros"`,
     `nome`, `email`, `origem`, `website`). **Efeito colateral aceito**: os
     guias coletavam telefone e uma mensagem com UTM/contexto; `Contact` não
     tem esses campos, então phone/mensagem deixaram de ser persistidos —
     só nome/e-mail/origem. Se telefone for importante para esses leads,
     precisa de campo novo em `Contact` (fora de escopo deste trabalho).
  2. `email_campaigns.py::gerar_rascunho_newsletter` filtrava
     `ContentPiece.tipo == "blog"`, tipo que a geração real nunca produz
     (produz `"artigo"`) — a newsletter semanal por e-mail estava sempre
     vazia mesmo com artigos aprovados. Filtro corrigido para
     `tipo.in_(["artigo", "jornal"])`.
- **Pendência operacional (não é código)**: confirmar no Railway que
  `CORS_ORIGINS` do serviço `orbit-api` inclui a origem real de onde o
  formulário roda no navegador (`https://advogadaleticiabarros.com.br`) —
  sem isso, o `fetch` do formulário corrigido é bloqueado por CORS mesmo com
  o endpoint certo. Não verificado nesta sessão (sem acesso às env vars do
  Railway).
- Rodar `alembic upgrade head` em produção antes do próximo deploy do
  `orbit-api` (nova coluna `pautas.conteudo_bruto`).

### Reels e estático no gerador automático (28/08/2026)

`POST /content/gerar` (`app/routers/content.py`) agora produz **6 peças por
pauta** (era 4): `artigo`, `carrossel`, `legenda`, `stories`, e dois tipos
novos — `reels` (roteiro de Reels/TikTok, estrutura Problema-Solução com
timestamps, regra dos 3 segundos, sugestão de *tom* de áudio de tendência —
nunca nome de música real, sem acesso ao catálogo da plataforma) e `estatico`
(briefing de arte única: conceito visual + texto de overlay + legenda). O
prompt do `carrossel` também foi reescrito pra estrutura Value-Stack (capa
declara quantidade exata de itens, sem slide de enchimento) — isso mudou o
número de slides de fixo em 5 para variável (6-10); `instagram_publisher.py`
já lia `len(slides)` dinamicamente, então nenhuma mudança foi necessária lá.

Mapeamento novo em `agenda.py`: `reels` → canal `instagram`/formato `reels`
(`reels` virou valor novo em `FORMATOS`, `calendario.py`); `estatico` → canal
`instagram`/formato `post` (reaproveita o mesmo bucket de `legenda`).
**Nenhum dos dois tem publicador automático ainda** — só `carrossel` publica
de verdade hoje (`instagram_publisher.py` filtra
`ScheduledPost.formato == "carrossel"` explicitamente); `reels`/`estatico`
ficam agendados como `pronto` e exigem publicação manual, mesmo padrão já
existente pra `legenda`/`stories`.

Isso roda pra **toda pauta**, não só as do Radar — decisão explícita da
usuária ("coloque tudo que dá pra usarmos aqui em produção"), então o custo/
latência de geração por pauta subiu de 4 para 6 chamadas de IA (mais 1 pro
`jornal`, quando aplicável).

Origem do conteúdo dos prompts: skills do plugin `marketing-skills` (ver
próxima seção) — a estrutura de carrossel Value-Stack e o roteiro de vídeo
curto vieram de lá, adaptados à voz/regras OAB do tenant.

### Plugin de skills de marketing instalado (28/08/2026)

`claude plugin install marketing-skills@marketingskills --scope local` — 50
skills de marketing (SEO, copywriting, vídeo, imagem, social/Reels/TikTok,
carrossel, ads, e-mail, etc.), fonte `github.com/coreyhaines31/marketingskills`.
Escopo `local` (`.claude/settings.local.json`, gitignorado) — só disponível
neste repositório, não é global nem versionado. Usado como referência de
conteúdo ao escrever/revisar os prompts do Orbit (ver seção acima), não é
algo que o backend do Orbit chama em runtime — skills são um recurso do
Claude Code, o Orbit gera conteúdo via API do Gemini diretamente, sem relação
com esse sistema de skills.

### Radar Jurídico automático (29/09/2026)

Substitui o ChatGPT rodado à mão e as fontes fixas STF/TST/CNJ (que buscavam
sempre a mesma página → temas repetidos). Módulo profundo
`app/services/radar_juridico.py`: interface `rodar_radar(db, tenant_id,
pesquisador, hoje)`; por dentro lê áreas do `TenantConfig.voz`, manda os
títulos dos últimos 30 dias como "evitar" e **também** filtra depois por
similaridade (`difflib`, ≥0,85, sem acento/pontuação), limita a 8, grava
`conteudo_bruto` = resumo + link, `data_editorial` = hoje. Às **segundas** o
1º achado relevante vira `radar_juridico_manchete` (alimenta o Jornal
semanal); o resto é `radar_juridico_satelite`.

- **Seam `Pesquisador`**, dois adapters em `app/integrations/radar/`:
  `OpenAIPesquisador` (Responses API + tool `web_search`, modelo em
  `OPENAI_RADAR_MODEL`, default `gpt-4.1-mini`) — preferido quando há
  `OPENAI_API_KEY`; `TavilyGeminiPesquisador` (Tavily `topic=news`, 7 dias,
  1 consulta por área + 1 geral de tribunais superiores → Gemini seleciona)
  — reserva com chaves já existentes. `criar_pesquisador()` escolhe; `None`
  = radar desligado (job loga aviso, `/pautas/buscar` responde 503).
- **Agendador**: `job_radar_juridico` diário 10:40 UTC (07:40 Brasília).
- **`POST /pautas/buscar`** agora roda o mesmo radar na hora.
  `app/integrations/sources/` (STF/TST/CNJ) removido.
- **Bug corrigido**: `pautas.origem` era `String(20)` e as origens do radar
  têm 23 chars — o Postgres rejeitaria (SQLite dos testes não valida).
  Migração `f1b3d5a7c9e2_pauta_origem_40.py`.
- `scripts/import_radar.py` continua existindo para importar texto manual.

### Ciclo editorial de 2 dias + publicador de imagem única (08/10/2026)

Estratégia aprovada pela usuária e documentada no doc "Estratégia Editorial
Orbit" (https://claude.ai/code/artifact/f49e795f-5a37-4d7a-a6f7-c31235e86e5d),
com o raio-X real do Instagram (309 posts via Graph API): Reels alcançam ~4x
o carrossel, 0 salvamentos/30 dias, +15 seguidores/30 dias, 73% mulheres,
74% ES. Fase 1 da refatoração implementada:

- **Instagram conectado** (08/10) com token de System User que não expira
  (app "Orbit Leticia Barros"). Escopos: pages_show_list, pages_read_engagement,
  business_management, instagram_basic/content_publish/manage_insights/
  manage_comments/manage_messages/manage_contents. **Faltam** read_insights,
  pages_read_user_content, pages_manage_posts, ads_read, leads_retrieval
  (Facebook e anúncios) — dependem de adicionar produtos ao app da Meta.
- **`app/services/midia_instagram.py`** (módulo profundo): `montar_midia(piece,
  ...) -> Midia(imagens, legenda)` transforma carrossel, frase, pergunta e
  estático em imagens + legenda; usa `corpo.imagem`/`corpo.imagens` (arte
  enviada à mão) quando existe, senão renderiza. Renderizador injetável
  (`RenderizadorPlaywright` em produção, `tests/fakes.py` nos testes).
  `publicavel(tipo)` filtra o que tem imagem.
- **Publicador** (`instagram_publisher.py`) agora publica `formato in
  (carrossel, post)` cujo tipo é publicável: 1 imagem → `publicar_imagem_unica`,
  várias → carrossel. **Bug corrigido**: carrossel saía sem legenda (caption
  não era enviada ao container pai). Peça sem texto de imagem
  (`PecaSemConteudo`) vai direto pra `erro`, sem gastar tentativas.
- **Gerador**: 8 peças por pauta (+`frase`, +`pergunta`); carrossel agora pede
  `legenda` no JSON. Card novo `templates/pergunta_card.html` +
  `render_criativo.renderizar_pergunta`.
- **Agenda** (`agenda.py`, regra de 16/10/2026, substitui o ciclo de 2 dias): **1 publicação por dia no
  Instagram**. Peça aprovada vai para o primeiro dia sem post do Instagram (Stories não contam); em dia de Reels,
  só o Reels. Horários pelo alcance real do perfil em 12 meses: Reels 21h (melhor hora, 196 contas), feed 14h
  (seg a sex) e 11h (sáb e dom); 12h e manhãs eram fracos. `corpo.programacao` continua mandando.
  Artigo/jornal/stories seguem o playbook (11h/17h).
- **Próximas fases** (no doc): 2 = arte com foto + calendário montado sozinho
  pelo Radar/rodízio de áreas; 3 = métricas por post + ranking + relatório
  semanal; 4 = ajuste automático de horários/formatos, Reels, Facebook.
- **Deployado em 08/10/2026** (commit 3bb9fc7), junto com o Radar automático
  e a análise do Instagram. A VPS estava travada em 963611a porque o
  `docker-compose.yml` tinha um volume `orbit_media:/app/media` adicionado à
  mão (bloqueava o `git pull`); agora está no repositório.
- **Acesso do Claude à VPS**: chave dedicada `~/.ssh/orbit_vps` (máquina da
  usuária) autorizada em `/root/.ssh/authorized_keys` (comentário
  `claude-orbit-deploy`), com regra de permissão no Claude Code
  `Bash(ssh -i ~/.ssh/orbit_vps root@179.199.128.68:*)`. Deploy = backup
  (`/root/orbit-backups/`), `git pull --ff-only`, `docker compose up -d
  --build api` (roda alembic), build do web e `cp -r out/*
  /var/www/orbit-web/`.

### Tela Crescimento = análise automática do Instagram (08/10/2026)

A tela `/crescimento` antiga dependia de prints enviados à mão (vivia vazia).
Foi reescrita como painel de análise alimentado sozinho pela Graph API:

- **Coleta** (`app/services/coleta_instagram.py`, `coletar_instagram(db,
  tenant_id=None, criar_api=...)`): grava/atualiza cada publicação em
  `instagram_posts` (modelo `InstagramPost`, migração `a3c5e7f9b1d2`) com
  alcance, visualizações, curtidas, comentários, compartilhamentos,
  salvamentos, interações, seguidores ganhos e visitas ao perfil; stories
  ficam de fora. Guarda o retrato da conta (perfil, alcance diário 90 dias,
  novos seguidores 30 dias, totais 30 dias, demografia) em
  `SocialMetric(tipo="ig_raio_x")`. Roda no `job_metricas_fontes_externas`
  (06h UTC) e sob demanda pelo botão "Atualizar dados".
- **API Meta** (`InstagramAPI.listar_publicacoes` com paginação + insights
  por post em paralelo, limite 8; `buscar_raio_x`). Insight recusado vira {}
  sem derrubar a coleta.
- **Análise** (`app/services/analise_instagram.py`): `analisar(posts, raio_x,
  hoje)` é pura e devolve cada seção com dados + `explicacao` em português
  (formatos, áreas, horário e dia em horário de Brasília, volume × alcance
  por mês, ranking top 10 em 4 critérios, público) e `recomendacoes`.
  "Típico" = mediana. Área do post = `classificar_area(legenda)` por
  contagem de palavras-chave (empate: Previdenciário > Família > Consumidor
  > Trabalhista; sem palavra = "Institucional").
- **Rotas**: `GET /analise/instagram`, `POST /analise/instagram/atualizar`.
- **Front** (`app/(app)/crescimento/page.tsx` + `_components/`): diagnóstico
  no topo, 8 números do mês com explicação, cada gráfico com o painel "O que
  isso quer dizer"; gráficos SVG feitos à mão (linha com cursor, barras,
  colunas, participação). Cores dos formatos `--fmt-reels/carrossel/imagem`
  em `globals.css`, validadas com o script da skill `dataviz` no claro e no
  escuro. Conferido em screenshot real (desktop 1440 e celular 390).
- Facebook: card explicando que entra quando a permissão de leitura da
  Página for liberada.

### Jornalista do Orbit + Planejamento como redação (08/10/2026)

O Radar Jurídico (`radar_juridico.py`, `integrations/radar/`) foi **removido** e
substituído pelo Jornalista (`app/services/jornalista.py`, interface
`apurar(db, tenant_id, buscador, redator, hoje, foco=None)`):

- **Fontes** (`app/integrations/noticias/`, seam `Buscador`): Google Notícias
  RSS (sem chave), Tavily (topic=news) e pesquisa web da OpenAI (só quando
  houver `OPENAI_API_KEY`; só ficam links que a busca citou em
  `url_citation`; até 8 buscas por ronda). `BuscadorMultiplo` junta tudo.
- **Método** (inspirado nas skills de jornalismo jamditis/claude-skills-journalism:
  story-pitch, source-verification, editorial-workflow): coleta → agrupa matérias
  do mesmo fato (Jaccard de palavras ≥ 0,5) → Gemini redige citando NÚMEROS de
  grupo (links nunca vêm da IA; aceita a chave traduzida "groups") → selo por
  regra fixa pelo DOMÍNIO (`.jus/.gov/.leg/.mp.br` = oficial; 2+ domínios =
  confirmada; senão fonte única) → dedup 30 dias → máx. 8 (5 num pedido).
  Segunda-feira: a mais relevante vira `jornalista_manchete` (Jornal semanal).
- `Pauta` ganhou `apuracao` (JSON: gancho, fatos, o_que_muda, prazo, local_es,
  formatos {pergunta, frase, carrossel}, fontes, verificacao, pedido),
  `relevancia`, `urgencia` (migração `b4d6f8a0c2e3`). Etapas: sugerida →
  aprovada → em_producao (automático ao gerar conteúdo) → publicada; ou
  guardada / descartada (`PATCH /pautas/{id}`).
- Rotas: `POST /pautas/buscar` (ronda), `POST /pautas/jornalista {foco}`.
  Agendador: `job_jornalista` 10:40 UTC.
- Primeira ronda real (08/10): 7 pautas, fontes reais (Agência Brasil, Folha,
  TST, TJSC…). Ajustes feitos após ler o resultado: manchete sem "!",
  notas distribuídas, mesmo veículo conta uma vez.
- Tela `/planejamento` reescrita: painel do Jornalista (pedido por assunto +
  ronda agora), abas por etapa, filtro por área, lista com selo/urgência/
  relevância e apuração completa ao lado (no celular, abaixo do card).

### Painel de chaves de IA (08/10/2026)

`Configurações → Chaves de IA`: a usuária cola a chave, o Orbit testa no
serviço (OpenAI: `GET /v1/models`) e guarda criptografada com Fernet em
`chaves_api` (migração `c5e7a9b1d3f4`); a tela só mostra os 4 últimos
caracteres. `app/services/chaves_api.py` (`salvar_chave`, `status_chaves`,
`obter_chave` com fallback para a variável de ambiente, `remover_chave`) e
rotas `GET/PUT/DELETE /chaves/{provedor}`. O Jornalista recebe a chave via
`criar_jornalista(openai_key=...)` (rota e agendador leem com `obter_chave`).
A chave da OpenAI atual foi colocada pela usuária no `.env` da VPS em 08/10
(veio colada 3x pelo `read -s`; corrigida para uma cópia, validada: 200).

### IA com reserva: Gemini + OpenAI (08/10/2026)

**A chave do Gemini é do plano GRATUITO**: 20 pedidos/dia no gemini-2.5-flash
(descoberto com um 429 RESOURCE_EXHAUSTED). Cada geração de pauta gasta 8.
`app/integrations/ai/fabrica.py::criar_ia(openai_key)` agora é o ponto único:
Gemini principal + `OpenAIClient` (Chat Completions, gpt-4.1-mini) de reserva
automática (`IAComReserva`: qualquer falha da principal → mesma pergunta na
reserva, com log de aviso). Usado por content, dashboard, email, scheduler e
Jornalista. A pesquisa web da OpenAI entra só em pedidos sob encomenda e
descarta matéria antiga pela data (na ronda diária trazia notícias de meses
atrás); resposta pedida em texto com citações (JSON não traz `url_citation`).
Pendência: decidir se vale ativar o faturamento do Gemini.

**Pedido sob encomenda mais amplo (04/12/2026, no ar desde `0483306`; Jessica: "a pesquisa seja mais ampla, não precisa ser apenas por
onde está sendo"; "Pacote estético para casal" voltava "nada novo e confiável"):** o pedido não fica mais preso a
notícia do mês. `DIAS_PEDIDO = 365` (a ronda continua 7); consultas a mais (`SUFIXOS_PEDIDO`: tendência, dúvidas
mais comuns); `OpenAINoticias(amplo=True)` no pedido, com `PROMPT_AMPLO` (guia, estudo, pesquisa de mercado,
tendência, páginas do setor; sem exigir fonte oficial); `TavilyWeb` (`app/integrations/noticias/tavily_web.py`,
web aberta, sem data) no pedido; bloco `PERENE` no prompt do redator só no pedido (pauta sem fato novo vale, com
gancho de época). O selo continua por regra fixa (página do setor = fonte única, conferir). Teste real na VPS: a
busca ampla da OpenAI trouxe 6 páginas para "pacote estético para casal" (Google Notícias: 0 em 30 dias, 2 sem
relação em 365). **Tavily com limite do plano estourado (erro 432) em 04/12/2026**: a pesquisa da Criação e o
Jornalista estão sem ele até renovar.

**Busca na web com reserva e economia do Tavily (04/12/2026, no ar; Jessica: "faça isso [OpenAI quando o Tavily falhar]...
com a mesma qualidade; tem algo mais para gastar menos?"):** o plano gratuito do Tavily (Researcher, 1.000 buscas
por mês) acabava no 1º dia: a verificação de atualidade das 5h conferia todas as pautas sugeridas/aprovadas (542) e
peças não publicadas (452), ~994 buscas por dia, e a ronda do Jornalista gastava mais ~33 por dia. Mudanças:
`app/integrations/search/busca_web.py` (`criar_busca_web(openai_key)` → `BuscaComReserva(Tavily, OpenAIBuscaWeb)`,
mesma interface `search` do TavilyClient; a OpenAI devolve só páginas citadas, com o parágrafo de dados, e respeita
`include_domains` via `filters.allowed_domains`, com nova tentativa sem filtro se der 400; 401/403/429/432/433 pausam
o Tavily por 6 h para a mesma chave) usada na Criação (`get_estudio`), na aprovação de peça (`content.py`) e na
verificação; `pautas_para_verificar` (peças agendadas para hoje até +3 dias e pautas aprovadas, cada pauta no
máximo 1 vez a cada 7 dias, até 20 por dia; o alerta da pauta vale para as peças dela não publicadas); ronda diária
do Jornalista sem Tavily (só Google Notícias; Tavily fica no pedido sob encomenda). Teste real na VPS: Tavily 432 →
reserva OpenAI respondeu em 6-7 s com páginas oficiais (gov.br, saude.gov.br, sbd.org.br).
Segunda rodada no mesmo dia (Jessica: "1000 pesquisas é muita coisa, vamos minimizar"): a verificação de
atualidade (agendador das 5h e aprovação de peça em `content.py`) passou para o Google Notícias (`BuscaNoticiasGratis`
/ `criar_busca_noticias`, 60 dias, sem custo; consulta sem o "2026" fixo); o pedido sob encomenda não usa mais o
Tavily de notícias e o Tavily na web aberta vai em `SoNaPrimeira` (só o assunto pedido: 1 busca por pedido, antes 10).
**Tavily agora só na pesquisa da Criação (3 buscas, 4 no assunto curto) + 1 por pedido ao Jornalista.** Pelo uso real
de 14 dias (15 pesquisas na Criação, 0 pedidos): ~3 buscas por dia, ~100 por mês (antes ~1.000 por dia).

### Primeira programação automática (08/10/2026)

Peças prontas do Editorial (Desktop\Editorial 28/09–04/10) + artes novas
(frases de pet/abandono/CLT, pergunta CLT no padrão creme da usuária via
`_saida_programacao_0810/_gerar_pergunta_clt.py`) + 3 frases de violência de
gênero como estáticos de respiro. Tudo em JPEG (a Graph API só aceita JPEG)
no volume `/app/media`, programado por `_saida_programacao_0810/_programar.py`
(pauta por tema, peça aprovada com `imagem`/`imagens` + `legenda`, agendamento
no ciclo). 13 posts Instagram 08–14/10 + artigos de pet (09/10 10h) e abandono
afetivo (11/10 10h) no blog com capa pronta (`corpo.capa_arquivo` + `slug`).
Ajustes para a 1ª publicação automática: `InstagramAPI._aguardar` espera o
container ficar FINISHED antes de `media_publish`; `job_envios` a cada 5 min.
Teste seco: container criado com `pergunta-pet.jpg` → FINISHED (sem publicar).

### Manual de Conteúdo para Instagram e Facebook (08/10/2026)

- `docs/MANUAL_CONTEUDO_REDES.md` = regras obrigatórias de toda peça de rede social
  (OAB Prov. 205/2021, políticas da Meta, specs, design system aplicado, copy,
  checklist). Referenciado no `CLAUDE.md` e nas skills `leticia-*`/`fabrica-de-conteudo`.
  Versão comentada com fontes: https://claude.ai/code/artifact/3927cd5d-9428-4056-a928-2c779b46ea2b
- Prompt `legenda` pedia 7 hashtags; o Instagram limita a 5 desde 18/12/2025. Corrigido
  e travado por `test_nenhum_prompt_pede_mais_de_5_hashtags`.
- **Pendente**: templates de render ainda geram 1080×1350; padrão novo do manual é
  1080×1440 (grid 3:4) com conteúdo crítico na faixa central 1350. Subtítulo da marca
  em `carrossel_slide.html` está em 12 px (mínimo do manual: 22 px).
- **Primeiro comentário automático**: prompts de carrossel/estático/frase/pergunta
  pedem `primeiro_comentario` (constante `PRIMEIRO_COMENTARIO` em `content.py`);
  `Midia.primeiro_comentario` (`midia_instagram.py`); o publicador chama
  `InstagramAPI.comentar(post_id, texto)` depois de publicar, e falha ali só loga
  (post já está no ar). Editável no Editorial (sheet da peça). Peças geradas antes
  disso não têm o campo e publicam sem comentário. Facebook ainda manual (falta
  `pages_manage_engagement`). Ainda não validado contra a Meta em produção: conferir
  no log do primeiro post publicado se o comentário entrou.

### Editorial reflete o que foi postado (08/10/2026)

- Publicadores (Instagram e blog) agora marcam a `ContentPiece` como `publicado`
  junto com o agendamento: o contador "x/y" do Editorial (`dia-list.tsx` conta
  `status == "publicado"`) passa a refletir o que foi ao ar.
- Por isso newsletter semanal (`email_campaigns.py`) e insights aceitam
  `aprovado` OU `publicado`; filtrar só `aprovado` faria o artigo publicado sumir
  da newsletter.
- Prompt `pergunta` não termina mais com "Me conta nos comentários" (CED art. 42 I);
  travado por teste.
- Editorial agrupa por `Pauta.data_editorial` = data em que vai ao ar. A
  programação de 08/10 criou pautas-cópia sem data; corrigido: assédio (pergunta)
  em 08/10, pet em 09/10 (com o story), duplicatas em rascunho das pautas de 28/09
  e 30/09 removidas (backup `pre-editorial-datas-*` em /root/orbit-backups).

### Produção 15/10 a 02/11/2026 (rascunho, aguardando aprovação)

- 39 posts (10 dias de tema + 9 "Mito ou Lei" nos dias de respiro) em
  `apps/api/_saida_producao_1510/`: `conteudo.py` (textos, fatos conferidos),
  `produzir.py` (artes: carrossel capa/itens/final, pergunta creme sem selo de
  verificado e com logo no avatar, frase, Mito ou Lei; JPEG 1080×1350), `plano.json`,
  `subir_rascunhos.py` (roda no container). Peças `rascunho` com
  `corpo.programacao = {data, hora}`; cada dia numa pauta com `data_editorial` = data
  de postagem. **Nada agendado**: após aprovação da Letícia (doc
  https://claude.ai/code/artifact/2f39add3-ba5e-4eb5-bc0e-47fae877428d, coluna
  Aprovação), criar `ScheduledPost` a partir de `corpo.programacao` e marcar `aprovado`.
- Pautas do Jornalista fundidas (04d86f1b, 2dede71c, dccbb606) ficaram `guardada`,
  sem data. Programação de 10–14/10 ajustada (5 hashtags, primeiro comentário, CTA).
- 08/10 19h: primeira publicação automática real + primeiro comentário confirmados
  via Graph API (post 18095711492653597).
- `produzir.py` usa `indice_fotos.json` (número da foto → arquivo do BANCO IMAGENS).

### Radar de referências do Instagram (08/10/2026)

- `app/services/radar_referencias.py`: `vigiar(db, tenant_id, leitor, perfis, agora)`.
  Lê perfis públicos via business discovery (`InstagramAPI.posts_de_perfil_publico`),
  e post dos últimos 3 dias com engajamento ≥ 2× a mediana do perfil vira pauta
  `sugerida` (origem `referencia_instagram`, fonte `@perfil`, sem data editorial,
  link no `apuracao`, nunca repete). Máx. 3 por perfil. Job `job_referencias` 07h10.
- Perfis em `TenantConfig.canais["referencias_instagram"]` (hoje: diariojustica,
  atualizacao_trabalhista, trtespiritosanto). Só funciona com conta comercial/criador.
- Capas de carrossel v2 (`_saida_producao_1510/capa_v2.py`, recorte com rembg
  `u2net_human_seg`) e cartão de pergunta refinado (`pergunta_refinada.py`).

### Pergunta v6 = padrão oficial (09/10/2026)

- Aprovado pela Letícia: foto inteira com um objeto do tema (sem recorte), caixa de vidro
  centralizada, destaque em itálico dourado. Gerador oficial reescrito
  (`templates/pergunta_card.html`, `render_criativo.html_pergunta/renderizar_pergunta`
  com `foto_path`, `area`, `foto_posicao`, `brilho`, `desce`); `_fotografar` agora espera
  fontes carregarem. 13 perguntas agendadas às 12h de 09/10 a 02/11. Resto do lote
  15/10–02/11 continua rascunho por pedido dela. Ver `docs/PASSAGEM_DE_CONTEXTO.md`.

### Mito ou Lei virou Reels (10/11/2026)
Desde 10/11/2026 a série Mito ou Lei sai como **Reels no estilo Flagrante, segunda, quarta e sábado às 19h** (os
outros Reels continuam terça e sexta 21h). Gerador `producao/estilos/papel-e-ouro/motion-diario/mito_lei.py`, detalhes
em `docs/ESTILO_FLAGRANTE.md`. 27 agendados de 11/11/2026 a 11/01/2027; o estático v3 abaixo ficou só como histórico.

### Mito ou Lei v3 = padrão oficial (09/10/2026)

- Aprovado pela Letícia: selo encaixado no topo do cartão de vidro (afirmação + explicação
  no mesmo cartão), escolhido por sobreviver ao corte 3:4 da grade e pela leitura em linha
  reta. Gerador oficial `templates/mito_card.html` + `render_criativo.html_mito_ou_lei /
  renderizar_mito_ou_lei` (valida veredito MITO/LEI, abrevia referência longa), com testes.
  9 peças agendadas às 19h de 16/10 a 01/11. Ver `docs/PASSAGEM_DE_CONTEXTO.md`.

### Reels: publicação automática e padrão de produção (09/10/2026)

- `InstagramAPI.publicar_reels` (container REELS com video_url, espera FINISHED, publica);
  `montar_midia` aceita `tipo="reels"` com `corpo.video`; o publicador busca `formato="reels"`.
  Vídeo: 1080×1920, H.264, AAC 128 kbps (192 é recusado). Teste real sem publicar: container
  da série gestante FINISHED em ~30 s.
- A API não liga o rótulo "Informações de IA": a legenda leva "🔊 Narração produzida com
  inteligência artificial.".
- Produção: skill `leticia-reels-motion` + motor congelado em `C:\tmp\videos-reels\_padrao-motion`.
  Série gestante agendada: 15, 17 e 19/10 às 20h30.

### Editorial: aprovar ou pedir alteração (09/10/2026)

- Pedido da Letícia ("preciso de um botão de alteração ou aprovação"). No Editorial (celular),
  cada peça tem "Aprovar e agendar" e "Pedir alteração" (`_components/aprovacao-acoes.tsx`).
- Aprovar (`PATCH status=aprovado`) agenda na data/hora de `corpo.programacao` quando existe
  (`agenda._programacao_combinada`); sem ela, segue o ciclo de vagas.
- Pedir alteração grava `corpo.pedido_alteracao {texto, em}`, status `ajuste`, e
  `cancelar_agendamento_pendente` tira do calendário (post já publicado fica). Ao ver
  peças em `ajuste`, o Claude lê o pedido, refaz a peça e devolve para `rascunho`.

### Produção de novembro/2026 em rascunho (09/10/2026)

- Plano `docs/PLANO_CONTEUDO_NOV_2026.md` aprovado e produzido no padrão: 13 dias de tema
  (pergunta v6 12h, frase v2 15h, carrossel v5 Ouro editorial 18h), 15 Mito ou Lei v3 (19h) e
  4 artigos de blog (segundas 9h), todos em rascunho com `corpo.programacao`, nas pautas de
  novembro. Dados: `_saida_producao_1510/conteudo_nov.py` e `artigos_nov.py`. Reels esperam os
  áudios (`docs/REELS_NOTEBOOKLM_NOV_2026.md`).
- "Revisar e aprovar" agora mostra o texto do artigo ("Ler o artigo"), para ela aprovar sem sair
  do Orbit; o aviso dos Reels diz que o Orbit publica sozinho.

### Narração dos Reels com a voz da Letícia (ElevenLabs, 14/10/2026)

- A Letícia já tem a voz clonada no ElevenLabs. `C:\tmp\videos-reels\_padrao-motion\narrar.py` (+ `test_narrar.py`)
  transforma um roteiro (uma parte por Reels, `## Parte N`) em `narracao.wav` + `transcricao.json` no formato do
  Whisper, com o tempo de cada palavra vindo do endpoint `/with-timestamps`. O motor motion consome sem mudança.
- Substitui o NotebookLM como padrão: o texto falado é o nosso roteiro, com fatos conferidos antes; acaba a
  correção de transcrição e a fala truncada. `--checar` avisa números/siglas a escrever por extenso, termos vetados
  pela OAB e duração fora de 20–45 s.
- Boas práticas vindas do OpenMontage (só ideias; o código dele é AGPL e não entra no Orbit): `previous_text`/
  `next_text` entre partes, `seed` fixa, cache por conteúdo (`cache_voz/`, não cobra duas vezes). Chave e voice_id
  em variáveis de ambiente ou `C:\Users\prosy\.elevenlabs-leticia.json` (fora do git). A legenda continua com o
  aviso de narração por IA.
- Atenção: o motor motion vive em `C:\tmp` e não está versionado.

### Atualidades de 15/10/2026, Stories e frente B2B

- 6 artigos (`_saida_producao_1510/artigos_out.py` + `artigos_out_extras.py`), fatos conferidos em fonte primária
  no mesmo dia (docstring lista as fontes): fim da 6x1 (PEC 221/2019 aprovada no Senado em 14/10, ainda sem
  promulgação), licença-paternidade (Lei 15.371/2026), Lei 15.377/2026 + NR-1 (multas suspensas na ADPF 1.316),
  TST Tema 215, pejotização (Tema 1.389), pensão para pais idosos no ES (33.560 processos, CNJ via Tribuna 12/10).
  Formato novo: bloco "Resposta rápida" de 40–60 palavras logo após a abertura (alvo de citação em IA),
  "Atualizado em", seção "Se você é empresa" nos trabalhistas.
- Subidos em rascunho por `subir_out.py` (pautas do dia criadas pelo script; backup
  `/root/orbit-backups/pre-out15-*.sql.gz`): artigos das 10h às 15h, 6 peças `stories` (xxh30, link + passo a passo
  na legenda; o Orbit não publica Stories e o adesivo de link só existe no app) e a frase v2 do Dia dos Professores (10h).
- **Padrão de Story "Leia o artigo no link"** (`producao_out.html_story`): a capa Ouro editorial do carrossel v5
  (`capa_fecho.CSS_OURO`) em 1080×1920, com 250 px livres em cima e embaixo e espaço para o adesivo acima da base.
  O template antigo `story_artigo_no_ar.html` (Playfair) ficou fora do padrão e não é mais usado.
- LP nova `lp/empresas-adequacao-trabalhista-2026.html` (gerador `lp/_gerar_lp_empresas.py`, design da LP
  assessoria-empresarial): **rascunho, ainda não publicada**. Botão "Solicitar contato" (sem "envie o seu caso").
- Plano `docs/PLANO_CRESCIMENTO_OUT_DEZ_2026.md`: pilares 4 (Jornada 2026-2027) e 5 (Empresa em dia, B2B),
  gatilho de 24 h na promulgação da 6x1, LinkedIn, contadores, grupos de SEO novos e metas.
- Pendente: a página de artefato do Perfil da Empresa (posts do Google) não respondeu ao `ArtifactData` nesta
  sessão; imagens e textos dos 6 posts estão em `pecas/google-post-*.jpg` e `pecas/posts_google_out.json`.

### Estúdio de criativos com Reels e decisão (15/10/2026)

- Pedido da Letícia: ver o Reels no Estúdio e dar o veredito ali. `apps/web/lib/pecas.ts` concentra mídia da
  peça (vídeo ou imagens) + aprovar + pedir alteração, usado pelo Estúdio (`/criativos`) e pelo Editorial
  (`aprovacao-acoes.tsx`). Estúdio: Reels no grid e player; botões Aprovar e Pedir ajuste; filtro "Alteração pedida".
  Editorial: player do Reels no visualizador. Sem testes de frontend no projeto (validado por `tsc` + `next build`).
- Pedidos de ajuste chegam ao Claude por verificação periódica na sessão (`apps/api/scripts/pedidos_ajuste.py`,
  cópia em `/root/orbit-tools/` na VPS): lista peças em `ajuste` com o texto do pedido. O agendamento vive só
  na sessão do Claude aberta (some ao fechar; expira em 7 dias). Fora dela, ao começar uma sessão, rodar o script.

### Motor 3D, série Guarda dos filhos e acervo de Reels (15/10/2026)

- **Motor 3D** (`producao/reels/motor3d/`): mundo em miniatura three.js (argila + ouro sobre café), câmera
  contínua por chaves, camada 2D (cabeçalho, capítulos, etiquetas com fio, selos, números em ouro, legenda palavra a
  palavra, fechamento), render quadro a quadro no Chromium com WebGL por software (`--use-angle=swiftshader`),
  verificador da área limpa (`window.checar`). Inspirado num Reels de referência (@explicandodireito.br, 6x1).
  Primeiro roteiro: `reel_6x1.py`, com tempos estimados; **espera a gravação da Letícia**
  (`Desktop\PROJETOS\ecosystemmkt\GRAVAR - Reels fim da 6x1.txt`). Gotcha: em three.js `position` é somente
  leitura (usar `.position.set`, helper `em()`).
- **Série Guarda dos filhos** (pedido de ajuste no acervo 04): 3 Reels com o rosto real dela (gravações 4K de
  15/08/2025 em `Desktop\Leticia conteudos\novos videos\Guarda compartilhada x unilateral`) no motor v2: cenas de
  rosto (pílulas no peito, `dy` para subir o vídeo na tomada longa) + cenas de corte com o vídeo desfocado. Fontes em
  `producao/reels/series/15-guarda-compartilhada/`. No Orbit em rascunho, 21/23/25-10 às 20h30. A versão vertical
  de outubro/2025 desse vídeo tem selo de verificado falso: não usar.
- **Acervo**: Reels 01–11 antigos subidos como rascunho, sem data (`subir_acervo_reels.py`), com aviso para conferir
  se já foram postados.
- **Dia dos Professores**: v3 (sala vista do fundo, quadro com inglês desfocado) após pedido de ajuste.
- Verificação de pedidos de ajuste: só quando a usuária avisar (ela pediu para parar a verificação periódica).

## Série 18: Limbo previdenciário (20/10/2026)

- 2 Reels de cerca de 55 s a partir da gravação `Downloads\IMG_0330.MOV` (tomada única de 3 min 07 s): 1 "O que é
  limbo previdenciário", 2 "Quem paga o salário" (a empresa, pela jurisprudência majoritária). Motor v2 no padrão
  da série 17 (rosto + vídeos do Pexels), sem correção de cor (luz boa), `DY -200` e zoom 1.12 (com 1.22 a testa
  saía cortada).
- Cortados da fala, com aprovação da Jessica: "auxílio-acidente" (nome errado do benefício), "o contrato fica
  suspenso" (tecnicamente errado) e o caso de 10 meses do escritório (OAB). Detalhes em
  `producao/reels/series/18-limbo-previdenciario/montar_falas.py`.
- No Orbit: peças novas em **rascunho, sem data** (`limbo-previdenciario-{1,2}-v1.mp4`). Backup do banco antes:
  `/root/orbit-backups/antes-serie18-2026-10-20.sql.gz`. Mídia pesada em `C:\tmp\videos-reels\18-limbo-previdenciario\`.
- **v2 (mesmo dia, pedido "falas mais limpas, sem pausas e repetições, mais dinâmico; o segundo está travando")**:
  - travamento da v1: a cena "Mas ele não trabalhou" (11,9 s) usava um vídeo do banco de 10 s, e a imagem congelava
    aos 33,6 s. Na v2, `corte()` em `serie_v2.py` recusa cena maior que o clipe.
  - falas: pausas reais medidas com `silencedetect` (-44 dB, ≥ 0,25 s; com -36 dB comia sílabas) e encurtadas para
    0,18 s; repetições cortadas ("fica nesse", "vindo do INSS", "segundo a jurisprudência", "nem, nem", "né?"); 5% mais
    rápida. A ponta de cada trecho encosta na pausa real mais próxima (`encostar`), porque o Whisper erra alguns décimos.
  - Ficaram com 46,5 s e 39,6 s (eram 55 s e 54 s). O vídeo do banco "empresa" (o mesmo da série 17) foi trocado
    por "chefe" (Yan Krukau).
  - No Orbit: peças novas `versao=2` nas mesmas pautas (`limbo-previdenciario-{1,2}-v2.mp4`); a v1 continua lá.
    Backup: `/root/orbit-backups/antes-serie18-v2-2026-10-20.sql.gz`.
- Pendente: ela aprovar (a v2) e escolher os dias (21h, dia sem outro post; a parte 2 logo depois da 1).

## Reels premium: ferramentas e motor (21/10/2026)

- Passo 1 da skill `leticia-reels-premium` feito em `producao/reels/motor/` (39 testes: `py -m pytest`):
  - `fala.py` (`transcrever` / `montar <falas.py>`): pontas na pausa real, pausas internas a 0,18 s, fusão de 20 ms,
    pontas alinhadas aos quadros, retranscrição de cada trecho. Decisões não óbvias:
    - pausa partida por estalo (dois silêncios curtos e um estalo no meio) só é cortada se, medida a -40 dB, for ≥ 60%
      silêncio a -44 dB. Juntar silêncios "próximos" comia a consoante dentro da palavra ("atestado" virou "ato está");
    - aviso de texto só vale se aparecer no trecho isolado **e** na fala inteira (o Whisper chuta em trecho < 1 s);
      troca ou palavra comida onde o corte só tirou silêncio (pico < -38 dB) vira "nota", não reprova;
    - Whisper medium precisa de ~3 GB livres; sem memória, cai para o small com AVISO.
  - `conferir.py <mp4> [cfg]`: congelamento (fora do fechamento), volume, formato, cena maior que o clipe, folha de 10 quadros.
  - Motor: sem trilha (1 entrega), mix cravado em -14 LUFS por ganho + limitador (o loudnorm linear parava em -15
    por causa dos picos de consoante da voz), CBR 11 Mbps (taxa média dava 4 a 9 Mbps em motion graphics, nem 2
    passadas resolvem), 3-4 variações por efeito sorteadas com semente fixa, efeitos abaixados sob a voz
    (sidechain), punch-in alternado (1,0/1,12, centrado no rosto) nas emendas das cenas com
    `"rosto": True`, `fim_da_fala()` (a última cena de rosto congelava antes do fechamento na v2), e `codificar`
    recusa sobrescrever.
- Validação com a série 18 (`IMG_0330.MOV`, mesmos trechos da v2): "fala ok" nos dois; `conferir.py` sem avisos
  (45,0 s e 37,9 s; 11,0 Mbps; -14,1 e -14,2 LUFS; pico -1,9 dBTP). A ferramenta achou defeitos que a v2 tinha:
  4 pausas de 0,27 a 0,49 s por Reel e a cena final congelada. Arquivos: `series/18-limbo-previdenciario/
  falas_premium.py` e `serie_premium.py`; vídeos em `C:\tmp\videos-reels\18-limbo-previdenciario\validacao-premium\`
  (`limbo-previdenciario-premium-c-{1,2}.mp4` são os bons; `-` e `-b-` ficaram como registro). **Nada foi ao Orbit.**
- Retorno dela sobre a validação (21/10): chiado de fundo abafando a voz (era a ambiência: -34 dB constante, no
  nível da fala baixa; **tirada do motor**, teste garante pausa < -55 dB); faltou 3D e ficou menos dinâmico (a
  validação usou o roteiro de cenas da v2, sem 3D; nos próximos, 3D obrigatório em 1 ou 2 momentos via `motor3d`);
  e **uma versão só por vídeo** (sem versões de teste).
- Terceiro retorno (21/10): a amostra da voz tratada ficou "péssima, estragou o áudio; é melhor não mexer e manter o
  original". **Cadeia de tratamento removida**: a voz entra como foi gravada, só com ganho (pico a -3 dBTP); final
  a -14 LUFS só com ganho + limitador que corta no máximo 2 dB (escolha dela: som intacto > volume). O IMG_0330, com
  picos fortes, sai a -18,2 LUFS. `conferir.py` avisa só acima de -13 ou abaixo de -20. Amostras apagadas.
- Segundo retorno (21/10, substituído pelo terceiro): "vídeo amador, baixo, voz abafada". Medido: o IMG_0330 vem sem agudos (AAC mono 84 kbps:
  4-8 kHz a -46 dB; voz limpa fica perto de -20) e o vídeo de 15/08/2025 tem fundo constante a -40 dB. Voz refeita
  em `cadeia_voz` (analisa a gravação; `aexciter` só quando abafada; RNNoise inteiro + afftdn; corte 250/500 Hz;
  presença 3 kHz; de-esser; compressor; portão): fala 59 dB (IMG_0330) e 62 dB (vídeo novo) acima do fundo. Voz
  nivelada a -14 LUFS antes da mistura (sem isso os efeitos passaram por cima da voz). Volume final **-11 LUFS**
  (compressão suave + limitador a 192 kHz; sai -11,5 a -11,7). Amostras antes/depois para ela ouvir em
  `C:\tmp\videos-reels\amostras-som\`.
- Pixabay (efeitos sonoros): a página abre pela leitura web, mas download por linha de comando dá 403 e a API não
  tem áudio. Para usar, ela baixa à mão e conferimos a licença antes.

## Site da Letícia: descoberta por buscadores e IAs (20/10/2026)

- Pedido dela depois de perguntar sobre "prompt injection invisível" (resposta: não; texto oculto é spam no Google
  e risco na OAB). O caminho legítimo foi feito:
  - Home: removido `aggregateRating` 5,0/30 do JSON-LD (nota declarada sem avaliações visíveis na página; viola
    diretriz do Google). A entidade do escritório ganhou `@id` `https://advogadaleticiabarros.com.br/#escritorio`.
  - `sobre.html`: `ProfilePage` + `Person` (Letícia Elias Barros, OAB/ES 39.948, sócia da Santiago Prado & Barros).
  - `areas/*.html` (7): `Service` (provider = `#escritorio`) + `FAQPage` das `<details>` visíveis + `BreadcrumbList`;
    `direito-familia` e `direito-previdenciario` ganharam canonical.
  - `llms.txt` refeito: 66 links sem repetição (páginas, 7 áreas, 6 guias/LPs, 47 artigos por área com resumo).
  - **IndexNow** (Bing e outros; o ChatGPT busca pelo índice do Bing): chave em `/6bc7d2f33225bd1d3c4af27b891f2ac6.txt`
    (pública por definição, constante em `app/services/site_descoberta.py`). Em 20/10 as 68 URLs do sitemap + llms.txt
    foram enviadas (`api.indexnow.org` respondeu 202).
- **Daqui pra frente é automático:** `blog_publisher._publicar_artigo` sobe o `llms.txt` regerado do índice do blog
  (`gerar_llms_txt`) e chama `avisar_indexnow([url_artigo, blog/])`; falha de rede só vira log.
- Backup da raiz do site antes da mudança: `/root/orbit-backups/site-leticia-raiz-2026-10-20.tgz` na VPS.
- **Pendente com ela:** criar a conta no Bing Webmaster Tools e adicionar o site (o jeito mais rápido é "Importar do
  Google Search Console", que já está verificado). Se o Bing pedir arquivo `BingSiteAuth.xml` ou meta `msvalidate.01`,
  ela manda o código e a gente sobe na raiz.

## LinkedIn B2B, Reels 2 por semana e TikTok (23/10/2026)

- **Tela Desempenho** (`/desempenho`, commit `c5d951e`): todos os canais numa tela (site/GA4, Search Console, Perfil
  da Empresa, Instagram, LinkedIn, TikTok, blog), com comparação com o mês anterior, listas (páginas, buscas, posts)
  e avisos. Módulo `services/desempenho.py`: `consolidar(fontes, hoje)` é pura; `montar_desempenho` só lê o banco
  (as coletas diárias das 06h). "Atualizar agora" chama `/presenca/atualizar` e `/analise/instagram/atualizar`.

- **LinkedIn** (estratégia em `docs/ESTRATEGIA_LINKEDIN_PME.md`, até 31/01/2027): perfil da Dra. conectado (token
  de 60 dias, vence 22/12/2026; o Orbit avisa 7 dias antes). Tela `/linkedin`: card **Resultados** (visitas e
  contatos vindos do LinkedIn, do GA4 em `painel.analytics.linkedin`, porque a API do LinkedIn não dá números),
  edição de post na fila, "Aprovar todos os rascunhos" e fila em ordem de data. Links do site saem com UTM
  (`link_com_utm`). Texto aceita menção `@[Nome](urn:li:organization:ID)`. **39 posts aprovados** (27/10 a
  28/01; terça, quarta e quinta às 8h). Os 4 que levam à LP de empresas esperam a LP ir ao ar.
- **Página da empresa** criada (0 seguidores). Capa em `producao/linkedin/capa-pagina-linkedin@2x.png`. Publicar na
  página e ler números depende da Community Management API (app separado, análise do LinkedIn).
- **LP de empresas** regerada (EC 141 promulgada em 16/10, seção e formulário do Checklist 2027) e **Checklist 2027**
  (`lp/checklist-2027-empresas.pdf`, gerador `lp/_gerar_pdf_checklist_empresas.py`): esperando a aprovação para
  subir (LP em `lp/`, PDF em `assets/downloads/`).
- **Reels: 2 por semana, terça e sexta 19h** (no máximo 19h desde 10/11/2026; antes 21h) (`DIAS_REELS` em `agenda.py`; feed nos outros cinco dias; Reels com
  data combinada fora desses dias vai para a próxima terça ou sexta). Calendário existente remarcado em 23/10
  (log em `/root/orbit-backups/remarcacao_reels_2026-10-23.json` na VPS). Em dezembro alguns dias de Reels também
  têm o carrossel das 14h já marcado (datas temáticas não foram mexidas).
- **TikTok (commit `0e93966`, no ar):** card na Visão Geral (Conectar), tela `/tiktok`, job `job_tiktok` a cada 10 min.
  Cada Reels do Instagram vai uma vez ao TikTok depois do horário do Instagram, a partir do dia da conexão
  (`conectado_em`), com envio do arquivo em partes (FILE_UPLOAD; não precisa verificar domínio). Com o app auditado
  pela TikTok sai direto e público; sem auditoria a TikTok só aceitaria privado, então o Orbit manda para a **caixa
  de rascunhos** do TikTok (`status="no_rascunho"`): a pessoa publica pelo app colando a legenda que a tela
  `/tiktok` mostra e clica "Já publiquei". Escopos: `user.info.basic,video.upload,video.publish`. Redirect que
  precisa estar no app da TikTok: `https://api.orbit.advogadaleticiabarros.com.br/integracoes/tiktok/callback`.
- **TikTok com agenda própria (23/10/2026, pedido "editorial próprio, horários de maior fluxo, viralização"):**
  estratégia em `docs/ESTRATEGIA_TIKTOK.md` (algoritmo, grade, música, formatos, metas, revisão em 20/11).
  `services/tiktok.py` agora tem **fila própria**: `publicar_fila_tiktok` (job a cada 10 min) põe cada Reels aprovado
  com agendamento ativo do Instagram (e peças `tipo="tiktok"`, para cortes só do TikTok) na próxima vaga livre de
  `GRADE_TIKTOK` (dom 10h, seg 18h, ter 12h, qua 20h, qui 18h), na ordem das datas do Instagram, e envia quando o
  horário do TikTok chega. Vaga em `corpo["tiktok"]` (`data`, `horario`; `fora=True` tira do TikTok).
  `PUT /tiktok/{id}/agenda` remarca/tira; a tela `/tiktok` mostra a fila. A regra antiga "só Reels depois da
  conexão" caiu: Reels já publicados no Instagram também vão (para o TikTok são novos). Música: som **comercial**
  "Em alta" posto no app ao publicar o rascunho, 10-15% sob a voz (a voz do arquivo não muda). A fila inicial
  (23 vídeos, séries em dias seguidos) vai até 24/11; depois disso precisa de cortes curtos e respostas a
  comentário para manter 5 por semana.
- 6 Stories de 16/10 ficaram como "pronto" e não saíram (o Orbit não publica Stories).

## Série 19: Contrato intermitente e teste de dois estilos (26/10/2026)

- Gravação `Desktop\NOVOS REELS\VIDEO 1` (IMG_0384 + IMG_0385, 4K HEVC 10 bits). Trabalho em
  `C:\tmp\videos-reels\19-video1\` (`fontes/bruto-1080.mp4` é a cópia 1080 usada pelo `fala.py`: o 4K estourava a
  memória). Textos em `producao/reels/series/19-contrato-intermitente/` (falas com fatos e cortes, roteiros dos dois
  estilos, créditos Pexels, legenda). Cortes jurídicos: "24 horas para recusar" (lei: 1 dia útil, CLT 452-A §2º) e
  FGTS "no valor do dia" (é depositado, §8º); a tela mostra o certo.
- **Dois estilos de Reels (pedido da Jessica: "deixe o motor antigo intacto", "sempre me pergunte"):** inteiro com banco
  de imagens (`producao/reels/motor/`, intocado) e **tela dividida** (`producao/reels/motor-dividida/`: `engine.html`
  com cena `"painel"`, `fx.js` com o verificador da legenda invertido, `diagramas.py` com título, relógio recorrente,
  calendário, recibo, dezembro, comparação, balão, meses e balança). Referências: dois Reels do
  @viniciusguimaraes.ia (diagrama no alto, pessoa embaixo). A skill `leticia-reels-premium` já manda perguntar.
- **3D como clipe de fundo:** `producao/reels/motor3d/clip3d.py <destino> semana cofre` grava `stock-3d-<nome>.mp4`
  (mundo da 6x1 sem a camada 2D). Usado no R1 inteiro (convocação e FGTS).
- **R1 pronto nos dois estilos** (`contrato-intermitente-{inteiro,dividida}-1.mp4`, 50,5 s, conferir sem avisos,
  -19,9 LUFS por causa dos picos), cópias em `Desktop\NOVOS REELS\VIDEO 1\PRONTOS`. Plano: os dois como **Trial Reels**
  (só não seguidores), mesma legenda; o vencedor vai aos seguidores e o R2 sai nesse estilo. **Ainda não foram ao Orbit.**
- **Imagem da Dra. original (26/10/2026, "a cor não ficou legal"):** a gravação era HDR do iPhone (HLG/BT.2020) lida como
  SDR, e a pele ficava acinzentada. `fala.py` agora converte HDR com tonemap mobius (testes em `test_fala.py`); os engines de
  `motor/` e `motor-dividida/` não aplicam saturação, contraste nem grão em cena com `bg.rosto`; véu de rosto só no peito.
  Saíram as **v2** (`contrato-intermitente-{inteiro,dividida}-v2-1.mp4`, conferir sem avisos); as v1 ficam como registro.
- **27/10/2026 ("os erros e gagueiras ainda estão aparecendo"; "cuidado com as cores"):**
  - Causa do gaguejo que passava: o Whisper normal limpa a hesitação, e o `_encostar` deixava a ponta escorregar até 0,5 s
    para a pausa vizinha, onde estava o recomeço. Agora `fala.py montar` faz uma passada **literal** (prompt com
    hesitação escrita, `LITERAL`) e `gaguejos()` acusa repetição de 1 a 3 palavras, palavra partida, hesitação ("hã") e
    palavra curta arrastada (> 0,9 s), com acento ("e é" e "há" passam). Pontas medidas à mão vão com `"fixo"`.
    Método que funcionou: transcrição literal do bruto, energia (RMS em janelas de 50 ms) nas emendas duvidosas e teste
    da emenda colada antes de montar; no fim, ler a transcrição literal da fala montada inteira.
  - **Cor:** a conversão HDR do `fala.py` nunca rodava (o ffprobe devolve `arib-std-b67,` com vírgula). Corrigido com
    teste; as falas já montadas foram convertidas. Confira sempre `color_transfer` = `bt709` na fala montada.
  - R1 **v3** nos dois estilos (sem "vai ser, vai ser" e "estará, estará"; gancho inteiro no quadro 1) e **R2** só na tela
    dividida (`contrato-intermitente-dividida-2.mp4`, 65 s; saiu o trecho murmurado "a maioria das empresas, grandes
    empresas, né"). Todos em `Desktop\NOVOS REELS\VIDEO 1\PRONTOS`, conferir sem avisos.
  - Regra do Reel de referência (27/10, "teste do mudo"): primeiro quadro forte, texto inteiro já na tela (`at=-1`), sem
    respiro antes de falar, resultado antes da explicação. Aplicada nas séries 19 (v3) e 20.
  - **Terceira variação, "inteiro com motion"** (27/10, "faça na versão inteira, mas use os mesmos tipos de animações que
    a outra está usando"): Dra. em tela cheia nas falas diretas; nos trechos de explicação, banco ou 3D bem escurecido
    (`DIAGRAMA_VEU`) com os diagramas da tela dividida descidos 150 px (`desce()`) para a faixa limpa do quadro cheio.
    Motor: cópia do `motor/` com `engine.html`, `fx.js` e `diagramas.py` da `motor-dividida/` (cena sem `painel` fica
    igual ao `motor/`, que não mudou). Roteiro: `series/19-contrato-intermitente/serie_inteiro_motion.py`; trabalho em
    `C:\tmp\videos-reels\19-video1\work-motion\`. Só o R1 por enquanto: os outros (R2 e os 3 da série 20) **só se ela
    aprovar**. O banco `stock-calendario` tem corações vermelhos (fora da paleta): não usar atrás de diagrama.
    Análise de ferramentas (Manim, Motion Canvas, SVG/Lottie): o motor já é "motion em código" (HTML + quadro a quadro,
    o mesmo princípio do Motion Canvas) e já desenha traço SVG (`stroke-dasharray`, classe `desenha`); Manim e Motion
    Canvas trariam outra cadeia de ferramentas sem ganho visual; Lottie só vale para ícones pontuais, com licença conferida.

- **Teste no ar (27/10/2026, 12h12):** `contrato-intermitente-dividida-v3-1.mp4` como Trial Reels com **graduação
  MANUAL** (`corpo.trial_graduacao`; a Meta não leva o teste aos seguidores), id 18117094946119300. O mesmo vídeo sai
  como **post novo** para os seguidores em **28/10 21:00** (quarta, fora do terça/sexta por pedido dela), com
  `corpo.depende_do_teste`: na hora, o Orbit (`services/teste_reels.py`) lê os números do teste e só publica se ele
  tiver ≥ 70% da mediana de visualizações dos últimos 10 Reels (≈ 190 em 27/10) ou ≥ 3 compartilhamentos+salvamentos;
  senão o agendamento fica `segurado` (log com o motivo). Script: `series/19-contrato-intermitente/subir_teste_e_feed.py`.

## Série 20: Gestante, limbo e 11 horas (27/10/2026)

- `Desktop\NOVOS REELS\VIDEO 2` (IMG_0387/0388/0390, um tema por arquivo, HLG). Trabalho em `C:\tmp\videos-reels\20-video2\`;
  textos em `producao/reels/series/20-gestante-limbo-interjornada/` (falas com fatos e cortes, roteiro, legendas).
- 3 Reels **tela dividida** (escolha dela): `gestante-experiencia-dividida-1.mp4`, `limbo-previdenciario-dividida-2.mp4`,
  `intervalo-11-horas-dividida-3.mp4` em `VIDEO 2\PRONTOS`, conferir sem avisos (-19,7 LUFS com ganho só no áudio).
- `diagramas.py` ganhou `linha_tempo`, `escudo`, `etapas`, `ficha` (com carimbo), `vai_e_volta`, `sem_salario`, `descanso`.
- Série 21 (assédio eleitoral, demissão pelo voto): roteiro de gravação em `producao/reels/series/21-assedio-eleitoral/`.
- Ferramentas novas na conta do Claude (fora do git): skills `watch` (vídeo por link, modo local), `impeccable` e
  `hallmark` (este só para site novo: proíbe itálico em título e caixa-alta espaçada, que são da identidade).

## Cliques no Google: títulos e descrições (27/10/2026)

- Diagnóstico (tela Google e site): 5.665 aparições e 51 cliques em 28 dias (CTR 0,9% na posição média 7,7, quando o
  esperado é 2-4%). Perfil da Empresa: 89 aparições em 30 dias, 0 cliques no site, 35 pedidos de rota.
- **GA4 "Conversões 0" está certo; os "16 contatos" enganam.** `contato_whatsapp`, `contato_ligacao` e `generate_lead`
  são eventos principais desde 22/10/2026 20h54 UTC (Admin API, `createTime`), e o Orbit já lê `keyEvents`. Os 16
  eventos são todos de 22/10 (dia da instalação, testes antes da marcação, que não é retroativa). De 23 a 27/10: zero
  contatos em ~50 visitas. Teste em navegador headless (envio ao GA bloqueado) em 27/10: o clique no WhatsApp dispara
  `contato_whatsapp` no artigo e na home, então a medição funciona e a falta de contato é real. `purchase` e
  `ads_conversion_Enviar_formul_rio_de_le_1` (jan/2025) seguem marcados sem dados.
- **Contato nos artigos (`conversoes.js`, versão `20261027`)**: o botão dos blocos `.article-cta` ("Busque orientação
  jurídica") levava a `contato.html`; agora abre o WhatsApp com o título do artigo (onde não há botão, entra um
  "Orientação pelo WhatsApp"). Bloco do meio também em artigos sem "O que fazer", se o texto não tiver `.article-cta`.
  Testado com Playwright nos 5 artigos mais lidos (script trocado na requisição, envio ao GA bloqueado): sem erro, evento
  `contato_whatsapp` no clique. Publicação: `apps/api/scripts/publicar_conversoes.py <js> <versão> [--aplicar]` (troca o
  `?v=` em todas as páginas; a hospedagem guarda o .js 30 dias). Simulado em 27/10: 85 páginas. **O `--aplicar` foi
  barrado pela trava de segurança e ainda não rodou.** Templates do Orbit já apontam para `?v=20261027` (deploy feito).
- Causa principal no site: quase todo `<title>` passava de 60 caracteres por causa do sufixo `| Dra. Letícia Barros`
  (o Google corta), descrições de 160-220 caracteres e algumas vetadas pela OAB ("muito fácil", "sair recebendo tudo",
  indenização de R$ 25 mil como chamariz). O índice do blog tinha **duas** meta descriptions.
- Artigos novos: `render_artigo_blog.titulo_da_aba` põe a marca só se couber em 60 caracteres (artigo e jornal);
  `REGRAS_TITULO_GOOGLE` em `routers/content.py` pede título de até 60 caracteres com o termo buscado primeiro e
  descrição de 120-155 com dado concreto e sem termos vetados.
- Páginas no ar: 66 títulos/descrições novos em `producao/seo/2026-10-27-titulos-google.json` (com o motivo de cada um).
  Aplicação: `apps/api/scripts/aplicar_titulos_google.py` (roda no container `api`; sem `--aplicar` só simula; guarda
  os originais num .tgz; avisa o IndexNow). Troca só `<title>` e meta description (`blog_seo.trocar_titulo_e_descricao`);
  H1 e og:* ficam. **Aplicado em 27/10/2026 15h44 (UTC)**: 66 páginas conferidas no site público; originais em
  `/root/orbit-backups/site-titulos-20261027-1544.tgz` (e `-1546.tgz` do ajuste de 2 títulos). API com o deploy.
- Search Console (28 dias até 24/10): 5 páginas têm 80% das aparições: banheiro/desvio de função (2.583, posição 5,7,
  CTR 0,5%), licença-maternidade 180 dias (1.336, posição 8,7), pai não paga pensão (328, 0 cliques), aborto espontâneo
  (191), fim da 6x1 (177, 0 cliques). Divórcio, plano de saúde e atestado falso estão na posição 30-90 (problema de
  ranking, não de título). "advogado trabalhista vitória" na posição 13-18. O Perfil da Empresa já tem o site com UTM
  `perfil-empresa` e botão de agendar pelo WhatsApp.
- **Artigos corrigidos e publicados (27/10/2026, `scripts/atualizar_artigos.py` + `blog_seo.atualizar_corpo_do_artigo`,
  textos em `producao/seo/artigos-corrigidos-2026-10-27/`, backup `/root/orbit-backups/site-artigos-20261028-0114.tgz`)**:
  `aposentadoria-hibrida-como-funciona` reescrito (antes: "CLT + facultativo", 30/35 anos, fator previdenciário e oferta
  direta de serviço; agora: rural + urbano, 62/65 anos, Decreto 3.048 art. 57 na redação do Decreto 10.410/2020, STJ
  Tema 1.007, prova do tempo rural); `carga-horaria-maxima-clt` reescrito (EC 141, 8h48 só com compensação, 12x36 com DSR
  e feriado embutidos e não hora extra, prescrição 2+5 anos, Súmula 338, sem "caso real"); `fim-da-escala-6x1` com as
  datas da EC 141 (publicada no DOU de 16/10/2026, edição extra: 42h e 2 folgas em 16/12/2026, 40h em 16/12/2027; o texto
  dizia "60 dias", a emenda diz "2 meses"). Fontes lidas no Planalto (Lei 8.213, EC 103, Decreto 3.048, EC 141). `areas/direito-familia` e `areas/direito-previdenciario` repetem as LPs de pensão e BPC.

## Campanha "demissão pelo voto" (assédio eleitoral, 27/10/2026)

- Pedido urgente da Jessica depois do 2º turno: falar só disso no dia, focado no trabalhador, com captação de leads.
  Briefing único com fatos conferidos e regras (neutro, sem partido/candidato; formulário "Quero orientação"):
  `producao/campanhas/2026-10-assedio-eleitoral/BRIEFING.md`.
- No ar: LP `lp/demissao-por-voto.html` (guia de provas em 6 cartões, STF Tema 237, denúncia no MPT, formulário no
  topo e no fim → `crm.advogadaleticiabarros.com.br/api/public/lead`, marca `[LP demissao-por-voto]`) e artigo
  `blog/demitido-por-causa-do-voto-o-que-a-lei-garante.html` (4 CTAs para a LP com `utm_source=blog`).
- Orbit em rascunho: 8 Stories (postar pelo app; enquete na 02, link na 08), frase 15h, carrossel 9 slides 18h
  (`66ac094b`), estático "5 provas" 20h; post LinkedIn para empresas (`5f13e925`) parado por pedido ("trabalhadores
  primeiro"). Arquivos para ela em `Desktop\ASSEDIO ELEITORAL\`.
- Reels animado: roteiro, cenas e Pexels prontos em `producao/reels/series/22-assedio-eleitoral-motion/` (mídia em
  `C:\tmp\videos-reels\22-assedio-eleitoral-motion\`), esperando o clone novo da voz: a chave do ElevenLabs não tem
  `voices_write`; amostra de 3 min 54 s em `Desktop\NOVOS REELS\voz-para-clonar-leticia.wav` para ela clonar no site.
- Reels v2, ângulo "vingança" (27/10, tarde): `roteiro-vinganca.txt` + `serie_vinganca.py` (a v1 ficou intacta), dois
  ganchos com o mesmo corpo: Reels 1 "Demitido por vingança?" (seguidores) e Reels 2 "Seu voto não pode custar o seu
  emprego" na foto da urna (Trial Reels). Fotos reais de urna no gancho B e na cena do voto secreto, com crédito na
  tela. "Recorde no ano" e "Cada caso tem detalhes" saíram da fala (ficam na tela) para caber em 45 s. Prévias com a
  voz antiga (só para aprovar o visual, nunca publicar): `PREVIA-voz-provisoria-demissao-por-vinganca-1/2.mp4`.
  Com o clone novo: `py clonar_voz.py` (se a chave ganhar Voices: Write) ou voice id do site na 2ª linha de
  `~/.elevenlabs-leticia.json` → `py narrar.py ../fontes/roteiro-vinganca.txt ../fontes/vinganca` →
  `NARRACAO=vinganca py serie_vinganca.py --checar` → `1 2`. Legenda: `legendas_vinganca.py`.
- Skills do skills.sh avaliadas para o Reels: nenhuma clona voz. `hyperframes-animation` = receitas de animação em
  HTML/GSAP (o motor já cobre o que este Reels usa); `instagram-marketing` = gancho e legenda; `Trail-Code/` é mapa de
  código para agentes, sem relação com vídeo.
- **Stories das 5 frases do trabalhador demitido** (28/10): `producao/frases/2026-10-28-demitido-posicao-politica/gerar_stories.py`
  (1080x1920, ordem: eleição acabou, 500 ilegal, 2.364/ES, escritório orientar, atendimento gratuito + adesivo de link
  para a LP com `utm_content=frases`). No Orbit como 5 `stories` em rascunho na pauta d7b867af (`subir_stories.py`,
  imagens `/app/media/story-demissao-voto-{1..5}.jpg`). A Jessica posta à mão.
- Impulsionar esse tema exige a autorização de "temas sociais, eleições ou política" da Meta.
- **Ângulo "listas por causa do voto"** (28/10): roteiros para aprovação em
  `producao/campanhas/2026-10-assedio-eleitoral/listas/ROTEIRO.md` (fatos e leis conferidos, carrossel 7 slides,
  legenda, Stories, artigo completo, LinkedIn, Reels para a Dra. gravar). As listas do ES (6 cidades, incl. Cachoeiro,
  A Gazeta 28/10) são de **boicote** a profissionais/comércio/igrejas, não de funcionários. Regra: nunca mostrar nem
  citar uma lista ou quem está nela.
- **Frases das listas no Orbit (28/10)**: 4 frases-notícia assinadas pelas duas sócias (Letícia OAB/ES 39.948 e
  Carolina Prado OAB/ES 29.557, confirmada em 28/10) em `producao/frases/2026-10-28-listas-voto/`, subidas como **um
  carrossel em rascunho** (peça `8126928c`, pauta `3ca54d6d`, 28/10 18h) com a legenda explicativa (≤ 2.200 caracteres,
  limite do Instagram). Imagens em `/app/media/listas-voto-*.jpg`. Script `subir_orbit.py` na pasta.
  Stories (4, 1080x1920) no Orbit em rascunho na mesma pauta (`subir_stories.py`). Artigo **no ar desde 28/10**:
  https://advogadaleticiabarros.com.br/blog/lista-por-causa-do-voto-e-crime.html (`blog-lp/artigo-lista-por-causa-do-voto.html`,
  `publicar_artigo_listas.py`; backup em `/tmp/bkp_artigo_lista_voto/` no container). Stories: a Jessica posta à mão.

## Google: furar a bolha (27-28/10/2026)

- Pedido: "rankear mais no Google, meu conteúdo tem que furar a bolha", depois "faça o que for necessário, pesquise
  os temas, revise o site". Análise completa (dados, buscas, temas em alta, fontes) em `docs/SEO_PLANO_GOOGLE_IA.md`,
  seção 27/10/2026. Resumo: aparições +62% em 28 dias com cliques parados; a página do banheiro já traz trabalhador
  em geral (fora da bolha) e é a base do grupo novo.
- **Grupo "O que a empresa pode exigir de você"**: 5 artigos em **rascunho** no Orbit (pautas novas nas quintas
  29/10, 05/11, 12/11, 19/11 e 26/11, 9h) + 5 `google_posts` em rascunho (mesmo dia, 10h, botão LEARN_MORE). Fonte
  `_saida_producao_1510/artigos_grupo_funcao.py`; capas e posts por `posts_google_grupo_funcao.py` (fotos Pexels,
  créditos em `_fotos_pexels/creditos-grupo-funcao.json`); carga por `subir_grupo_funcao.py` (idempotente, roda no
  container). Todos passaram em `verificar_texto_oab` (valores em reais por extenso, "em dobro" no lugar de "100%").
  **Aprovados pela usuária em 28/10** (`_saida_producao_1510/aprovar_grupo_funcao.py`, mesmo caminho do PATCH
  status=aprovado): `scheduled_posts` canal blog "pronto" nas 5 quintas às 9h; `google_posts` "aprovado" às 10h.
- **Revisão no ar** por `scripts/aplicar_trocas_site.py` (trocas exatas de `producao/seo/<data>-trocas-site.json`,
  geradas e conferidas por `producao/seo/2026-10-27-trocas-site.py`; tudo ou nada; backup em `/root/orbit-backups/`;
  `blog_seo.aplicar_trocas`). Aplicado em 28/10 01h18 UTC (`site-trocas-20261028-0118.tgz`): pensão (caso real com
  valor, prescrição, Juizado, SISBAJUD), aborto espontâneo (estabilidade), banheiro (valores de dano moral), home
  (tela de carregamento em 0,9 s; sem rolagem lateral no celular). **O site usa CRLF:** o gerador lê bytes, sem
  normalizar, e as respostas do FAQ se repetem no JSON-LD (trocar as duas).
- **IndexNow respondeu 403 `UserForbiddedToAccessSite`** em 28/10 (em 20/10 dava 202). A hospedagem barra
  user-agents de robô vindos de IP que não é do robô (Googlebot/Bingbot falsos → 403), então o teste local não
  conclui; o caminho é ela cadastrar o site no Bing Webmaster Tools (importar do Search Console).
- Ficou para decisão dela: as 10 LPs de área usam "Enviar meu caso para análise / Receba a análise do seu caso"
  (não é "gratuita", mas é o tom que o 10/10 tirou); selo "5.0 no Google" e "5+ anos" nos blocos de contato dos
  artigos; "© 2025" no rodapé; foto de banco de imagens grande antes da resposta nos artigos (no celular a resposta
  só aparece depois de uma tela inteira de foto).
- Caixa de contato duplicada nos artigos (`.article-cta` + `.contato-meio` do `conversoes.js`): avisado à sessão que
  cuida do `conversoes.js` (versão 20261027, publicação pendente).
- **Comparação com o 1º do Google (28/10)**: seção em `docs/SEO_PLANO_GOOGLE_IA.md`. Google bloqueia busca
  automatizada (captcha) e o Bing headless devolve lixo: líderes identificados pela pesquisa web. Aplicado no ar
  (`producao/seo/2026-10-28-trocas-site.*`, backup `site-trocas-20261028-0929.tgz`): licença 180 dias com tabela,
  passo a passo, quem paga e links de gestante; banheiro com "O que a Justiça já decidiu". **`escolher_relacionados`
  agora escolhe por assunto** (versão final 4910953: outra área só com 2+ palavras em comum, palavras genéricas fora,
  vagas sem assunto ficam com as leituras atuais via `reserva`). **API atualizada na VPS em 28/10** (a usuária rodou o
  deploy; a trava do modo automático barra deploy pedido por mim, mesmo com regra de permissão). Os 30 artigos já
  publicados tiveram o bloco refeito por `scripts/renovar_relacionados.py` (backup `site-relacionados-20261028-1123.tgz`;
  banheiro e licença ficam de fora, com leituras escolhidas à mão).

## Instagram: seguidores e visualizações (27/10/2026)

- Pedido: "preciso ganhar seguidores e views" (método dos 10 passos de um post do @denderson.ai). Análise completa
  em `docs/ANALISE_INSTAGRAM_2026-10-27.md` (337 posts do banco, retrato da conta, 30 ideias de Reels com gancho A/B,
  rotina de sexta).
- Diagnóstico: 415 seguidores parados desde 09/10; 987 contas alcançadas em 30 dias; 23 envios e 2 salvamentos no mês.
  Os 8 Reels acima do dobro da média (751) são todos rosto + humor, bastidor ou relato pessoal, com legenda curta e de
  15 a 60 envios. Os Reels de série (pergunta e resposta, 19 a 23/10) tiveram de 57 a 333, e a agenda até janeiro só tem
  esse tipo. Reels à tarde tiveram alcance mediano maior que às 21h (amostra pequena: testar, não trocar).
- **Feito:** a coleta grava `instagram_posts.tempo_medio_ms` (`ig_reels_avg_watch_time`, com volta às métricas de
  sempre se a Meta recusar; migração `b4d6f8a0c2e4`). **Falta publicar a API na VPS** (o deploy foi bloqueado pela
  permissão nesta sessão) e rodar "Atualizar dados" na tela Crescimento.
- **Esperando o ok da Dra./Jessica** (mexe em regra dela): 1 dos 2 Reels semanais no formato que funcionou; sexta às
  15h por 4 semanas; Trial Reels de 1 para 2 por semana; legenda pedindo envio; 1 collab por mês; refazer e fixar o
  post de apresentação.
  - 28/10: a Jessica pediu "o ideal" e Instagram e TikTok "por igual". Recomendado ligar os 4 primeiros; ainda não
    implementado (relatório `docs/contexto/relatorios/2026-10-28-perfil-google-frase-voto-lp-es.md`).

## Perfil na Pesquisa do Google e LP do ES (28/10/2026)

- **Perfil na Pesquisa** (creators.google/profile): 10 mil seguidores em uma rede e só EUA/Canadá/Índia. A Dra. não
  entra hoje. O site já tem `sameAs` (Instagram, LinkedIn, Facebook) em `sobre.html` e na home; os artigos novos agora
  usam o mesmo `@id` e as 3 redes (`blog_seo.py`, `ID_DRA`/`REDES_DRA`). Falta o TikTok (pedir o @).
- **LP do ES juntada à LP nacional** (pedido de 28/10): `lp/demissao-por-voto.html` ganhou a seção `#espirito-santo`, 4 perguntas do ES e números corrigidos (sem "recorde" nem "~10x 2022"); **no ar desde 28/10** (`blog-lp/publicar_lp_v2.py`, backup da v1 em `/tmp/bkp_lp_voto_v1.html` no container). Antes era:
  ângulo local para não concorrer com a LP nacional; marca `[LP assedio-eleitoral-es]`. **Ainda não está no ar.**
  Post do Google publicado em 28/10 (`google_posts` f9fe7650); artigo do blog com os números corrigidos.
- Frase "demitido pela posição política... atender gratuitamente" feita a pedido da Jessica, que assumiu o risco
  ético. Home com botão da campanha no topo (`blog-lp/home_alerta.py`, `remover` quando a campanha acabar).

## Pendências conhecidas (por ordem de "quão perto de virar trabalho ativo")

- **Cliques no Google (27/10/2026)**: (1) em 17/11/2026 comparar o CTR das 5 páginas principais no Search Console
  (antes: 0,9% no geral, 0,5% na do banheiro); (2) se a do banheiro seguir abaixo de 2% na posição 5-6, reescrever o
  primeiro parágrafo como resposta direta (o Google pode estar respondendo no próprio resultado); (3) ela: marcar os 3 eventos de contato como principais no GA4,
  1 post por semana no Google com botão para artigo, pedir
  avaliações que citem área e cidade; (4) [feito em 27/10] artigos de aposentadoria híbrida e carga horária.
- **Furar a bolha (28/10/2026)**: (1) [aprovados e agendados em 28/10] 5 artigos das quintas e 5 posts do Google;
  (2) em 17/11 ver se as buscas de função/limpeza e as páginas da pensão e do aborto subiram de posição; (3) ela:
  Bing Webmaster Tools (IndexNow 403), decidir o texto das LPs ("análise do seu caso"); (4) próximos grupos em
  `docs/SEO_PLANO_GOOGLE_IA.md` (jornada depois da 6x1, saúde e afastamento, saída do emprego).

- **Crescimento orgânico (19/10/2026, pedido "faça tudo")**:
  - Feito no Orbit: capa do Reels no quadro do gancho (`thumb_offset`, padrão 1200 ms, `corpo.capa_ms`); Trial
    Reels ligado (`corpo.trial_reels` + agendamento `formato="trial"`, que não ocupa o dia dos seguidores; a Meta
    aceitou `trial_params` na v21). Rotina: 1 Trial por semana com o gancho B de um Reels da semana. Primeiro
    teste: "5 coisas" (gancho B) em 20/10 12h.
  - Localização pronta no código (`INSTAGRAM_LOCATION_ID`), mas a Meta recusa a página da Dra. porque ela não tem
    endereço. Ligar quando ela cadastrar o endereço de Vitória/ES na página (id 688466407676130).
  - Pendente com ela: campo Nome do perfil com palavra-chave; endereço na página do Facebook; republicar no
    Facebook exige reconectar com `pages_manage_posts`; YouTube Shorts exige conexão Google nova (uploads de app não
    verificado ficam privados). Hora extra 3/3: versão de até 45 s em produção (`fala-r6`).

- **PENDENTE (pedido de 18/10/2026, esperar ela liberar)**: limpeza do disco C (temporários do Windows com mais de 2
  dias, cerca de 13 GB, e cache do npm, 3,5 GB; Downloads é dela e não se toca) e instalação do **VoiceStudio**
  (debpalash/VoiceStudio, AGPL, app local de clonagem de voz; CPU-only precisa de cerca de 5 GB). Ela vai avisar.

- **Reels até 15/11 (16/10/2026)**: 16 Reels em dia útil às 21h (`reels_ate_1511.py`), séries em dias alternados, 13º
  entre 4 e 12/11 (pico de busca 6-12/11). Base: dados do perfil (terça melhor; sábado/domingo fracos; 21h) e pesquisa.
  Reels novo "5 coisas que a empresa não pode fazer com a gestante" (gravação da Dra., série 16) em 19/10.
- **Acervo de Reels (01-11) NÃO está no padrão**: texto fora da margem em 7, selo de verificado falso no 05 e 08,
  visual antigo e legenda provisória. Precisa ser refeito no motor atual antes de agendar. O 03 tinha sido aprovado
  e auto-agendado para 02/01/2027: agendamento pausado (nada apagado).

- **REGRA (16/10/2026): material pronto nunca some.** Versão nova é peça nova e arquivo novo (nome com versão); não
  reaproveitar peça de material pronto, não trocar vídeo sem guardar o anterior, não esconder material por
  ordenação. O Reels 04 do acervo (guarda, original da Dra.) tinha sido reaproveitado como Parte 1 da série Guarda e
  foi restaurado como peça própria (`restaurar_acervo04_1610.py`). Antes e depois de qualquer script que mexe em
  peças, contar por tipo e conferir que nada sumiu.

- **Reels: área segura nova (15/10/2026)**. A gestante 1/3 saiu com texto cortado nas bordas no iPhone (tela
  cheia corta ~98 px por lado) e foi excluída. Regra nova: laterais **150 px**, topo 270, base 672 (y ≤ 1248),
  legenda falada com no máximo 700 px de largura, centralizada (x 190–890) e longe da coluna de ícones da
  direita. No motor v2 (`producao/reels/motor`), a camada gráfica de cada cena é encolhida para o centro
  (`ZONA` = 0,83 em engine.html). Assim, o que é desenhado em x=90 cai em x≈155, já contando o push-in de
  1,03. O pó de ouro e as explosões passam pela mesma conta. O cabeçalho virou só "Letícia Barros" + série.
  O `.kick` ficou com 27 px, para continuar ≥22 px depois da escala. `checar()` (fx.js) agora usa 150/930
  e mede também o cabeçalho e a legenda. Motor v1 (série gestante, pasta 12): mesma ideia com `ZONA` 0,78,
  porque lá os elementos nascem em x=70 e a câmera chega a 1,06. Também ganhou `--checar`. O motor 3D
  (`pagina.html`) usa os mesmos limites. O verificador confere também durante as animações, a cada 0,1 s:
  carimbos que ficam ~1 s na tela escapavam da regra antiga de "só depois de assentar". Ele mede a moldura
  de carimbos e pílulas. O carimbo não quebra linha, encolhe a fonte sozinho até caber, e a batida inicial
  (até 2,4x) é limitada à área segura. Pílula "pop" cresce a partir da borda esquerda. Os 15 reels foram
  re-renderizados em 16/10, passaram no verificador e a folha de prova foi enviada a ela.
  Depois: mostrar amostras, subir com `?v=` novo e reagendar (todos os reels estão "pausado"; a gestante 1/3
  precisa de data nova).
- **Calendário de 1 post por dia (16/10/2026)**. Ela pediu: "uma publicação por dia" e "reels quando for dia de reels
  a noite". Aplicado por `_saida_producao_1510/aplicar_calendario_1610.py` (backup
  `/root/orbit-backups/pre-calendario-1por-dia-202610160841.sql.gz`). 16/10 a 31/12: 74 dias com 1 post, mais 3 Reels
  da Guarda (rascunho, `programacao` 23, 25 e 27/10, entram quando ela aprovar no Estúdio). Prioridade: Reels a cada
  2 dias nas séries, conteúdo de data marcada (eleição, 13º, 20/11, Natal) no prazo, carrossel, Mito ou Lei, e
  **frase aos domingos 11h**. **81 peças aprovadas ficaram na reserva**: sem agendamento, com
  `corpo.reserva {desde, motivo, programacao_antiga}`, prontas para usar em 2027 ou para tapar buraco. Os 15 Reels
  apontam para os vídeos da área segura nova (`?v=sz1`); a Gestante 1/3 voltou para 17/10 às 21h.
- **Revisão das frases do feed (pedido de 15/10/2026)**. Rodada 1 (16/10): 17 aprovadas. Destas, 12 mudaram de
  texto, receberam imagem nova (`frases_revisao_1610.py`, `?v=rev1610`) e guardam `corpo.frase_antiga`. 3 ela
  mandou manter a antiga. A de medida protetiva foi retirada ("não coloque nada sobre esse assunto"); só a frase
  saiu, o carrossel ficou. Rodada 2: 14 reescritas estão "Para avaliar" na página, com o pedido dela ao lado.
  Pedidos para não esquecer: evitar "também" e "combinado", ser direta e popular, dar nome às coisas
  (temporário, mãe/pai/filho), nunca soar como cobrança ao trabalhador. Ao aprovar, aplicar em `corpo.frase` e
  refazer a imagem.
- Histórico da revisão das frases. Ela achou "não" demais e leitura pouco fluida, inclusive
  nas aprovadas. Página de aprovação: https://claude.ai/artifact/VJaiy4ECR8aWKaVt3xqMP2 (db `frases/<id da
  peça>`: antiga, nova, status pendente/aprovada/refazer, pedido). Tem as 35 frases aprovadas de 17/10 a 31/12.
  **Nada muda no Orbit antes de ela aprovar.** Depois: aplicar as aprovadas em `corpo.frase`, refazer as imagens
  e reescrever as que ela pedir de novo. A regra vale daqui pra frente: menos negação, frase afirmativa e curta.

0. **Chave da OpenAI para o Jornalista** (opcional — terceira fonte):
   `OPENAI_API_KEY` no `.env` da API na VPS + `docker compose up -d api`.
   DNS/HTTPS da VPS: resolvidos (verificado 29/09/2026, cert até 28/11/2026).

1. **Redesenho visual — polimento por página ainda falta**: o tema claro já é o
   padrão de todo o app (22/07, ver "O que está pronto") — isso resolveu a cor/fundo/
   cards de todas as 9 telas de uma vez, via tokens. O que **ainda não** foi feito é
   o polimento bespoke que Login e Visão Geral receberam (ícones nos campos, stagger
   de entrada próprio da tela, contadores animados, hover glow específico) — as
   outras 6 telas (Planejamento, Aprovação, Calendário, Criativos, E-mails,
   Avaliações; Configurações já foi conferida visualmente e está OK mas simples)
   herdam só o básico (cores corretas + hover genérico do Card + transição de rota).
   Se a usuária pedir mais polimento visual, é apply o mesmo tratamento página a
   página, não mexer nos tokens de novo. Skills de design pra usar: `shadcn-ui`,
   `taste-design`, `ui-ux-pro-max-skill`, `stitch-design` (`~/.claude/skills/`).
2. **Estilo real dos criativos do Instagram**: Estúdio de Criativos hoje só gera
   texto-dourado-sobre-fundo-escuro; usuária quer o estilo real que ela usa (fotos de
   banco de imagens, formato "Me faça uma pergunta", formato "Segunda Jurídica",
   selo circular da marca). Ver `app/services/render_criativo.py`. Referência:
   repo `advogadaleticiabarros-del/blogautomaticoleticia` →
   `squads/@squad-design/criativos-estaticos/templates/`.
3. **Variantes de legenda via Groq**: teste A/B de 2-3 legendas alternativas na tela
   de Aprovação, gerado por Groq. Design aprovado, não construído ainda.
4. **Instagram — token do sistema**: RESOLVIDO em 08/10/2026 (ver "Ciclo
   editorial de 2 dias"). Falta só o produto da Meta para dados do Facebook.
5. **Publicador do Instagram**: cobre carrossel + imagem única (frase, pergunta,
   estático) desde 08/10/2026. Stories e Reels ainda sem publicador.
6. **`known_hosts=None` no SFTP do blog**: verificação de host key desabilitada
   (`app/integrations/publish/sftp_client.py`) — risco aceito por falta de acesso à
   fingerprint real do host; documentado, não resolvido.
7. **Fase 1 do redesenho — nunca vista num navegador real**: nenhum agente neste
   projeto teve acesso interativo a browser. Toda a Fase 1 (temas, motion, login,
   visão geral) foi verificada só via `tsc`/`build`. Recomendo checagem visual manual
   nos 4 temas + `prefers-reduced-motion` antes de assumir que está 100% correto.

## Decisões e observações que não são óbvias lendo o código

- **Groq é só pra triagem** (urgência de avaliações), não fallback nem geração de
  conteúdo principal — decisão explícita da usuária, não uma limitação técnica.
- **Categoria do blog vem sempre de `Pauta.area`**, sem mapeamento — decisão de
  design pra manter simples.
- **Capa do artigo de blog é intencionalmente simples** (dourado/preto via
  Playwright), não fotográfica — o estilo fotográfico é exclusivo do Estúdio de
  Criativos do Instagram (pendência 2 acima), fora de escopo pro publicador de blog.
- **`ScheduledPost.canal="blog"` só virou publicação de verdade em 22/07/2026** —
  antes disso era só uma categorização visual no calendário, sem nada publicando.
- **Railway CLI perde login entre sessões** — se `railway status`/`railway up`
  falhar com "Unauthorized", gerar um token novo em railway.app → Project Settings →
  Tokens e usar como `RAILWAY_TOKEN=... railway ...` (funciona sem `railway login`
  interativo). No Git Bash do Windows, prefixar `MSYS_NO_PATHCONV=1` em comandos que
  passem paths Unix-style como valor de variável (senão o Git Bash reescreve
  `/home/...` pra um path do Windows).
- **Todo o histórico de decisão de design/plano de implementação** fica versionado
  em `docs/superpowers/specs/` e `docs/superpowers/plans/` — vale checar antes de
  redesenhar algo já decidido.

## Editor de artes manual (05/11/2026; peças da semana em 09/11)

A Jessica ajusta artes à mão em `producao/editor/` (atalho "Editor de artes" na Área de Trabalho, ou `Abrir editor.bat`).
Local e gratuito. Salva em `pecas/<nome>/peca.json`, e a versão dela vale mais que o script de origem: leia esse arquivo
antes de continuar uma peça. Fotos e `saidas/` não vão para o git. Desde 09/11 estão lá as 37 peças estáticas dos estilos
(Palavra de Ouro, Verbete, Papel e Ouro, Objeto em Cena, Manchete), trazidas por `importar_estilos.py`: textos editáveis e
fundo fixo. Detalhes em `docs/contexto/relatorios/2026-11-05-editor-de-artes.md` e `2026-11-09-pecas-da-semana-no-editor.md`.

## Como continuar uma sessão neste projeto

1. Leia este arquivo primeiro.
2. Se for mexer em algo que tem uma spec/plano recente em `docs/superpowers/`, leia
   o mais recente relacionado antes de propor mudanças.
3. Ao terminar uma implementação/mudança relevante (feature nova, bugfix não-trivial,
   decisão de design), **atualize este arquivo** — seções "O que está pronto",
   "Pendências" e "Decisões" são as que mais mudam.

## Calculadora do 13º salário (06/11/2026)

LP `lp/calculadora-13-salario.html` + cálculo `lp/js/calculo-13.js` (testes `node lp/js/calculo-13.test.js`). O
resultado só aparece depois de nome, WhatsApp e e-mail, que vão ao CRM (`[LP calculadora-13]`, `utm_campaign`
`calculadora-13-2026`). Tabelas 2026: INSS Portaria MPS/MF 13/2026, IR com a redução da Lei 15.270/2025. **No ar desde 09/11**:
https://advogadaleticiabarros.com.br/lp/calculadora-13-salario.html (publicada por
`producao/campanhas/2026-11-calculadora-13/publicar_calculadora.py`, no container da API).
**v2 clara (Papel e Ouro, resultado em recibo) no ar desde 09/11**, no sitemap, com schema WebApplication, og:image e link cruzado com o artigo do 13º da gestante (`publicar_seo.py`); Story e textos em `producao/campanhas/2026-11-calculadora-13/`; backup da v1 em `/tmp/bkp_calc13_v1/` no container. Relatório:
`docs/contexto/relatorios/2026-11-06-calculadora-13-salario.md`.

### Reels Gestante e insalubridade + Pensão 30%, versão 2 (07/11/2026)
Mesmo visual da V2 do 13º (`work/serie_gest_v2.py`, números 11, 12, 13 e 15). Efeitos sonoros v3 com gravações reais
da Mixkit (`work/som3.py`), que agora são o padrão de som para os próximos Reels motion. As peças agendadas (24/11,
27/11, 01/12 e 11/12) apontam para `<nome>-v2.mp4`, e as versões antigas ficam guardadas. Relatório:
`docs/contexto/relatorios/2026-11-07-reels-gestante-pensao-v2.md`.

## Manchete é o padrão do estático único (09/11/2026)

Pedido da Jessica: toda peça avulsa de feed sai no estilo Manchete, com faixa dourada em cima e embaixo. Feitos 21
estáticos novos (`manchete-14` a `34`, temas dos Flagrantes; o 20 do Flagrante ficou de fora por repetir a manchete-10)
e 11 Flagrantes novos (23 a 33, temas do Manchete; a 03 e a 10 ficaram de fora). Nada agendado; a Dra. confere as
citações. Detalhes em `docs/ESTILO_MANCHETE.md` e `docs/ESTILO_FLAGRANTE.md`.

**Estáticos planejados em Manchete no Orbit (09/11/2026, aplicado):** as 72 perguntas, frases e Mito ou Lei de 10/11 a
31/12 trocaram de arte (`trocar_arte_manchete.py`; URL antiga em `corpo.imagem_anterior`; backup
`/root/orbit-backups/antes-manchete-20261109.sql.gz`). Datas e horários iguais: 18 delas estão agendadas, o resto é
reserva (regra de 1 post por dia). Vagas de 25/11 e 09/12: `agendar_vagas.py`, esperando ok. Editorial pronto até 31/12;
não há plano de janeiro.

**Reels de terça e sexta viraram Flagrante (10/11/2026, aplicado):** os 13 Reels antigos das 21h foram trocados pelos
Flagrante com capa textura (`reels_flagrante.py`; antigos em `corpo.reserva`; backup
`/root/orbit-backups/antes-reels-flagrante-20261110.sql.gz`). A API na VPS manda `cover_url` (`corpo.capa`). Dockerfile da
API instala `libatomic1` (sem ela o build quebra no playwright). Mito ou Lei: 27 Reels às 19h, segunda, quarta e sábado.

**Estilo Moldura Viva (10/11/2026, aplicado):** é a capa padrão dos Reels Mito ou Lei, com papel claro e foto saindo da
moldura dourada (`docs/ESTILO_MOLDURA_VIVA.md`, `capas_mito_foto.py`). As 27 capas estão no Orbit em `corpo.capa`. Regra: a mesma
imagem nunca vai em dois posts, mesmo do mesmo tema.

## Reels motion diários · Estilo Flagrante (09/11/2026)

Nome do estilo: **Flagrante** (`docs/ESTILO_FLAGRANTE.md`). Os 13 foram aprovados pela Jessica em 09/11.

Pedido da Jessica: "pelo menos 1 motion original desse [23:47] por dia, com variados assuntos". Motor comum em
`producao/estilos/papel-e-ouro/motion-diario/motor.py` (fundo café, fios de ouro, marca-texto, fechamento, área segura,
efeitos reais Mixkit, -14 LUFS, sem narração). Cada episódio é um arquivo `NN_assunto.py` com cena, sons e legenda.
Lote 1 (7 dias): atestado, holerite, ponto britânico, pedido de demissão, férias, almoço de 20 min, experiência.
**Nada agendado:** a regra de Reels no Instagram é terça e sexta 21h; um por dia precisa de decisão dela (TikTok diário
ou mudar a regra). Relatório `docs/contexto/relatorios/2026-11-09-reels-motion-diarios.md`.

## Link na bio (09/11/2026)

`lp/bio/index.html` no ar em https://advogadaleticiabarros.com.br/bio/ (Papel e Ouro, foto real, faixas com o público, WhatsApp em destaque, calculadora, guia da gestante, empresas via WhatsApp até a LP de empresas subir, blog, site; UTM `linkbio`; noindex). Publicação: `producao/campanhas/publicar_bio.py`. Relatório: `docs/contexto/relatorios/2026-11-09-link-na-bio.md`.

## Carrossel contínuo a partir de referências (09/11/2026), em espera

A Jessica mandou referências de carrosséis em panorama, em que os slides formam uma imagem só. Refizemos o "Mãe por adoção" (textos de `carrosseis_v5_dados.py`, chave `licenca-adotante`) em `producao/estilos/carrossel-referencias/`:
- `gerar.py` (v1, slides soltos);
- `gerar_v2.py` (panorama contínuo);
- `gerar_v2_brilho.py` (a V2 com dourado metálico e foto do tema na capa);
- `gerar_v3.py` (5 variações contínuas: A Ouro em diagonal, B Revista, C Fio condutor, D Cartões, E Objetos e arco).

Página com as 6 opções (V2 e A a E) para a Dra. escolher: https://claude.ai/artifact/BmAEyzh7RXCsfrw4VRPNsF.

**Situação:** em espera ("decidimos outra hora"). Por enquanto, continua valendo o que já existe da Dra.; nada foi aplicado nem programado. Os PNGs ficam só local (`.gitignore`); gere de novo com os scripts.

Regras novas da Jessica:
- capa sempre com foto do assunto e última página sempre a Dra.;
- todo dourado em degradê metálico com reflexo e brilho (constantes `METAL`/`GLOW` em `gerar_v3.py`).

## Caderno da marca e editorial até 31/01/2027 (10/11/2026)

Pedido da Jessica: organizar a semana, montar um caderno com os estilos, feed harmônico, claro e completo até o fim de
janeiro, 2 posts por dia (outros posts ao meio-dia quando há Reels), Reels gravado pela Dra. no domingo, e salvar todo o
contexto no Orbit.
- **Regra nova da agenda** (`agenda.py`, testes em `tests/test_agenda_um_por_dia.py`): até 2 no feed por dia, post às
  12:00 (todos os dias) e Reels às 19:00; post e Reels não disputam a vaga.
- **Caderno**: `docs/CADERNO_DA_MARCA.md`; página no Orbit `/caderno` (`apps/web/app/(app)/caderno/page.tsx`, lê os docs no
  build com `apps/web/lib/markdown.ts`; teste `node --experimental-strip-types apps/web/lib/markdown.test.mts`).
  Página visual: https://claude.ai/artifact/P9qD3jR6JvvRoMj6kZGBWf (`_saida_producao_1510/pagina_caderno.py` + `.html`).
- **Editorial**: `docs/EDITORIAL_DO_FEED.md`. Montado por `_saida_producao_1510/montar_editorial_jan.py` (decisões de
  cada vaga) e aplicado por `aplicar_editorial_jan.py` (container). Backup antes: `/root/orbit-backups/antes-editorial-jan-20261110.sql.gz`.
  Resultado: 11/11 a 31/01 com post às 12h todo dia (25/12 livre para o Natal) e Reels às 19h; 59 peças novas
  (34 Manchetes, 8 de marca, 9 Flagrante prontos, 8 Mito ou Lei de janeiro), 17 frases da reserva, carrosséis e frases
  de 11h/14h passaram para 12h, Mito de 07/01 foi para 06/01.
- **Mito ou Lei de janeiro**: `conteudo_jan.py` (afirmações já aprovadas como estático) + `mito_lei.py` (TELA 01-13 a 01-30)
  + capas Moldura Viva (`capas_mito_foto.py`, fotos novas em FOTOS).
- **Domingo com a Dra.**: 7 Reels gravados por ela em 15/11 a 27/12, 15h30, **pausados** até a versão no motor moderno ser
  aprovada; capa com retrato real dela sentada em quadro 3D (`producao/reels/capas_dra.py`). Janeiro: ela precisa gravar.
- Horário de 15h30 no domingo: os dois Reels de domingo com mais alcance do perfil saíram entre 15h29 e 15h46.

### Fevereiro de 2027 (11/11/2026)

Pedido: "pode fazer até o máximo que der, até fevereiro ou março". Aplicado (backup
`/root/orbit-backups/antes-editorial-fev-20261111.sql.gz`) por `montar_editorial_fev.py` + `aplicar_editorial_jan.py
editorial_fev.json`: 12 Reels Mito ou Lei novos (`conteudo_fev.py`, textos novos, conferência da Dra. pendente), 8 Flagrantes
da reserva, 13 perguntas da reserva com arte **clara** (`conteudo_planejado.py claras`, a café fica em
`corpo.imagem_anterior`), 9 frases novas (`FRASES_EXTRA` em `conteudo_fev.py`) e 6 acentos escuros. Todo dia de fevereiro
tem post às 12h; quintas e domingos ainda só têm 1 post. Março: só 3 Flagrantes na reserva, o resto é produção nova.
O editorial foi renomeado para `docs/EDITORIAL_DO_FEED.md`.

## APIs públicas e tela "Ferramentas" (11/11/2026)

Pedido da Jessica: usar APIs da lista `public-apis` no Orbit e nos outros projetos.
- **Sem chave, já funcionando:**
  - `app/integrations/brasil.py` (`DadosBrasil`): feriados nacionais (BrasilAPI, reserva Nager.Date), CEP (BrasilAPI,
    reserva ViaCEP) e CNPJ (BrasilAPI, confere os dígitos antes de chamar).
  - `services/datas_editoriais.py`: feriados + datas das áreas da Dra. (13º, aposentado, acidente de trabalho, Mães...).
  - Openverse (fotos, só CC0/domínio público).
  - Câmara dos Deputados como fonte do Jornalista, **só sob encomenda** (`pedido=True`), porque PL não é notícia do dia.
  - Disify/Kickbox para conferir e-mail (descartável, sem caixa).
- **Com chave, cadastrada em Configurações** (validadas em `chaves_api.py`):
  - Pixabay (2º banco de fotos);
  - NewsData (fonte diária do Jornalista quando houver `NEWSDATA_API_KEY` no servidor);
  - Google (`GOOGLE_API_KEY`, que serve para PageSpeed e Safe Browsing);
  - Bitly (link curto e cliques);
  - remove.bg (recorte de fundo).
- **Onde aparece:**
  - `BancoDeFotos` (`integrations/imagens/banco.py`) junta Pexels + Pixabay + Openverse, intercala e pula imagem já
    usada (`evitar`). Os scripts de produção podem trocar `Pexels(...)` por `criar_banco_de_fotos(...)`.
  - Rotas em `routers/ferramentas.py` (`/ferramentas/...`) e tela `/ferramentas` no painel (menu "Ferramentas").
  - Testes em `tests/test_apis_publicas.py`.
- **Limites:**
  - PageSpeed sem chave esbarra em 429.
  - Safe Browsing v4 é para uso não comercial; se o Orbit virar SaaS pago, trocar pelo Web Risk.
  - Unsplash ficou de fora (exige aprovação de app); o Openverse cobre parte.

### Série "CLT em 2027" (16/11/2026)
- 3 artigos novos prontos em `producao/blog/novos-2026-11-16/` (guia de 2027, escala de 42 horas com a liminar do STF de
  12/11, hora extra com o divisor 210). **Não publicados**: o modo automático barrou a publicação no site, e ela espera
  o ok da Jessica (`publicar.py` no `vps-api-1`).
- 3 carrosséis v5 (`carrosseis_2027.py`, `DADOS=c2027`) para as quartas 09, 16 e 30/12 às 12h, no lugar de Manchetes
  avulsas, que voltam para a reserva. Conferência: https://claude.ai/artifact/X6kounP7zSLTGBRf1Rnb4P.
- Liminar das ADIs 8.041/8.042 ainda sem referendo do Plenário: reconferir antes de cada data.
- Relatório: `docs/contexto/relatorios/2026-11-16-serie-clt-2027.md`.

## Série 23 · Reels da Dra. sobre contrato intermitente (16-17/11/2026)

- Gravações `Desktop\NOVOS REELS\3\IMG_2092.MOV` e `IMG_2093.MOV` (4K HLG, convertidas para BT.709). Estilo **inteiro com
  banco** (escolha da Jessica), com os diagramas da tela dividida descidos para o quadro cheio (como a série 19 motion).
- R1 "o 13º já vem na diária" (63,6 s) e R2 "intermitente de fachada" (91,5 s): `C:\tmp\videos-reels\23-reels-3\`
  (`intermitente-13-na-diaria-1.mp4`, `intermitente-de-fachada-2.mp4`), conferir.py sem avisos, -17 LUFS (picos fortes).
- Gancho: a frase forte da Dra. abre o vídeo com zoom, título no topo e carimbo, e volta depois na fala (pedido dela).
- Fatos e cortes no docstring de `producao/reels/series/23-novos-reels-3/falas.py`. Cortes jurídicos: FGTS "na diária"
  (é depositado, art. 452-A §8º), "não tem direito a férias" (§9º), "nada mais vai receber".
- Esta gravação tem o rosto baixo e perto: `DY` por Reel (-220 e -110) e textos de rosto numa linha só em y=985.
- `motor3d/clip3d.py` ganhou `livro` (lei que abre e caneta que assina) e `cofre9` (cofre de 9 s).
- Lição: o Whisper erra o tempo das palavras em até 1 s em trechos com hesitação; para cortar no meio de frase, medir o
  envelope de 50 ms do áudio (wav 16 kHz) e marcar `"fixo"`. Rodar `fala.py montar` um Reel por vez (dois em paralelo
  esgotam os 16 GB com 4K HDR).
- Banco: só o que já estava no disco (a busca no Pexels pelo Orbit precisa de SSH, bloqueado nesta sessão).
- **Versões B (17/11/2026)**, pedido da Jessica: "parece o mesmo; o vídeo 1 é o que é o trabalho intermitente, o 2 é
  estudo de caso (não chegou cliente, é fictício); mantenha os que você fez, no fim escolhemos". R3
  `o-que-e-o-intermitente-3.mp4` (70 s, abre com "hoje chegou um atendimento", comparação comum x intermitente) e R4
  `intermitente-estudo-de-caso-4.mp4` (84,7 s, capítulos o caso / as provas / a lei / o desfecho, ficha do caso, linha do
  tempo, "situação hipotética" na tela). Cortes em `falas_v2.py`; cenas `reel3`/`reel4` no mesmo `serie.py`.
  O "E o que que acontece nesse caso" do início do IMG_2093 tem "que que": a fala entra em "o trabalhador".
- **Reels de teste (17/11/2026):** pedido da Jessica "em primeiro momento, vamos postar no Reels teste, todos, e depois
  escolher 2 ou 3 para a grade". As 4 versões agendadas como Trial Reels (graduação MANUAL) para 17/11: 1B 09:30, 2B
  11:30, 1A 14:30, 2A 16:30 (`subir_testes.py`, backup `/root/orbit-backups/antes-testes-serie23-20261117-1007.sql.gz`).
  Capa = quadro do gancho (capa_ms padrão). A grade sai depois como peça nova, com a capa "Domingo com a Dra.".
- **Seção "Reels de teste" no Desempenho (17-18/11/2026, no ar desde 18/11):** pedido "precisamos de uma seção de Reels
  de teste lá, para sabermos do desempenho desses Reels" e "para os próximos". `services/desempenho.py::_reels_teste`
  lista todo agendamento `formato="trial"` dos últimos 60 dias (junta com `InstagramPost` por `platform_post_id`):
  visualizações, alcance, envios, salvos, curtidas, tempo médio, horário de Brasília e situação (agendado, aguardando
  coleta, menos de 24 h, 0 visualizações, vai bem, abaixo da meta). Meta = `teste_reels.julgar` (70% da mediana dos
  últimos 10 Reels do feed ou 3 envios + salvamentos); `views_referencia` tira os testes dessa mediana (o teste zerado
  de 27/10 puxava a meta para baixo, inclusive na liberação automática). Em 18/11 a meta calculada era 50 visualizações.
  O teste de 27/10 tem 0 visualizações também lido direto da Meta: falta conferir no app se ele foi entregue.
- **Resultado dos testes (18/11/2026):** os 4 testes de 17/11 quase não foram entregues (1A, 1B e 2B com 0 visualizações, 2A com 1;
  o de 27/10 também 0). A página da Dra. (abaixo) ganhou o número e o link de cada teste e o aviso de que a escolha fica pelo
  vídeo. Falta conferir no app por que os Trial Reels não são entregues.
- Pendente: escolher 2 ou 3 pelo desempenho dos testes; antes disso, a Dra. ainda pode escolher pela página (https://claude.ai/artifact/BjkSFXaZPJKA9GahNRJbXp, com as
  quatro); depois capa no padrão "Domingo com a Dra." e envio ao Orbit (rascunhos para dom 22/11 e 29/11 às 15h30).

- **Por que os testes não têm visualizações (investigado em 18/11/2026):** a Meta confirma 0 ou 1 visualização nos 5
  testes (inclusive o de 27/10, com 22 dias). Status da conta todo verde, opção "Teste" aparece no app, `trial_params`
  vale "para todas as versões" (changelog de 03/12/2025) e os Reels normais alcançam quem não segue (105 contas em 7 dias).
  Sem causa provada: ou o envio de teste pela API não é entregue, ou é o tipo de vídeo (todos os 5 eram gravações
  longas da Dra.). Para separar, os Reels curtos passaram a sair também como teste (abaixo).
- **Reels curtos em dobro (18/11/2026):** pedido "todos os reels curtos que ainda estão para sair, vamos jogar para reels
  teste, mas mantenha a data de publicação normal" + "é para publicar duas vezes". Cada Mito ou Lei e Flagrante agendado
  ganhou uma cópia `formato="trial"` (graduação MANUAL, título "Teste · …") às **10h do mesmo dia**; o normal das 19h
  ficou igual. 74 testes de 18/11/2026 a 09/03/2027 (o de 18/11 às 17h). Script idempotente
  `producao/reels/testes/teste_dos_curtos.py` (rodar de novo quando entrarem Reels curtos novos na grade); a cópia não
  leva `tiktok` nem `programacao`. Backup `/root/orbit-backups/antes-testes-curtos-20261118.sql.gz`.
  **Cancelado no mesmo dia (16h45, antes do 1º teste):** "se existe esse risco cancele" (o mesmo vídeo duas vezes no
  dia pode ser tratado como repetido). As 74 cópias foram apagadas por `cancelar_teste_dos_curtos.py`; os 74 Reels
  normais das 19h seguem como estavam. Não repetir a duplicação.

- **1B publicado para os seguidores (20/11/2026, 19h31):** pedido "Publique esse hoje" + "post você agora" (avisada do risco de
  vídeo repetido, já que o mesmo vídeo está no ar como teste desde 17/11; liberar o teste no app era a alternativa).
  https://www.instagram.com/reel/Df-u4sABUo1/ (id 17965152332998780), no feed, com primeiro comentário. Capa própria
  `dra-capa-2026-11-20.jpg` (`capas_dra.py`, que agora aceita rótulo por capa: "Com a Dra." por não ser domingo).
  Script `series/23-novos-reels-3/publicar_1b.py`. **Vídeo 2 (pedido de 20/11):** 2B sáb 21/11 19h30 ("amanhã, mesmo horário")
  e 2A dom 22/11 15h30 (o limbo 2/2 desse domingo segue pausado), capas `dra-capa-2026-11-21.jpg` ("Com a Dra.") e
  `dra-capa-2026-11-22-intermitente.jpg`; script `agendar_parte2.py`. Vincular os Reels (1B → 2B) só no app (a API não
  tem). `capas_dra.py`: folga maior embaixo do itálico (o "f" de "fachada" cortava); vale comparar o alcance
  do 1B com os Reels normais (60 a 75 visualizações) para ver se o Instagram tratou como repetido.

## Referências adaptadas (18/11/2026)

A Jessica mandou 16 criativos de outros perfis ("para copiar para os assuntos da Leticia"). Viraram 14 peças em
`producao/estilos/referencias-1811/` (`gerar.py`, motor do Manchete; textos em `conteudo.json`; conferência com
`pagina.py`, publicada em https://claude.ai/artifact/SajKU7DkA792SfgysRZ7ny). Copiamos só a estrutura (composição e
hierarquia), nunca logo, nome ou frase das referências.

Agendadas no Orbit no mesmo dia, a pedido da Jessica ("programe as postagens em horarios disponiveis e livres"), com
`agendar.py` + `plano_agenda.json` (rodam no container; `vagas`, `plano`, `aplicar`; idempotente pela imagem; bloco
`mover` troca de dia posts já agendados). Todas às 12h, como post do feed. O meio-dia estava ocupado até 12/03/2027,
então as duas peças de época entraram no lugar de assuntos sem data: a 12 (compra não recebida) em dom 29/11, depois
da Black Friday, e o carrossel "Casamento depois dos 70" foi para 22/03; a 09 (fim de ano) em qua 16/12, antes do prazo
da 2ª parcela do 13º, e a "Manchete: Carteira assinada" foi para 29/03. As outras 12 ficam de 13 a 27/03/2027. Backup
antes: `/root/orbit-backups/antes-referencias-1811-20261118.sql.gz`. Artes em `/media/ref-NN-*.jpg`.

## Módulo Criação: gerar conteúdo pelo painel (30/11/2026)

- **Disposição "mesa" (02/12/2026, pedido: "qual é mais produtiva?" → opção A):** `criacao/page.tsx` tem no topo assunto,
  área, Pesquisar, Gerar e a faixa de estilos (miniaturas por família, rolagem lateral). Embaixo, em tela 2xl, três
  colunas: Apuração | arte (parada) com foto | Textos e publicar. Abaixo de 2xl a arte fica parada à esquerda e a
  direita vira abas (Apuração / Textos e publicar); no celular, uma coluna. Recentes numa tira no pé. As 5 opções
  desenhadas: https://claude.ai/artifact/YAfUw8UEdZ5xgcsoEQfEm9

Pedido da Jessica: "quero que os usuários gerem os conteúdos por lá... os estilos, o design system, colocar os assuntos,
pesquisar os assuntos, tudo isso que faço por aqui". Regras dela: **módulo novo, sem mudar os que já existem**; linguagens
leves (Python, HTML/CSS e o Next.js que já existe); **sem custo novo de IA** (Gemini; Claude por API foi recusado por custo).

- **Tela `/criacao`** (menu "Criação"): assunto → Pesquisar (Tavily + resumo, base legal, ângulos, fontes) → estilo →
  Gerar peça (textos, foto do banco, arte 1080×1440) → editar textos, trocar foto/enquadramento/estilo, reescrever →
  Aprovar e agendar (usa o `PATCH /content/{id}` que já existia; entra na grade das 12h como `estatico`).
- **Código:** `apps/api/app/criacao/` (`estilos.py` catálogo com campos e limites; `arte.py` HTML → JPG com faixas
  douradas; `estudio.py` núcleo `Estudio(ia, buscador, fotos, desenhista, pasta, base_url)`; `modelos/*.html`; fontes OFL
  locais em `fontes/`), `apps/api/app/routers/criacao.py`, `apps/web/app/(app)/criacao/page.tsx`. Tocados só para ligar:
  `app/main.py` (registro da rota) e `components/app-shell.tsx` (link). Testes: `tests/test_criacao.py`.
- **Estilos no painel (47 desde 30/11/2026, pedido da Jessica: "quero todos esses estilos dentro do orbit"):** cada
  layout aprovado em `producao/estilos/` virou um modelo com campos, agrupado por família na tela: Manchete (14: os 13
  layouts + versão papel), Papel e Ouro (12: a grade de 9 + número, mito e o genérico), Palavra de Ouro (3: faixa, foto
  grande, vertical), Verbete (1), Objeto em Cena (3, estilo em teste) e Referências de 18/11 (14). Catálogo em
  `apps/api/app/criacao/catalogo/<família>.py` (tipos em `tipos.py`; `estilos.py` junta tudo e ordena), desenho em
  `modelos/<id>.html` com pedaços comuns em `_partes.html` (topo, pílula, rodapé, monograma) e `_ref.html` (base das
  Referências). Os modelos não têm nome, @ nem foto fixos da Dra.: usam a marca do cliente; onde o original tinha recorte
  (objeto sem fundo ou retrato da Dra.) o modelo usa a foto escolhida com máscara ou moldura. Prévia de todos:
  `test_todos_os_estilos_tem_modelo_e_exemplo_que_cabe` confere campos, limites e família. Fora da Criação por enquanto:
  carrossel, Reels (Flagrante, Mito ou Lei, Domingo) e os cartões antigos (frase, pergunta, mito, jornal) que já têm
  fluxo próprio. Texto entre `*asteriscos*` sai em itálico. Marca da arte vem do cliente
  (`identidade_visual.marca` ou nome do tenant sem "Advogada", e `voz.oab`): já serve para outros clientes.
- **Área Constitucional (01/12/2026, pedido da Jessica):** entrou na Criação (lista e pesquisa no STF e na
  Constituição; cada área busca no seu tribunal, em `pesquisa.TRIBUNAIS`), no Jornalista (ronda, classificação),
  no Radar, na análise do Instagram, no blog (`NOMES_AREA`) e no seed. **Publicado em 01/12/2026** (dc66fba, junto
  com os 74 estilos e a pesquisa funda; backup `/root/orbit-backups/orbit-antes-estilos-20261201.dump`); a
  `voz.areas` do tenant em produção já inclui "Constitucional". Falta só `identidade_visual.marca.retrato` (a Dra.
  escolhe a foto do fecho dos carrosséis).
- **Carrossel pelo Claude (01/12/2026):** `/criacao/montar` aceita `fotos_extras` (miolo, guardadas em
  `fotos_opcoes` para os ajustes) e o MCP `orbit_criar_peca` tem `fotos_miolo` e mostra todas as páginas numa
  prancha numerada. Relatório `docs/contexto/relatorios/2026-12-01-carrossel-pelo-claude.md`.
- **Data escolhida vendo o editorial + baixar (01/12/2026):** `services/editorial.py` + `routers/producao.py` +
  `criacao/programar.tsx`. Dia ocupado: a Jessica decide na hora ("substituir" guarda a antiga com `corpo.sem_data`,
  sem apagar; "junto" = outro horário no mesmo dia). Previsto de cada dia vem de `TenantConfig.canais.grade_semanal`.
  Download = .zip (páginas + textos.txt). Relatório `docs/contexto/relatorios/2026-12-01-editorial-e-baixar.md`.
- **Acervo oficial na Criação (01/12/2026):** a Jessica marcou num Artifact ("Acervo de estilos do feed",
  https://claude.ai/artifact/CNakWacZ7oWrw5jjrFNg6y) os estilos oficiais e pediu "todos os estilos no órbit ... com
  excelência". A Criação passou a 74 estilos em 11 famílias. Cada modelo foi portado do gerador original de
  `producao/estilos/` ou de `_saida_producao_1510/` e conferido lado a lado:
  - Manchete 15: saiu a 07 Etiqueta, que não foi escolhida; entraram celular dourado e dias de calendário, e
    `manchete_papel` virou a pergunta clara;
  - Linha diária 3: pergunta, frase e Mito ou Lei;
  - Papel e Ouro 12;
  - Palavra de Ouro 5, com o Grito A e o Grito D;
  - Verbete 1;
  - Objeto em Cena 3;
  - Referências 14;
  - Clássicos 3: frase fosca e cartões de pergunta;
  - Carrossel 11: V2 oficial, v5, v4, v3, capa com foto, contínuo A a E e dados (Escala 5x2);
  - Story 1;
  - Capa de Reels 6: Textura, Clara, Café, Dividida, Cena e Moldura Viva.

  O núcleo ganhou outros formatos. `Estilo.formato` = "vertical" (1080×1920), `paginas` (o carrossel é uma faixa de N
  páginas, que o `DesenhistaPlaywright` corta), `tipo_peca` (estatico, carrossel, story ou capa_reels; a rota grava esse
  tipo e, no carrossel, `corpo.imagens`) e `acabamento` (faixas douradas da borda; o V2, os contínuos, o Story e as capas
  têm faixas próprias). `Estudio.desenhar_peca` devolve `imagem` e `imagens`. As fotos do miolo vêm das outras opções da
  peça (`extras`), e o fecho usa `identidade_visual.marca.retrato` do cliente (sem ele, uma das fotos).

  Todos os carrosséis usam o mesmo conteúdo (formato v5: `capa_*`, `i1..i5_*`, `check1..3`, `fecho_*`, `palavra`); só a
  Escala 5x2 tem campos próprios (8 páginas de dados). Equivalências: o "v2 de outubro", o "V2 modelo" e o "contínuo V2"
  são o mesmo gerador (`car_v2`), e o v9/v10 eleitoral é o v5. Na tela, o carrossel aparece com as páginas lado a lado,
  e a capa de Reels tem "Baixar a capa" em vez de aprovar, porque não vai sozinha ao feed.

  Fora daqui: os vídeos Reels Flagrante e Mito ou Lei (motor de vídeo, próxima etapa) e o Domingo com a Dra.
  (gravação). Testes: `tests/test_criacao_formatos.py`.
- **Pesquisa funda (01/12/2026, Jessica: "esta vindo muito generico, muito mesmo"):** `app/criacao/pesquisa.py`
  (`Pesquisadora(ia, web, noticias)`, usada por `Estudio.pesquisar`). Antes era uma busca só no Tavily ("tema + lei") e,
  com o plano estourado (432), a IA resumia de memória. Agora: 3 buscas focadas no Tavily (lei só em sites
  .gov/.jus/.leg com `include_domains`; súmula/tese TST/STJ; dúvidas "posso, tenho direito, prazo, exceções") +
  Google Notícias dos últimos 180 dias (sem chave), em paralelo, cada uma pode falhar sozinha; fontes oficiais primeiro,
  sem repetir, até 14. O prompt proíbe frase genérica e exige fatos com número, prazo, requisito, exceção ou súmula,
  cada um com o número da fonte (vira link). Campos novos: `fatos`, `jurisprudencia`, `novidades`, `mitos`,
  `situacoes`, `perguntas`, `profundidade` (rasa se < 3 fatos concretos com fonte; o aviso sugere um recorte). Os
  campos antigos (`resumo`, `base_legal`, `pontos`, `cuidados`, `fontes`, `aviso`) continuam. A escrita recebe tudo e
  tem regra de usar fato concreto na arte e dois na legenda. Custo: 3 créditos do Tavily por pesquisa (antes 1).
- **Ganchos prontos e assunto curto (03/12/2026, no ar desde `dce4320`; Jessica: "pesquisar assuntos com poucas palavras, como início do
  verão, para que dê os ganchos para eu usar mesmo" + "precisa nichar a cada usuário"):** a pesquisa devolve
  `ganchos` (6 a 8: `gancho` = primeira frase até 90 caracteres, `angulo` = recorte que vira o assunto, `formato`,
  `url` da fonte) e `amplo`. Assunto com até 4 palavras (`assunto_amplo`) ganha bloco "ASSUNTO AMPLO" no prompt
  (ligar o momento ao ramo e ao público) e 1 busca a mais (`tema + consulta_padrao` do nicho: 4 créditos do Tavily).
  O prompt leva a data de hoje e o perfil da conta (`perfil_da_conta`: `redacao.quem` + `redacao.publico` do nicho do
  cliente, com o que a conta gravou em `voz["redacao"]`), então cada usuário recebe ganchos do nicho dele. Assunto amplo
  com ganchos troca o aviso de "pesquisa rasa" por "escolha um gancho". Na tela, bloco "Ganchos prontos" no topo da
  Apuração: tocar põe o ângulo no assunto e manda `gancho` no `/criacao/rascunho`; `Estudio.escrever(gancho=...)`
  acrescenta "GANCHO ESCOLHIDO" ao prompt (a peça abre com ele). Testes em `test_criacao_pesquisa.py` e `test_criacao.py`.
- **Peça guardada** como `ContentPiece` `tipo="estatico"`, `corpo.origem="criacao"`, com `imagem`, `textos`, `pesquisa`,
  `fotos_opcoes`, `avisos` (limites + `conformidade_oab` + máx. 5 hashtags; "bloqueia" trava o Aprovar). Cada redesenho é
  arquivo novo em `/media/criacao-*.jpg` e o anterior fica em `versoes_anteriores`.
- **No ar desde 30/11/2026** (API e painel na VPS). Teste real: as 5 artes saíram certas, mas a cota da Gemini estava
  esgotada (caiu na reserva OpenAI) e o Tavily respondeu 432 (limite do plano): a pesquisa saiu sem fontes, com aviso.
- **MCP do Orbit** (`apps/mcp-orbit`, pedido de 30/11: "que roda junto com o Claude"): servidor stdio (mcp 2.x) no
  computador da Jessica; o Claude da assinatura escreve e o Orbit desenha, confere, guarda e agenda, sem IA paga.
  Ferramentas `orbit_guia`, `orbit_pesquisar`, `orbit_buscar_fotos` (prancha numerada), `orbit_criar_peca`,
  `orbit_ajustar_peca`, `orbit_listar_pecas`, `orbit_ver_peca`, `orbit_aprovar_peca` (recusa se houver aviso que
  bloqueia). Usa `GET /criacao/guia` e `POST /criacao/montar` (peça com texto pronto, `corpo.autor="claude-mcp"`).
  Registrado como `orbit` (escopo user) nos perfis `.claude` e `.claude-conta-2`; login em `~/.orbit/mcp.env`
  (`ORBIT_EMAIL`/`ORBIT_SENHA`, fora do git). Instalação: `apps/mcp-orbit/README.md`.
- **Depois:** carrossel e Flagrante na Criação, editor de artes online, MCP remoto (para a Dra. usar no Claude dela).

## Painel no design system Satelis, sem cara de IA (01/12/2026, em andamento)

Pedido da Jessica: refazer as telas do painel com o método unslop (github.com/heydamir/unslop, CC BY 4.0) e o caderno
da marca **Satelis** (kit em `C:\Users\prosy\Desktop\PROJETOS\MINHA EMPRESA\kit-marca-satelis`, fora deste repositório).
Decisões dela: o painel se apresenta como **satelis | conteúdo** (assinatura de produto do caderno, rodapé "Desenvolvido
por Satelis"); só os temas **Claro e Escuro** Satelis (escuro segue o aparelho), login no tema **Linho**; e **uma tela de
cada vez**.

- **Parte 1 feita (base + login):**
  - `globals.css`: tokens do caderno, com uma ponte para os nomes do shadcn. Saíram os temas dourado, esmeralda, azul e
    violeta, junto com o seletor de bolinhas.
  - `layout.tsx`: fontes Sora, Instrument Sans, IBM Plex Mono e Cormorant (essa só no login). Título "Satelis Conteúdo"
    e favicon Satelis.
  - `theme-provider.tsx`: aparência sistema, claro ou escuro (chave `satelis-aparencia`).
  - Botão, campo, cartão, etiqueta e abas na medida do caderno: cartão sem subir nem brilhar no hover; a etiqueta ganhou
    as variantes `positivo`, `atencao`, `erro` e `marca`.
  - `app-shell.tsx`: menu de 232 px com nomes, em grupos, e o ponto cobre no item ativo. No celular, gaveta. O rodapé
    mostra o e-mail de quem entrou e o botão "Sair" (substituindo o "LB" fixo).
  - `login/page.tsx` refeito como a tela `ConteudoEntrar` do kit. Logo gerado do SVG oficial em
    `components/satelis-logo.tsx`.
- **Gotcha:** no caderno, `--accent`, `--accent-text` e `--accent-soft` são o cobre, mas o shadcn já usa `--accent`
  para o fundo do hover. Aqui o cobre se chama `--cobre`, `--cobre-texto` e `--cobre-suave` (classes `text-cobre-texto`,
  `bg-cobre-suave`). `bg-primary`/`text-primary` agora são a cor Noite (ação), não mais o dourado.
- **Gotcha:** a ponte de cores fica em `:root, [data-theme]` para que uma seção com `data-theme="linho"` recalcule as
  cores do shadcn.
- **Tela TikTok refeita (01/12/2026)** com três formas de ver, que a Jessica pediu para manter ("quero as 3 opções"):
  **Tarefas** (rascunhos do mais antigo ao mais novo, um aberto com legenda e passo a passo; fila por semana ao lado),
  **Semana** (grade só dos dias com vaga, setas entre semanas, rascunhos à direita) e **Quadro** (Para gravar →
  Para editar → Na fila → Esperando você no app → Publicado, com detalhe numa gaveta). A escolha fica no navegador
  (`tiktok-vista`).
  - Avisos no topo: envio com falha, rascunhos parados e pauta atrasada. Rascunho com "Ver vídeo"; mudar a data e tirar
    do TikTok numa janela com confirmação.
  - Código em `app/(app)/tiktok/` (`_lib/datas.ts` com teste `datas.test.mts`, `_components/comum.tsx` e
    `vista-{tarefas,semana,quadro}.tsx`). A API não mudou; a grade vem de `situacao().grade` (dia do Python, convertido
    em `gradeDaSemana`).
  - Propostas que ela viu antes: artifact https://claude.ai/artifact/E4vyC8shrg2v7KXUTYPwrp
- **Visão geral refeita (01/12/2026)**, mesclando as 3 propostas que a Jessica aprovou (artifact
  https://claude.ai/artifact/8mzYf7BiRHKLBC4mkMavq7):
  - frase do dia calculada da agenda real, faixa de números do público e agenda com a próxima publicação em destaque;
  - "Precisa de você": rascunhos do TikTok, rascunhos e ajustes com link para `/criativos?status=…` (o Estúdio agora
    lê esse filtro do endereço) e roteiros para gravar;
  - gráfico de 8 semanas (escala de 50 em 50, frase comparando com a semana anterior) e conteúdos por etapa;
  - canais em cartões, com as mesmas ações de antes (conectar, reconectar, colar token) e desconectar com confirmação;
  - "O que melhorar", com o mesmo `/dashboard/insights`.
  - Código em `app/(app)/visao-geral/_components/`. Saíram `components/motion/` (CountUp, StaggerList), que só ela
    usava.
- **Google e site (`/presenca`) refeita (01/12/2026)**, nas 7 abas, sem mudar o que fazem:
  - números em faixa (`Faixa`/`Kpi` em `presenca/_components/comuns.tsx`), com a comparação escrita
    ("+183% vs. 28 dias antes");
  - avisos e regras da OAB no padrão do caderno (`Aviso`, `ListaOab`), etiquetas de status com palavra;
  - "Sugerir com IA" virou "Sugerir texto", e as estrelinhas e a varinha mágica saíram;
  - apagar um post pede confirmação na própria tela (era `confirm()`);
  - a fila de posts mostra primeiro o que vai sair, e os publicados ficam recolhidos;
  - as tabelas longas abrem com 25 linhas e "Ver mais" (`Tabela inicial={25}`).
  - Os gráficos compartilhados com Crescimento (`crescimento/_components/graficos.tsx`) passaram a usar cobre e ganharam
    `unidade`/`rotulo` (a dica dizia "contas" para tudo).
  - O LinkedIn importa `Secao`, `TextoComOab` e `ListaOab` daqui, então já herdou o visual novo.
- **Editorial (celular da Dra., `/editorial`) refeito (01/12/2026)**, com duas formas de ver que a Jessica escolheu manter
  ("gostei do B e do C"; propostas no artifact https://claude.ai/artifact/Vb3tzs7gdPymWiCwjAHK9E):
  - **Dias:** faixa de dias e artes em grade;
  - **Feed:** as peças de hoje e dos 7 próximos dias em sequência, com Copiar legenda e Aprovar;
  - a troca fica no navegador (`editorial-vista`).
  - Agrupa por dia de verdade (`_lib/agrupar.ts`, teste `agrupar.test.mts`): antes cada pauta virava um "dia", e eram 261
    linhas em 45 dias. A tela busca todas as peças numa chamada (`listarTodasPecas`) em vez de uma por pauta.
  - Os Reels mostram `corpo.capa` ou o primeiro quadro do vídeo.
  - Saíram a barra de abas (com "Ajustes", que não fazia nada), `dia-card`, `dia-list`, `peca-card` e o tema dourado.
    `/editorial/dia` leva para `/editorial`.
  - O manifesto do app instalado passou a usar o nome e os ícones da Satelis.
- **Google e site, abas Perfil e Buscas (01/12/2026, segunda rodada):**
  - **Perfil** (`presenca/_components/aba-perfil.tsx`): prévia "Como aparece no Google", que muda enquanto se edita;
    dados organizados (categorias, horário com o dia de hoje, área sem CEP nem "Brasil" repetido); atributos em
    português e só os ligados (antes mostrava os desligados também, em inglês); serviços sem descrição marcados;
    serviços padrão do Google traduzidos; fotos por tipo, com as que faltam.
  - **Buscas** (`aba-buscas.tsx` e `_lib/buscas.ts`, teste `buscas.test.mts`): temas, faixas de posição,
    oportunidades perto do topo (cliques a mais estimados pela taxa média de cada posição), buscas na 1ª página sem
    clique, o que mudou contra os 28 dias anteriores, e a tabela completa com filtro por tema e campo de procura.
  - **API:** o Search Console passa a trazer 1000 buscas (eram 250), as dos 28 dias anteriores
    (`consultas_anteriores`) e 250 páginas. As 250 buscas antigas somavam 1.407 das 27.256 aparições: o Google esconde
    as buscas raras, então mesmo com 1000 a lista não cobre tudo.
- **Planejamento refeito (01/12/2026)**, com duas formas de ver: **Painel** (principal) e **Quadro**. A Jessica escolheu
  "C principal e B secundário" no artifact https://claude.ai/artifact/5YLoC1EeCUScmqvnEB5zKb.
  - **Painel:** números (novas, urgentes, últimos 7 dias, em produção), novas por área e por origem, Jornalista,
    3 destaques e a lista por etapa, com procura, filtro de área, "só urgentes" e 25 por vez.
  - **Quadro:** colunas por etapa, 8 por vez.
  - O detalhe abre numa gaveta, nas duas formas.
  - Código em `planejamento/_components/` (`comum.tsx`, `vista-painel.tsx`, `vista-quadro.tsx`). A API não mudou.
  - Em 01/12 eram 496 pautas novas acumuladas, 193 delas de referências importadas, com a primeira frase da notícia
    como título.
- **No ar na VPS (01/12/2026):** base, login, TikTok, Visão geral, Google e site (com Perfil e Buscas novos), Editorial e Planejamento (até `a6f8a75`); Desempenho em 02/12 (`123be10`).
- **Desempenho refeito (02/12/2026)**, versão A do artifact https://claude.ai/artifact/HqyhB6r1U7zvJNhaXdhzKu ("a seção
  Últimos 90 dias ficou perfeita, não mude; para baixo melhore, quero ver de todos os canais").
  - Topo: placar de 5 números (contam ao abrir, com variação escrita) e "Últimos 90 dias" com botões de métrica,
    barras diárias, média de 7 dias em cobre e o mês anterior sobre fundo cinza.
  - Abaixo, uma seção por canal (Site, Busca no Google, Perfil no Google, Instagram, Reels de teste, LinkedIn, TikTok,
    Blog) com barra "Ir para" presa no topo; cada seção anima quando aparece.
  - Instagram: carrossel circular dos 5 posts que mais alcançaram (pedido dela), com a capa real do post.
  - API: `consolidar` devolve também `painel`, montado pela função pura `services/desempenho_painel.montar_painel`
    (testes em `tests/test_desempenho_painel.py`). As `secoes` antigas continuam (Reels de teste ainda lê delas).
  - **Capas dos posts:** `GET /desempenho/capas?ids=` pede ao Instagram na hora (`InstagramAPI.capa`), porque o link da
    imagem vence em poucas horas; não vai para o banco. Falha num post = cartão com a legenda no lugar.
  - Front em `desempenho/_components/` (`graficos.tsx` com as peças, `topo.tsx`, `canais-google.tsx`,
    `canal-instagram.tsx`, `canais-fila.tsx`), contas em `_lib/formatar.ts` (+ teste) e CSS próprio em
    `desempenho.css`, todo dentro de `.dz`. Gotcha: o número animado é um `span` dentro de `b`; regra de `span` genérica
    no pai encolhe o número.
- **Gotcha:** com `trailingSlash: true`, o `usePathname()` vinha diferente no build e no navegador, e o menu acusava o
  erro #418 do React em todas as telas. O `app-shell.tsx` agora tira a barra final.
- **Próximas telas, uma por vez:** Criação, Aprovação, Calendário, Estúdio de criativos,
  Caderno, LinkedIn, E-mails, Crescimento (+ Auditoria), Ferramentas, Configurações
  (incluir a escolha de aparência).
- **Parte 1 publicada na VPS em 01/12/2026** (commit `4157efc`; `git pull` + `npm run build` + `cp -r out/*` para `/var/www/orbit-web`). A cópia anterior do painel está em `/root/backup-orbit-web-20261201`.
- **Planejamento → Criação (01/12/2026, no ar na VPS desde `8f3c361`):** a pauta do Planejamento vira peça.
  - O botão **"Produzir conteúdo"** abre `/criacao?pauta=<id>` (antes ia para a Aprovação, que desde `ace6699` não gera
    nada, e a pauta ficava parada).
  - A Criação lê `GET /criacao/assuntos/{id}`: assunto, área e a apuração do Jornalista já viram a pesquisa (sem gastar
    IA). O rascunho vai com `pauta_id`, a peça fica ligada à pauta e a pauta passa a "Em produção".
  - A rota agora devolve também `formatos` (pergunta/frase/carrossel sugeridos pelo Jornalista). A tela mostra os três
    e escolhe o estilo: pergunta → `manchete_papel`, frase → `feed_frase`, carrossel → `car_v2`.
  - No Planejamento, cada pauta mostra quantas peças já saíram dela e quantas foram aprovadas, com link para
    `/aprovacao?pautaId=`. "Nova peça" na Criação vira "Outra peça desta pauta".
  - Junto foram para o git as rotas `/criacao/assuntos` e `/criacao/pesquisar` guardando a pesquisa como pauta
    (estavam prontas e testadas, sem commit).
  - Pendente, se ela quiser: produzir em lote todos os formatos sugeridos (pesa na cota grátis do Gemini).
- **Prévia do modelo na Criação (01/12/2026, no ar na VPS desde `6fe11bf`, 74 prévias já desenhadas; pedido: "ver uma prévia do modelo... para não fazer imagens à toa"):**
  - `GET /criacao/estilos/{id}/previa` → `Estudio.previa()`: desenha o `exemplo` do estilo uma vez, com a marca do
    cliente e fotos de exemplo **fixas** (`app/assets/previa-foto-1..3.jpg`, Pexels), e guarda em
    `media/previa-<id>-<assinatura>.jpg`. A assinatura muda sozinha quando mudam o modelo, `_*.html`, as fotos, o
    exemplo ou a marca. No máximo 2 desenhos ao mesmo tempo (semáforo).
  - Não usar o banco de fotos na prévia: a busca genérica "woman working office" trouxe uma estátua nua.
  - Tela: miniatura em cada cartão (`apps/web/app/(app)/criacao/previa.tsx`, carrega só quando a família está aberta)
    e prévia grande com "Usar este modelo" (carrossel com setas). Com peça já gerada, tocar no cartão abre a prévia
    em vez de redesenhar direto.
  - O aviso React #418 na Criação já existia antes (não é desta mudança).
- **E-mails reorganizada (01/12/2026, no ar na VPS desde `4041bd0`):** `apps/web/app/(app)/emails/page.tsx` em três blocos.
  - **Criar:** quatro cartões.
    - *Artigo para o blog:* `POST /criacao/pesquisar` (pesquisa com fontes, guardada como pauta) e depois
      `POST /content/gerar {tipos: ["artigo"]}`, com link para revisar na Aprovação. Aprovado, vai para o blog e para a
      newsletter.
    - *Peça para o Instagram:* abre `/criacao?tema=&area=` (a Criação aceita esses parâmetros).
    - *Newsletter da semana:* mostra quantos artigos aprovados ou publicados nos últimos 7 dias vão entrar e fica
      desligada sem nenhum.
    - *Boas-vindas.*
  - **Campanhas:** abas Para revisar / Aprovados / Enviados, agrupadas em Newsletters e Sequência de boas-vindas, com
    "Arquivar".
  - **Contatos:** tabela (os 8 últimos, com "Ver todos").
- **`/content/gerar` aceita `tipos`** (1 pedido de IA por tipo em vez de 8; tipo desconhecido → 422; o Jornal só sai
  sem `tipos`). O material do prompt (`material_da_pauta`) agora inclui a base legal e os fatos com fonte da pesquisa
  da Criação.
- **Visão geral, segunda versão (01/12/2026, pedido: "mais elegante, fluida, com movimento, sem poluir"), no ar desde 02/12/2026:**
  - **Abertura** em papel quente (`bg-cobre-suave` com dois brilhos suaves), com a frase do dia em Cormorant
    (`font-editorial`), a etiqueta "Próxima às HH:MM · pronta" e o botão Ver agenda.
  - **Números em cartões:** ícone fino e número que conta até o valor. Minigráfico só no de conteúdos, com a série real
    da produção por semana. Sem "+12%" inventado: a API não tem histórico de seguidores.
  - **Agenda em linha do tempo**, com a próxima publicação em destaque e um fio cobre à esquerda.
  - **"Precisa de você"** em linhas clicáveis, com ícone, seta e o total de ações.
  - **Produção:** as barras crescem da base, e ao passar o mouse aparecem os valores da semana. Também mostra o total
    produzido.
  - **Etapas:** a rosca em tons de cobre (`color-mix` com o fundo do cartão) se desenha ao aparecer, e passar o mouse
    destaca a etapa.
  - **Canais:** cartões sobem 2 px no hover.
  - **"O que melhorar":** cartão quente com ilustração.
  - **Movimento** em `_components/movimento.tsx` (`Revelar`, `Contador`, `useApareceu`): uma entrada por bloco, só
    `transform` e `opacity`, `--ease-out` (novo token em `globals.css`, junto com `--ease-in-out`), nada acima de
    0,9 s, e tudo desligado com "reduzir movimento".
  - **Skills novas no projeto** (MIT, de `emilkowalski/skills`, commit `cdc447a`): `animate`, `choreograph`,
    `review-animations` e `find-animation-opportunities`. A `design-taste-frontend` (`leonxlnx/taste-skill`) foi
    avaliada e recusada: é para sites de vitrine e instala um gancho que roda Node ao fim de cada resposta.

- **Visão geral, terceira versão (02/12/2026, no ar desde `6d62272`; pedido: "disposição, alinhamento,
  fontes e tirar a cara de IA", skills unslop + impeccable):** as duas linhas principais com a mesma divisão
  (conteúdo | 380 px); números numa faixa só (saíram os 5 cartões com ícone e o minigráfico); à direita "Precisa de você"
  + "O que melhorar"; títulos sem ícone, peso 500; situações em texto com ponto em vez de pílula; canais em linhas num
  canais em cartões, 3 por linha (escolha dela entre 3 opções; a versão em linhas não agradou). Relatório:
  `docs/contexto/relatorios/2026-12-02-visao-geral-alinhamento.md`.
- **Fontes do painel: padrão "Imprensa clássica" (02/12/2026, escolha da Jessica para TODAS as telas: "Esse é o
  padrão"):** **Libre Franklin** na interface inteira (títulos, textos, números e horários; `font-sans`, `font-display`
  e `font-mono` apontam para ela em `globals.css`, com algarismos tabulares) e **Libre Caslon Text** nas frases
  editoriais (`font-editorial`: frase do dia, total da Produção, títulos do login; só pesos 400/700, então
  `font-normal`). **Cormorant Garamond** só no logotipo (`font-marca`, `components/satelis-logo.tsx`). Chaves de API
  em `font-codigo` (mono do sistema). Saíram Sora, Instrument Sans e IBM Plex Mono do kit Satelis: a impeccable
  (`new-work.md`) lista Instrument Sans, IBM Plex e Cormorant como escolhas típicas de IA. O painel deixa de seguir o
  kit Satelis nas fontes; as cores continuam as do caderno. Comparação no artifact
  https://claude.ai/artifact/Xtti1F1iYc4HTcoTrfgqNa.
- **Logotipos das redes (02/12/2026):** cartões de Canais com os desenhos oficiais em uma cor
  (`visao-geral/_components/marcas.tsx`, Simple Icons 9.21.0, CC0).

- **Cache do painel (02/12/2026, no ar):** o nginx do `orbit-web` não mandava `Cache-Control`. Depois de um deploy, o
  Chrome entregava o `index.txt` antigo, e o Next 15 abria o `.txt` cru (`doMpaNavigation` quando o build id não
  bate). Correção (`deploy/vps/nginx-orbit-web.conf`): HTML e `.txt` com `no-cache`, `/_next/static/` imutável, e
  `/x/index.txt` sem o cabeçalho `RSC` redireciona para `/x/`. Backup: `/root/orbit-web.nginx.bak-20261202-121036`.
  Relatório: `docs/contexto/relatorios/2026-12-02-cache-do-painel.md`.
- **Programação Editorial (02/12/2026, no ar desde `6d62272`, publicada junto com a Visão geral a pedido da Jessica; pedido: juntar Estúdio de criativos +
  Calendário "para não precisar de dois módulos", nome escolhido por ela):** `apps/web/app/(app)/programacao/` substitui
  Aprovação, Calendário editorial e Estúdio de criativos (um item só no menu). Vistas em `?visao=`: `semana` (entrada:
  "Esperando você" + 7 dias com feed, vagos da grade semanal, blog/e-mail e "+ planejar"), `aprovar` (fila com J/K/A,
  `?pautaId=` do Planejamento), `mes` (calendário + peças para aprovar com data), `perfil` (grade do Instagram, antigo
  `calendario/grade-instagram.tsx`) e `acervo` (busca + situação + formato; `?status=`). Painel único da peça em
  `detalhe.tsx` (aprovar, pedir ajuste, mudar data com o `Programar` de `criacao/programar.tsx`, baixar). Dados em
  `dados.ts` (`usePecas`) e `agendamento.tsx` (`useAgendamentos`, `montarDias`). `/aprovacao`, `/calendario` e
  `/criativos` só redirecionam (`components/redireciona.tsx`). Sem mudança na API.

- **Editorial unificado na Programação Editorial (02/12/2026):** o item Editorial saiu do menu. O painel da peça da
  Programação (`programacao/detalhe.tsx`) ganhou o que era só do Editorial: legenda e primeiro comentário editáveis
  (salvam ao sair do campo) e "Marcar como postado" nas aprovadas. `/editorial` e `/editorial/dia` redirecionam para
  `/programacao/?visao=semana`. O grupo `app/(editorial)` foi removido; `uploadMidia` foi para `lib/midia.ts`.
  Relatório: `docs/contexto/relatorios/2026-12-02-editorial-unificado.md`.

- **Programação Editorial mais leve (02/12/2026, no ar, junto com o Editorial unificado):** abria baixando ~3 MB sem compressão (`/content` inteiro e `/pautas`
  com a apuração de 845 pautas). Agora a API comprime respostas acima de 1 KB (`GZipMiddleware` em `app/main.py`; o
  nginx só comprimia HTML) e há `GET /pautas/titulos` (id, título, área), usado pela Programação. Relatório:
  `docs/contexto/relatorios/2026-12-02-programacao-mais-leve.md`.

- **Reprovar e Pedir ajuste pela Criação (02/12/2026, no ar):** na Programação, "Reprovar" usa o status `rejeitado` (a API
  tira da agenda) com motivo em `corpo.reprovacao`; fica no Acervo, em "Reprovadas", com "Voltar para aprovação".
  "Pedir ajuste" de peça da Criação abre `/criacao/?peca=<id>` (`GET /criacao/{id}`), onde "O que corrigir?" chama
  `/criacao/{id}/reescrever` com `pedido`: a IA corrige em cima do texto atual, `ajuste` volta para `rascunho` e o
  pedido fica em `corpo.ajustes`. Peças de fora da Criação seguem com o pedido escrito. Relatório:
  `docs/contexto/relatorios/2026-12-02-reprovar-e-ajuste-na-criacao.md`.

## Orbit multicliente (desde 02/12/2026)
Regra da Jessica: **cada cliente é uma conta separada e nada se mistura** (dados, marca, estilos, logins, documentos).
Este repositório é o produto Orbit e o projeto da Dra. Letícia: **nada específico de outro cliente fica aqui**. O que
é de cada cliente fica no projeto dele e na conta dele no Orbit, e o trabalho de um cliente é feito no projeto do
Claude daquele cliente, com o login dele (MCP `orbit` por pasta, `ORBIT_CREDENCIAIS`).
- **Ramo:** `app/nicho.py` concentra o que muda por ramo (`juridico`, `estetica`, `software`; `Tenant.nicho`):
  regras do prompt, pesquisa, conferência que bloqueia a aprovação e redação do Jornalista. Regras de um cliente vão em
  `TenantConfig.regras_compliance` dele (`frases_proibidas`, `termos_atencao`). Ramo desconhecido cai no jurídico.
- **Administradora:** `User.role = "admin"` escolhe o cliente pelo cabeçalho `X-Cliente` (`core/deps.py`; a troca vale
  só no pedido e nunca é gravada; cliente comum recebe 403). Seletor no menu (`components/seletor-cliente.tsx`).
  Painel `/administracao` (`app/routers/admin.py`, `app/services/painel_admin.py`): clientes (novo entra vazio e
  desligado), usuários e senhas geradas, volume do mês e horas (`app/services/uso.py`: janelas de 5 min por pessoa e
  cliente; canal "claude" pelo User-Agent `orbit-mcp`; `horas_lancadas` para trabalho fora do Orbit).
- **Modelos de arte da conta (03/12/2026):** os modelos do código (`app/criacao/catalogo`, `modelos/*.html`) são os
  da advocacia. Cliente de outro ramo guarda os seus na conta (`estilos_conta`, `app/criacao/estilos_conta.py`):
  definição (campos, limites, formato `feed45` 1080×1350 / `feed` / `vertical`, páginas, tipo) + desenho Jinja rodado
  em caixa de areia, sem acabamento dourado. Rotas `PUT`/`DELETE /criacao/modelos/{id}`; MCP `orbit_salvar_modelo`
  (devolve a prévia) e `orbit_apagar_modelo`. Migração `d9f1b3c5e7a9`. No ar desde 03/12/2026. O desenho pode escolher a
  composição de cada página por um campo de texto (`{% if t.p2_tipo == ... %}`), o que serve de motor de carrossel.
- **Marca do cliente:** `GET`/`PUT /marca`, gravada pelo projeto do próprio cliente (MCP `orbit_salvar_marca`).
- **Cliente vindo de outro projeto:** `POST /producao/importar` (`services/importacao.py`), idempotente por
  `origem_id`. Com `canais.publicacao_pelo_orbit`, o futuro e automático fica "pronto"; manual e passado ficam fora
  da fila; o que o Orbit publicou nunca volta. O publicador posta a arte importada como está, stories só com
  `canais.stories_automaticos` (os "prontos" da Letícia seguem à mão) e o local vem de `canais.instagram_location_id`
  (o global do servidor é o endereço da Letícia e só vale para a advocacia).
  - **Criação de fora vai para "Para aprovar" (03/12/2026, "toda a criação vá para lá"):** situação `para_aprovar`
    grava a peça como `rascunho` (fila Aprovar), sem agendamento. Aprovada no Orbit, `agendar_conteudo_aprovado` usa a
    data e hora do projeto de origem (a grade de Reels da advocacia não vale para peça importada) e fica "pronto" só
    com `publicacao_pelo_orbit` e sem `publicacao_manual`. Reimportar nunca desfaz decisão (aprovada, publicada ou
    reprovada: `acao: "mantida"`); com alteração pedida, volta para a fila só quando chega refeita.
- **Ainda jurídico no código:** `/content/gerar`, e-mails/newsletter, Google (presença), LinkedIn, blog e datas
  editoriais. Revisar antes de ligar esses canais para cliente de outro ramo.

## Conexões no cliente certo (03/12/2026)
- O `state` do OAuth (Instagram, Google, LinkedIn, TikTok) leva usuário **e cliente** (`?cliente=` no início, vindo do
  seletor); antes, conexão feita pela administradora caía na conta do login (Letícia). O Google da Rafa, gravado
  por engano na Letícia, foi movido para a Rafa; **a Letícia precisa reconectar o Google** (posts a partir de 07/12).
  Relatório: `docs/contexto/relatorios/2026-12-03-conexao-google-no-cliente-certo.md`.
- **Google e site em nome do cliente da conta (04/12/2026, publicado; respostas com SEO em `347f827`):** as sugestões por IA
  (resposta a avaliação, descrição do perfil, post) tinham a voz da advocacia escrita no código (`VOZ` em
  `services/gestao_google.py`) e saíam "Dra. Letícia" em qualquer conta. Agora `quem_escreve(nicho, nome, registro)`
  monta a voz pelo cliente da conta (`_quem` em `routers/presenca.py`: `marca_do_cliente` + `nicho_de`). A conferência
  antes de publicar (resposta, perfil, post e o job de posts em `central_google.publicar_post`) usa as regras do ramo do
  cliente (`nicho.verificar`); sem `verificar`, continua a OAB. Painel: textos "da Dra."/"da OAB" e o site da Letícia
  como reserva saíram da tela de Google e site.
  Depois, no mesmo dia, as respostas a avaliações deixaram de ser genéricas:
  - `quem_escreve(..., voz=)` usa `principios`, `frases_exemplo` e `proibicoes` do `TenantConfig.voz` da conta;
  - `sugerir_resposta(..., perfil=, ja_publicadas=)` responde ao comentário (sem a tradução do Google);
  - SEO local: "profissão em cidade" ou o bairro citado, uma vez; o serviço entra só se a pessoa o citou;
  - não repete as respostas já publicadas.
- **Melhorias e Buscas do Google por cliente (04/12/2026, no repositório):** a aba Melhorias da Rafa mostrava páginas
  do site da Letícia (`lp/calculadora-13-salario.html`, `bio/index.html`), "tom da Dra.", link com utm quebrado
  (`https://vercel.app/...`) e "3º" como erro de digitação. Causas e correções:
  - `central_google._site_padrao(dominio)`: o SFTP da hospedagem só é lido para o cliente cujo domínio é
    `settings.BLOG_SFTP_DOMINIO` (padrão `advogadaleticiabarros.com.br`); vale para a checagem do site e para
    "artigo no ar" dos posts. `diagnosticar` também descarta checagem de site de outro domínio (coleta antiga).
  - `presenca_google.dominio_raiz`: site em plataforma (`*.vercel.app`, `netlify.app`, `github.io`...) usa o endereço
    inteiro (`rafaeladiniz.vercel.app`), senão Analytics e Search Console procuram "vercel.app".
  - `diagnostico_presenca.diagnosticar(painel, hoje, cliente)`: recebe o `QuemEscreve` da conta; OAB, "escritório",
    LegalService e "caso encerrado" só para conta jurídica; teste mensal nas IAs com perguntas tiradas do Perfil do
    próprio cliente (profissão, cidade, serviços), sem a lista fixa da Letícia nem o link do plano dela.
  - Aba Buscas: `classificador(cliente, perfil)` em `presenca/_lib/buscas.ts`; nome vem do cliente, temas jurídicos só
    para conta jurídica (os outros agrupam pelos serviços do Perfil), região pela cidade do Perfil. A API devolve
    `cliente: {nome, juridico}` em `/presenca`.
  - Relatório: `docs/contexto/relatorios/2026-12-04-melhorias-google-por-cliente.md`.

### LPs e páginas (04/12/2026)
Menu Canais → **LPs e páginas** (`/paginas`): páginas do site do cliente para abrir com um clique. A lista fica na conta
de cada cliente, em `canais.paginas` da marca (`{site, lista:[{grupo,titulo,endereco,nota}]}`), editada na própria tela
em texto (`Grupo | Título | /endereco/ | nota`). Nunca pôr a lista de um cliente no repositório. Lógica em
`apps/web/lib/paginas.ts` (teste `paginas.test.mts`). Relatório: `docs/contexto/relatorios/2026-12-04-secao-lps-e-paginas.md`.
- **Criação: Postar agora e gancho + estilo (07/12/2026):** botão "Postar agora" (`POST /criacao/{id}/postar-agora`,
  `instagram_publisher.publicar_agora`): aprova se preciso e publica na hora; agendamento fica `publicando` durante o
  envio (o robô não pega) e volta à data anterior se o Instagram recusar. Gancho e estilo são escolhas independentes
  (faixa "Sua escolha"; digitar o assunto não desmarca o gancho; "Gerar nova com esta escolha" com peça aberta); a IA
  usa o gancho literal no 1º campo do estilo. **No ar desde 07/12/2026.** Relatório: `docs/contexto/relatorios/2026-12-07-criacao-postar-agora-gancho-estilo.md`.

## Formato Notícia na Criação (08/12/2026)
- Família nova **Notícia**: `noticia_agora`, `noticia_recorte`, `car_noticia_agora` e `car_noticia_recorte` (5 páginas),
  mais `story_noticia` na família Story.
- Serve para fato do dia, decisão judicial ou lei nova. Detalhes em `docs/ESTILO_NOTICIA.md`.
- Os carrosséis de notícia têm 5 páginas: o teste de formatos aceita 5 só para essa família.


## Aniversariantes (09/12/2026)
- Menu **Relacionamento → Aniversariantes** (`/aniversariantes`): equipe, empresa (data de fundação), clientes,
  parceiros e outros, por conta. Tabela `aniversariantes` (migração `e1a3c5b7d9f2`), rotas `/aniversariantes`
  (listar, criar, editar, apagar, `POST /importar` com lista colada `Nome | categoria | dd/mm[/aaaa] | contato | obs`).
- Lógica de datas em `services/aniversarios.py` (29/02 vira 28/02 em ano comum; "hoje" no fuso de Brasília); tela usa
  `lib/aniversarios.ts` (faixas, mensagem pronta neutra para qualquer ramo, link do WhatsApp). Visão geral mostra a
  faixa "Aniversariantes da semana" quando há alguém nos próximos 7 dias.
- Dados pessoais: só no banco da conta; nunca no repositório. Testes: `tests/test_aniversarios.py`, `lib/aniversarios.test.mts`.

## Prova social das avaliações do Google (09/12/2026)

- Pedido da Jessica: "botão de produzir prova social" para todos os perfis, no feed ou nos Stories, na identidade de
  cada conta. Nome na arte: primeiro nome + inicial.
- **Onde fica o botão:**
  - na Criação, painel "Prova social" (`criacao/prova-social.tsx`);
  - na tela Google e site, link "Produzir prova social" em cada avaliação de 4 ou 5 estrelas, que abre
    `/criacao?avaliacao=<name>`.
- **API:** `GET /criacao/prova-social/avaliacoes` e `POST /criacao/prova-social`. O texto vem do último painel Google
  guardado, nunca da tela.
- **Módulo:** `app/criacao/prova_social.py` com o modelo `modelos/prova_social.html`. Cores e fontes saem de
  `identidade_visual`; `identidade_visual.prova_social` fixa as cores à mão.
- **Depoimento intocável:** a rota de redesenhar ignora `depoimento/autor/nota/quando`, e reescrever refaz só a legenda.
- **Advocacia (OAB, Prov. 205/2021):** a peça é feita, mas `conferir` marca "bloqueia" e ela não pode ser aprovada.
- Testes em `tests/test_prova_social.py`. Relatório: `docs/contexto/relatorios/2026-12-09-prova-social-google.md`.

## Inspirações (14/12/2026)

- **No ar desde 14/12/2026**, junto com a prova social e as regras de foto por ramo.
- Menu **Produção → Inspirações** (`/inspiracoes`): catálogo de estilos de vídeo de cada conta, com prévia, ficha e o
  botão "Copiar pedido" (nome + descrição completa + referência; o assunto fica por último para completar).
- **Quem cadastra é o Claude do projeto do cliente**, pelo MCP: `orbit_listar_inspiracoes`, `orbit_salvar_inspiracao`
  (ficha + MP4 de até 900 KB) e `orbit_apagar_inspiracao`. A Jessica manda inspirações todo dia. Nada de catálogo de
  cliente no repositório.
- Tabela `inspiracoes` (migração `f3b5d7e9a1c4`), rotas `/inspiracoes`. A prévia fica **no banco**, não em `/media`:
  `/media` abre sem login e os vídeos são de outros perfis. O limite de 900 KB vem do 1 MB padrão do nginx.
- Texto do pedido e filtros em `apps/web/lib/inspiracoes.ts` (teste `inspiracoes.test.mts`); API em `tests/test_inspiracoes.py`.

## Vozes e efeitos (15/12/2026)

- Menu **Produção → Vozes e efeitos** (`/sons`): biblioteca de áudio de cada conta. Cada voz e cada efeito tem botão
  de ouvir, quando usar, crédito, licença e fonte, e um botão para copiar o pedido.
- Mesmo molde das Inspirações. Tabela `sons` (migração `a5c7e9b1d3f6`); o áudio (MP3, OGG ou WAV, até 900 KB) fica no
  banco e só toca com login. O Claude do projeto do cliente cadastra pelo MCP (`orbit_listar_sons`, `orbit_salvar_som`,
  `orbit_apagar_som`), sempre com licença livre. O conteúdo de cada cliente fica no projeto dele, nunca aqui.
- Testes: `tests/test_sons.py` e `lib/sons.test.mts`.

## Auditoria de marca e rebranding 2027 (21/12/2026)

- Pedido: analisar o projeto inteiro da Dra. com as skills de marca (`brand-building-skills`) e "rever as aparências, as
  cores, está tudo muito escuro, sem texturas, não está atrativo, rever tudo para o ano que vem".
- Resumo e decisões pendentes: `docs/AUDITORIA_DE_MARCA_2026-12.md`.
- Ficha da marca para as skills: `.agents/brand-context.md`.
- Versão completa (artefato privado): https://claude.ai/artifact/5RP7taskcb6JgXN1epEbr2.
- Diagnóstico: o alcance por post caiu com 2 posts por dia; 25 das 52 capas de 25/11 a 21/12 são escuras; a regra do
  feed claro não chegou aos carrosséis nem ao Flagrante.
- Proposta: reposicionamento com renovação visual (rota A "Papel vivo" + C "Dra. em cena"; B "Luz capixaba" em teste).
- **Nada aplicado.** O que está agendado continua igual até a Dra. decidir.

## Roteiros e editorial de Reels 2027 (22/12/2026)

- Menu **Produção → Roteiros** (`/roteiros`): roteiro e copy de cada Reels, com filtro por mês e série, cópia do roteiro
  (para a Dra. gravar ou para a edição) e da legenda com o primeiro comentário, e andamento (rascunho, aprovado,
  produzido, publicado). Gravar texto diferente do aprovado volta o roteiro a rascunho; a API recusa mais de 5 hashtags.
- Tabela `roteiros` (migração `b7d9f1a3c5e8`), rota `routers/roteiros.py`, conector `orbit_listar_roteiros`,
  `orbit_salvar_roteiro` e `orbit_apagar_roteiro`. Testes: `tests/test_roteiros.py`, `lib/roteiros.test.mts` e o teste
  do MCP.
- Conteúdo: 50 Reels de 02/01 a 28/02/2027 no visual 2027, em `producao/editorial-2027/` (envio com `enviar.py`).
  Detalhes e pendências em `docs/EDITORIAL_REELS_2027_JAN_FEV.md`. Nada agendado: os Reels antigos seguem na agenda até a
  Jessica aprovar os novos.
- **No ar desde 22/12/2026:** publicado na VPS e os 50 roteiros enviados à conta da Letícia (todos em rascunho).

## Natal 2026 no visual 2027 (24 e 25/12/2026)
- 9 opções de post de Natal (árvore em foto, presente com fita e lacre, palavra NATAL, 3 com árvore clássica desenhada
  em `arvore.js` e 3 com presépio: 2 em foto do Pexels e 1 em silhueta de ouro, `presepio.svg`) e Stories/status do
  WhatsApp de cada uma, claras, com o selo da Dra.: `producao/natal-2026/` (gerador `gerar_natal.py`, artes em `pecas/`).
- Conferência: https://claude.ai/artifact/YEYJymCR7vNSzv72YSYLVE. Nada no Orbit nem agendado até a escolha delas.
- Relatório: `docs/contexto/relatorios/2026-12-24-natal-2026-criativos.md`.

## Licença da Satelis Central (22/12/2026)
- A Jessica quer vender a Orbit por assinatura pela Satelis Central (https://central.satelis.tech, produto `orbit-mkt`) e escolheu "a Central manda".
- `apps/api/app/services/licenca_satelis.py` (testes em `tests/test_licenca_satelis.py`): na subida e a cada 15 min (job `job_licencas` no agendador), copia da Central o estado dos clientes cadastrados lá, ligados pelo **endereço = slug do tenant**.
  - `ativo` desliga em bloqueado ou cancelado.
  - Cliente que a Central bloqueou fica só para consulta: `get_current_user` recusa as gravações com 403 e o aviso da Central.
  - A administradora continua livre.
- Cliente fora da Central não muda. Exemplo: o tenant `prosystem` já era inativo e continua entrando como antes.
- Os bloqueios ficam na memória do processo. Se a API reiniciar com a Central fora do ar, o cliente bloqueado volta a gravar até a Central responder; o `ativo` continua desligado.
- **Liga só com `SAAS_LICENCA_PRODUTO_CHAVE` no `.env` da API na VPS** (gerada na Central: Assinaturas → Orbit Marketing → Editar produto → Gerar chave do sistema). Sem ela, nada roda.
