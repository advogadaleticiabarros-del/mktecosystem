# Estilo Notícia (fato do dia, decisão, lei nova)

**Origem.** Pedido da Jessica em 08/12/2026: "preciso de um formato de post específico como Decisão ou notícia, algo
que destaque que é uma informação/decisão nova e relevante".
- Prancha das propostas: https://claude.ai/artifact/41GT3Gg6dqd44E5rHvwQVU.
- Ela escolheu o **C (Recorte)**. O **B (Agora)** foi usado no primeiro post, https://www.instagram.com/p/DgsPcwIFslL/
  (TRT-ES, contratação emergencial na greve do Transcol).
- No mesmo dia ela pediu: "coloque os formatos NOVOS NO ORBIT, PARA QUE EU POSSA PRODUZIR DIRETO POR LA".

**Na Criação.** Família **Notícia** (`app/criacao/catalogo/noticia.py`), desenhos em `app/criacao/modelos/`:

| Estilo | Tipo | Quando usar |
| --- | --- | --- |
| `noticia_agora` | estático 1080×1440 | Fato quente do dia (greve, enchente, decisão que saiu hoje). Foto em cima, faixa dourada "Agora · tema · data" com ponto vermelho, manchete no café. |
| `noticia_recorte` | estático 1080×1440, sem foto | Lei, decisão ou regra nova com um trecho para mostrar. Recorte de jornal inclinado, marca-texto, selo redondo (NOVO, DECISÃO, NOVA LEI, MUDOU). |
| `car_noticia_agora` | carrossel 5 páginas | Capa Agora, o que aconteceu, o que diz a lei, o que você faz (checklist), fecho com retrato. |
| `car_noticia_recorte` | carrossel 5 páginas, sem foto | Mesmo miolo, com a capa Recorte. |
| `story_noticia` (família Story) | story 1080×1920 | Avisa nos stories que a notícia saiu: selo "Post novo · Notícia", chamada e a capa Agora em miniatura. Pela API sai sem figurinha de link. |

O miolo dos dois carrosséis tem os mesmos campos (`MIOLO`), então trocar de capa não obriga a reescrever.
As páginas ficam em `_noticia.html`.

## Regras do formato
- Na capa vão sempre a data e a fonte (tribunal, lei ou órgão). No primeiro comentário vão a base legal e a notícia
  de origem.
- O texto é prudente, como pede a OAB: "pode ser questionado", "decisão provisória", sem prometer resultado.
- O fato quente sai no mesmo dia. Se a decisão mudar, a legenda ganha "Atualização".
- Na foto, nada de placa, marca ou rosto conhecido.
