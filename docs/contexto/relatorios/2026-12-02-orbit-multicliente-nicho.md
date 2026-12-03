# Orbit multicliente: ramo fora do código, administradora e painel (02/12/2026)

Detalhes de cada cliente ficam no projeto do próprio cliente, nunca aqui (regra da Jessica: nada se mistura).

## Pedido
Cadastrar outros clientes no Orbit, de ramos diferentes, cada um com o seu estilo e os seus motores de produção, sem
levar nada da Dra. Letícia; administrar todos os usuários e medir volume de trabalho e horas.

## Feito
- `app/nicho.py`: o que muda por ramo num módulo só (testes em `tests/test_nicho.py`); a Letícia segue idêntica.
- Papel de administradora com troca de cliente (`X-Cliente`), seletor no menu, `GET /auth/eu`.
- Cliente novo entra vazio: catálogo de estilos, datas, caderno e auditoria da Letícia não aparecem em outra conta.
- `GET`/`PUT /marca` e ferramentas do MCP (`orbit_ver_marca`, `orbit_salvar_marca`, `orbit_enviar_imagem`); o MCP
  entra com o login do projeto aberto (`ORBIT_CREDENCIAIS`), registrado por pasta.
- Painel `/administracao` com clientes, usuários, volume do mês e horas (`c5cb380`, migração `c7e9a1b3d5f7`).

## Verificado
- `pytest` da API e do MCP passando; build do painel sem erro; em produção, login de cliente recebe 403 no painel da
  administradora e cada conta vê só o que é dela.

## Decisões
- Cliente novo entra desligado (senão os robôs do agendador rodam para ele).
- Senhas só no computador da Jessica, nunca no git.
- 03/12/2026: o script de cadastro com dados de clientes saiu deste repositório (os dados vivem na conta de cada
  cliente no Orbit e no projeto dele).

## Pendente
- Estilos de arte próprios de cada cliente, feitos no projeto do cliente.
- Canais ainda jurídicos no código (ver `docs/CONTEXTO_PROJETO.md`).

## Próxima sessão
Trabalho de um cliente: abrir o Claude na pasta do projeto dele.
