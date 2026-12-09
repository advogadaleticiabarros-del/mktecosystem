# Carrossel: greve do Transcol, 70% da frota e atrasos (09/12/2026)

## Pedido
Jessica: post para trabalhadores sobre o bom senso das empresas com os atrasos da greve (70% da frota na Grande Vitória).
"Não o que está nas linhas da lei, nem leis que não existem", sem prejudicar um lado só. Depois: "carrossel, com gancho
forte sobre a rota em 70% na grande vitória".

## Feito
- Peça no Orbit `849b27f1-19f0-4156-9805-a24017ed813c`, estilo `car_noticia_agora` (5 páginas), status **rascunho**.
  Capa: "Só *70% dos ônibus* rodando na Grande Vitória. Quem paga pelo atraso?". Miolo: o fato (liminar), o que a
  empresa pode fazer (flexibilidade, compensação, trabalho de casa, carona), o que o trabalhador faz (avisar, prova,
  propor compensação). Fecho: "Greve não é culpa sua. *Nem da empresa.*" com retrato real (`_retratos/estudio-claro-cadeira.jpg`).
- Peça `e3315ae5-...` (1ª versão, fecho com foto de banco em vez do retrato) ficou guardada como rascunho, não usar.
- Página de conferência: https://claude.ai/artifact/Y5UZwwbJ8CZWvoDUNZBjFP (gerada por `pagina_conferencia.py`).

## Verificado
- Fatos conferidos em Folha Vitória e A Gazeta: liminar TRT-17 de 04/12 (70% de 6h a 9h e 17h a 20h, seg a sáb; 60% no
  resto), greve desde 07/12, audiência sexta 11/12 às 17h. Orbit sem avisos de OAB.
- Não verificado: publicação (nada foi aprovado nem agendado).

## Decisões e porquês
- Sem tese jurídica sobre desconto/advertência: só boas práticas de acordo, como pedido. Base legal citada apenas para o
  contexto (liminar e Lei 7.783/89, arts. 10 e 11, transporte coletivo como serviço essencial).
- `identidade_visual.marca.retrato` do cliente está **vazio**; o fecho cai numa foto do miolo. Contorno: retrato enviado
  com `orbit_enviar_imagem` e passado como 2ª foto de `fotos_miolo`. Não gravei na marca sem o ok da Jessica.

## Pendente
- Jessica/Dra.: conferir e aprovar (`orbit_aprovar_peca` só com pedido explícito). Fato do dia: publicar ainda em 09/12.
- Jessica: decidir se grava o retrato em `identidade_visual.marca.retrato` (resolve o fecho de todos os carrosséis).
- Se a audiência de 11/12 mudar a greve, legenda ganha "Atualização".

## Próxima sessão
Ler a peça com `orbit_ver_peca 849b27f1-...`; aprovar ou ajustar com `orbit_ajustar_peca`. Skills: `voz-leticia`, `instagram-marketing`.
