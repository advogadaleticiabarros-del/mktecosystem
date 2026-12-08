# Criação: família Notícia no Orbit (08/12/2026)

## Pedido
"coloque os formatos NOVOS NO ORBIT, PARA QUE EU POSSA PRODUZIR DIRETO POR LA". São os formatos de notícia e decisão
escolhidos no mesmo dia: o C (Recorte), o preferido, e o B (Agora), usado no post do TRT-ES.

## Feito
- `app/criacao/catalogo/noticia.py`: 5 estilos novos. Detalhes em `docs/ESTILO_NOTICIA.md`.
  - `noticia_agora` e `noticia_recorte`: estáticos de 1080×1440.
  - `car_noticia_agora` e `car_noticia_recorte`: carrosséis de 5 páginas com o mesmo miolo (o que aconteceu, a lei, o
    que você faz e o fecho com o retrato).
  - `story_noticia`: story "Post novo · Notícia" com a capa Agora em miniatura.
- Desenhos em `app/criacao/modelos/`: `_noticia.html` (páginas comuns) e um arquivo por estilo.
- `estilos.py`: a família entra na tela logo depois de Manchete. O teste de formatos aceita carrossel de 5 páginas só
  para a família Notícia.
- A tela não mudou: as famílias vêm da API.

## Verificado
- A suíte da API passou inteira: 520 testes.
- Os 5 estilos foram desenhados localmente com o `DesenhistaPlaywright` e conferidos na prancha. No Recorte, o selo
  cobria a data e sobrava papel vazio; as duas coisas foram corrigidas.
- **Produção:**
  - backup do código em `/root/orbit-backups/orbit-src-antes-de830b5-*.tgz`;
  - `git pull` e `docker compose up -d --build api` (de 6a12d0c para de830b5; só este commit mexe em `apps/`);
  - a API subiu sem erro e os 5 estilos aparecem no catálogo;
  - o `noticia_recorte` e o `car_noticia_recorte` foram desenhados dentro do contêiner.
- **Não verificado:** a tela da Criação no navegador, com login.

## Próximos passos
- A Jessica cria a primeira peça pela Criação (família Notícia) e diz se a IA preencheu bem os campos.
- O formato A (carimbo "Decisão") não foi feito, porque ela não escolheu.
