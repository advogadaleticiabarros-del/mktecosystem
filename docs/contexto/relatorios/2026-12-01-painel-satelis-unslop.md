# Painel no design system Satelis, sem cara de IA (parte 1 de várias)

## Pedido
"vamos refatorar as telas do orbit? Tirar a cara de IA de tudo (github.com/heydamir/unslop) e preciso que siga o design
system da SATELIS". Decisões da Jessica:
- nome **satelis | conteúdo**;
- só os temas Claro e Escuro;
- "vamos por partes, todas as telas, mas uma de cada vez".

## Feito
- Auditoria unslop do `apps/web`, com cara de IA forte:
  - 5 temas coloridos e botão em degradê dourado;
  - brilho e blob orbital no login;
  - cartões que sobem e brilham no hover;
  - Chakra Petch e "ORBIT" em caixa-alta;
  - ícones Sparkles e Wand, e emoji na Auditoria;
  - "Bem-vinda de volta!" e "Segurança de nível empresarial";
  - menu só de ícones, com o avatar "LB" fixo.
- Parte 1 (base + login): detalhes na seção "Painel no design system Satelis" de `docs/CONTEXTO_PROJETO.md`.
  Arquivos alterados:
  - `app/globals.css`, `app/layout.tsx` e `app/login/page.tsx`;
  - `components/app-shell.tsx`, `components/theme-provider.tsx` e `components/satelis-logo.tsx` (novo);
  - `components/ui/{button,card,input,badge,tabs}.tsx`;
  - `public/marca/*` e os favicons;
  - removidos: `ambient-glow`, `cursor-glow`, `logo-mark` e `theme-switcher`.
- Fonte do caderno: `C:\Users\prosy\Desktop\PROJETOS\MINHA EMPRESA\kit-marca-satelis` (fora do git deste repositório).

## Verificado
- `tsc --noEmit` e `npm run build` passaram. O primeiro build falhou ao baixar a Instrument Sans do Google Fonts; o
  segundo passou sem nenhuma mudança.
- Fotos com o Playwright do build servido localmente:
  - login no computador (1440) e no celular (390);
  - casca com o menu em Configurações, nos temas claro e escuro.
- **Não verificado:**
  - as telas internas com dados reais da API (as fotos foram tiradas sem backend);
  - (publicação feita depois: veja a seção Publicado abaixo).

## Publicado
- Com o ok da Jessica ("pode publicar"): push `4157efc` e rebuild do painel na VPS. A cópia anterior está em `/root/backup-orbit-web-20261201`.
- `https://orbit.advogadaleticiabarros.com.br/login/` respondeu 200; a foto mostra o login novo.

## Decisões e porquês
- Os tokens do caderno foram ligados aos nomes do shadcn (`--primary` = ação Noite, `--accent` = fundo do hover), para
  que todas as telas herdem a marca sem reescrever cada uma.
- O cobre do caderno ganhou o nome `--cobre*`, porque `--accent` colide com o shadcn.
- O menu foi agrupado (Produção, Canais, Resultados, Sistema), porque 16 itens só de ícones eram ilegíveis.
- No login, saíram "Lembrar de mim" e "Esqueci minha senha", que estavam desativados e não funcionavam.
- Foi incluído "Sair", e o e-mail de quem entra fica guardado no navegador para mostrar as iniciais.

## Pendente
- As outras telas, uma por vez, na ordem da lista do CONTEXTO_PROJETO. A Jessica confere cada uma.
- Escolha de aparência na tela Configurações (vai junto com essa tela).

## Próxima sessão
Abrir `app/(app)/visao-geral/page.tsx` e rodar a skill `unslop:unslop` só nessa tela, já com a direção decidida
(caderno Satelis). Tirar `StaggerList`/`CountUp`, usar `o-stat` (número + comparação), etiquetas `positivo`/`atencao`.
Conferir com foto do Playwright (script de exemplo: `npx serve out -l 4319` + Chromium, com `localStorage.token`).
