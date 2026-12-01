# Escolher a data vendo o editorial e baixar a peça — 01/12/2026

**Pedido da Jessica:** "Quero poder baixar o que eu produzir, e quero poder saber como esta o editorial antes de
programar, para que eu escolha as datas". Dia ocupado: ela escolheu "você decide na hora".

## O que mudou
- **Serviço `app/services/editorial.py`:** `editorial()` mostra, dia a dia, o previsto na grade semanal
  (`TenantConfig.canais.grade_semanal`) e o que já está agendado, com miniatura. `programar()` põe a peça na data:
  - em dia livre, entra direto;
  - em dia com post do feed e sem decisão, devolve `DataOcupada` sem mexer em nada;
  - com "substituir", a peça de lá fica guardada sem data: continua aprovada, ganha `corpo.sem_data` e perde a
    `programacao`, e nada é apagado;
  - com "junto", as duas saem no mesmo dia, em horários diferentes.
  
  Peça já aprovada muda de data na hora. Peça guardada volta para a agenda ao receber data nova. Reels, Stories e
  Trial não ocupam o dia. Não aceita data passada nem peça já publicada. `sem_data()` lista as guardadas.
- **Rotas `app/routers/producao.py`:** `GET /producao/editorial`, `GET /producao/sem-data`,
  `POST /producao/{id}/programar` (409 com o ocupante) e `GET /producao/{id}/baixar`. O download é um .zip com as
  páginas (`pagina-01.jpg`…, ou `arte.jpg`) e um `textos.txt` com data, legenda, primeiro comentário e texto
  alternativo.
- **Painel (`criacao/programar.tsx`):**
  - na Criação, "Quando publicar" mostra 4 semanas de editorial, até 13 com "ver mais";
  - ao tocar no dia, escolhe o horário e, se o dia estiver ocupado, decide entre colocar no lugar ou publicar junto;
  - o botão "Aprovar para dd/mm às hh:mm" grava a data e aprova;
  - a lista "Guardadas sem data" tem "Escolher data";
  - o botão "Baixar" vale para toda peça, incluindo a capa de Reels;
  - "Aprovar no próximo dia livre" continua como opção.
- **Seed:** `GRADE_SEMANAL`, a grade do `docs/EDITORIAL_DO_FEED.md`.
- **Testes:** 7 novos em `tests/test_producao.py`. No total, 431 passando.

## Pendências
- Publicado em 01/12/2026 com o ok da Jessica ("pode subir"): backup
  `/root/orbit-backups/orbit-antes-editorial-20261201.dump`, API e painel reconstruídos, `canais.grade_semanal`
  gravado no tenant da Dra. O editorial real foi conferido (02 a 04/12 com previsto, posts e miniaturas).
- Na quinta, a frase das 19h é `post` e conta como post do feed: escolher quinta pede decidir entre substituir e
  publicar junto.
- A agenda está cheia até 29/03/2027. Na prática, quase toda escolha cai em "dia ocupado".
