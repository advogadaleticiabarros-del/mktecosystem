# Carrossel: greve do Transcol e desconto do dia (07/12/2026)

## Pedido
A Jessica pediu um carrossel de 6 páginas para a Dra. Letícia, com capa clara e um trabalhador de mochila no ponto de ônibus, voltado à Grande Vitória e baseado nas notícias do dia. A dúvida a responder: "Pode descontar o dia se o patrão não disponibilizou transporte nem mesmo de Uber?".

## Feito
- Gerador próprio: `producao/carrosseis/2026-12-07-greve-transcol/gerar.py`. Os 11 modelos de carrossel do Orbit têm 7 páginas e quase todos têm capa escura. O `car_v5` é claro, mas a capa dele (Ouro editorial) é escura.
- O gerador faz 6 páginas de 1080×1440 em papel claro, com café só na página 3, dourado metálico e as faixas douradas (`_aplicar_acabamento_dourado`). O fecho usa o retrato `estudio-claro-cadeira`.
- Páginas: `producao/carrosseis/2026-12-07-greve-transcol/paginas/greve-transcol-1..6.jpg`. Fotos do Pexels (8988512 na capa, 32260311 na página 4) na subpasta `fotos/`.
- Página de conferência: `conferencia.html`, publicada como Artifact em https://claude.ai/artifact/AGC9NC1TNbxbEz9s6u7xie. Tem as artes, a legenda, o primeiro comentário, o texto alternativo, a base legal e as notícias.
- Base legal usada:
  - CLT, art. 473 (faltas justificadas; a greve de ônibus não está na lista);
  - CLT, art. 501 (força maior, como tese para questionar o desconto);
  - Lei 605/1949, art. 6º (descanso semanal remunerado);
  - Lei 7.418/1985 (vale-transporte; não obriga a empresa a pagar Uber).
- Notícias de 07/12: a greve começou à 0h01. Há liminar exigindo 70% da frota no pico. A conciliação no TRT-17 terminou sem acordo (fontes: A Gazeta, Tribuna Online, Folha Vitória).

## Verificado
- As 6 páginas foram renderizadas e conferidas numa prancha. Na v1, o dourado sumia no papel e o título da capa passava por cima da foto; as duas coisas foram corrigidas na v2.
- A foto da capa foi conferida em tamanho cheio: não tem marca de terceiros nem dado pessoal.
- **Não verificado:** a conferência jurídica da Dra. e o texto do carrossel no app do Instagram.

## Decisões e porquês
- O carrossel não foi criado no Orbit (`orbit_criar_peca`), porque nenhum estilo dá 6 páginas com capa clara. Por isso ele não está na Criação nem no calendário do Orbit.
- O texto é prudente, como pede a OAB: o desconto "pode ser questionado"; convenção coletiva, trabalho de casa e compensação de horas aparecem como saídas possíveis, sem prometer resultado.
- O número de ônibus circulando ficou fora da arte, porque as fontes não batem (16,5% segundo o GVBus, menos de 10% segundo outra fonte).

## Publicação (07/12/2026, 18h42)
- A Jessica aprovou: "Pode postar, ficou otimo".
- Backup do banco antes de gravar: `/root/orbit-backups/antes-carrossel-greve-20261207.sql.gz`.
- As artes foram para `/app/media/greve-transcol-2026-12-07-1..6.jpg`.
- `publicar.py` (rodado dentro do container) criou a pauta, a peça aprovada `56c09d4d-8383-4ce0-926f-8fbe2b9f5cae` e o agendamento `d7034543-383f-4713-accb-0f1cf5916d19`, com status "pronto" no horário da hora. Tudo na conta da Letícia (`ee0338d3-...`), fixada no script: o Orbit tem três clientes.
- O robô da fila publicou: https://www.instagram.com/p/DgqbSDBFrdG/ (CAROUSEL_ALBUM, id `18123061124094166`). Conferido pela Graph API: o post existe e o primeiro comentário com a base legal entrou.
- O "Postar agora" (`publicar_agora`) ainda não está em produção; por isso foi usada a fila.

