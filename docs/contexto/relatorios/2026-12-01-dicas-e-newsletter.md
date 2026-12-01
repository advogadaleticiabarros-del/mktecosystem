# 01/12/2026 — Dicas do painel e captura da newsletter

## Pedido
A Jessica colou as 5 dicas da tela "O que melhorar" (Gemini) e pediu ajuda.

## O que se descobriu (banco de produção, só leitura)
- "208 pendentes, gargalo": 201 eram fila futura (2/dia). Atrasados reais: 7 Stories de
  divulgação de artigos (9 a 16/10), que são postados à mão e ficaram esquecidos.
- Publicações nas 4 semanas: 53 no Instagram + 9 no blog. Todas conferidas na Meta, na conta
  **@adv.leticiabarros2**, nos horários certos (12h e 19h).
- "Menos dourado nos Reels": correção de meados de outubro, já atendida pelo padrão de 21/10.
- Contatos da newsletter: 0 desde sempre; e-mails entregues: 0; 3 newsletters marcadas como
  enviadas (para ninguém) e 4 rascunhos parados desde 23/11.

## O que foi feito
1. **CORS na VPS** (`/home/orbit-src/deploy/vps/.env`): domínio do site (com e sem www) em
   `CORS_ORIGINS`; API reiniciada; pré-checagem do navegador passou de 400 para 200. Cópia:
   `.env.bak-20261201-cors`.
2. **`insights.py`**: números pela agenda (publicadas, fila futura com ritmo, atrasadas por
   formato), newsletters enviadas/rascunho, correções só da janela, prompt explica fila,
   ritmo e CRM. 4 testes novos; suíte completa com 435 testes passando.

## Pendências
- Reagendar os 7 Stories para dezembro (barrado pela permissão automática; aguardando ok).
  Conferir se os artigos (6x1, pejotização STF) seguem atuais antes de postar.
- Aprovar ou descartar os 4 rascunhos de newsletter.
- Conferir com a Jessica se @adv.leticiabarros2 é o perfil certo da Dra.
- Fazer uma inscrição real no Jornal da Semana para confirmar que o contato chega ao Orbit.
