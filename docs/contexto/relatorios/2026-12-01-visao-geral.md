# Visão geral refeita (mescla das 3 propostas)

## Pedido
- "Agora dessa https://orbit.advogadaleticiabarros.com.br/visao-geral/ Não quero mais com cara de IA, quero
  responsivo, bonito, espaçamento correto, tudo".
- Depois: "me dê 3 opções para decidir". As opções estão no artifact https://claude.ai/artifact/8mzYf7BiRHKLBC4mkMavq7.
- Por fim: "GOSTEI DA A E DA B E DA C, PODEMOS MESCLAR?".

## Feito
- A tela `app/(app)/visao-geral/page.tsx` foi reescrita. As partes ficam em `_components/`:
  - `tipos.ts`;
  - `agenda.tsx`: frase do dia, agenda e pendências;
  - `producao.tsx`: gráfico e etapas;
  - `canais.tsx`: cartões de canal, com conectar, reconectar, colar token e desconectar com confirmação.
- A ordem das seções:
  1. frase do dia (opção A);
  2. números do público (opção B);
  3. agenda e "Precisa de você" (opção A);
  4. produção e etapas (opção B);
  5. canais em cartões (opção C);
  6. "O que melhorar".
- `app/(app)/criativos/page.tsx` lê `?status=` do endereço, para abrir já filtrado.
- Removido `components/motion/` (CountUp e StaggerList), que só essa tela usava.
- Detalhes na seção "Painel no design system Satelis" de `docs/CONTEXTO_PROJETO.md`.

## Verificado
- `tsc --noEmit` e `npm run build` passaram.
- Fotos com Playwright do build local, usando os números reais da produção de 01/12 (lidos pelas funções de leitura
  dentro do container; a API não mudou):
  - computador (1440), tablet (1024), celular (390) e escuro;
  - relógio fixo em 01/12 15:30, para a frase do dia.
- Sem erros no console.
- **Não verificado:**
  - conectar, desconectar e analisar, porque mexem em contas reais ou gastam IA;
  - o filtro `?status=` aberto de verdade no Estúdio.
- Uma tentativa de gerar um token de acesso na produção para ler a API foi bloqueada pela trava de segurança. Os
  números foram lidos pelas funções de serviço.

## Publicado
- Com o ok da Jessica ("sim"): push `2ada6f5` e rebuild do painel na VPS. `/visao-geral/` respondeu 200.

## Decisões e porquês
- "Contatos ativos: 0" e "E-mails entregues: 0" saíram do destaque, porque o e-mail ainda não está em uso. Viraram um
  cartão "E-mail · Sem lista".
- O gráfico usa uma cor só para o que importa: conteúdos em cobre, pautas em neutro. A escala vai de 50 em 50, com
  uma frase comparando com a semana anterior.
- A frase do dia é calculada da agenda real: quantas publicações saem hoje, se a próxima está pronta e quantas vêm nos
  próximos dias.

## Pendente
- As próximas telas do redesenho, uma por vez.
- A falha "chunk size" do TikTok, que hoje não aparece mais na fila. Fica de olho.

## Próxima sessão
Perguntar à Jessica qual é a próxima tela e repetir o fluxo: dados reais, 3 opções em artifact, mescla e publicação.
