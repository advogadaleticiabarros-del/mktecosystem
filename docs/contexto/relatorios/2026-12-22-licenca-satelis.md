# 22/12/2026: licença da Satelis Central na Orbit Marketing

## Pedido
A Jessica: "pode ligar a licença nos outros sistemas". Ela escolheu "a Central manda".

## Feito
- `apps/api/app/services/licenca_satelis.py`, com testes em `tests/test_licenca_satelis.py`.
- Bloqueio das gravações em `apps/api/app/core/deps.py`.
- Job a cada 15 min em `apps/api/app/scheduler.py`.
- Resumo em `docs/CONTEXTO_PROJETO.md`, seção "Licença da Satelis Central".

## Verificado
- `pytest`: 555 passaram, a suíte inteira, com os 3 testes novos.
- Não verificado: a cópia real contra a Central. Ela liga só com a chave no `.env` da VPS e um cliente cadastrado lá.

## Decisões e porquês
- O bloqueio de acesso vale só para quem a Central bloqueou, não para todo tenant inativo. O `prosystem` já era inativo e não pode mudar ("clientes fora da Central continuam como estão").
- Bloqueia só gravação, nunca leitura nem a administradora, como nos CRMs.

## Pendente
- Jessica: gerar a chave na Central, pôr `SAAS_LICENCA_PRODUTO_CHAVE` no `.env` da API e publicar.
- Jessica: cadastrar os clientes com o endereço igual ao slug.

## Próxima sessão
Com a chave na VPS, publique (`deploy/vps`) e confira no log do agendador a linha "Licença Satelis: {'central': 'ok', ...}".
