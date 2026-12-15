# Vozes e efeitos: biblioteca de áudio por cliente no Orbit (15/12/2026)

## Pedido
"Coloque em alguma seção lá no Orbit, pode ser seção voz e efx (efeitos sonoros), como se fosse uma biblioteca mesmo."
Antes, a Jessica aprovou o rodízio das três vozes (Antonio, Thalita e Francisca) e pediu para não substituir nada,
só acrescentar.

## Feito
- API: `models/som.py`, migração `a5c7e9b1d3f6`, `routers/sons.py`.
- Painel: `app/(app)/sons/page.tsx`, `lib/sons.ts`, item no menu Produção.
- MCP: `orbit_listar_sons`, `orbit_salvar_som`, `orbit_apagar_som`.
- Carga da ProSystem no projeto dela (`squads/squad-editor/tools/carregar_sons_orbit.py`): 3 vozes e 41 efeitos CC0.
  Os 6 efeitos que o caderno de marca proíbe ficaram de fora.

## Verificado
Ver a seção do deploy, abaixo.

## Decisões e porquês
- Áudio no banco, como nas Inspirações: só toca com login.
- O áudio só é baixado quando alguém clica em ouvir, porque são dezenas de arquivos.
- Formatos MP3, OGG e WAV. O Safari pode não tocar OGG; nesse caso a tela avisa.
