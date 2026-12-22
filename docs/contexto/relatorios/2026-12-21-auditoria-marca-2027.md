# Auditoria de marca e rebranding 2027 (21/12/2026)

## Pedido
A Jessica pediu para instalar uma skill de rebranding ("a mais poderosa de todas") e usá-la para analisar o projeto
inteiro da Dra. Letícia. No meio da análise, acrescentou: "está tudo muito escuro, sem texturas, não está atrativo,
precisamos rever tudo para o ano que vem".

## Feito
- Plugin `brand-building-skills` instalado no perfil `.claude-conta-2`. O relatório da instalação está em
  `C:\Users\prosy\relatorios-claude\2026-12-21-skill-rebranding.md`.
- `.agents/brand-context.md`: ficha da marca no formato das skills de marca, montada só com dados confirmados.
- `docs/AUDITORIA_DE_MARCA_2026-12.md`: resumo da auditoria, do diagnóstico, das rotas e das decisões pendentes.
- Artefato privado com a análise completa, a grade do feed e os esboços das 3 rotas:
  https://claude.ai/artifact/5RP7taskcb6JgXN1epEbr2. A fonte ficou no scratchpad da sessão (`marca-2027.html`).
- `docs/CONTEXTO_PROJETO.md`: entrada nova apontando para a auditoria.

## Verificado
- Números lidos do banco do Orbit em produção, só com leitura (`instagram_posts`, `social_metrics` `ig_raio_x` de
  30/11, `scheduled_posts` + `content_pieces`).
- Brilho e detalhe medidos com PIL nas 52 capas de 25/11 a 21/12, baixadas de `/media`.
- A grade foi montada e olhada.
- **Não verificado:**
  - se as arrobas sem o "2" estão livres;
  - os números de dezembro, que ainda acumulam;
  - quem é a mulher na peça "TRABALHO / Letícia Barros" de 09/12 (pode ser a Dra. ou uma foto de banco).

## Decisões e porquês
- **Reposicionamento com renovação visual, não rebranding total:** o valor do dourado, das fontes e do nome é alto, e o
  problema está na execução (feed escuro e liso, a Dra. ausente, dois públicos no mesmo perfil).
- **Rotas como esboço em CSS, não como peças:** a Dra. escolhe o caminho antes de gastar produção.
- A proposta de 1 post por dia contraria a regra de 10/11 (2 por dia). Ficou como decisão dela, sem aplicar.

## Pendente
As 6 decisões da Dra., listadas em `docs/AUDITORIA_DE_MARCA_2026-12.md`. Nada foi agendado, apagado ou alterado no
Orbit nem no Instagram.

## Próxima sessão
Com a rota escolhida, produzir 6 peças-modelo (2 estáticos, 2 capas de carrossel, 2 capas de Reels) e mostrar com o
arquivo de conferência. Antes de terminar qualquer peça, conferir a textura na miniatura de 300 px.
Skills: `brand-building-skills:brand-identity`, `brand-building-skills:brand-launch` e `leticia-carrossel`. As regras
de `docs/MANUAL_CONTEUDO_REDES.md` continuam valendo.

## Continuação: renovação 2027 (mesmo dia)

- **Pedido:** manter os formatos e trocar as cores e texturas ("moderno, hoje está tudo muito antigo, escuro"). Pesquisar
  tendências de 2027, os pensadores de branding e a aplicação no jurídico. Renovar site, posts, estratégia e o Orbit.
  Vetada a frase "vou ser sincera com você".
- **Feito:**
  - página de renovação (artefato privado https://claude.ai/artifact/WCaxTFbFkZwiCz89WsYs5V) com as 3 rotas (Mar de
    Vitória, Argila e Sol, Arquivo Riso) aplicadas aos 6 formatos, usando fotos do banco e o retrato real da Dra.;
  - resumo em `docs/RENOVACAO_2027.md`;
  - frase vetada retirada de `.claude/skills/voz-leticia/SKILL.md`, de `docs/CADERNO_DA_MARCA.md` e da primeira página
    (versão 2).
