# Módulo Roteiros e editorial de Reels de jan/fev 2027 (22/12/2026)

## Pedido
"Vamos montar o editorial novo a partir de 02/01/2027, crie um novo modulo roteiros, e copys para reels, no orbit."
Escolhas da Jessica: "Novo, no visual 2027" e "Janeiro e fevereiro".

## Feito
- **Módulo Roteiros**:
  - API: `app/models/roteiro.py`, migração `b7d9f1a3c5e8`, `app/routers/roteiros.py` (GET com período, PUT, PATCH do
    status, DELETE). Status nasce rascunho; texto alterado volta a rascunho; até 5 hashtags.
  - Painel: `app/(app)/roteiros/page.tsx` e `lib/roteiros.ts`, item no menu Produção. O texto copiado não usa travessão.
  - Conector: `orbit_listar_roteiros`, `orbit_salvar_roteiro`, `orbit_apagar_roteiro`.
- **Editorial**: 50 roteiros com copy em `producao/editorial-2027/` (25 Mito ou Lei, 16 Flagrantes, 9 Domingos com a
  Dra.), com conferidor de regras em `modelo.py` e envio em `enviar.py`. Resumo em `docs/EDITORIAL_REELS_2027_JAN_FEV.md`.

## Verificado
- Testes da API: 552 passando, incluindo os 3 novos. MCP: 14 passando. `lib/roteiros.test.mts` ok. `npm run build` ok.
- Tela aberta no navegador com os 50 roteiros e API simulada, no computador e no celular (o título no celular foi
  corrigido depois da primeira foto). Filtro "Domingo com a Dra." mostra 9.
- Conferidor: os 50 roteiros sem problemas; dias da semana batem com a grade.
- **Não verificado:** publicação no servidor e envio para a conta da Letícia (ver abaixo).

## Decisões
- O status fica fora da ficha, para o Claude poder regravar o texto sem apagar a aprovação; mas texto diferente volta a
  rascunho, porque o aprovado tem de ser o que vai ao ar.
- Temas mantidos da grade já aprovada; só roteiro e copy são novos. Nada foi tirado da agenda.

## Pendente
- A Dra. confere as bases legais e grava os 9 Domingos; a Jessica aprova na tela.
- Conferir o Carnaval em Vitória/ES (08/02).

## Próxima sessão
Se ainda não estiver no ar: publicar na VPS (`git pull`, `docker compose up -d --build` em `deploy/vps`, rebuild do web)
e rodar `ORBIT_CREDENCIAIS=~/.orbit/leticia.env python producao/editorial-2027/enviar.py`. Skills: `contexto-orbit`,
`voz-leticia`, `relatorio-final`.
