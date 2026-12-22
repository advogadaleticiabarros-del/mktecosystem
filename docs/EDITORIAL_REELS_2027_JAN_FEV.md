# Editorial de Reels 2027: 02/01 a 28/02 (visual 2027)

Pedido da Jessica em 22/12/2026: "Vamos montar o editorial novo a partir de 02/01/2027, crie um novo módulo roteiros, e
copys para reels, no orbit". Escolhas dela no mesmo dia: **novo, no visual 2027** e **janeiro e fevereiro**.

**Status: rascunho.** Nada foi agendado nem tirado da agenda. Os Reels antigos de jan/fev continuam agendados até a
Jessica aprovar os novos; quando um roteiro novo for produzido e aprovado, o antigo do mesmo dia volta para a reserva
(material pronto nunca é apagado).

## Onde está

- **Orbit, tela Roteiros** (menu Produção): os 50 roteiros, filtro por mês e série, botões "Copiar roteiro" e
  "Copiar legenda e comentário", e o andamento (rascunho, aprovado, produzido, publicado). Texto alterado depois de
  aprovado volta a rascunho.
- **Fonte dos textos:** `producao/editorial-2027/roteiros_jan.py` e `roteiros_fev.py`; formato e conferência em
  `modelo.py`; envio com `enviar.py` (login de `~/.orbit/leticia.env`).
- **Conector:** `orbit_listar_roteiros`, `orbit_salvar_roteiro`, `orbit_apagar_roteiro`.

## Grade (a mesma em vigor)

| Dia | 19h | Quantos |
| --- | --- | --- |
| seg, qua, sáb | Mito ou Lei (motor) | 25 |
| ter, sex | Flagrante (motor) | 16 |
| dom 15h30 | Domingo com a Dra. (ela grava) | 9 |

Os posts das 12h e a frase de quinta seguem `docs/EDITORIAL_DO_FEED.md`. Temas: os mesmos já aprovados para jan/fev,
com roteiro e copy novos. Domingos novos: 03/01 três coisas para conferir, 10/01 férias de janeiro, 17/01 material
escolar, 24/01 viagem com os filhos, 31/01 salário-maternidade de quem foi demitida, 07/02 o que entra na rescisão,
14/02 grávida com medo de contar, 21/02 provas de assédio, 28/02 provas de hora extra.

## Visual 2027 de cada série

Capas no gerador `producao/renovacao-2027/modelos/gerar_v3.py`:
- **Mito ou Lei:** foto do assunto esmaecendo no papel, sem moldura, título "Mito ou *Lei?*", botões MITO/LEI;
- **Flagrante:** relógio em ouro, balão da mensagem e a pergunta grifada;
- **Domingo com a Dra.:** capa de revista com a foto inteira dela, título com o assunto e botão Assista em café.

## Regras que o conferidor (`modelo.py`) aplica a cada roteiro

- Legenda de 600 a 1.200 caracteres e até 5 hashtags; bordão do perfil no fim das legendas trabalhistas.
- Proibidos: travessão, "deficiência" (usar necessidades especiais), "ex" (usar genitor), a fórmula "não é X, é Y",
  frase de efeito, oferta direta de serviço (OAB) e vícios de IA.
- Chamada sempre impessoal: "procure uma advogada de confiança".

## O que depende de alguém

- **Dra.:** conferir as bases legais de todos os roteiros (escritas de memória); gravar os 9 Domingos (o roteiro de
  cada um está em "Copiar roteiro"; ela pode falar com as próprias palavras).
- **Jessica:** aprovar na tela; decidir quando cada Reels novo entra no lugar do antigo agendado.
- **Pontos para checar:** Carnaval em Vitória/ES (08/02); quem paga o afastamento da medida protetiva (23/01) está
  descrito como tema em discussão.
