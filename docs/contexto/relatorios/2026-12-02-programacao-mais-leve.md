# Programação Editorial mais leve para abrir (02/12/2026)

## Pedido
"Programação editorial está um pouquinho pesada para abrir."

## Causa (medida no banco de produção, só leitura)
- Ao abrir, a tela baixava `/content` (505 peças, ~1,3 MB em JSON) e `/pautas` (845 pautas com a apuração inteira,
  ~1,7 MB), mas das pautas só usa id, título e área.
- O nginx tem `gzip on` com o `gzip_types` padrão (só `text/html`), então o JSON da API ia sem compressão.

## Feito
- API: `GET /pautas/titulos` devolve só `id`, `titulo` e `area` do cliente (consulta só dessas colunas).
- API: `GZipMiddleware(minimum_size=1000)` em `app/main.py`; respostas acima de 1 KB vão comprimidas para quem aceita
  gzip, o que vale também para Planejamento, Visão geral etc. A API não tem resposta em fluxo (SSE), então nada trava.
- Painel: `programacao/dados.ts` usa `/pautas/titulos`.
- Estimativa: de ~3 MB para algo perto de 0,3 MB por abertura (JSON comprime 5 a 8 vezes). Não medido em produção:
  gerar um acesso para medir a API foi barrado pela trava de segurança, com razão.

## Verificado
- Testes novos em `tests/test_pautas_router.py` (`/pautas/titulos` traz só as 3 chaves e só do próprio cliente;
  `/pautas` vem com `content-encoding: gzip`). Suíte inteira: 440 passaram.
- `tsc --noEmit` e `npm run build` sem erros.

## Pendente
Publicar quando a Jessica pedir. Desta vez **API e painel**: backup do banco, `docker compose up -d --build api`,
depois o build do painel.
