# Google e site: abas Perfil e Buscas

## Pedido
- "melhore essa https://orbit.advogadaleticiabarros.com.br/presenca/#perfil".
- No meio: "https://orbit.advogadaleticiabarros.com.br/presenca/#buscas deixe mais analítico, está muito listado e
  preciso de mais resultados".

## Feito
- **Perfil** (`apps/web/app/(app)/presenca/_components/aba-perfil.tsx`, separada de `abas-gestao.tsx`):
  - prévia de como o Perfil aparece no Google, que acompanha a edição;
  - dados organizados: categorias, horário com o dia de hoje, área de atendimento limpa;
  - atributos em português, só os ligados;
  - serviços sem descrição marcados e serviços padrão traduzidos;
  - link do site dizendo se tem rastreio;
  - fotos por tipo, com as que faltam.
- **Buscas** (`aba-buscas.tsx`, `_lib/buscas.ts` com teste):
  - números do site, temas e faixas de posição;
  - "Perto do topo", com cliques a mais estimados por mês;
  - "Aparece e ninguém clica";
  - "O que mudou" (subiram, caíram, novas);
  - tabela completa com filtro.
- **API** (`apps/api/app/services/presenca_google.py`): 1000 buscas (eram 250), as dos 28 dias anteriores e 250 páginas
  (eram 100). Teste em `tests/test_presenca_google.py`.

## Verificado
- API: `pytest` completo, 435 testes passando.
- Web: `tsc`, `npm run build` e `buscas.test.mts` passaram.
- Fotos com Playwright, usando os dados reais de 01/12: Perfil no computador e no celular, Buscas no computador.
- **Não verificado:**
  - a busca nova no Google de verdade: precisa publicar a API e rodar "Atualizar agora";
  - "O que mudou", que só aparece depois dessa atualização;
  - os botões que salvam no Google.

## Decisões e porquês
- As 250 buscas antigas somavam 1.407 das 27.256 aparições (5%), porque o Google esconde as buscas raras. 1000 é o
  máximo que vale a pena por atualização; a tela diz quanto do total as buscas listadas cobrem.
- O ganho estimado usa a taxa média de clique por posição (estimativa de mercado), e a tela avisa que é estimativa.
- Atributos desligados saíram: "requires appointments" aparecia como se fosse verdade.

## Publicado
- Foi ao ar junto com a publicação de outra sessão (`8f3c361`, 01/12 às 16h04): a API foi reconstruída e o painel copiado. A VPS tem `consultas_anteriores` no código, e o JS do painel tem a prévia do Google.

## Pendente
- Depois, rodar "Atualizar agora" na aba Google e site para trazer as 1000 buscas.
- Próximo pedido: 3 versões do Planejamento.

## Próxima sessão
Com o ok: `git push`; na VPS, `cd /home/orbit-src && git pull && cd deploy/vps && docker compose up -d --build api`
(só a API) e depois o rebuild do painel.