- **Verificado:**
  - a página foi renderizada uma vez no Edge sem interface e 4 ajustes foram feitos;
  - a peça "TRABALHO" de 09/12 tem a própria Dra. (corrige o "não verificado" acima).
- **Fontes:** estão listadas na página. A Pantone 2027 (Aqua Splash) foi confirmada em várias publicações. As listas de
  tendência são blogs de agência, então valem como direção, não como dado.
- **Pendente:** as 6 decisões da Dra. (`docs/RENOVACAO_2027.md`).
- **Próxima sessão:** com a rota escolhida, levar a paleta para os modelos do Orbit e fazer as 6 peças-modelo. Skills:
  `brand-building-skills:brand-identity` e `brand-building-skills:brand-guidelines`.

## Continuação 2: paleta Champagne, gelo e ouro (mesmo dia)

- **Pedido:** "não gostei, eu ainda quero a cor com os elementos ouro, não quero fugir tanto das cores que já temos
  definidos, quero uma cor champagne, branco gelo, bege um pouco mais brilhante [...] estude a psicologia das cores [...]
  cores principais e secundárias [...] complementares e a aplicação na elegância e no direito".
- **Feito:** paleta nova em `docs/RENOVACAO_2027.md` (seção "Versão 2") e artefato privado
  https://claude.ai/artifact/EPkUcJicBBp6f4YtFRZ6BD com psicologia das cores, principais, secundárias, duas
  complementares, regra 60-30-10, tabela de contraste e as 6 peças nas duas variações. Fonte no scratchpad
  (`paleta-champagne.src.html` + `build_paleta.py`).
- **Verificado:** contraste calculado pela fórmula WCAG para todas as combinações; a página foi renderizada no Edge sem
  interface e conferida.
- **Decisões:** o ouro claro dá contraste de 1,6 a 2,1 sobre os fundos claros, então fica só em elementos gráficos e o
  texto dourado usa o ouro escuro. A complementar azul-noite é a recomendada por ser o complemento do ouro (contraste
  5,6). As rotas da primeira versão ficam só como registro.
- **Não verificado:** a pesquisa sobre champagne e bege especificamente é fraca (blogs de mercado); está dito na página.
- **Pendente:** a Dra. aprova a base e escolhe a complementar A ou B.

## Continuação 3: texturas e manual profissional 2027 (mesmo dia)

- **Pedido:** "Quero variações das texturas também". Depois: estudar design profissional (fontes premium, espaçamento,
  disposição), tirar a cara de IA, GEO e SEO para sair nas respostas das IAs, Instagram, TikTok, Google e LinkedIn, com
  foco em crescimento.
- **Feito:**
  - página da paleta (versão 2 do artefato https://claude.ai/artifact/EPkUcJicBBp6f4YtFRZ6BD) com 8 texturas: papel
    algodão, cetim champagne, linho, papel vergê, mármore claro, folha de ouro, relevo seco e pérola, mais a tabela
    de textura por formato;
  - `docs/MANUAL_PROFISSIONAL_2027.md` e o artefato https://claude.ai/artifact/1Xq2WFDQAnQ15KBwudYeC6.
- **Verificado:** as texturas foram renderizadas no Edge sem interface (o mármore precisou de 3 ajustes até não parecer
  mancha; a folha de ouro e o selo seco, de 1). A página do manual também foi renderizada; o Edge sem interface não abre
  janela de celular, então a largura de celular não foi conferida.
- **Decisões:**
  - as texturas da página são procedurais (CSS e SVG) só para escolher; para produção, a recomendação é escanear
    papel real, porque ruído gerado é sinal de IA;
  - o LinkedIn não muda até 31/01/2027 (regra da skill `leticia-linkedin`).
- **Não verificado:** a licença das fontes para renderização em servidor; os números de busca por IA que vêm de empresas
  que vendem ferramentas (estão marcados como direção).
- **Pendente:** as 5 decisões do manual, mais a base da paleta e a cor complementar.

## Continuação 4: peças-modelo e pesquisa profunda (mesmo dia)

- **Pedido:** "Crie 1 carrossel, 1 estático, com as cores que mandou e as texturas, quero ver exatamente como vai ficar".
  Depois: pesquisar a internet inteira (conceitos, produções profissionais com IA) "antes de escolher qualquer coisa".
  E a pergunta: "de onde saiu esse azul?".
- **Feito:**
  - `producao/renovacao-2027/modelos/gerar.py` (Playwright) e `conferencia.json`: estático Manchete "Saiu às 23h.
    Voltou às 7h." (papel vergê) e carrossel "5 direitos de quem está grávida e trabalha" (7 páginas, algodão e cetim,
    fecho com retrato real em pérola). Página de conferência: https://claude.ai/artifact/SpHxHZQXMiJZZLZ8Kga4CT;
  - dossiê `docs/PESQUISA_PROFUNDA_2027.md` e artefato https://claude.ai/artifact/RqqrdQLPfBLKWhH4LfFnp1.
