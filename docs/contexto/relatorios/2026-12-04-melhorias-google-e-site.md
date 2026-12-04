# 04/12/2026 — Melhorias do "Google e site" (Letícia Barros)

## Pedido
Print da aba Melhorias (7 itens) com "vamos resolver essas questões".

## Feito
- **Páginas sem Analytics** (`bio/index.html`, `lp/calculadora-13-salario.html`): o trecho do GA4 (G-5B513VWB4D,
  carregado na 1ª interação ou em 2 s, igual às outras LPs) foi inserido direto nos arquivos do ar, via SSH root
  (dono `siteleticia` mantido). Backup em `/root/backups/site-leticia-ga-20261204/` na VPS. Só o GA subiu; o trabalho
  local ainda não publicado da calculadora (botão "Enviar esta calculadora", link para /calculadoras/) não foi ao ar.
- Mesmo trecho nas fontes locais: `lp/bio/index.html`, `lp/calculadora-13-salario.html`, modelo de
  `lp/_gerar_calculadoras.py` e do índice em `lp/_gerar_calculadoras_2.py`; os dois geradores foram rodados de novo
  (todas as `lp/calculadora-*.html` e `calculadoras/index.html` agora têm GA; o diff só acrescenta linhas).
  **Sem commit**: esses arquivos estão misturados com trabalho em andamento de outra sessão.
- **"blog/index.html sem descrição"** era falso alarme: a página tem descrição, mas o BeautifulSoup grava
  `content` antes de `name` e o verificador só aceitava a outra ordem. Corrigido `_meta` em
  `apps/api/app/services/checagem_site.py` + teste. Commit `a97a581` (enviado ao GitHub).

## Verificado
- `curl` nas duas páginas: HTTP 200 e GA presente.
- `pytest tests/test_checagem_site.py`: 3 passaram (o teste novo falhava antes da correção).
- **Não verificado:** a API na VPS ainda não tem o `a97a581` — o deploy foi barrado pela trava do modo automático.
  Até o deploy, o item do blog continua aparecendo no painel.

## Decisões e porquês
- Editar só o GA no arquivo do servidor (não subir a cópia local), para não publicar trabalho alheio inacabado.
- Itens do Perfil da Empresa (descrição do serviço, fotos) mudam conteúdo público: ficam para a Jessica confirmar.

## Pendente
- Deploy da API (Jessica): `cd /home/orbit-src && git pull --ff-only && cd deploy/vps && docker compose up -d --build api`.
- Depois do deploy, "Atualizar agora" no painel e marcar Analytics como feito.
- Perfil (Jessica/Dra.): descrever o serviço "Advogada Penal" (confirmar se o serviço é da Dra. Carolina Prado), enviar
  fotos novas (espaço, Dra., atendimento), pedir avaliações a clientes com caso encerrado, olhar a queda de aparições.
- Commit dos arquivos de `lp/` junto com o trabalho das calculadoras, por quem estiver nele.

## Próxima sessão
Conferir se a API foi publicada (`docker exec vps-api-1 grep -c "qualquer ordem" app/services/checagem_site.py`),
atualizar o painel e seguir com os itens do Perfil. Skills: `leticia-seo-local`, `contexto-orbit`.
