# 08/12/2026: Jornalista dava erro no "Apurar" (pedido por assunto)

## Pedido
Jessica mandou print do Planejamento com "O Jornalista não conseguiu terminar a apuração" ao pedir a pauta "estetica corporal": "esta dando erro".

## Feito
- Causa provável (pelo código): no pedido por assunto, `apurar` fazia ~5 consultas em fila e cada uma passava por
  todas as fontes em fila (Google Notícias, Câmara, Tavily, pesquisa web da OpenAI com tempo limite de 180 s). O nginx
  da API (`deploy/vps/nginx-orbit-api.conf`) usa o padrão de 60 s, cortava a conexão e a tela mostrava o erro.
- `apps/api/app/integrations/noticias/base.py`: `BuscadorMultiplo` agora chama as fontes em paralelo, cada uma com
  prazo (`prazo=35` s); fonte lenta é descartada como fonte fora do ar.
- `apps/api/app/services/jornalista.py`: as consultas de `apurar` rodam em paralelo, até `CONSULTAS_SIMULTANEAS = 6`
  ao mesmo tempo (para não abusar do Google Notícias na ronda). A ordem de partida se mantém, então `SoNaPrimeira`
  (Tavily, 1 busca por pedido) continua pegando o assunto pedido.
- Teste novo: `test_buscador_multiplo_nao_espera_fonte_lenta` em `apps/api/tests/test_fontes_noticias.py`.

## Verificado
- O teste novo falhou antes da correção e passa depois; a suíte da API passa inteira (521 testes).
- **Não verificado:** os logs de produção. O acesso SSH à VPS foi bloqueado nesta sessão, então a causa (tempo limite
  do nginx) é dedução pelo código, não está confirmada no log. O deploy foi feito por outra sessão; o código novo foi conferido dentro do contêiner.

## Decisões e porquês
- Corrigir no código (paralelo + prazo) em vez de só aumentar o `proxy_read_timeout` do nginx: a tela ficaria minutos
  esperando e o botão "Fazer a ronda agora" tem o mesmo problema.

## Pendente
- Deploy: já está no ar. A VPS está em `f74a256`, que inclui `f55038d`, e o contêiner `vps-api-1` tem o código novo
  (conferido em 08/12/2026). Quem fez o deploy foi outra sessão.
- Testar "estetica corporal" de novo. Se ainda falhar, ler `docker logs` da API para ver o erro real.

## Próxima sessão
Repetir o pedido no Planejamento e ler os logs da API se falhar. Skills: `contexto-orbit`, `diagnosing-bugs` se o erro continuar.
