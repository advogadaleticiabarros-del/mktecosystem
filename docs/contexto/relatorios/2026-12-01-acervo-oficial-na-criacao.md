# Acervo oficial de estilos dentro do Orbit (01/12/2026)

## Pedido
A Jessica pediu um levantamento de tudo o que já foi construído, com a reprodução e o nome de cada estilo. Recebeu o
Artifact "Acervo de estilos do feed" (77 entradas) e marcou 73 como oficiais. Depois pediu: "Quero todos os estilos no
órbit para que eu escolha qual usar. Coloque lá dentro com excelência para que na hora da produção realmente saia uma
arte com o estilo e padrão que estou escolhendo."

## Feito
- A Criação tem 74 estilos. Cada modelo foi portado do gerador original, não refeito de memória, e conferido em
  prancha lado a lado com a peça aprovada.
- Formatos novos no núcleo:
  - carrossel de 7 ou 8 páginas;
  - Story e capa de Reels em 1080×1920;
  - faixas douradas da borda opcionais, para estilos que já desenham as próprias;
  - fotos extras para o miolo e retrato do cliente para o fecho.
- Os 11 carrosséis usam o mesmo conteúdo do v5. A IA escreve uma vez, e dá para trocar de desenho sem reescrever.
- A Escala 5x2 tem campos próprios, porque é um carrossel de dados de 8 páginas.
- Tela: o carrossel aparece com as páginas lado a lado, e a capa de Reels tem "Baixar a capa".
- Saiu do catálogo a Manchete 07 (Etiqueta), que não foi marcada. O modelo continua no código.

## Equivalências da lista dela
- "Carrossel V2 modelo", "v2 de outubro" e "contínuo V2" saíram do mesmo gerador e viraram um estilo só (`car_v2`).
- O "assédio eleitoral v9/v10" é o carrossel v5 aplicado a outro tema (`car_v5`).
- "Frase v1 e v2" é um modelo só (Frase fosca).
- "Pergunta v1 a v6" virou dois modelos: cartão claro (v2 a v4) e cartão sobre foto (v6).
- "Capa de Reels · Padrão" e "Clara" eram a mesma capa e viraram "Clara (padrão)".

## Verificado
- 421 testes da API passaram. Na versão registrada (sem as mudanças abertas da outra tarefa), os 19 testes da
  Criação passaram.
- Prancha com os 74 estilos desenhados com o texto de exemplo e fotos do banco, todos sem erro.
- `tsc` sem erro na tela.

## Pendente
- Deploy na VPS, junto com os dois trabalhos anteriores: precisa do ok da Jessica.
- Retrato da Dra. para o fecho dos carrosséis: gravar `identidade_visual.marca.retrato` do cliente com a URL de um
  retrato aprovado. Sem ele, o fecho usa uma das fotos do banco.
- Reels Flagrante e Mito ou Lei em vídeo dentro do Orbit: é outro trabalho, um motor de vídeo no servidor.
- Os objetos recortados (opção E do contínuo, v4, v5) viraram fotos em moldura, porque não existe recorte automático.
- Mudanças da outra tarefa (assuntos do Planejamento na rota e no teste da Criação) continuam abertas e fora do commit.
