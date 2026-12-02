# Logotipo oficial nas artes da Criação (02/12/2026)

## Pedido
- "Logotipo da Dra. Letícia está incorreto" (print de um "Pergunta com foto": círculo dourado com "LB" digitado).

## Causa
- O macro `mono` (`apps/api/app/criacao/modelos/_partes.html`) desenhava as iniciais do nome num círculo. Usado em
  13 modelos (assinaturas, capas de Reels, marca-d'água do car_v4/v5). Não era o logotipo oficial
  (`logo/logo-sem-fundo.png` = `apps/api/app/assets/logo-leticia.png`, selo com balança e LB entrelaçado).

## Feito
- `identidade_visual.marca.logo` do cliente (arquivo em `app/assets` ou endereço) entra na marca
  (`routers/criacao.py: marca_do_cliente`).
- `arte.py: logo_da_marca` embute o arquivo recortado e reduzido a 320 px (PNG em data URI); endereço vale como está.
- `mono` usa o logotipo quando existe; sem logotipo (outros clientes), continua com as iniciais.
- Testes em `tests/test_criacao.py` (22 passando). Conferido desenhando 7 modelos com o logotipo.
- Prévias dos modelos se refazem sozinhas (a assinatura delas inclui a marca).

## No ar (02/12/2026, "publique")
- A API já tinha sido publicada às 19h04 por outra sessão (fase 2 multicliente, `98fe104`), que inclui `0e01a91`.
- Backup do banco: `/root/orbit-backups/orbit-20261202-190738.sql.gz`.
- Gravado `identidade_visual.marca.logo = "logo-leticia.png"` só no cliente da Dra. (`ee0338d3-...`). Rafaela e
  ProSystem seguem com as iniciais (sem logotipo cadastrado).
- Conferido na API do ar: a assinatura da Dra. sai com o logotipo; `/health` 200.
- Peças já criadas ficam como estão (material pronto nunca some); o logotipo novo vale para peças novas e para
  "Aplicar na arte".

## Também visto: pesquisa rasa (erro 432 da Tavily)
- Conta Tavily no plano gratuito "Researcher": 1000 de 1000 buscas do mês usadas. A Tavily recusa com 432 e a
  pesquisa da Criação fica sem a busca na web. Depende da Jessica: esperar a renovação mensal ou contratar plano.
