# Prévia dos modelos na Criação

## Pedido
- "Na produção de conteúdo quero poder ver uma prévia do modelo, para saber se é esse que eu quero, para não fazer
  imagens à toa" (print da tela Criação, passo 2 · Estilo).

## Feito
- API: `GET /criacao/estilos/{id}/previa` (`apps/api/app/routers/criacao.py`) e `Estudio.previa()`
  (`apps/api/app/criacao/estudio.py`). Desenha o texto de exemplo do estilo com a marca do cliente e fotos de exemplo
  fixas (`apps/api/app/assets/previa-foto-1..3.jpg`), uma vez só, e guarda em `media/previa-<id>-<assinatura>.jpg`.
  O desenho da peça foi separado em `_fotografar`/`_urls`, usados pela peça e pela prévia.
- Painel: `apps/web/app/(app)/criacao/previa.tsx` (miniatura + janela da prévia) ligado em `page.tsx`. Cartões em uma
  coluna, com a miniatura à esquerda. Dica: "Nenhuma imagem é gerada até você usar o modelo."
- Teste: `test_previa_do_estilo_usa_o_exemplo_e_fica_guardada` em `apps/api/tests/test_criacao.py`.

## Verificado
- `pytest tests/test_criacao.py`: 13 passaram.
- Prévias reais desenhadas no computador (Manchete 04, 05, Caderno, Carrossel V2 com 7 páginas, capa de Reels): ok.
- `tsc` e `npm run build` passaram. Fotos da tela com Playwright (API simulada): miniaturas, janela no computador e no
  celular, setas do carrossel.
- Publicado com o ok da Jessica ("publique"): push `6fe11bf`, `docker compose up -d --build api`, build do painel e
  cópia para `/var/www/orbit-web` (cópia anterior em `/root/backup-orbit-web-20261201-previa`).
- Na VPS, as 74 prévias foram desenhadas de uma vez (169 s, nenhuma falha). `/criacao/` respondeu 200, a imagem da
  prévia 200 e a rota da prévia 401 sem login (existe e pede login).
- **Não verificado:** o botão "Usar este modelo" com peça já gerada (redesenha) e a tela logada em produção.

## Decisões e porquês
- Prévia desenhada pelo próprio Orbit com o `exemplo` de cada estilo, guardada para sempre: sempre igual ao modelo
  atual e sem gasto de IA. A primeira abertura de cada modelo leva alguns segundos.
- Fotos de exemplo fixas: a busca no Pexels trouxe imagem imprópria (estátua nua).
- Com peça já gerada, tocar no cartão abre a prévia em vez de redesenhar direto (era o que gerava imagem à toa).

## Pendente
- Modelo novo ou alterado: a prévia é desenhada na primeira abertura (alguns segundos). Nada a fazer.

## Próxima sessão
- Abrir /criacao, abrir uma família e conferir as miniaturas. Skill: `contexto-orbit`.
