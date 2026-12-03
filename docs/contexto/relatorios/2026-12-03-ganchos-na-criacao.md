# Ganchos prontos na pesquisa da Criação (03/12/2026)

## Pedido
Jessica, na tela Criação: "quero poder pesquisar assuntos com poucas palavras, como início do verão etc., para que dê
os ganchos para que eu possa usar mesmo". Durante a tarefa: "precisa nichar a cada usuário".

## Feito
- `apps/api/app/criacao/pesquisa.py`: campo novo `ganchos` (primeira frase, recorte, formato, link da fonte) e `amplo`;
  assunto de até 4 palavras recebe instrução "ASSUNTO AMPLO" e uma busca a mais; o prompt leva a data de hoje e o
  perfil da conta logada (`perfil_da_conta`: quem é e público, do nicho do cliente + `voz["redacao"]` da conta).
- `apps/api/app/criacao/estudio.py` e `apps/api/app/routers/criacao.py`: `/criacao/rascunho` aceita `gancho`; a escrita
  abre a peça com ele.
- `apps/web/app/(app)/criacao/page.tsx`: bloco "Ganchos prontos" no topo da Apuração; tocar escolhe o gancho e põe o
  recorte no assunto. Texto de ajuda genérico (vale para qualquer cliente).
- Registro técnico em `docs/CONTEXTO_PROJETO.md` (seção Módulo Criação, "Ganchos prontos e assunto curto").

## Verificado
- Testes da API: 491 passaram (inclui 6 novos em `tests/test_criacao_pesquisa.py` e o do gancho em `tests/test_criacao.py`).
- `tsc --noEmit` do painel sem erro. ESLint não rodou (configuração antiga do eslint no projeto).
- **Não verificado:** pesquisa real com IA e Tavily (qualidade dos ganchos de verdade) e a tela logada no navegador.
- **Publicado na VPS** com o ok da Jessica ("pode publicar"), junto com `d41a71c` e `fc74ac5` (ela escolheu publicar
  a main inteira): API reconstruída ("Application startup complete", `/health` ok) e painel montado e copiado (o
  arquivo da tela Criação já tem "Ganchos prontos"; `/criacao/` responde 200). Backups: banco em
  `/root/backup-orbit-db-20261203-ganchos.dump`, painel anterior em `/root/backup-orbit-web-20261203-ganchos`.

## Decisões e porquês
- Ganchos vêm em toda pesquisa, não só na curta: são úteis sempre; a busca extra só entra no assunto curto (custo).
- "Nichar" usa o que a conta já tem (`redacao.quem`/`publico`), nada escrito no código para um cliente (Orbit multicliente).
- Escolher o gancho troca o assunto pelo recorte e manda o gancho à parte, em vez de colar tudo no assunto.

## Pendente
- Contas sem `voz["redacao"].publico` próprio usam o público padrão do ramo; vale preencher pelo `orbit_salvar_marca`.

## Próxima sessão
Pesquisar "início do verão" numa conta de estética e numa de advocacia e conferir se os ganchos
saem do nicho certo. Skills: `contexto-orbit`.
