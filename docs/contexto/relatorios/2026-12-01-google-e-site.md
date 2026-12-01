# Google e site refeita (7 abas)

## Pedido
"Agora vamos fazer essas https://orbit.advogadaleticiabarros.com.br/presenca/ Todas essas". O print mostrava as 7 abas:
Resumo, Melhorias, Perfil, Avaliações, Posts, Buscas e Site e IAs. Mesmo pedido das outras telas: sem cara de IA,
responsiva e no padrão Satelis.

## Feito
- Arquivos alterados em `apps/web/app/(app)/presenca/`:
  - `page.tsx`: abas do caderno, contagem de pendências em tom de atenção, "Atualizado hoje às 03:01";
  - `_components/comuns.tsx`: `Faixa`, `Kpi`, `Aviso`, `ListaOab`, `Tabela` (com `inicial`), `Secao`, `Campo` e
    `Etiqueta`;
  - `_components/abas-leitura.tsx`;
  - `_components/abas-gestao.tsx`.
- `crescimento/_components/graficos.tsx`: linha e barras em cobre, `unidade` e `rotulo` na linha, média arredondada.
- A lógica, as rotas da API e a checagem da OAB não mudaram.
- Detalhes na seção "Painel no design system Satelis" de `docs/CONTEXTO_PROJETO.md`.

## Verificado
- `tsc --noEmit` e `npm run build` passaram, sem erro no console.
- Fotos com Playwright do build local, usando os dados reais da produção de 01/12 (lidos pelas funções de leitura do
  container): as 7 abas no computador; Resumo, Perfil e Posts no celular; Resumo no escuro.
- **Não verificado:**
  - os botões que gravam no Google (salvar descrição, serviços, link, botão Agendar, enviar foto, responder avaliação,
    agendar, publicar e apagar post), porque mexem no Perfil real;
  - a tela do LinkedIn, que usa as mesmas peças.

## Publicado
- Com o ok da Jessica ("pode publicar"): push `bb1e3aa` (inclui `648bce0`) e rebuild do painel na VPS. `/presenca/` e `/editorial/` responderam 200.

## Decisões e porquês
- Na aba Site e IAs, "Pronto para as IAs?" subiu para o topo, por ser a checagem que pede ação.
- As melhorias saem ordenadas por prioridade (alta, média, baixa).
- Avaliações abre em "Todas" quando não há nenhuma sem resposta (hoje: 15 avaliações, todas respondidas).

## Pendente
- Publicar na VPS: esperando o ok da Jessica.
- As próximas telas, uma por vez.

## Próxima sessão
Se a Jessica autorizar: `git push` e, na VPS, `cd /home/orbit-src && git pull && cd apps/web && npm run build && cp -r
out/* /var/www/orbit-web/`.
