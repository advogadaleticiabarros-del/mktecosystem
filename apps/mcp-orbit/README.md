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
| `orbit_ver_marca` / `orbit_salvar_marca` | Marca do cliente do login: voz, cores, fontes, logotipo, regras, áreas, canais |
| `orbit_listar_inspiracoes` / `orbit_salvar_inspiracao` / `orbit_apagar_inspiracao` | Estilos de vídeo da conta, com prévia (tela Inspirações) |
| `orbit_listar_sons` / `orbit_salvar_som` / `orbit_apagar_som` | Biblioteca de vozes e efeitos da conta (tela Vozes e efeitos) |
| `orbit_enviar_imagem` | Sobe logotipo ou retrato e devolve o endereço para a marca |

**Um cliente por projeto (regra de 02/12/2026: nunca misturar clientes).** O conector entra com o login de um
cliente só, e o Orbit só deixa ler e gravar a conta desse login. Cada pasta de projeto tem o seu conector, no escopo
local (nunca no escopo de usuário), apontando o próprio arquivo de login:

```
cd <pasta do projeto do cliente>
claude mcp add orbit --scope local -e ORBIT_CREDENCIAIS=%USERPROFILE%\.orbit\<cliente>.env -- python -m orbit_mcp.servidor
```

Arquivos de login em `%USERPROFILE%\.orbit\` (fora do git): um por cliente (ex.: `leticia.env`).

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
