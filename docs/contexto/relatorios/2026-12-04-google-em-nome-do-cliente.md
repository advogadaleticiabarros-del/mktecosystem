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

## Publicado (04/12/2026, com o ok da Jessica)
- API recriada e painel copiado na VPS (`4042fdf`). Backup do painel em `/root/backup-orbit-web-20261204-1354-google`.
- Conferido: a API responde 401 sem login e `/presenca/` responde 200. Lendo as três contas, cada uma tem o próprio
  nome e a própria profissão (advogada, esteticista, equipe de software).
- Não verificado: a sugestão gerada de fato na tela, logada.
- Pedido da Jessica: "tem que ser assim, diferente para cada usuário novo que eu incluir". Cliente novo precisa de
  `tenants.nicho` e nome da marca. O registro (`voz.oab`) é opcional.

## Pendente
- Ela conferir na tela: "Sugerir resposta" na conta de estética sai no nome dela.

## Próxima sessão
Se a sugestão sair errada em alguma conta, conferir `nicho` e nome da marca dessa conta.

## Segunda parte: respostas menos genéricas e com SEO local (04/12/2026)
**Pedido:** "Respostas muito genéricas, vamos melhorar, pegar o contexto e colocar com a voz da Rafa, gentil e
preocupada com cuidado, além disso, respostas em SEO, para ranquear mais ela no Google."

**Feito** (`apps/api/app/services/gestao_google.py`, `apps/api/app/routers/presenca.py`):
- `quem_escreve(..., voz=)` põe no prompt os `principios`, `frases_exemplo` (só como tom) e `proibicoes` do
  `TenantConfig.voz` da conta. Vale para qualquer cliente novo que tenha esses campos.
- `sugerir_resposta(..., perfil=, ja_publicadas=)`:
  - responde ao que a pessoa escreveu, tirando a tradução automática "(Translated by Google)";
  - chama pelo primeiro nome e evita frases prontas;
  - não assina "eu" (antes saía "Um abraço, eu.");
  - SEO local: "profissão em cidade" (ex.: esteticista em Vitória) ou o bairro citado, uma vez, sem lista de
    palavras-chave;
  - o serviço entra só se a pessoa o citou (discrição);
  - não repete as respostas já publicadas no painel.
- No jurídico, o sigilo continua: entra só a cidade ou o bairro, nunca o serviço.

**Verificado:**
- A suíte completa (514) passou antes do ajuste final; depois dele, 17 testes de Google e presença passaram.
- Sugestões geradas com a IA real dentro do contêiner da API, com a voz e o painel da conta de estética. Nada foi
  publicado e o serviço não mudou.
- Resultado: as 5 respostas partem do comentário, usam "esteticista em Vitória" ou "região de São Pedro" e não
  repetem frase entre si. Avisos da conferência: nenhum.

**Publicado (04/12/2026, 12h47, com o ok da Jessica):** API recriada na VPS em `347f827`; o contêiner tem o código novo e a API responde 401 sem login. Só a API mudou (o painel não).

**Pendente:** ela conferir na tela e gerar de novo as sugestões antigas (Claudio, Rosilene).