- **Verificado:** as 8 imagens foram renderizadas e olhadas. As citações legais foram escritas de memória: ADCT art. 10,
  II, b; Súmula 244, I, TST; STF Tema 497; CLT arts. 392 § 4º I e II, 396 e 66; OJ 355 SDI-1; Lei 11.770/2008.
  **Não conferidas** em fonte oficial: a Dra. precisa revisar.
- **Decisões:**
  - fonte Libre Franklin no lugar da Inter (já é a do painel), Playfair mantida no Manchete e EB Garamond no carrossel,
    até decidirem a fonte premium;
  - foto do estático: Pexels 7623555 (Miriam Alonso), baixada para `_fotos_pexels`. O autor da 6991886 (gestante)
    não está registrado.
- **Pendente:**
  - escolher paleta, complementar, fonte e textura;
  - conferir o interruptor de IA do Search Console;
  - versão 2 das peças (linha fina e citação nas páginas internas).

## Continuação 5: uma arte de cada estilo e versão 2 premium (mesmo dia)

- **Pedido:**
  - "preciso que crie uma arte com cada um dos meus estilos, quero ver como cada um ficará de fato";
  - "faça os ajustes de acordo com as pesquisas que foram feitas, já adequando a produção premium de design";
  - resposta à decisão 10: a Dra. aceita ser fonte da imprensa capixaba ("sim"), anotada em
    `docs/MANUAL_PROFISSIONAL_2027.md`.
- **Feito:**
  - `producao/renovacao-2027/modelos/gerar_estilos.py`, com 9 estilos: capa Flagrante, capa Moldura Viva (Mito ou
    Lei), capa Domingo com a Dra., Notícia Recorte, Palavra de Ouro, Papel e Ouro (recibo do 13º), Verbete (aviso
    prévio), Frase e Pergunta. Somados ao Manchete e ao carrossel de `gerar.py`, são 11 estilos;
  - textos e base legal em `conferencia-estilos.json`.
- **Versão 2, com os ajustes da pesquisa:**
  - textura real: papel 7598536, linho 7794364 e sombra de janela 25685899 do Pexels, tratadas em
    `modelos/texturas/` (JPG fora do git; recriar com as fotos originais), no lugar do ruído gerado;
  - café como cor escura de destaque no lugar do azul;
  - dourado profundo nas letras sobre fundo claro;
  - seção "Na prática" nas páginas internas do carrossel;
  - frase de apoio maior no Manchete.
  - A v1 fica guardada em `pecas/`.