## Artigo do blog e SEO (07/12/2026, noite)
- **Pedido:** "faça agora um artigo para o site SEO, para aparecer na IA e GEO sobre esse assunto, com FAQs"; depois "pode postar" e "faça tudo que precisa fazer para ranquear no google e ter alcance e mais chances de cliques".
- **Texto:** `producao/carrosseis/2026-12-07-greve-transcol/artigo.py`, com resposta rápida no topo, tabela-resumo e 8 perguntas frequentes (viram o schema FAQPage). A prévia aprovada está em https://claude.ai/artifact/VjRLqy9jMYSoWv4MwxUC2m.
- **Publicação:** `publicar_artigo.py` (container) criou a peça `1647870b-4cd3-45ae-ac33-8ce073ccfce5` e rodou o `blog_publisher` na hora. Antes, conferiu que não havia outro artigo vencido na fila.
  - Endereço: https://advogadaleticiabarros.com.br/blog/greve-de-onibus-grande-vitoria-patrao-pode-descontar-falta.html
  - Capa recortada à mão, porque o recorte automático cortava o rosto.
- **SEO:** `seo_greve.py` (container). Originais guardados em `/root/orbit-backups/site-greve-20261207/`.
  - `<title>` curto: "Greve do Transcol: patrão pode descontar o dia de falta?" (55 caracteres). O H1 continua com "greve de ônibus na Grande Vitória".
  - Links internos no corpo para "desconto no salário" e "banco de horas".
  - "Continue lendo" trocado para desconto no salário, banco de horas e carga horária (o automático tinha escolhido burnout e atestado).
  - Quadro "Greve de ônibus" com link para o artigo novo nos artigos de desconto no salário e de banco de horas, antes das perguntas frequentes.
  - Post no Perfil da Empresa no Google, publicado na hora, com botão "Saiba mais" e imagem `google-greve-transcol-2026-12-07.jpg`.
  - Bing Webmaster API: as 3 URLs enviadas (resposta 200).
- **Verificado com curl no site:**
  - o artigo tem `article-hero` e nenhum `blog-grid`;
  - estão no ar o FAQPage, o `<title>` novo, os 3 cards relacionados e os links de entrada nos 2 artigos;
  - o artigo está no `index.html`, no `sitemap.xml` e no `llms.txt`;
  - a capa responde 200.
- **IndexNow** continua respondendo 403 `UserForbiddedToAccessSite`, mesmo com o arquivo da chave respondendo 200 no site (já na VPS). O Bing recebe pela API dele, que funciona. Fica para investigar: provavelmente a chave ficou bloqueada no IndexNow desde o tempo da Hostinger.

## Pendente
- A conferência jurídica da Dra. não foi feita antes de publicar (carrossel e artigo), porque a Jessica aprovou direto.
- Jessica: pedir a indexação no Google Search Console ("Inspecionar URL", depois "Solicitar indexação") com a URL do artigo.
- Sugestões que não fiz:
  - Story com figurinha de link para o artigo (é postado à mão).
  - Pôr o artigo na página de links da bio (`lp/bio/index.html` tem mudança local de outra sessão, sem commit; não mexi).
  - Atualizar o artigo com a notícia do fim da greve quando ela acabar.

## Próxima sessão
- Se houver ajuste, edite `gerar.py`, rode de `apps/api` com `python ../../producao/carrosseis/2026-12-07-greve-transcol/gerar.py` e publique de novo o `conferencia.html` no mesmo Artifact.
- Skills sugeridas: `leticia-carrossel` e `voz-leticia`.

## Story de divulgação (08/12/2026)
- `story.py` gera `paginas/story-greve-transcol.jpg` (1080x1920, claro, com espaço para a figurinha de link). A Jessica posta à mão.
