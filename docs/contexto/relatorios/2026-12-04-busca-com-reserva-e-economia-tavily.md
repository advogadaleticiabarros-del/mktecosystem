# Busca na web com reserva e economia do Tavily (04/12/2026)

## Pedido
Jessica: fazer a pesquisa da Criação usar a busca da OpenAI quando o Tavily falhar, "com a mesma qualidade do
Tavily", e "tem algo mais que podemos fazer para gastar menos?".

## Feito
- Diagnóstico: plano gratuito do Tavily (1.000 buscas/mês) esgotado. A verificação de atualidade diária fazia uma
  busca por pauta sugerida/aprovada (542) e por peça não publicada (452), ~994 por dia; a ronda do Jornalista, ~33 por dia.
- `apps/api/app/integrations/search/busca_web.py` (novo): Tavily com a pesquisa web da OpenAI de reserva, mesmo formato.
- `apps/api/app/services/verificacao_atualidade.py` + `apps/api/app/scheduler.py`: verifica só o que vai ao ar em até
  3 dias e as pautas aprovadas, 1 vez por semana por pauta, até 20 por dia.
- `apps/api/app/routers/criacao.py`, `apps/api/app/routers/content.py`: usam a busca com reserva.
- `apps/api/app/services/jornalista.py`: ronda diária sem Tavily (Google Notícias); Tavily só no pedido.
- Detalhes técnicos em `docs/CONTEXTO_PROJETO.md` ("Busca na web com reserva e economia do Tavily").

- Segunda rodada (Jessica: "1000 pesquisas é muita coisa"): verificação de atualidade e conferência ao aprovar peça
  pelo Google Notícias (grátis); pedido ao Jornalista com 1 busca do Tavily (antes 10). Tavily fica só na pesquisa da
  Criação. Uso real de 14 dias → ~3 buscas por dia (~100 por mês).

## Verificado
- 511 testes passaram (rodada final) (novos: `tests/test_busca_web.py`, seleção em `tests/test_verificacao_atualidade.py`, ronda
  sem Tavily em `tests/test_jornalista.py`).
- Teste real na VPS com o módulo novo: Tavily 432 → OpenAI respondeu em 6-7 s; filtro de sites oficiais funcionou
  (gov.br, saude.gov.br, sbd.org.br) e cada página veio com parágrafo de dados concretos.
- Google Notícias na verificação, de verdade: 5 notícias recentes e certas para "jornada de 42 horas hora extra".
- **No ar na VPS** (Jessica: "PODE PUBLICAR"): a API já rodava `ef7ba4f` (publicada por outra sessão depois de
  `7633982`); conferido no contêiner: Criação com `BuscaComReserva`, ronda só com `GoogleNewsRSS`, `/health` ok.
  Backup do banco: `/root/backup-orbit-db-20261204-tavily.dump`.
- **Não verificado:** a pesquisa completa pela tela da Criação e a verificação das 5h rodando no agendador.

## Decisões e porquês
- Tavily continua como primeira opção (traz o texto da página); a OpenAI só entra na falha.
- Pausa de 6 h no 432 em vez de desligar: quando o plano renovar (mês novo), o Tavily volta sozinho.
- Verificação: pautas só sugeridas não são conferidas (ninguém escolheu ainda); o que vai ao ar é conferido antes.

## Pendente
- Nenhuma decisão de plano: ~100 buscas por mês cabem com folga no gratuito (1.000).

## Próxima sessão
Pesquisar um assunto na Criação e conferir fontes e ganchos; no dia seguinte, ver no log das 5h
quantas pautas foram verificadas. Skills: `contexto-orbit`.
