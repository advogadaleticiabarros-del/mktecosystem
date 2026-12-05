# Seção "LPs e páginas" no painel (04/12/2026)

## Pedido
"Quero uma página em que todas as LPs fiquem disponíveis para que eu possa clicar e abrir", "dentro do Orbit, uma
seção LPs". Primeiro com as páginas de uma cliente; depois as da Letícia, "para podermos nos organizar".

## Feito (commit `3e0f5ce`)
- Item novo no menu (grupo Canais): **LPs e páginas** → `/paginas` (`apps/web/components/app-shell.tsx`).
- Tela `apps/web/app/(app)/paginas/page.tsx`: páginas em cartões por grupo, cada uma abre em aba nova; busca; botão
  "Editar lista" com o endereço do site e uma página por linha (`Grupo | Título | /endereco/ | nota`), para colar.
- `apps/web/lib/paginas.ts`: ler/escrever a lista, agrupar e montar o endereço (caminho + site; recusa `javascript:`).
- A lista fica **na conta de cada cliente**, em `canais.paginas` da marca (`GET/PUT /marca`, já existente). Sem
  mudança na API nem no banco.

## Verificado
- `node --experimental-strip-types apps/web/lib/paginas.test.mts`: ok.
- `npx tsc --noEmit` sem erros nos arquivos novos; `npm run build` local gera `/paginas`.
- **Publicado na VPS em 05/12/2026** com autorização da Jessica (backup `/root/backup-orbit-web-20261205-lps`);
  `/paginas/` responde 200. Visual na tela não conferido.

## Decisões e porquês
- Lista no banco, por cliente, e não no código: o repositório é público e não pode ter dados de outros clientes
  (regra "nunca misturar clientes"). Cada login vê só as próprias páginas; a administradora troca pelo seletor.
- Edição em texto (uma linha por página) em vez de formulário: dá para colar a lista inteira de uma vez.

## Continuação 05/12/2026: lista da Letícia
- Pedido: "busque a do usuário Leticia Barros e publique as dela também, não misture os usuários".
- Gravada pelo MCP `orbit` deste projeto (login da Letícia, conferido com `orbit_ver_marca`), só a chave
  `canais.paginas`: 24 páginas de advogadaleticiabarros.com.br (fonte: sitemap no ar + links da bio, cada uma 200).
- Das calculadoras do `lp/`, só a do 13º está no ar; as outras 11 dão 404 no site e ficaram fora da lista.

## Pendente
- As listas dos outros clientes são coladas na tela pela Jessica, cada uma com o cliente escolhido no seletor
  (nada de outro cliente é gravado a partir deste projeto).
- Quando as calculadoras novas forem publicadas no site, acrescentar na lista da Letícia.

## Próxima sessão
Publicar o web e abrir `/paginas` com o cliente escolhido. Para a Letícia: montar a lista das LPs dela (`lp/`) e
colar na tela com a conta dela. Skill: contexto-orbit.
