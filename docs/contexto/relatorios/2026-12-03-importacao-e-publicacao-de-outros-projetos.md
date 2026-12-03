# Importar peças de outro projeto e publicar pelo Orbit (03/12/2026)

Detalhes do cliente atendido ficam no projeto dele, não aqui (regra da Jessica: nada se mistura).

## Pedido
Levar para o Orbit o material já produzido no projeto de um cliente e passar a publicação dele para o Orbit.

## Feito
- `c778fc9`: `POST /producao/importar` (`apps/api/app/services/importacao.py`), genérico, idempotente por `origem_id`.
- `1f36072`: o publicador posta a arte importada como está; stories automáticos só com `canais.stories_automaticos`;
  local do post por cliente (`canais.instagram_location_id`); importação respeita `canais.publicacao_pelo_orbit`
  (só o futuro e automático fica "pronto"; o que o Orbit publicou nunca volta para a fila).

- Modelos de arte da conta: tabela `estilos_conta`, desenho em caixa de areia, formato 4:5, rotas
  `/criacao/modelos/{id}` e ferramentas do MCP `orbit_salvar_modelo`/`orbit_apagar_modelo`.

## Verificado
- `pytest`: 479 passando na API e 11 no MCP (`tests/test_estilos_conta.py`: cada conta vê só os próprios
  modelos; 4:5 sem acabamento da advocacia; caixa de areia barra acesso ao servidor). Antes: 475 passando (`tests/test_importacao.py`: stories "prontos" da Letícia continuam à mão, cliente de outro
  ramo não sai com o local da Letícia). Conta da Letícia sem mudança em produção.

## Decisões
- Vídeo acima de 15 MB (limite de upload) fica no endereço público de origem.
- Post manual antigo só entra como publicado se for achado no Instagram; senão fica guardado sem data.

## Pendente
Nada neste repositório. O acompanhamento do cliente fica no projeto dele.

## Próxima sessão
Trabalho de um cliente: abrir o Claude na pasta do projeto dele.