- **Página de conferência:** https://claude.ai/artifact/9775pzh8tsiaM7qQ4CHXeD
- **Fotos novas:** Pexels 8719576 (carteira) e 6892909 (calendário).
- **Verificado:** as 17 imagens da v2 foram renderizadas e conferidas na folha de miniaturas.
- **Não verificado:** as bases legais das legendas, escritas de memória (CLT arts. 6º, 66, 67, 146, 386, 392, 396,
  459, 461, 473, 477, 483, 487 e 488; Súmulas 171, 244, 261 e 428 do TST; Leis 605/1949, 4.090/1962, 4.749/1965,
  11.770/2008, 12.506/2011 e 14.611/2023). A Dra. precisa revisar.
- **Pendente:** a fonte premium, a aprovação da Dra. e o escaneamento de papel físico (opcional, porque as fotos
  reais já resolvem).

## Continuação 6: capa Domingo com a Dra. refeita (v3)

- **Pedido:** "Essa capa de reels está horrível, melhore com tudo que pesquisamos".
- **Causa:** a v2 usou recorte da Dra., que já tinha sido reprovado em 10/11 (`producao/reels/capas_dra.py` usa a foto
  inteira em quadro 3D). Além disso, o recorte saiu cortado nos joelhos, o quadro ficou torto e o título era vago.
- **Feito:** `producao/renovacao-2027/modelos/gerar_domingo.py`, que gera `estilo-domingo-capa-v3.jpg`:
  - foto inteira `estudio-claro-cadeira`, aproximada até o rosto ler bem na miniatura;
  - quadro de galeria em 3D com paspatur, sombra na parede e luz de janela real aquecida;
  - gancho com o assunto ("O que entra na sua rescisão?"), alinhado à esquerda;
  - botão "Assista" em café.
  - Página de conferência atualizada (versão 2 do artefato). A v2 da capa fica guardada.
- **Verificado:** a capa foi renderizada e conferida no tamanho cheio e no recorte de 3:4 da grade.

## Continuação 7: capa Domingo sem quadro (v4)

- **Pedido:** "Não quero dentro desse quadro, é brega."
- **Feito:** `gerar_domingo.py` passou para a v4, uma capa de revista.
  - Foto inteira `estudio-claro-cadeira`, sem recorte e sem filtro, ocupando a capa e esmaecendo no papel em cima e
    embaixo.
  - Gancho "O que entra na sua rescisão?" no alto e botão em café.
  - Página de conferência atualizada (versão 3 do artefato). A v3 (quadro) fica guardada.
- **Memória:** quadro ou moldura em volta da foto da Dra. é "brega"; atualizei `domingo-com-a-dra`.
- **Verificado:** a capa foi renderizada e conferida no tamanho cheio e no recorte de 3:4.

## Continuação 8: análise geral ("Analise tudo")

**Pedido:** "Analise tudo", depois da capa do Domingo v4.

**Feito:** as 17 artes v2/v4 foram revistas lado a lado e cruzadas com a memória, o manual profissional e o manual de conteúdo.
- `docs/RENOVACAO_2027.md` e a memória `rebranding-2027` ainda recomendavam o azul-noite como complementar. Agora dizem
  café como acento escuro, e o azul aparece como descartado.
- `gerar_domingo.py`: a docstring falava da v3 e havia uma constante `OURO3D` sem uso. As duas foram corrigidas.

**Problemas encontrados nas artes (nenhuma refeita; esperando ok da Jessica):**
1. Moldura em volta de foto, que ela chamou de "brega" em 21/12:
   - fecho do carrossel (Dra. dentro de arco dourado);
   - Moldura Viva / Mito ou Lei (foto em quadro dourado).
2. Recorte da Dra., já reprovado: estilo Pergunta.
3. Frase "Atestado não é favor. É documento." usa a fórmula "não é X, é Y", proibida pelo manual 2027.
4. Notícia Recorte:
   - linhas cinzas fingindo texto, com cara de modelo;
   - letra de 20px no cabeçalho da lei, abaixo do mínimo de 22px.
5. Pergunta:
   - selo, monograma gigante ao fundo e barra que imita o Instagram, ou seja, excesso de elementos;
   - @ com "2".
