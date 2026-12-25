# Natal 2026: criativos de feed e Stories no visual 2027 (24/12/2026)

## Pedido
Jessica, 24/12/2026 às 20h50: "criativo estático de Natal para o Instagram da Dra. Letícia, com a nova aparência, 3
variações para escolher, em um deles uma árvore de Natal linda, posts claros mas dentro da identidade da Dra.; faça também
3 variações para Stories e status do WhatsApp. Acolhedor, em forma de agradecimento e simples, coisas curtas, use o
logotipo da Dra."

## Feito
- `producao/natal-2026/gerar_natal.py`: gera as 6 artes usando a base das artes v3 da marca 2027
  (`producao/renovacao-2027/modelos/gerar_estilos.py` e `gerar_v3.py`: paleta, texturas reais, faixas douradas, rodapé).
  `RASCUNHO=<pasta>` gera numa pasta temporária, sem contar versão; sem ele, aborta se o arquivo já existir.
- Três ideias, cada uma no feed (1080×1440) e no Stories/status (1080×1920), em `producao/natal-2026/pecas/*-v1.jpg`:
  1. **Árvore**: foto real (Pexels 19189126, Valeria Boltneva) esmaecendo no papel gelo, selo dourado no topo;
     "Feliz Natal. Obrigada por cada história que você me confiou este ano."
  2. **Presente**: papel champagne amarrado com fita de ouro, o selo com miolo café como lacre no cruzamento;
     "Obrigada por estar aqui em 2026. Feliz Natal. Com carinho, Letícia Barros."
  3. **Palavra NATAL** (estilo Palavra de Ouro): faixa de foto de enfeite champagne (Pexels 14561651, Jonathan Borba),
     selo no rodapé; "é tempo de agradecer. Obrigada por este ano. Que o seu Natal tenha mesa cheia e casa em paz."
- Fotos baixadas em `producao/natal-2026/fotos/` (também 14561648, 14561649 e 19369861, não usadas).
- Logotipo: `logo/logo-sem-fundo.png` (selo dourado transparente) e `logo/logo-800x800.png` (miolo café).
- Página de conferência (regra de 11/11/2026): `producao/natal-2026/conferencia/index.html`, publicada em
  https://claude.ai/artifact/YEYJymCR7vNSzv72YSYLVE (artes, texto de cada arte, legenda, primeiro comentário, texto
  alternativo, horário sugerido e checagem OAB/Meta/marca).
- Legenda única para as três opções (4 hashtags) e primeiro comentário só com a pergunta 💬, sem linha de base legal
  (peça institucional, sem citação de lei).

### Segundo pedido (24/12, mesma noite): opções 4 a 6
- Jessica: "Faça mais 3 versões parecidas com a primeira, a Árvore quero verde com bolas vermelhas e douradas, laços
  vermelhos pequenos, e laços dourados grandes e estrela dourada em cima."
- Nenhuma foto do banco gratuito tinha a combinação (buscas no Orbit: laço vermelho sem estrela, estrela com fundo
  escuro, laços dourados sem vermelho). A árvore passou a ser desenhada em canvas por `producao/natal-2026/arvore.js`
  (camadas de galhos com agulhas, sombra entre camadas, pisca-pisca, bolas, laços, estrela facetada, vaso de ouro; sem
  IA). A semente muda a posição dos enfeites; a quantidade acompanha o tamanho da árvore.
- `gerar_natal.py` ganhou `natal-feed-classica-{1,2,3}` e `natal-story-classica-{1,2,3}`, na diagramação da opção 1:
  4 = árvore à direita sob o texto; 5 = árvore alta à direita, texto em coluna; 6 = árvore em cima, texto e selo embaixo.
- Página de conferência atualizada no mesmo link (versão 2), com as seis opções.
- Candidatas baixadas e não usadas: `producao/natal-2026/fotos/candidatas/` (fora do git, como todo JPG de `producao/`).

