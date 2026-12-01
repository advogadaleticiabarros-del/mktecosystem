# Tela TikTok refeita, com três formas de ver

## Pedido
- "Vamos melhorar essa tela https://orbit.advogadaleticiabarros.com.br/tiktok/ Deixar mais funcional, mais bonita".
- Depois: "me dê 3 versões em artefato para que eu possa escolher". As versões estão no artifact
  https://claude.ai/artifact/E4vyC8shrg2v7KXUTYPwrp.
- Por fim: "quero as 3 opções, para poder ver das 3 formas, coloque pra mim".

## Feito
- `app/(app)/tiktok/page.tsx` ganhou um seletor de visão no cabeçalho: Tarefas, Semana e Quadro. A escolha fica salva no
  navegador.
- `_components/comum.tsx` reúne o que as três visões compartilham:
  - tipos, avisos e resumo em números;
  - passo a passo de como publicar pelo app;
  - ações do rascunho: copiar legenda, ver vídeo, já publiquei;
  - janela "Mudar data ou tirar", com confirmação antes de tirar.
- As visões estão em `vista-tarefas.tsx`, `vista-semana.tsx` e `vista-quadro.tsx`. As datas (funções puras, com teste)
  ficam em `_lib/datas.ts`.
- `components/app-shell.tsx`: a barra final do endereço é normalizada, o que corrige o erro #418 do React em todas as
  telas.
- A API não mudou. Usa `GET /tiktok`, `PUT /tiktok/{id}/agenda` e `POST /tiktok/{id}/publicado`.
- Detalhes na seção "Painel no design system Satelis" de `docs/CONTEXTO_PROJETO.md`.

## Verificado
- `tsc --noEmit`, `npm run build` e o teste `datas.test.mts` passaram.
- Fotos com Playwright do build local, usando os dados reais da produção de 01/12 (lidos pelo container, sem gravar
  nada):
  - as três visões no computador;
  - Tarefas no celular (390) e no escuro;
  - a gaveta do Quadro e a janela de mudar data.
- O alerta #418 do React sumiu em configuracoes, tiktok e visao-geral.
- **Não verificado:** os cliques que gravam ("Já publiquei", "Salvar data", "Tirar do TikTok"), porque testá-los
  mexeria nos dados reais. As rotas da API são as mesmas de antes.

## Decisões e porquês
- Os avisos ficam no topo porque o problema real é o fluxo parado:
  - 13 rascunhos esperando no app, o mais antigo de 25/10;
  - o envio de 01/12 às 12:00 recusado pelo TikTok ("chunk size is invalid");
  - 4 roteiros atrasados.
- O texto da nova tentativa segue o código: a cada 10 minutos, até 3 vezes (`LIMITE_TENTATIVAS`, `job_tiktok`).
- A Semana mostra só os dias da grade (dom a qui), porque sexta e sábado não têm publicação.
- A antiga seção "Para gravar e editar" ainda dizia "até 20/11"; esse texto saiu.

## Pendente
- **A falha de envio do TikTok** ("invalid_params: The chunk size is invalid"), no vídeo "Mito ou Lei: A
  licença-maternidade pode começar antes do parto". Não foi investigada. Precisa do ok da Jessica para mexer no
  `tiktok_api`.
- Os 13 rascunhos parados no app do TikTok, que dependem de alguém publicar pelo celular.
- As próximas telas do redesenho, uma por vez.

## Próxima sessão
Se a Jessica pedir, investigar o "chunk size" em `apps/api/app/integrations/social/tiktok_api.py` (o tamanho dos
pedaços do upload precisa seguir a regra da API do TikTok). Senão, seguir para a próxima tela do redesenho.
