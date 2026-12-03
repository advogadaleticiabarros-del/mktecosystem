# Conexões (Google, Instagram, LinkedIn, TikTok) gravadas no cliente certo — 03/12/2026

## Pedido
Jessica: "não estou conseguindo conectar no Google da Rafaela".

## Feito
- **Causa:** o login das plataformas (OAuth) é navegação de página inteira, sem o cabeçalho `X-Cliente`. O `state`
  levava só o usuário, e o retorno gravava a conexão em `user.tenant_id`. A Jessica (administradora, conta de origem
  = Letícia), com a Rafa aberta na tela, conectou duas vezes hoje: as duas gravaram o Google **da Rafa na conta da
  Letícia**, apagando o acesso Google antigo da Letícia. A Rafa continuava "não conectada".
- **Código:** `apps/api/app/routers/integracoes.py` ganhou `_quem_conecta` (início: token + `?cliente=`) e
  `_dono_do_state` (retorno): o `state` (30 min) leva usuário e cliente, com a mesma regra de `get_current_user`
  (só a administradora escolhe outro cliente; cliente comum recebe 403). Vale para Instagram, Google, LinkedIn e
  TikTok. `state` antigo sem cliente continua valendo para a conta do login.
  Front: `visao-geral/_components/canais.tsx` manda `&cliente=` com o cliente do seletor.
- **Produção (banco):** backup `/root/orbit-backups/antes-google-rafa-20261203.sql.gz` (tabelas
  `social_connections` e `social_metrics`); a conexão `google_business` do perfil "Rafaela Diniz Esteticista" foi
  movida do tenant `leticia-barros` para `rafaela-diniz`.

## Verificado
- Testes novos em `apps/api/tests/test_integracoes_google_business.py` (administradora conecta no cliente aberto;
  cliente comum não conecta em outra conta): falharam antes, passam depois. Suíte da API: 481 passaram.
  `tsc --noEmit` do web sem erros.
- Banco: Rafa com `google_business` ativo; Letícia sem conexão Google.
- Métricas Google da Letícia dos últimos 3 dias são todas do perfil dela (troca ocorreu depois da coleta das 06h UTC).
- Nenhum post do Google da Letícia saiu no perfil da Rafa (todos os publicados têm o local dela).
- **Não verificado:** deploy do código na VPS (não feito nesta sessão); painel da Rafa atualizado com dados reais.

## Decisões e porquês
- Mover a linha em vez de pedir nova conexão da Rafa: o acesso gravado é do Google dela, autorizado por ela.
- O acesso Google antigo da Letícia não tem como voltar (foi sobrescrito): precisa reconectar.
- Sem a nova conexão, os posts do Google da Letícia ficam com erro (o envio busca a conexão pelo cliente do post);
  não vão para outro perfil.

## Pendente
- **Reconectar o Google da Letícia antes de 07/12** (próximo post agendado): Jessica, com a Letícia aberta, entrando
  com a conta Google do perfil dela. Funciona mesmo antes do deploy (a Letícia é a conta de origem dela).
- Push + deploy da correção na VPS (API e web) para as próximas conexões de outros clientes: Jessica autoriza.
- Até o deploy: **não conectar nenhum canal com outro cliente aberto** (cairia na conta da Letícia de novo).

## Próxima sessão
Confirmar a reconexão da Letícia (`social_connections` com `google_business` em `leticia-barros`) e depois
"Atualizar agora" no `/presenca` de cada uma. Skills: `contexto-orbit`.
