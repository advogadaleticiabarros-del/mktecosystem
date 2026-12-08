# Carrossel "fato do dia": TRT-ES libera contratação emergencial na greve do Transcol (08/12/2026)

## Pedido
A Jessica escolheu um formato novo para pautas de notícia ou decisão da Dra. Letícia. Na prancha de propostas
(https://claude.ai/artifact/41GT3Gg6dqd44E5rHvwQVU), ela escolheu o **C (recorte de jornal)** e ficou em dúvida no
**B (faixa "Agora")**. Depois pediu: "faça esse post de fato do dia - use o link"
(https://www.instagram.com/p/DgsFr6_hmEu/, da A Gazeta ES).

## Feito
- `producao/carrosseis/2026-12-08-trt-contratacao-emergencial/gerar.py`: 5 páginas de 1080×1440 com a capa no
  formato B (foto em cima, faixa dourada "Agora · Greve do Transcol · 08/12" e título no café). Ele importa o CSS e
  as funções do `gerar.py` de 07/12.
- Páginas:
  1. capa;
  2. o que a Justiça decidiu;
  3. Lei de Greve e a proibição de substitutos;
  4. o que fazer quem ficou no ponto;
  5. fecho com o retrato `estudio-claro-cadeira`.
- A foto é a do Pexels 34373687, recortada abaixo da placa "CDMX" do ponto (`fotos/34373687-sem-placa.jpg`).
- `textos.json` tem a legenda, o primeiro comentário (base legal e fonte) e o texto alternativo.
- Conferência: `conferencia.html`, publicada em https://claude.ai/artifact/K7PUhm2sKVPmcSgc8fdd2s.

## Base legal
- Lei 7.783/1989:
  - art. 7º, parágrafo único: proíbe contratar substitutos, salvo nas hipóteses dos arts. 9º e 14;
  - art. 10, V: o transporte coletivo é serviço essencial;
  - art. 11: em serviço essencial, é obrigatório garantir os serviços indispensáveis à população.
- CLT, art. 473: lista das faltas justificadas.

## Não feito / pendente
- A íntegra da decisão não foi lida, só a notícia da A Gazeta. A conferência jurídica da Dra. ainda não foi feita.
- O formato C (escolhido) ainda não virou estilo no módulo Criação.

## Publicação (08/12/2026, 11h41)
- **Pedido da Jessica:** "pode postar agora como destaque e faça um storie tambem para indicar que tem poste novo de
  noticia".
- **Backup do banco:** `/root/orbit-backups/antes-carrossel-trt-20261208.sql.gz`. As artes foram para
  `/app/media/trt-contratacao-2026-12-08-1..5.jpg` e `story-trt-contratacao-2026-12-08.jpg`.
- **`publicar.py` (rodado no container):**
  - criou a pauta, a peça `2f729651-5ad6-4f6d-b084-1c1ef66d0759` e o agendamento
    `e09049d6-0c3e-450c-8de1-2856515b3791`;
  - publicou na hora com `publicar_agora`, fora da fila do robô;
  - depois postou o story pela API e o registrou como peça `stories` publicada.
- **Carrossel:** https://www.instagram.com/p/DgsPcwIFslL/ (CAROUSEL_ALBUM, 5 imagens). O primeiro comentário com a
  base legal entrou (conferido pela Graph API).
- **Story:** `story.py` gera um story escuro com o selo "Post novo · Notícia", a capa em miniatura e "Já está no feed".
  Ele foi publicado: id `18107463689643349`, tipo STORY, sem figurinha de link (a API não permite).
- **Destaque:** fixar o post no perfil e pôr o story nos Destaques **não** é possível pela API do Instagram. A Jessica
  faz isso no app.
