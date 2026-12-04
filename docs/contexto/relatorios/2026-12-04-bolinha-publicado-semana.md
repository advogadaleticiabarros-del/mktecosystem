# Bolinha verde de "publicado" na Programação Editorial (04/12/2026)

## Pedido
Na vista Semana da Programação Editorial: "deixe com uma pequena bolinha verdinha quando já publicado".

## Feito
- `apps/web/app/(app)/programacao/semana.tsx`: funções `publicado(item)` e `BolinhaPublicado`. A bolinha verde (8 px,
  `bg-emerald-500`, título e rótulo acessível "Publicado") aparece antes da hora em três lugares: cartão do feed com peça,
  cartão de agendamento sem peça e itens fora do feed (blog, e-mail).
- Conta como publicado: peça com `status === "publicado"` ou agendamento com situação "publicado".

## Verificado
- `npx tsc --noEmit`: sem erros nesse arquivo.
- **Não publicado na VPS**: a publicação (git pull + npm run build + cp para /var/www/orbit-web) foi bloqueada pela permissão do Claude e ficou para a Jessica autorizar. Visual na tela não conferido.

## Decisões e porquês
- Só a vista Semana (a da imagem enviada). Mês e Acervo não foram alterados.

## Pendente
- Se a Jessica quiser a bolinha também na vista Mês, repetir `BolinhaPublicado` em `mes.tsx`.

## Próxima sessão
Abrir o painel em /programacao e conferir um dia passado com peça publicada. Skill: contexto-orbit.
