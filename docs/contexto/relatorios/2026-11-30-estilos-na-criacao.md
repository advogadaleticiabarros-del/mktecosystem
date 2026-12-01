# Todos os estilos de post dentro da Criação do Orbit (30/11/2026)

## Pedido
A Jessica perguntou quais eram os estilos novos de post e, depois da lista completa, pediu: "quero todos esses estilos
dentro do orbit". Antes, a Criação tinha só 5 estilos (Manchete foto e papel, Palavra de Ouro, Verbete, Papel e Ouro).

## Feito
- 42 modelos novos na Criação, total de 47, cada um com campos, limites, dicas para a IA e exemplo:
  - Manchete: layouts 02 a 13 (caderno, palavra gigante, pessoa ao lado, faixa em itálico, pontilhado, etiqueta,
    "Você sabia?", número, café e anel, celular, família, "Mito ou Realidade?");
  - Papel e Ouro: capa com nome, deu positivo, frase grande, recibo, foto e título, errata, mito, lei tarjada,
    23:47, citação e foto, número gigante;
  - Palavra de Ouro: foto grande e vertical;
  - Objeto em Cena: te disseram, caderno, cinta dourada (estilo ainda em teste);
  - Referências de 18/11: as 14 estruturas.
- Catálogo separado por família em `apps/api/app/criacao/catalogo/`, tipos em `tipos.py`. Os desenhos estão em
  `modelos/*.html`, e os pedaços comuns ficam em `_partes.html` e `_ref.html`.
- Tela `/criacao`: os estilos aparecem agrupados por família, em blocos que abrem e fecham.
- Teste do catálogo ampliado e teste novo `test_catalogo_tem_todos_os_lotes_aprovados`.

## Decisões
- Os modelos não levam nome, @ nem foto fixos da Dra. Usam a marca do cliente (nome e registro), porque o Orbit atende
  vários clientes desde 23/11.
- Onde o original tinha recorte (objeto sem fundo, retrato da Dra. sem fundo) ou SVG próprio, o modelo usa a foto
  escolhida com máscara, moldura ou faixa. Em vez do avatar do Instagram entra um monograma dourado com as iniciais.
- Ficaram de fora o carrossel, os Reels (Flagrante, Mito ou Lei, Domingo com a Dra.) e os cartões antigos (frase,
  pergunta, mito, jornal), que já têm fluxo próprio no Orbit.

## Verificado
- `tests/test_criacao.py`: 12 passaram.
- Os 47 modelos foram desenhados com o exemplo e fotos do banco, e as pranchas foram conferidas a olho: textos
  dentro da arte, faixas douradas e marca em todas.
- `tsc` sem erro na tela da Criação.

## Pendente
- **Deploy na VPS:** não foi feito. Precisa da autorização da Jessica (API e painel).
- O commit leva só este trabalho. Ficaram fora, sem mexer, as mudanças de outra tarefa que já estavam abertas:
  rota `apps/api/app/routers/criacao.py` (assuntos e `pauta_id`), o teste correspondente em `tests/test_criacao.py`,
  templates do blog e do jornal, nginx, calculadoras e protótipos do site.
- Exemplos de base legal nos campos vêm das peças já aprovadas. Antes de publicar uma peça nova, conferir a lei na
  fonte, como sempre.
