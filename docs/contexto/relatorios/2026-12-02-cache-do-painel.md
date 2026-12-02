# Painel abria o arquivo cru `index.txt` depois de uma publicação (02/12/2026)

## O que a Jessica viu
Depois da publicação da Visão geral nova, ao clicar no menu (Visão geral, depois Criativos), o navegador abria
`/visao-geral/index.txt` e mostrava texto cru em vez da tela, mesmo com Ctrl+F5.

## Causa
- O nginx do painel (`orbit-web`) não mandava `Cache-Control`. O Chrome guardava os `index.txt` (o arquivo que o
  Next busca ao navegar sem recarregar) por conta própria.
- Depois do deploy, o navegador entregava o `index.txt` da versão anterior. O Next 15.5 compara o número da versão
  (`b`) e, quando não bate, faz `doMpaNavigation(res.url)` para o endereço do próprio `.txt`
  (`next/dist/client/components/router-reducer/fetch-server-response.js`). Daí a tela crua.
- O Ctrl+F5 renova só a página aberta, não esses arquivos buscados por baixo.

## O que mudou (no ar)
`/etc/nginx/sites-available/orbit-web` na VPS, espelhado em `deploy/vps/nginx-orbit-web.conf`:
- HTML e `index.txt`: `Cache-Control: no-cache` (o navegador confere a cada visita; com ETag, custa quase nada).
- `/_next/static/`: `max-age=31536000, immutable` (os nomes mudam a cada build).
- `/x/index.txt` aberto direto no navegador (sem o cabeçalho `RSC`): redireciona 302 para `/x/`.

Backup da configuração anterior: `/root/orbit-web.nginx.bak-20261202-121036`. `nginx -t` passou antes do reload.

## Conferido
- `index.txt` direto: 302 para a página.
- `index.txt` com `RSC: 1`: 200 `text/plain`, `no-cache`.
- Páginas: `no-cache`. JS: `immutable`.
- `/login/` e a API: 200.

## Observações
- Quem já tinha os arquivos antigos guardados precisou limpar o cache uma vez. Daqui em diante não precisa.
- O Editorial abre sem o menu lateral **de propósito**: é o grupo `(editorial)`, feito como aplicativo para o
  celular. A Jessica perguntou; foi oferecido colocá-lo dentro do painel no computador, sem resposta ainda.
