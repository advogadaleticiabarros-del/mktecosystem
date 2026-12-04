# Google e site: sugestões em nome do cliente da conta (04/12/2026)

## Pedido
"Estou tentando responder aos comentários [de outra conta], e está pegando como base da Dra Letícia na hora de Sugerir a
resposta" (print da aba Avaliações com sugestões assinadas "Dra. Letícia Barros (OAB/ES 39.948)").

## Feito
- `apps/api/app/services/gestao_google.py`: saiu o texto fixo `VOZ`. `QuemEscreve` + `quem_escreve(nicho, nome,
  registro)` montam a voz pelo cliente. `sugerir_resposta`, `sugerir_descricao` e `sugerir_post` recebem `quem`.
  Sigilo (jurídico) ou discrição (outros ramos) conforme o ramo. O convite do post usa a profissão do cliente.
  `publicar_post`, `responder_avaliacao` e `editar_perfil` aceitam `verificar`: sem ele, continua a OAB.
- `apps/api/app/routers/presenca.py`: `_quem(db, user)` usa `marca_do_cliente` e `nicho_de` da Criação. Sugestões,
  `conferir-oab`, responder e editar perfil conferem pelas regras do ramo.
- `apps/api/app/services/central_google.py`: o job de posts confere pelo ramo do tenant.
- Painel (`app/(app)/presenca/_components/`): "Resposta da Dra." virou "Resposta publicada", o campo diz
  "Resposta pública", "Regra da OAB" virou "Regra de publicidade" e o site da Letícia deixou de ser a reserva.

## Verificado
- Testes novos: `test_sugestoes_escrevem_em_nome_do_proprio_cliente`,
  `test_quem_escreve_confere_com_as_regras_do_ramo` e `test_sugestao_e_conferencia_seguem_o_cliente_da_conta` (rota,
  conta de estética fictícia).
- Suíte completa da API (497) passou antes de mexer na publicação; depois, 54 testes de presença, Google e nicho
  passaram. `tsc` e `npm run build` do painel sem erros.
- Não verificado em produção: depende de publicar. Também falta conferir se o nome da marca de cada conta está
  preenchido (`identidade_visual.marca.nome` ou nome do tenant).

## Decisões e porquês
- Os dados do cliente vêm da conta dele (`nicho_do_cliente`, `marca_do_cliente`), nunca do código (regra "nunca
  misturar clientes"). Nada de cliente específico entrou no repositório.
- Mantida a OAB como padrão quando ninguém passa `verificar`, para não mudar o comportamento da Letícia.
- Fora do escopo: `_post_dict` (lista de posts) ainda mostra avisos pela OAB, e `nicho.JURIDICO.redacao` tem o nome
  da Letícia (é anterior a esta tarefa).

## Pendente
- Publicar na VPS (API e painel), com o ok da Jessica.

## Próxima sessão
Com o ok: `git pull` na VPS, rebuild da API e do painel (`deploy/vps/README.md`). Depois, na conta de outro ramo,
"Sugerir resposta" deve sair no nome dela.
