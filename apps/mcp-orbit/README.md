# MCP do Orbit

O Claude (Claude Code ou Claude Desktop, com a assinatura de quem usa) escreve o conteúdo, e o Orbit desenha a arte
no estilo da marca, confere OAB e limites, guarda a peça em **Criação** no painel e agenda quando aprovada. Não usa IA
paga: o texto vem do Claude.

## Ferramentas

| Ferramenta | O que faz |
| --- | --- |
| `orbit_guia` | Marca, voz, regras e campos de cada estilo |
| `orbit_pesquisar` | Pesquisa do Orbit sobre o tema (resumo, base legal, fontes) |
| `orbit_buscar_fotos` | Fotos do banco com prancha numerada para escolher |
| `orbit_criar_peca` | Cria a peça com o texto escrito pelo Claude e devolve a arte |
| `orbit_ajustar_peca` | Troca textos, estilo, foto ou enquadramento e desenha de novo |
| `orbit_listar_pecas` / `orbit_ver_peca` | Peças da Criação |
| `orbit_aprovar_peca` | Aprova e agenda a publicação (só com pedido explícito) |

## Instalar (uma vez por computador)

1. `python -m pip install -e apps/mcp-orbit` (dentro do repositório).
2. Crie `%USERPROFILE%\.orbit\mcp.env` (fora do git), com o login do painel:
   ```
   ORBIT_EMAIL=seu-email-do-painel
   ORBIT_SENHA=sua-senha-do-painel
   ```
3. Claude Code: `claude mcp add orbit --scope user -- python -m orbit_mcp.servidor`.
   Claude Desktop: em `claude_desktop_config.json`, `"mcpServers": {"orbit": {"command": "python", "args": ["-m", "orbit_mcp.servidor"]}}`.

Opcional: `ORBIT_API` aponta para outra instalação do Orbit (padrão: a API de produção).

## Testes

`cd apps/mcp-orbit && python -m pytest -q`
