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

## Pendente
- A conferência jurídica da Dra. não foi feita antes de publicar, porque a Jessica aprovou direto.

## Próxima sessão
- Se houver ajuste, edite `gerar.py`, rode de `apps/api` com `python ../../producao/carrosseis/2026-12-07-greve-transcol/gerar.py` e publique de novo o `conferencia.html` no mesmo Artifact.
- Skills sugeridas: `leticia-carrossel` e `voz-leticia`.
