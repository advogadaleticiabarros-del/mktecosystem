# Jornalista: pedido de pauta mais amplo (04/12/2026)

## Pedido
Jessica, no Planejamento, depois de pedir "Pacote estetico para casal" e receber "O Jornalista não encontrou nada
novo e confiável": "Preciso que a pesquisa seja mais ampla, não precisa ser apenas por onde está sendo. Como podemos
melhorar?"

## Feito
- `apps/api/app/services/jornalista.py`: pedido sob encomenda com janela de 365 dias (ronda segue 7), duas
  variações de busca a mais (tendência, dúvidas mais comuns), bloco PERENE no prompt (aceita pauta sem fato novo,
  com gancho de época, sem inventar) e duas fontes a mais só no pedido: OpenAI em modo amplo e Tavily na web aberta.
- `apps/api/app/integrations/noticias/openai_noticias.py`: `amplo=True` usa `PROMPT_AMPLO` (guias, estudos,
  tendências, páginas do setor) em vez de "só notícia nova de fonte oficial".
- `apps/api/app/integrations/noticias/tavily_web.py`: novo (Tavily `topic=general`, sem data).
- Registro em `docs/CONTEXTO_PROJETO.md` (bloco "Pedido sob encomenda mais amplo").

## Verificado
- Testes: 495 passaram (novos em `tests/test_jornalista.py` e `tests/test_openai_noticias.py`).
- Teste real na VPS, sem publicar o código: OpenAI ampla trouxe 6 páginas do setor para "pacote estético para casal";
  Google Notícias trouxe 0 (30 dias) e 2 sem relação (365 dias).
- Tavily na VPS respondeu **432 (limite do plano)**: hoje ele não contribui em lugar nenhum.
- **Publicado na VPS** com o ok da Jessica ("pode publicar"): commit `0483306`, só a API (painel sem mudança).
  API no ar (`/health` ok, painel já chamando `/pautas`), código novo carregado no contêiner. Backup do banco:
  `/root/backup-orbit-db-20261204-jornalista.dump`.
- **Não verificado:** um pedido completo pelo painel (gasta busca e IA; fica para a Jessica testar).

## Decisões e porquês
- Ronda diária intocada: só o pedido sob encomenda ficou amplo (a ronda já trazia notícia antiga quando abria demais).
- Selo continua por regra fixa: página do setor aparece como "fonte única", para a Jessica conferir.
- Tavily na web aberta entra mesmo com o 432: falha sozinho sem derrubar o resto e volta a valer quando o plano renovar.

## Pendente
- Tavily: renovar o plano ou trocar de fonte (Jessica decide). Afeta também a pesquisa da Criação (ganchos).

## Próxima sessão
Pedir "Pacote estético para casal" no Planejamento da conta de estética e conferir as pautas.
Skills: `contexto-orbit`.
