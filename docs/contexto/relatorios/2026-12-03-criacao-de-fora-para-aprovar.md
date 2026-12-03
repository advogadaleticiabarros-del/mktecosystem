# Criação feita fora do Orbit vai para "Para aprovar" (03/12/2026)

Detalhes do cliente ficam no projeto dele (regra: nada se mistura).

## Pedido
"Só preciso que toda a criação vá para lá": o que é criado no projeto de um cliente tem que aparecer na fila
"Para aprovar" do Orbit, em vez de páginas de aprovação separadas.

## Feito
- `services/importacao.py`: situação nova `para_aprovar` em `POST /producao/importar`. Peça entra como `rascunho`
  (fila Aprovar), sem agendamento; data e hora do projeto ficam em `corpo.programacao`. Reimportar:
  - aprovada, publicada ou reprovada no Orbit: não mexe (`acao: "mantida"`);
  - com alteração pedida: volta para a fila só quando a peça chega refeita (arte, textos ou data mudaram);
  - histórico do Orbit (`pedido_alteracao`, `reprovacao`, `versoes_anteriores`) é preservado;
  - agendamento antigo não publicado é retirado enquanto a peça espera decisão.
- `services/agenda.py`: peça importada aprovada no Orbit é agendada na data e hora combinadas no projeto de origem;
  fica "pronto" só com `canais.publicacao_pelo_orbit` e sem `publicacao_manual`, senão "planejado".

## Verificado
- `pytest`: 5 testes novos em `tests/test_importacao.py`; suíte da API com 486 passando.

## Pendente
- **Deploy da API na VPS** (Jessica autoriza). Até lá, o Orbit recusa `para_aprovar`; o envio do projeto do cliente
  avisa e segue com o resto.

## Próxima sessão
Depois do deploy, rodar o envio no projeto do cliente e conferir a fila Aprovar da conta dele.
