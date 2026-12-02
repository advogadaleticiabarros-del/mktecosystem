# Desempenho refeito (02/12/2026)

## Pedido
Jessica: "deixe mais visual, fluido, KPI de fato, com movimentos e ótimos dashboards que dê para entendermos ao olhar".
Ela recebeu 3 versões (Placar, Caminho, Canais) e escolheu a A: "a seção Últimos 90 dias ficou perfeita, não mude;
para baixo melhore, quero ver de todos os canais". Depois pediu, para "Os 5 posts que mais alcançaram", um
"carrossel circular, ao clicar para o próximo um dá lugar ao outro com as informações surgindo". Aprovou com "pode aplicar".

## Feito
- Prévia: https://claude.ai/artifact/HqyhB6r1U7zvJNhaXdhzKu (versão 2 = a aprovada).
- API (`apps/api`):
  - `services/desempenho_painel.py` (novo): `montar_painel(fontes, hoje)`, pura. Séries de 90 dias e um bloco por canal.
  - `services/desempenho.py`: `consolidar` devolve `painel`; `montar_desempenho` lê também os posts do Instagram de 90 dias
    e o blog de 90 dias para trás; nova `capas_dos_posts(leitor, ids)`.
  - `routers/desempenho.py`: `GET /desempenho/capas?ids=` (até 10 ids numéricos).
  - `integrations/social/instagram_api.py`: `capa(media_id)`.
  - Testes: `tests/test_desempenho_painel.py` (10 testes).
- Web (`apps/web/app/(app)/desempenho/`): `page.tsx` reescrito, `_components/` (graficos, topo, canais-google,
  canal-instagram, canais-fila), `_lib/formatar.ts` + `formatar.test.mts`, `_lib/tipos.ts`, `desempenho.css`.
- `docs/CONTEXTO_PROJETO.md`, seção do Satelis.

## Verificado
- `pytest tests/test_desempenho_painel.py tests/test_desempenho.py`: 18 passaram.
- `node --experimental-strip-types .../formatar.test.mts`: ok. `tsc --noEmit` sem erros na tela; `npm run build` ok.
- Código novo da API rodado só leitura no banco de produção (dentro do container, sem trocar o que estava no ar):
  resposta completa, 93 posts do Instagram em 90 dias. As 5 capas vieram do Instagram.
- Fotos da tela compilada com esses dados: computador, celular (390 px, sem rolagem lateral) e escuro, sem erro no console.
- Publicado na VPS em 02/12/2026 (commit `123be10`): API recompilada (`/desempenho` e `/desempenho/capas` respondem 401 sem login,
  como esperado) e painel compilado e copiado para `/var/www/orbit-web` (`/desempenho/` responde 200).
- Não verificado no ar com login: a tela aberta pela Jessica e a busca das capas pelo Instagram na rota publicada.

## Decisões e porquês
- `painel` é uma chave nova; `secoes` ficou para não quebrar nada (a seção de Reels de teste ainda lê dela).
- Capas pedidas à parte e na hora: o link do Instagram vence; guardar no banco daria imagem quebrada.
- Gráfico "Cada post dos 90 dias": um post de 3.654 contas achatava os outros; a escala para em 1,4 × o percentil 90
  e a barra cortada mostra o número.
- Sem biblioteca de gráficos: SVG e HTML com os tokens Satelis, um tom de destaque (cobre) por gráfico.

## Pendente
- Botões que gravam não existem nesta tela; "Atualizar agora" chama as mesmas rotas de antes (não testado no ar).
- Pontos de atenção que a tela mostrou (decisão da Jessica): 16 buscas do 13º na licença-maternidade na primeira página
  quase sem cliques; última avaliação do Google há 13 meses; última foto do perfil em agosto; 13 rascunhos no TikTok,
  o mais antigo há 37 dias; post do LinkedIn de 12/11 esperando o artigo.

## Próxima sessão
- Próxima tela do Satelis, quando ela escolher (Criação, Aprovação, Calendário, Estúdio, Caderno, LinkedIn, E-mails,
  Crescimento, Ferramentas, Configurações). Skills: `unslop`, `dataviz`, `codebase-design`.
