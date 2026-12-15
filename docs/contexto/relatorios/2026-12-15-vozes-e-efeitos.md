# Vozes e efeitos: biblioteca de áudio por cliente no Orbit (15/12/2026)

## Pedido
"Coloque em alguma seção lá no Orbit, pode ser seção voz e efx (efeitos sonoros), como se fosse uma biblioteca mesmo."
Antes, a Jessica aprovou o rodízio das três vozes (Antonio, Thalita e Francisca) e pediu para não substituir nada,
só acrescentar.

## Feito
- API: `models/som.py`, migração `a5c7e9b1d3f6`, `routers/sons.py`.
- Painel: `app/(app)/sons/page.tsx`, `lib/sons.ts`, item no menu Produção.
- MCP: `orbit_listar_sons`, `orbit_salvar_som`, `orbit_apagar_som`.
- Carga da ProSystem no projeto dela (`squads/squad-editor/tools/carregar_sons_orbit.py`): 3 vozes e 38 efeitos CC0.
  Ficaram de fora os 6 efeitos que o caderno de marca proíbe e 3 que estão vazios (0 bytes) neste computador:
  `fs-127197-fast-simple-chop`, `fs-169867-swoosh` e `fs393811`, os três da categoria Transição. A cópia da skill
  `sound-effects` também está vazia; provavelmente o disco estava cheio em 05/11.

## Verificado
- API: 548 testes. MCP: 13. `npm run build` ok.
- **Publicado em 15/12/2026** (`8c0f341`), com backup em `/root/orbit-backups/antes-sons-20261215-1137.sql.gz`. A migração rodou.
  `/sons` responde 401 sem login. A tela, aberta logada na conta da ProSystem, mostra 41 sons em 8 grupos; a voz Thalita e
  o Whoosh tocaram, sem erro na página.
- **Não verificado:** o Safari (formato OGG).

## Pendente
- Acrescentar efeitos (Transição tem só o Whoosh) e os sons de loja combinados: digitação, caixa registradora,
  impressora de cupom, bipe de código de barras, moedas, papel, notificação e o plim do forno.

## Decisões e porquês
- Áudio no banco, como nas Inspirações: só toca com login.
- O áudio só é baixado quando alguém clica em ouvir, porque são dezenas de arquivos.
- Formatos MP3, OGG e WAV. O Safari pode não tocar OGG; nesse caso a tela avisa.
