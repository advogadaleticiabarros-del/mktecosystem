# Importar peças de outro projeto e publicar pelo Orbit (03/12/2026)

Detalhes do cliente atendido ficam no projeto dele, não aqui (regra da Jessica: nada se mistura).

## Pedido
Levar para o Orbit o material já produzido no projeto de um cliente e passar a publicação dele para o Orbit.

## Feito
- `c778fc9`: `POST /producao/importar` (`apps/api/app/services/importacao.py`), genérico, idempotente por `origem_id`.
- `1f36072`: o publicador posta a arte importada como está; stories automáticos só com `canais.stories_automaticos`;
  local do post por cliente (`canais.instagram_location_id`); importação respeita `canais.publicacao_pelo_orbit`
  (só o futuro e automático fica "pronto"; o que o Orbit publicou nunca volta para a fila).

## Verificado
- `pytest`: 475 passando (`tests/test_importacao.py`: stories "prontos" da Letícia continuam à mão, cliente de outro
  ramo não sai com o local da Letícia). Conta da Letícia sem mudança em produção.

## Decisões
- Vídeo acima de 15 MB (limite de upload) fica no endereço público de origem.
- Post manual antigo só entra como publicado se for achado no Instagram; senão fica guardado sem data.

## Pendente
Nada neste repositório. O acompanhamento do cliente fica no projeto dele.

## Próxima sessão
Trabalho de um cliente: abrir o Claude na pasta do projeto dele.
