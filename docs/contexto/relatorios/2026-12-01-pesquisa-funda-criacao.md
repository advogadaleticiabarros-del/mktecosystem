# Pesquisa da Criação menos genérica (01/12/2026)

## Pedido
A Jessica: "preciso melhorar a forma de pesquisa, esta vindo muito generico, muito mesmo."

## Causa
A pesquisa da Criação fazia uma única busca no Tavily ("tema + área + lei direito Brasil", 6 resultados) e pedia à
IA um resumo de 3 a 5 frases. Quando o plano do Tavily estourava (em 30/11 ele respondeu 432), não vinha nenhuma fonte,
e a IA escrevia de memória. A escrita da peça recebia só o resumo e os ângulos.

## Feito
- Módulo novo `apps/api/app/criacao/pesquisa.py` (`Pesquisadora`), chamado por `Estudio.pesquisar`:
  - 3 buscas focadas no Tavily: a lei só em sites oficiais, a jurisprudência (súmula/tese TST e STJ) e as dúvidas
    reais;
  - Google Notícias dos últimos 180 dias, sem chave e sem custo;
  - tudo em paralelo, e uma busca que falha não derruba as outras;
  - fontes oficiais primeiro, sem repetir, até 14, com data quando houver.
- Prompt novo: proíbe frase genérica e exige fatos com dado concreto e o número da fonte. Devolve também
  jurisprudência, novidades, mitos, situações reais e perguntas do público.
- A pesquisa mede a profundidade. Com menos de 3 fatos concretos com fonte, ela fica marcada como rasa, e o aviso
  sugere um assunto mais específico.
- A escrita da peça recebe a pesquisa inteira e precisa usar um fato concreto na arte e dois na legenda.
- `TavilyClient.search` aceita `include_domains`. A rota da Criação passa o Google Notícias.
- Tela `/criacao`: mostra a profundidade, os fatos com link, os tribunais, as novidades e os mitos. Situações e
  perguntas viram assunto com um clique, e as fontes oficiais ganham marca.
- O MCP já devolve a pesquisa inteira ao Claude, então ele recebe os campos novos sem mudança.

## Verificado
- `tests/test_criacao_pesquisa.py` (4 novos) e `tests/test_criacao.py`: 16 passaram. `tsc` sem erro na tela.
- Busca real do Google Notícias para "licença-maternidade": 5 notícias datadas e específicas, por exemplo a decisão
  do STF de set/2026 que unificou os prazos e a nova licença-paternidade de nov/2026.
- Não deu para testar a IA e o Tavily de verdade neste computador, porque as chaves ficam só no servidor.

## Pendente
- Deploy (este trabalho e o de 30/11, os 47 estilos): precisa do ok da Jessica.
- Custo: cada pesquisa gasta 3 créditos do Tavily em vez de 1. Se o plano continuar estourando, as notícias e a IA
  seguram, mas vale conferir o painel do Tavily.
- Ficaram fora do commit, sem mexer, as mudanças da outra tarefa em `routers/criacao.py` e `tests/test_criacao.py`.
