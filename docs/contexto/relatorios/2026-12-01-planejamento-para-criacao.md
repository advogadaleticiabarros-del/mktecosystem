# Planejamento → Criação: pauta vira peça (01/12/2026)

## Pedido
"Preciso poder transformar o que está na janela de pautas do Planejamento em conteúdo em produção."

## Diagnóstico
O botão "Aprovar pauta e revisar" só marcava a pauta como aprovada e abria a Aprovação. Desde `ace6699` a Aprovação
não gera conteúdo, então a pauta chegava numa tela vazia e nada era produzido.

## O que mudou
- **Planejamento** (`apps/web/app/(app)/planejamento/page.tsx`): botão "Produzir conteúdo" (ou "Produzir outra peça")
  abre a Criação com a pauta. Cada pauta mostra "N peças · N aprovadas", com link para a Aprovação filtrada.
- **Criação** (`apps/web/app/(app)/criacao/page.tsx`): com `?pauta=<id>`, mostra o quadro "Pauta do Planejamento",
  preenche assunto e área, usa a apuração do Jornalista como pesquisa (sem chamar a IA), mostra os formatos sugeridos
  (pergunta, frase, carrossel) já ligados a um estilo e manda `pauta_id` ao gerar. Corrigido o plural "1 fontes".
- **API** (`apps/api/app/routers/criacao.py`): `GET /criacao/assuntos/{id}` devolve `formatos`. Entraram no commit as
  rotas de assuntos e a pesquisa guardada como pauta, que estavam prontas sem commit.
- Teste: `tests/test_criacao.py` (12 passando).

## Como foi conferido
API e web rodando localmente com banco SQLite de teste (pauta do Jornalista e pauta com 2 peças), prints no
computador (1440 px) e no celular (390 px): botão, chegada na Criação com a apuração e os formatos, contagem de peças.

## Pendências
- Opcional: produzir em lote todos os formatos sugeridos da pauta (pesa na cota grátis do Gemini, 20 pedidos/dia).
- Gotcha já existente: com "reduzir movimento" ligado no aparelho, o `template.tsx` dá aviso de hidratação no modo
  de desenvolvimento (não aparece para quem usa normalmente).

## Publicação (01/12/2026, 19h)
- Backup do banco: `/root/orbit-backups/antes-planejamento-criacao-20261201-1900.sql.gz` (2,1 MB).
- API reconstruída (`docker compose up -d --build api`); `/criacao/assuntos/{id}` responde 401 sem login, como deve.
- Painel: `npm run build` + cópia para `/var/www/orbit-web`; cópia anterior em `/root/backup-orbit-web-20261201-1905`.
- O site serve o build novo do Planejamento (`page-f4fc31d3dfcf5d0d.js`).
