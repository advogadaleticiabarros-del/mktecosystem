# E-mails: tela organizada, com artigo do blog e peça do Instagram (01/12/2026)

## Pedido
"Organize melhor essa página e coloque a opção de gerar conteúdo (Criação) e artigo para o blog também."

## O que mudou
- **Tela E-mails** (`apps/web/app/(app)/emails/page.tsx`), em três blocos:
  - **Criar**, com quatro cartões:
    - *Artigo para o blog:* pesquisa com fontes e escreve só o artigo, com link "Pronto: revisar" para a Aprovação;
    - *Peça para o Instagram:* abre a Criação com o tema;
    - *Newsletter da semana:* diz quantos artigos entram e fica desligada sem nenhum;
    - *Boas-vindas:* avisa quando a sequência já existe.
  - **Campanhas:** abas Para revisar / Aprovados / Enviados, agrupadas por tipo, com Aprovar e Arquivar.
  - **Contatos:** tabela (antes só aparecia o número).
- **Criação** aceita `?tema=` e `?area=`.
- **API** (`routers/content.py`, `schemas/content_piece.py`): `POST /content/gerar` aceita `tipos` (só o artigo = 1
  pedido de IA em vez de 8) e o prompt usa a base legal e os fatos com fonte da pesquisa.
- **Testes:** 2 novos em `tests/test_content_gerar.py`; a API inteira passa (438).

## Como foi conferido
API local com IA e pesquisa falsas (as dos testes) e banco SQLite com campanhas e contatos de exemplo. No navegador:
o artigo foi gerado e apareceu "Pronto: revisar" com link para a Aprovação; a newsletter passou a mostrar "1 em
revisão"; "Abrir na Criação" chegou com o tema preenchido. Prints no computador e no celular.

## Observações
- O artigo usa a pesquisa da Criação (Tavily + IA) e depois 1 pedido de IA para escrever.
- A pesquisa do artigo também fica em Criação → assuntos pesquisados (origem "criacao").

## Publicação (01/12/2026, 20h)
- Backup do banco: `/root/orbit-backups/antes-emails-20261201-2014.sql.gz` (2,1 MB).
- API reconstruída em `4041bd0`; `/content/gerar` responde 401 sem login, como deve.
- Painel: build + cópia para `/var/www/orbit-web`; cópia anterior em `/root/backup-orbit-web-20261201-2018`.
- O site serve o build novo de E-mails (`page-b34da223c1f805b1.js`).
