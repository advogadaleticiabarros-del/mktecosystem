# Melhorias e Buscas do Google separadas por cliente (04/12/2026)

## Pedido
A aba Melhorias do Google da Rafa (estética) mostrava coisas da Letícia. "Cada usuário deve ser individual; não pode ter
nada misturado, nenhum material, nada."

## O que estava misturado
1. **Site da Letícia na conta da Rafa:** a checagem do site lia o SFTP global (hospedagem da Letícia) para qualquer conta.
   Daí "Páginas sem o código do Google Analytics: bio/index.html, lp/calculadora-13-salario.html".
2. **Domínio errado:** `rafaeladiniz.vercel.app` virava `vercel.app`. O link com utm saiu `https://vercel.app/?utm...`,
   e o Analytics e o Search Console eram procurados com o domínio da plataforma.
3. **Textos da advocacia fixos:** "tom da Dra.", conferência pela OAB, "escritório", "caso encerrado", schema
   LegalService, perguntas do teste nas IAs sobre Vitória/gestante e link do plano da Letícia.
4. **Aba Buscas:** temas fixos da advocacia ("Busca pelo nome" = letícia barros) e região sempre "Vitória, Vila Velha,
   Serra, ES".
5. **Falso erro de digitação:** "3º" era marcado como palavra errada.

## O que mudou
- `services/central_google.py`: `_site_padrao(dominio)` só devolve a hospedagem para o domínio configurado em
  `BLOG_SFTP_DOMINIO` (`config.py`). Mesma trava no job de posts e no "publicar agora".
- `services/presenca_google.py`: `dominio_raiz` mantém o endereço inteiro em plataformas (Vercel, Netlify, GitHub Pages...).
- `services/diagnostico_presenca.py`: `diagnosticar(painel, hoje, cliente)`; todos os textos em nome do cliente; regras e
  schema do ramo; perguntas do teste mensal tiradas do Perfil do cliente; ignora checagem de site de outro domínio;
  números ordinais (3º, 1ª) não são erro.
- `routers/presenca.py`: passa o cliente da conta ao diagnóstico e devolve `cliente` na resposta.
- Painel: `presenca/_lib/buscas.ts` (`classificador`), `aba-buscas.tsx`, `tipos.ts`, `page.tsx`.

## Testes
- API: 509 testes passando antes do ajuste final; depois, `test_diagnostico_presenca`, `test_presenca_google` e
  `test_presenca_rotas` (22) passando. Teste novo com o caso da Rafa confere que não aparece "Dra.", "OAB",
  "escritório", "advoca", "Letícia", "Vitória", "gestante" nem "calculadora".
- Painel: `buscas.test.mts` ok (inclui cliente de estética) e `tsc` sem erros.

## Observações
- A Letícia perde a lista fixa de 8 perguntas do teste mensal nas IAs e o link do plano dela; agora as perguntas vêm do
  Perfil (profissão + cidade + serviços).
- Depois de publicar, a Rafa precisa clicar em "Atualizar agora" para refazer a coleta com o domínio certo. Até lá, as
  recomendações já saem sem o site da Letícia (a checagem antiga é descartada).

## Pendente
- Publicado na VPS em 04/12 (API recriada, painel copiado; backup do painel em `/root/backup-orbit-web-20261204-1440-google-cliente`), com o ok da Jessica, junto com o `09459f2`.
- A trava do site compara com o domínio recalculado do link do Perfil (a coleta antiga da Rafa gravou "vercel.app" no painel e na checagem).
