# Rafaela Diniz: material importado e publicação passada para o Orbit (03/12/2026)

## Pedido
"Agora lance o que já temos da Rafa lá dentro do Orbit" e, depois, "pode publicar e depois vamos ligar tudo dela no
Orbit, como tem que ser".

## Feito
- `c778fc9`: rota `POST /producao/importar` (`apps/api/app/services/importacao.py`), genérica para qualquer cliente.
- `1f36072`: o publicador do Instagram posta a arte importada como está, publica stories de quem liga
  `canais.stories_automaticos`, usa o local do próprio cliente (o global é o endereço da Letícia e só vale para a
  advocacia) e a importação respeita `canais.publicacao_pelo_orbit`.
- No repositório da Rafa (`60295d1`, conta dela no GitHub): `EDITORIAL/enviar_para_orbit.py` levou 157 peças com o
  login da Rafa (confere a conta antes de gravar). Publicador antigo de lá desligado (`PUBLICACAO_ATIVA=nao`, tarefa
  do Windows desativada). Detalhes no `_contexto/ESTADO.md` da Rafa.
- No Orbit da Rafa: Instagram conectado com o token do projeto dela (lido do `.env` e passado direto ao servidor,
  sem passar pela conversa), `publicacao_pelo_orbit` e `stories_automaticos` ligados.

## Verificado
- `pytest`: 475 passando (testes novos em `tests/test_importacao.py`: fila só com futuro automático, nada publicado
  volta, stories só de quem pediu, a Rafa não sai com o local da Letícia, stories "prontos" da Letícia continuam).
- Produção: Rafa com 157 peças, 30 "prontas", 5 planejadas (manuais); Letícia com as mesmas 508 peças; ProSystem
  vazia. Token lido pelo Orbit: conta `esteticarafaeladiniz`, 56 posts. Segundo envio não duplicou nada.
- Não verificado ainda: a primeira publicação feita pelo Orbit na conta da Rafa (rodízio de 03/12 às 12h).

## Decisões
- Agendada importada fica "planejado" enquanto o cliente não passa a publicação para o Orbit, para não sair em dobro.
- Vídeos acima de 15 MB (limite de upload) ficam no site da cliente e o Orbit aponta para lá.
- Post manual antigo só vira "publicado" se a legenda for achada no Instagram; senão fica para a Jessica conferir.

## Pendente
- Tarefa do Windows "Rafaela Diniz - Enviar ao Orbit" (a cada 3 h): barrada pela trava automática, espera o ok da
  Jessica. Sem ela, a fila do Orbit vai até 15/12 (calendário) e 16/12 (rodízio).
- Token da Rafa sem permissão de métricas: o Desempenho do Orbit dela fica vazio até gerar outro token.
- Local (endereço) da Rafa nos posts: falta o id da página com endereço (`canais.instagram_location_id`).

## Próxima sessão
Conferir no Orbit (Programação da Rafa) se o rodízio de 03/12 12h e o carrossel das 19h saíram; depois, criar a tarefa
do Windows com o ok da Jessica.