### Terceiro pedido (25/12, 7h30): opções 7 a 9 com presépio
- Jessica: "E se fizer com um presépio? Bem bonito?"
- `gerar_natal.py` ganhou `natal-feed-presepio-{1,2,3}` e `natal-story-presepio-{1,2,3}`:
  7. **Presépio de madeira**: foto Pexels 10068742 (Doralin Tunas), tons claros com pisca-pisca e pinhas, na diagramação
     da opção 1; nome e OAB ao lado do selo (a etiqueta da opção 1 cobriria as figuras). "Feliz Natal. Que a paz deste
     Natal chegue à sua casa."
  8. **Sagrada Família**: foto Pexels 5989265 (Guilman), descendo do alto e esmaecida nas laterais e embaixo, texto
     embaixo como cartão. "Feliz Natal. Obrigada por estar aqui em 2026. Que o seu Natal seja de paz."
  9. **Presépio em ouro**: `producao/natal-2026/presepio.svg`, vetor desenhado à mão (estábulo, José com cajado, Maria
     ajoelhada, Menino com halo, estrela-guia), centrado. "Feliz Natal. Que a luz deste Natal encontre a sua casa.
     Obrigada por este ano." (Stories sem a última frase.)
- Outras fotos baixadas e não usadas: 5989258, 38391916 (figura parece recortada e colada), 41205342 (figuras pequenas).
- Página de conferência no mesmo link, versão 3, com as nove opções e o texto alternativo de cada uma.

## Verificado
- As 12 artes foram abertas e conferidas: sem corte, sem sobreposição, nada abaixo de 24 px, Stories sem texto nos
  250 px do topo e da base. Nas 4 a 6, corrigido o corte reto do brilho na borda do canvas e duas quebras de linha.
- Opções 7 a 9 abertas e conferidas do mesmo jeito. No rascunho, a 7 cortava o presépio (zoom alto) e a vinheta oval
  da 8 apagava o Menino; os dois foram refeitos antes da versão final.
- Página de conferência publicada (versão 2). Não verificado: aparência dela no celular da Jessica.
- Nada foi enviado ao Orbit nem agendado.

## Decisões e porquês
- Selo fora do lado do "NATAL": no primeiro rascunho ele ficava colado na palavra e lia "NATALO"; foi para o rodapé.
- Etiqueta da assinatura da opção 1 à direita, sobre o sofá, para não cobrir os presentes sob a árvore.
- Opções 1 a 3 com foto real do Pexels; opções 4 a 6 com árvore desenhada em código, porque a árvore pedida não existe
  no banco gratuito e imagem gerada por IA está fora do manual 2027. Vermelho entra só nos enfeites, a pedido dela; o
  papel continua gelo (feed claro).
- Texto sem tríades, sem "não é X, é Y" e sem frase de efeito (vetos de 21/12/2026).
- Presépio: duas fotos reais (o pedido era "bem bonito", e o banco tinha boas opções) e uma em silhueta de ouro, que
  combina com a marca sem depender de foto. Nada de moldura em volta das fotos (vetada como "brega" em 21/12/2026):
  elas esmaecem no papel.
- Horário sugerido: feed na sexta 25/12 às 12h, porque o editorial (`docs/EDITORIAL_DO_FEED.md`, linha 13) deixa o dia
  livre para a mensagem de Natal; Stories e status na noite de 24 ou na manhã de 25.

## Pendente
- Jessica e a Dra. escolhem a opção de feed e os Stories entre as nove (decisão delas; cartão #327 no Satelis Central).
- Depois da escolha: subir a arte no Orbit (`orbit_criar_peca` ou peça manual) e agendar 25/12 às 12h, só com o
  "aprovar" dela por escrito. Stories e status são postados à mão pelo celular.

## Próxima sessão
- Se ela escolher: enviar a arte escolhida ao Orbit como peça nova e agendar 25/12 12h (skill `instagram-marketing` ou
  conector `orbit`), com a legenda e o comentário da página de conferência.
- Ajuste pedido em alguma arte: subir `VERSAO` para `v2` em `gerar_natal.py` (a v1 fica guardada).