6. A capa do carrossel tem metade escura (café), contra a regra do feed claro (escuro só como acento).
7. Assinatura do rodapé diferente em cada estilo ("OAB/ES 39.948" sozinho ou com o nome).
8. Tamanhos de letra fora da escala do manual (118, 112, 104, 86, 58...) e mais de 3 tamanhos por peça.

**Verificado:** sintaxe do `gerar_domingo.py` (ast). Nenhuma arte foi renderizada nesta continuação.

**Pendente:** a Jessica decidir se gera a v3 das artes com essas correções. As decisões da Dra. continuam iguais.

**Próxima sessão:** com o ok, gerar versões novas (nunca sobrescrever) dos estilos 1 a 8 acima e republicar a conferência
9775pzh8tsiaM7qQ4CHXeD.

## Continuação 9 (22/12/2026): artes v3 com a análise aplicada

**Pedido:** "ok" para os 8 ajustes da continuação 8.

**Feito:** o gerador `producao/renovacao-2027/modelos/gerar_v3.py` é novo; os de v2 ficam intactos. Ele aceita nomes de
peças como argumento e aborta se o arquivo já existe.
- Versões geradas:
  - v3 de 8 estilos, do Manchete e das 7 páginas do carrossel;
  - Domingo v5, porque a v3 já era a do quadro; muda só o título, que passou a 128 px;
  - Pergunta e Palavra de Ouro em v4. As v3 delas tinham a foto com borda reta e "útil." sozinho na linha, e ficaram guardadas.
- Mito ou Lei e fecho do carrossel: a foto não fica mais em moldura; ela esmaece no papel.
- Pergunta: retrato inteiro (`escritorio-logo-blusa-branca.jpg`) no lugar do recorte. Saíram o monograma, o selo e a barra do Instagram.
- Frase: "Com atestado, a falta não sai do seu salário." A base legal passou a ser Lei 605/1949, art. 6º, § 1º, "f".
- Notícia: arts. 2º e 5º da Lei 14.611/2023 no lugar das linhas cinzas.
- Legendas: as da Frase e da Notícia saíram da fórmula "não é X, é Y".
- `conferencia-estilos.json` aponta para as versões novas, e a página 9775pzh8tsiaM7qQ4CHXeD foi republicada (versão 4).

**Verificado:** todas as peças foram renderizadas e conferidas por folha de contato. O texto dos arts. 2º e 5º da Lei
14.611 foi escrito de memória e **não foi conferido** no Planalto: a Dra. precisa conferir.

**Pendente:** a aprovação da Jessica e da Dra. As decisões da continuação 8 continuam abertas.

## Continuação 10 (22/12/2026): grade harmônica do feed

**Pedido:** "qual seria uma sequência harmônica para postar? faça como se fosse a grade do feed".

**Feito:** montei a imagem `producao/renovacao-2027/modelos/pecas/grade-feed-2027-v1.jpg`, que fica fora do git
(regra `producao/**/*.jpg`).
- Formato: 12 posições, uma semana de terça a domingo, 2 publicações por dia, conforme a regra da grade.
- As capas de Reels aparecem cortadas no 3:4 do perfil.
- Ordem de publicação:
  1. terça: Manchete às 12h e Flagrante às 19h;
  2. quarta: carrossel da gestante e Mito ou Lei;
  3. quinta: Pergunta e Frase;
  4. sexta: Notícia e Flagrante nº 2, a produzir;
  5. sábado: Palavra de Ouro e Mito nº 2, a produzir;
  6. domingo: Verbete às 12h e Domingo com a Dra. às 15h30.
- O Recibo do 13º ficou de fora porque depende da data ("venceu ontem").

**Decisões:**
- Foto e tipografia se alternam na grade.
- As duas peças com a Dra. não ficam vizinhas.
- A faixa escura do "SALÁRIO" fica isolada entre peças claras.
- São 12 peças, múltiplo de 3, para não desalinhar as linhas do feed atual.

**Nada foi agendado.**
