# Criação: "Postar agora" e gancho + estilo juntos (07/12/2026)

## Pedido
1. Botão no módulo de Criação para postar no Instagram no mesmo momento.
2. Poder escolher o gancho **e** o estilo: um não pode desmarcar o outro, e a IA não pode trocar a escolha.

## O que mudou
- **API `POST /criacao/{id}/postar-agora`** (`apps/api/app/routers/criacao.py`): só peça aprovada, sem aviso que
  bloqueia, de formato publicável (estático/carrossel). Move o agendamento para agora com status `publicando` (fora da
  fila do robô, que só pega `pronto`: não sai em dobro) e publica na hora. Se o Instagram recusar, volta para a data e
  hora de antes e a peça continua aprovada.
- **`instagram_publisher.py`**: o envio virou `_enviar` (mesmo caminho do robô) e ganhou `publicar_agora` +
  `NaoPublicou` (mensagem que vai para a tela). Primeiro comentário continua sendo postado.
- **Tela (`apps/web/app/(app)/criacao/page.tsx`)**:
  - Botão **Postar agora** ao lado de "Aprovar no próximo dia livre" (e também em peça já aprovada). Pede confirmação,
    aprova se precisar e publica. Depois de publicada, a edição trava.
  - Faixa **"Sua escolha: Gancho · Estilo"**: mostra os dois juntos, com X para tirar o gancho.
  - Digitar no assunto não desmarca mais o gancho (só uma pesquisa nova limpa).
  - Com peça aberta, escolher outro gancho e/ou estilo e tocar em **"Gerar nova com esta escolha"** cria peça nova
    (a anterior fica em "Criadas recentemente").
- **IA (`apps/api/app/criacao/estudio.py`)**: o gancho escolhido vai como obrigatório no primeiro campo do estilo
  escolhido, com as mesmas palavras sempre que couber; proibido trocar gancho ou formato.

## Testes
- 6 testes novos (`tests/test_criacao.py`, `tests/test_instagram_publisher.py`). Suíte da API: 520 passando.

## Cuidados
- Se o servidor cair no meio do envio, o agendamento pode ficar em `publicando` (o robô não pega). Conferir no
  Calendário e voltar para `pronto` se não saiu.

## Deploy
- No ar em 07/12/2026 (commit 6a12d0c): API recompilada (alembic e uvicorn sem erro), painel recompilado e copiado para `/var/www/orbit-web/`. Backup em `/root/orbit-backups/orbit-src-antes-6a12d0c-*.tgz`.

## Correção de 08/12/2026 (o problema continuava)
- Causa real: na peça vinda de pauta do Planejamento, os cartões "O Jornalista sugeriu" (Pergunta/Frase/Carrossel) são os ganchos, mas tocar neles **trocava o estilo**, e o cartão só ficava marcado enquanto aquele estilo estava escolhido. Escolher outro modelo desmarcava o gancho; o texto do cartão nem ia para a IA.
- Agora os cartões ("Ganchos do Jornalista") marcam só o gancho, que vai para a IA; o estilo é escolhido à parte e nenhum desmarca o outro.
