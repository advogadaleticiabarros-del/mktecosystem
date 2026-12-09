# Regras de foto na Criação (09/12/2026)

## Pedido
Jessica: "precisa melhorar o contexto de busca de imagens em criação, está pegando imagens que não fazem sentido com os
temas dentro do Orbit, estabeleça regras".

## Feito (commit 63225f5)
- **Causa:** a IA escrevia `busca_foto` (2 a 4 palavras em inglês) só com a dica do modelo, sem as regras do ramo, e a
  Criação usava a primeira foto que voltava. O Openverse (títulos de Flickr) e o Pixabay (busca em `pt` com consulta em
  inglês) traziam resultado solto.
- `apps/api/app/nicho.py`: bloco `FOTO_GERAL` + `Nicho.regras_foto` por ramo (jurídico, estética, software), somados a
  `regras_compliance["regras_foto"]` da conta. Entra em `regras_escrita`, então vale no prompt da Criação e no
  `orbit_guia` do conector.
- `apps/api/app/criacao/estudio.py`: `busca_foto` agora pede 3 a 5 palavras concretas ligadas ao tema. Essa linha foi
  para o git no commit edba7e1/7eabd9a de outra sessão, que pegou o arquivo já editado.
- `apps/api/app/integrations/imagens/banco.py`: `relevancia()` ordena as fotos pela descrição (palavras da consulta
  primeiro; texto, logo, ilustração ou 3D vão para o fim). Vale para a Criação, "mais fotos", `/ferramentas/fotos` e o
  conector.
- `outros_bancos.py`: Pixabay com `lang=en`.
- `apps/mcp-orbit/orbit_mcp/servidor.py`: a descrição do `orbit_buscar_fotos` e o passo 4 do fluxo citam o bloco FOTO.

## Verificado
- `pytest`: API com 538 testes aprovados e mcp-orbit com 11 aprovados. Há testes novos de ordem por relevância e das
  regras de foto.
- **Não verificado:** produção. **Não publicado na VPS:** `/home/orbit-src` está em 50fb3e0 e o 7eabd9a (prova social,
  de outra sessão) está no meio e espera o ok da Jessica.

## Decisões
- As regras ficam no bloco de regras, que já chega ao prompt e ao guia. Não criei campo novo no guia.
- A ordem por relevância não descarta foto: as que não batem com a consulta só vão para o fim, para nunca faltar
  opção.

## Pendente
- Jessica: autorizar o deploy (`git pull` + `docker compose up -d --build api` em `/home/orbit-src/deploy/vps`). O
  7eabd9a sobe junto.
- Jessica: aprovar `regras_foto` próprias da ProSystem (via `orbit_salvar_marca`), por exemplo farmácia com balcão,
  prateleira e conferência de lote, padaria com massa, forno e fornada, pessoas brasileiras, sem celular ou tablet.

## Próxima sessão
Depois do deploy, criar uma peça com foto em cada conta e ver se a foto escolhida bate com o tema.
