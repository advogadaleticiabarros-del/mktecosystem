# Prova social a partir das avaliações do Google (09/12/2026)

## Pedido
Jessica: "pegar os depoimentos do Google e colocar um botão de produzir prova social, e ir para o módulo de criação;
todos os perfis precisam dessa prova social, e podemos produzir direto de lá. Pode ser para o feed ou para os stories,
e segue a identidade (design system) de cada usuário." Nome na arte: **primeiro nome + inicial** (escolha dela).
Advocacia: ela pediu "para todos". Combinado: o botão aparece em todas as contas, mas na advocacia a peça sai marcada
"bloqueia" (OAB), porque o Provimento 205/2021 proíbe depoimento de cliente.

## Feito
- `apps/api/app/criacao/prova_social.py` (módulo novo): paleta (fundo, texto, destaque) e fontes tiradas de
  `TenantConfig.identidade_visual` de cada conta, nome curto, trecho do depoimento cortado em frase inteira, avisos
  (bloqueio da OAB) e legenda pela IA da conta, com um texto de reserva se a IA falhar.
- `apps/api/app/criacao/modelos/prova_social.html`: modelo único para feed (1080×1350) e Stories (1080×1920, áreas
  seguras), com encaixe automático do texto.
- `apps/api/app/routers/criacao.py`:
  - `GET /criacao/prova-social/avaliacoes` lista as avaliações de 4 e 5 estrelas com texto, lidas do último painel
    Google guardado.
  - `POST /criacao/prova-social` (`avaliacao`, `formato`) cria a peça.
  - Redesenhar não deixa mudar o depoimento nem trocar o estilo.
  - Reescrever refaz só a legenda.
  - Pautas `origem="prova_social"` ficam fora da lista do Planejamento na Criação.
- `apps/api/app/criacao/estudio.py`: `conferir` soma os avisos da prova social. Também ganhou a propriedade `Estudio.ia`.
- Tela:
  - `apps/web/app/(app)/criacao/prova-social.tsx`: painel "Prova social" na Criação.
  - `criacao/page.tsx`: liga o painel, aceita `?avaliacao=<name>` e trava os campos do depoimento.
  - `presenca/_components/abas-gestao.tsx`: link "Produzir prova social" em cada avaliação de 4 ou 5 estrelas.
- Testes: `apps/api/tests/test_prova_social.py` (8 testes).

## Verificado
- Os 536 testes da API passaram.
- `tsc --noEmit` do painel passou. O ESLint não roda (o projeto não tem `eslint.config`).
- Artes desenhadas com o Playwright local nas identidades da Rafa (feed e Stories) e da Letícia (feed longo): cores e
  fontes certas, e o texto longo encolhe até caber.
- **Não verificado:** a tela no navegador, o deploy na VPS e a publicação de Stories (segue o caminho dos outros
  estilos "story", que é só Aprovar).

## Decisões e porquês
- **Texto da avaliação vem do servidor, nunca da tela.** A peça só é criada a partir do painel do Google guardado
  daquela conta, para ninguém publicar um "depoimento" que não está no Google.
- **Depoimento travado.** A tela não deixa editar e a rota ignora mudanças nos campos `depoimento`, `autor`, `nota` e
  `quando`. Texto longo vira trecho com "…", e a peça mostra um aviso de "atenção".
- **Modelo próprio em vez dos estilos da conta.** Os estilos de cada conta têm campos de matéria (título, apoio), que
  não servem para depoimento. Por isso o modelo é um só, pintado com as cores e fontes da conta.
- **Escolha automática das cores:**
  - fundo = a cor mais clara;
  - texto = a mais escura, com contraste de pelo menos 7:1;
  - destaque = primeiro nome de cor que bata com destaque/primária/assinatura/dourado/rosé; sem isso, a cor mais
    saturada, ignorando cores de WhatsApp, oferta e pink;
  - para fixar à mão: `identidade_visual.prova_social = {fundo, texto, destaque, tema}`.
- **Fontes fora das três embutidas** (EB Garamond, Inter, Playfair Display) vêm do Google Fonts na hora de desenhar.
- **Advocacia:** a peça é gerada, mas o aviso "bloqueia" impede aprovar e postar (na tela e no MCP). O aviso é
  recalculado em todo redesenho, então não some.

## Pendente
- Deploy na VPS: esperando o ok da Jessica.
- A Jessica decide se quer o dourado metálico da Letícia nessa arte. Por enquanto não faz diferença, porque na
  advocacia a peça fica bloqueada.
- Conferir no navegador com uma conta de estética que tenha o Google conectado.

## Próxima sessão
Depois do deploy, abrir a Criação de uma conta não jurídica, produzir uma prova social de feed e uma de Stories e
olhar a arte. Skills: `contexto-orbit`, `relatorio-final`.
