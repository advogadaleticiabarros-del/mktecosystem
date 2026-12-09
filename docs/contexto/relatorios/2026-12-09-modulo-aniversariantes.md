# Módulo de aniversariantes no Orbit (09/12/2026)

## Pedido
"Faça um módulo de aniversariantes - Equipe - empresa - clientes etc", "dentro do Orbit".

## Feito
- API: modelo `apps/api/app/models/aniversariante.py`, migração `apps/api/alembic/versions/e1a3c5b7d9f2_aniversariantes.py`
  (depois de `d9f1b3c5e7a9`), serviço `apps/api/app/services/aniversarios.py`, rotas `apps/api/app/routers/aniversariantes.py`
  (registradas em `app/main.py`).
- Painel: tela `apps/web/app/(app)/aniversariantes/page.tsx` (adicionar, editar, apagar, colar lista, filtro por categoria,
  busca, faixas Hoje / 7 dias / 30 dias / adiante, copiar mensagem, WhatsApp, e-mail), lógica `apps/web/lib/aniversarios.ts`,
  item novo no menu (grupo "Relacionamento") em `components/app-shell.tsx`, faixa "Aniversariantes da semana" na Visão geral.
- `docs/CONTEXTO_PROJETO.md`, seção "Aniversariantes (09/12/2026)".

## Verificado
- `pytest`: 528 testes passando (5 novos em `tests/test_aniversarios.py`, incluindo isolamento entre clientes).
- `node --experimental-strip-types lib/aniversarios.test.mts`: ok. `tsc` sem erro nos arquivos novos. `npm run build`: ok.
- **Publicado em 09/12/2026** (commit `071660e`): na VPS a migração `d9f1b3c5e7a9 -> e1a3c5b7d9f2` rodou ao subir a API;
  `/aniversariantes` na API responde 401 sem login; painel rebuildado, `https://orbit.advogadaleticiabarros.com.br/aniversariantes/` responde 200.
- **Não verificado:** uso real logado no navegador (cadastrar, colar lista, WhatsApp).

## Decisões e porquês
- Tabela própria por conta (não `TenantConfig.canais`, como em LPs e páginas): são dados pessoais e a lista cresce.
- "Empresa" = data de fundação (da própria empresa ou de empresas clientes/parceiras); mostra "N anos de fundação".
- Mensagens prontas neutras e assinadas com o nome da conta (Orbit é multicliente); sem IA, sem custo.
- Importação ignora quem já existe com mesmo nome e mesma data; linhas com erro voltam para a caixa para corrigir.

## Pendente
- Ideias não feitas: lembrete por e-mail no dia, arte de aniversário pela Criação.

## Próxima sessão
Abrir `/aniversariantes` logada e cadastrar os primeiros aniversariantes de cada cliente. Skill: `contexto-orbit`.
