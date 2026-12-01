# Editorial (celular da Dra.) com duas formas de ver

## Pedido
- "vamos melhorar essa https://orbit.advogadaleticiabarros.com.br/editorial/".
- Depois: "me dê 3 versões para que eu possa escolher". As versões estão no artifact
  https://claude.ai/artifact/Vb3tzs7gdPymWiCwjAHK9E.
- Por fim: "Gostei do B e do C, consegue deixar para poder escolher?".

## Feito
- `app/(editorial)/editorial/page.tsx` ganhou a troca **Dias / Feed** no topo, salva no navegador.
- Componentes novos em `_components/`:
  - `vista-dias.tsx`: faixa de dias e grade de artes, com resumo de peças, postadas e para aprovar;
  - `vista-feed.tsx`: hoje e os 7 próximos dias em sequência, com Copiar legenda e Aprovar (ou Abrir);
  - `peca-midia.tsx`: miniatura com arte, capa ou primeiro quadro do vídeo, e etiqueta de status.
- `_lib/agrupar.ts` agrupa as pautas em dias de verdade (com teste `agrupar.test.mts`). `listarTodasPecas` faz uma
  chamada só, em vez de uma por pauta.
- A folha da peça (`peca-viewer-sheet.tsx`) ganhou título, quando sai e etiqueta de status. Aprovar, pedir alteração,
  legenda, primeiro comentário, baixar e marcar como postado continuam iguais.
- `editorial.css` foi reescrito com os tokens Satelis. Sai o tema dourado do layout.
- Removidos: barra de abas ("Ajustes" não fazia nada), `dia-card`, `dia-list` e `peca-card`.
- `/editorial/dia` leva para `/editorial`.
- `public/editorial-manifest.json`: nome e ícones da Satelis.

## Verificado
- `tsc --noEmit`, `npm run build` e o teste de agrupamento passaram.
- Fotos com Playwright do build local, usando as peças reais de 24/11 a 15/12 (lidas dentro do container) e as artes
  carregadas do servidor do Orbit: Dias no celular (claro e escuro) e no computador, Feed no celular e a folha da peça
  aberta. Sem erros no console.
- **Não verificado:**
  - aprovar, pedir alteração e marcar como postado, porque mexem em peças reais;
  - a miniatura do Reels pelo primeiro quadro, porque o teste não tinha o endereço do vídeo;
  - o app instalado no celular da Dra., que pode guardar o ícone antigo até ser reinstalado.

## Publicado
- Com o ok da Jessica ("pode publicar"): push `bb1e3aa` (inclui `648bce0`) e rebuild do painel na VPS. `/presenca/` e `/editorial/` responderam 200.

## Decisões e porquês
- Um dia passou a ser a data editorial, e só entram pautas com peça. Havia 261 linhas para 22 dias com peça.
- O Feed esconde as pautas do TikTok, que não têm arte, e mostra quantas são no cabeçalho do dia.
- Abre no dia de hoje; se hoje não tiver peça, no próximo dia que tiver.

## Pendente
- Publicar na VPS: esperando o ok da Jessica, junto com a tela Google e site (commit `648bce0`).

## Próxima sessão
Com o ok: `git push` e, na VPS, `cd /home/orbit-src && git pull && cd apps/web && npm run build && cp -r out/*
/var/www/orbit-web/`.
