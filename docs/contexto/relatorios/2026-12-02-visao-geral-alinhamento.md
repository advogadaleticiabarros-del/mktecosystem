# Visão geral: disposição, alinhamento e fontes (02/12/2026)

## Pedido
"Vamos melhorar a disposição dessa tela, alinhamento, fontes e tirar a cara de IA; use alguma skill.sh para fazer isso
mas junto com a que já usamos." Veio com um print da Visão geral publicada (`16ff595`).

## Feito
- Skills: **unslop** (a que já usamos no painel Satelis) + **impeccable** (skills.sh; usada a referência `craft-floor`
  e o `detect`).
- `apps/web/app/(app)/visao-geral/page.tsx`:
  - as duas linhas principais usam a mesma divisão (`LINHA`: conteúdo | 380 px), então as bordas batem;
  - à direita, "Precisa de você" e "O que melhorar" empilhados, o que fecha o buraco que ficava embaixo das pendências;
  - os 5 cartões com ícone e o minigráfico viraram uma faixa só, com células separadas por fio (rótulo, número, período);
  - títulos dos painéis sem ícone, Sora 16 px peso 500, contagens em texto discreto (sem pílula);
  - "O que melhorar" sem a ilustração de barras e sem fundo quente;
  - "Canais conectados" virou o painel "Canais", com um canal por linha.
- `_components/agenda.tsx`:
  - abertura sem os brilhos radiais, com a frase em Cormorant numa linha só no computador;
  - "Próxima às 12:00, pronta" em texto com ponto;
  - situação da agenda em texto ("Pronto" discreto, só erro e publicado com cor), sem a borda cobre de 3 px;
  - pendências sem ícone em círculo, com o número alinhado à direita numa coluna.
- `_components/producao.tsx`: pesos 600 → 500, legenda das etapas em colunas fixas, rosca em cima da legenda no
  computador; `Minigrafico` removido (não era usado em mais nenhum lugar).
- `_components/canais.tsx`: cartões viraram linhas (nome e conta | números | situação | ações), situação com ponto em
  vez de pílula, sem o hover que levantava o cartão. As ações (conectar, colar token, desconectar com confirmação) são
  as mesmas.

- Correção (`4b99003`): `app/layout.tsx` não carregava a Sora no peso 500, e os títulos e números novos caíam para 400.
  Agora carrega 400, 500 e 600.

- Fontes no painel todo (`6d62272`, pedido: "ótimo, faça as alterações suba para VPS"): 44 títulos em 26 arquivos
  passaram de Sora 600 para Instrument Sans 500 (`font-sans font-medium`), incluindo o `CardTitle` de
  `components/ui/card.tsx`; números (`tabular-nums`) e título da página continuam em Sora; o total da Produção em
  Cormorant 44 px.
- Canais (pedido: "na seção de Canais não gostei muito do jeito que está"; ela escolheu "Cartões em grade" entre 3
  opções): voltaram a ser cartões, 3 por linha no computador (2 no tablet, 1 no celular), mesma altura, com o número
  grande em cima e as ações no pé. Saiu o painel em volta (cartão dentro de cartão). Canais sem números mostram uma
  frase curta (LinkedIn, Site).
- Logotipos nos Canais (pedido: "incluir os logotipos originais das redes"): `_components/marcas.tsx` com os desenhos do
  Simple Icons 9.21.0 (CC0) em uma cor (Instagram, Google, LinkedIn, TikTok, Search Console); E-mail segue com o
  envelope. Conectado em `text-ink`, desconectado apagado. No repositório, ainda não publicado.
- Fontes (pedido: "a fonte ainda me parece muito IA"): as 4 vêm do kit Satelis (`4157efc`); a impeccable
  (`new-work.md`) lista Cormorant, IBM Plex e Instrument Sans como escolhas típicas de IA. Opções para ela escolher no
  artifact https://claude.ai/artifact/Xtti1F1iYc4HTcoTrfgqNa: Atual, A Redação (Schibsted Grotesk + Source Serif 4,
  recomendada), B Imprensa clássica (Libre Franklin + Libre Caslon), C Do sistema.
- Ela escolheu "B · Imprensa clássica para todas as telas - Esse é o padrão" e aprovou os logotipos ("pode subir
  tudo"). `app/layout.tsx` carrega Libre Franklin (`--font-franklin`), Libre Caslon Text (`--font-editorial`) e
  Cormorant só para o logotipo (`--font-marca`); `globals.css` aponta sans/display/mono para a Franklin e cria
  `.font-codigo`; frase do dia ajustada para 34 px (a Caslon é mais larga).

## Verificado
- `tsc` passou; `impeccable detect` na pasta não achou nada.
- Prints com Playwright (Python) no `next dev`, com a API simulada (números do print dela): 1600 claro, 390 celular,
  1440 escuro. O único erro na página é o aviso de hidratação de uma camada acima da tela, que já existia.
- `npm run build` passou no computador e na VPS.
- **Publicado na VPS** em 02/12/2026 (`6d62272`, junto com a Programação Editorial, a pedido dela). Backup do painel
  anterior: `/root/backup-orbit-web-20261202-131129`. `/visao-geral/`, `/programacao/`, `/aprovacao/` e `/login/`
  respondem 200, e o código no ar tem as mudanças.
- Canais em cartões publicados em 02/12/2026 ("pode publicar"), commit `c59a99e`. Backup anterior:
  `/root/backup-orbit-web-20261202-132137`. `/visao-geral/` responde 200.
- Fontes Imprensa clássica + logotipos publicados em 02/12/2026 ("pode subir tudo"), commit `75de1cb`. Backup anterior:
  `/root/backup-orbit-web-20261202-134429`. `/visao-geral/`, `/login/` e `/configuracoes/` respondem 200 e o CSS no ar
  carrega a Libre Franklin. Prints locais conferidos: Visão geral, Canais com logotipos e login.
- Não verificado: a tela logada com os dados reais; as outras telas só pela montagem (mesma base de fontes).

## Decisões e porquês
- Mantido o que ela aprovou na versão anterior: papel quente na abertura, frase em Cormorant, linha do tempo, rosca,
  movimento de entrada.
- Minigráfico tirado: repetia a série do gráfico de produção logo abaixo, e o unslop o trata como enfeite.
- Seguidores sem histórico na API, então o detalhe é "no perfil", sem variação inventada.

## Pendente
- Abrir a Visão geral e a Programação logada e conferir com os dados reais.

## Próxima sessão
- Conferir logada; ajustes visuais com as skills `unslop` e `impeccable`. Para voltar atrás, copiar o backup de volta
  para `/var/www/orbit-web`.
