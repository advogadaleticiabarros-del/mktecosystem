# Área Constitucional no Orbit (01/12/2026)

## Pedido
A Jessica: "quero que inclua a área de constitucional também".

## Feito
- Criação: "Direito Constitucional" entrou na lista de áreas. A pesquisa dessa área busca a lei na Constituição e a
  jurisprudência no STF (tese, repercussão geral, ADI, ADPF, direito fundamental). As outras áreas também passaram a
  buscar no tribunal certo: TST no trabalhista, STJ/TNU/STF no previdenciário, STJ em família, consumidor e empresarial.
- Jornalista:
  - reconhece a área;
  - a ronda diária busca também notícias do STF sobre direitos fundamentais;
  - a IA pode classificar a pauta como Constitucional.
- Radar de referências e análise do Instagram: posts sobre STF e Constituição ganham a área Constitucional.
- Blog: nome da categoria "Constitucional". Cadastro inicial do cliente (seed): a área entra na lista.

## Verificado
- 421 testes da API e os 2 testes novos em `tests/test_criacao_pesquisa.py` passaram.

## Pendente
- Na produção, a lista de áreas do cliente já cadastrado (configuração do tenant) só muda com o deploy e uma
  atualização no banco. Fazer junto com o deploy autorizado.
- A ronda diária do Jornalista passa a ter mais 3 buscas (Google Notícias, sem custo; Tavily quando houver).

## Publicação (01/12/2026)
- Push `6362651..dc66fba` e deploy na VPS com o ok da Jessica ("pode subir"): backup
  `/root/orbit-backups/orbit-antes-estilos-20261201.dump`, API reconstruída (74 estilos carregados, /health 200),
  painel reconstruído e copiado para `/var/www/orbit-web`.
- Banco: `tenant_configs.voz.areas` da Dra. Letícia passou a incluir "Constitucional".
- Pendente: `identidade_visual.marca.retrato` (retrato real da Dra. no fecho dos carrosséis) aguarda ela escolher a foto.
