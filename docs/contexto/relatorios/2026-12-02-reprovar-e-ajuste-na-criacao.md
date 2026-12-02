# Reprovar criativo e "Pedir ajuste" pela Criação (02/12/2026)

## Pedidos
- "Quero poder reprovar também o criativo."
- "Ao pedir ajuste, deve ir para a criação, para que possa pedir as correções e fazer dentro da plataforma mesmo."

## Feito
**Reprovar** (Programação Editorial, painel da peça, `programacao/detalhe.tsx`):
- Botão "Reprovar" com motivo opcional. Usa o status `rejeitado`, que a API já tinha: o `PATCH /content/{id}` chama
  `cancelar_agendamento_pendente`, então a peça sai da agenda (o que já foi publicado fica).
- Nada é apagado: o motivo fica em `corpo.reprovacao` e a peça aparece no Acervo, no filtro novo "Reprovadas" (fora
  de "Todas as situações"). A peça reprovada mostra "Voltar para aprovação" (status `rascunho`).
- `lib/pecas.ts`: `reprovarPeca`, `voltarParaAprovarPeca` e o rótulo "Reprovada".

**Pedir ajuste → Criação:**
- Peça feita na Criação (`corpo.origem == "criacao"` com `estilo`): o botão abre `/criacao/?peca=<id>`.
- Peças de fora (Reels editados, peças feitas por script): continuam com o pedido escrito de antes (status `ajuste`),
  porque a Criação não tem como redesenhá-las.
- API:
  - `GET /criacao/{id}` abre a peça; só aceita peças da Criação, as outras dão 404.
  - `POST /criacao/{id}/reescrever` aceita `{"pedido": "..."}`. A IA recebe o pedido e o texto atual e corrige em
    cima dele (`Estudio.escrever(pedido=, atuais=)`, uma chamada de IA). A foto fica.
  - O pedido entra em `corpo.ajustes`. Se a peça estava em `ajuste`, volta para `rascunho` (Aprovar).
  - Sem `pedido`, o "Reescrever com a IA" continua como era.
- Criação:
  - aviso "Ajuste pedido na Programação Editorial", com link de volta;
  - caixa "O que corrigir?" com o botão "Corrigir com a IA";
  - aberta pela Programação, a peça pode ser corrigida mesmo já aprovada e continua na agenda, com a arte nova;
  - a versão anterior fica em `versoes_anteriores`.

## Verificado
- Testes novos em `tests/test_criacao.py`:
  - abrir pelo id;
  - corrigir com pedido (o prompt leva o pedido e o texto atual, a foto fica, `ajuste` vira `rascunho`, o pedido fica
    registrado);
  - Reels de fora não abre na Criação.
- Suíte inteira: 442 passaram.
- `tsc --noEmit` e `npm run build` sem erros.
- Playwright no build com a API simulada:
  - Reels: "Pedir ajuste" continua com o texto; "Reprovar" manda `status: rejeitado` com o motivo e tira a peça da fila;
  - peça da Criação: "Pedir ajuste" abre `/criacao/?peca=p1` com o aviso; "Corrigir com a IA" manda o `pedido` e
    mostra "Corrigida.";
  - sem erro na página.

## No ar (02/12/2026, "PODE PUBLICAR")
API e painel publicados (`8c35e4c`). Backups: banco em `/root/orbit-backups/orbit-20261202-153049.sql.gz`, painel em
`/root/backup-orbit-web-20261202-153049`.
Conferido: `/health` 200; `GET /criacao/{piece_id}` no ar (401 sem login); `/programacao/`, `/criacao/` e `/login/`
200; sem erro no log da API.
Falta: conferir logada com uma peça real (reprovar e corrigir).
