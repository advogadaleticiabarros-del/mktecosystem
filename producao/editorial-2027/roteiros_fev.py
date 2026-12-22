"""Reels de fevereiro de 2027 (01/02 a 28/02): 12 Mito ou Lei, 8 Flagrantes e 4 Domingos com a Dra.
Temas da grade aprovada (docs/EDITORIAL_DO_FEED.md), com roteiro e copy novos no visual 2027."""
from modelo import domingo, flagrante, mito

FEV = [
    # seg 01/02
    mito("2027-02-01", "2027-02-01-mito-escola-pede-papel-higienico",
         "A escola pode pedir papel higiênico na lista de material", "mito",
         "Mito. Material de uso coletivo não pode estar na lista.",
         ["Papel higiênico, copo descartável e material de limpeza são usados por todos. A lei proíbe a escola de cobrar isso na lista.",
          "Esse custo já está na mensalidade. A escola só pode pedir o material de uso individual do aluno."],
         "Questione por escrito e guarde a resposta da escola.",
         """A lista de material veio com papel higiênico, copos descartáveis e produto de limpeza? Pode riscar.

1. A escola particular não pode exigir material de uso coletivo na lista (Lei 9.870/1999, art. 1º, § 7º).
2. Esses custos fazem parte da mensalidade.
3. A escola pode pedir o que o seu filho usa sozinho: caderno, lápis, livros, material de arte individual.

Na prática:
Separe os itens coletivos e pergunte à escola por escrito. Guarde a resposta. Se a escola condicionar a matrícula à compra, isso também é abusivo.

Se não resolver, procure o Procon ou uma advogada de confiança.""",
         "Lei 9.870/1999, art. 1º, § 7º (incluído pela Lei 12.886/2013)",
         "A lista do seu filho veio com item coletivo?",
         ["materialescolar", "voltaasaulas", "direitodoconsumidor", "procon", "vitoriaes"], trabalhista=False),

    # ter 02/02
    flagrante("2027-02-02", "2027-02-02-flagrante-carteira-depois",
              "Carteira assinada só depois", "08:10", "Patrão", "Começa hoje. A carteira eu assino depois que você passar na experiência.",
              "Pode assinar a carteira só depois da experiência?",
              "Não. O registro vale desde o primeiro dia de trabalho.",
              "A empresa tem 5 dias úteis para anotar a carteira, contados da admissão. A experiência já é um contrato e entra na carteira.",
              "Anote o seu primeiro dia e guarde mensagens e fotos do trabalho.",
              """"Começa hoje, a carteira eu assino depois da experiência." É uma das frases que mais escuto. E está errada.

1. O contrato de experiência já é contrato de trabalho e precisa estar registrado.
2. A empresa tem 5 dias úteis, a partir da admissão, para anotar a carteira (CLT, art. 29).
3. Trabalhar sem registro tira de você FGTS, contribuição ao INSS e segurança numa demissão ou num acidente.

Na prática:
Anote o primeiro dia de trabalho. Guarde mensagens, escalas, fotos no local e o nome de colegas. Tudo isso prova o vínculo.

Se você trabalha sem carteira, procure uma advogada de confiança.""",
              "CLT, arts. 29 e 41", "Você já trabalhou sem carteira assinada?",
              ["carteiraassinada", "clt", "direitotrabalhista", "primeiroemprego", "vitoriaes"]),

    # qua 03/02
    mito("2027-02-03", "2027-02-03-mito-mensalidade-atrasada-prova",
         "Com a mensalidade atrasada, a escola pode impedir a criança de fazer prova", "mito",
         "Mito. A escola não pode punir o aluno pela dívida.",
         ["A lei proíbe a escola de suspender provas, reter documentos ou aplicar qualquer penalidade pedagógica por atraso.",
          "A escola pode cobrar a dívida e pode não renovar a matrícula no ano seguinte. Mas o aluno estuda até o fim do ano."],
         "Peça a negociação por escrito e guarde os comprovantes.",
         """A mensalidade atrasou e a escola avisou que seu filho não faz a prova? Isso a lei proíbe.

1. A escola não pode suspender provas, reter documentos escolares ou aplicar penalidade pedagógica por falta de pagamento (Lei 9.870/1999, art. 6º).
2. A criança continua estudando até o fim do ano letivo.
3. A escola pode cobrar a dívida pelos meios normais e pode recusar a rematrícula do ano seguinte.

Na prática:
Proponha um acordo por escrito. Guarde mensagens e comprovantes. Se a criança for exposta ou impedida, anote data e quem estava presente.

Se aconteceu com o seu filho, procure o Procon ou uma advogada de confiança.""",
         "Lei 9.870/1999, art. 6º", "Você sabia que a escola não pode barrar a prova?",
         ["mensalidadeescolar", "escola", "direitodoconsumidor", "voltaasaulas", "vitoriaes"], trabalhista=False),

    # sex 05/02
    flagrante("2027-02-05", "2027-02-05-flagrante-pede-demissao-voce",
              "Pressionada a pedir demissão", "22:05", "Gerente", "Melhor você pedir demissão. Se eu te mandar embora fica feio no seu currículo.",
              "É melhor pedir demissão?",
              "Quem pede demissão perde a multa de 40%, o saque do FGTS e o seguro-desemprego.",
              "Demissão não aparece no currículo. E, se a empresa está errando com você, a lei prevê a rescisão indireta, em que você sai recebendo tudo.",
              "Não peça demissão por mensagem. Guarde a conversa.",
              """"Pede demissão, é melhor para você." Melhor para quem?

O que você perde quando pede demissão:
1. A multa de 40% do FGTS.
2. O saque do FGTS.
3. O seguro-desemprego.

E o argumento do currículo não se sustenta: o motivo da saída não vai para a carteira de trabalho.

Se a empresa atrasa salário, não deposita FGTS ou humilha você, a lei prevê o contrário: a rescisão indireta, em que você sai recebendo como se tivesse sido dispensada (CLT, art. 483).

Não peça demissão no impulso nem por mensagem. Guarde a conversa e procure uma advogada de confiança antes.""",
              "CLT, art. 483; Lei 8.036/1990, arts. 18 e 20",
              "Já te pediram para pedir demissão?",
              ["pedidodedemissao", "rescisaoindireta", "direitotrabalhista", "clt", "vitoriaes"]),

    # sáb 06/02
    mito("2027-02-06", "2027-02-06-mito-teste-de-gravidez-contratacao",
         "A empresa pode exigir teste de gravidez na contratação", "mito",
         "Mito. Exigir teste de gravidez é proibido e é crime.",
         ["A lei proíbe exigir teste, exame ou atestado de gravidez para admitir ou manter alguém no emprego.",
          "A conduta é crime, com pena de detenção e multa. E a empresa pode ser condenada a indenizar."],
         "Guarde o pedido, por escrito ou por mensagem, e o nome de quem pediu.",
         """Na entrevista, o pedido: "traz um exame de sangue, pode ser o de gravidez". Isso é proibido.

1. É crime exigir teste, exame ou atestado de gravidez na contratação ou para manter alguém no emprego (Lei 9.029/1995, art. 2º).
2. A CLT também proíbe essa exigência (art. 373-A, IV).
3. A empresa ainda pode ser condenada a indenizar por discriminação.

Perguntar se você pretende ter filhos, como critério para contratar, também é prática discriminatória.

Guarde o e-mail, a mensagem ou o formulário com o pedido e o nome de quem pediu. Se aconteceu com você, procure uma advogada de confiança.""",
         "Lei 9.029/1995, arts. 1º e 2º; CLT, art. 373-A, IV",
         "Já te pediram teste de gravidez numa entrevista?",
         ["gestante", "discriminacao", "direitotrabalhista", "mulheresnotrabalho", "vitoriaes"]),

    # dom 07/02
    domingo("2027-02-07", "2027-02-07-dra-o-que-entra-na-rescisao",
            "O que entra na sua rescisão",
            "O que entra na *sua rescisão?*",
            "Foi demitida sem justa causa? Antes de assinar a rescisão, confere se tem isso tudo.",
            ["Saldo de salário: os dias trabalhados no mês.",
             "Aviso prévio: 30 dias, mais 3 por ano de casa, até 90. Férias vencidas e proporcionais, sempre com o terço. E o 13º proporcional.",
             "No FGTS, a multa de 40%, e a liberação do saque e do seguro-desemprego.",
             "E o prazo: a empresa tem 10 dias, depois do fim do contrato, para pagar e entregar os papéis.",
             "Salva esse vídeo e confere linha por linha antes de assinar."],
            """Demitida sem justa causa? Antes de assinar a rescisão, confira linha por linha. Eu explico o que precisa estar lá.

1. Saldo de salário: os dias trabalhados no mês.
2. Aviso prévio: 30 dias, mais 3 por ano trabalhado, até 90 (Lei 12.506/2011).
3. Férias vencidas e proporcionais, com o terço.
4. 13º proporcional.
5. Multa de 40% sobre o FGTS, liberação do saque e guias do seguro-desemprego (Lei 8.036/1990, art. 18, § 1º).

E o prazo: 10 dias depois do fim do contrato para pagar e entregar os documentos (CLT, art. 477, § 6º). Atrasou, tem multa.

Algo faltando? Não deixe para depois. Procure uma advogada de confiança.""",
            "CLT, art. 477, § 6º; Lei 12.506/2011; Lei 8.036/1990, art. 18, § 1º",
            "Você conferiu a sua última rescisão linha por linha?",
            ["rescisao", "fgts", "direitotrabalhista", "clt", "vitoriaes"],
            obs="Capa já desenhada: estilo-domingo-capa-v5 (renovação 2027)."),

    # seg 08/02
    mito("2027-02-08", "2027-02-08-mito-carnaval-feriado-nacional",
         "Carnaval é feriado nacional", "mito",
         "Mito. Carnaval só é feriado onde lei estadual ou municipal disser.",
         ["Os feriados nacionais estão na lei, e o Carnaval não está na lista.",
          "Em muitas cidades é ponto facultativo. Se não houver lei local, a empresa pode exigir o trabalho, e o dia é normal."],
         "Confira a lei da sua cidade e o que diz a convenção coletiva da sua categoria.",
         """Carnaval chegou e a dúvida também: "é feriado? Posso faltar?".

1. O Carnaval não é feriado nacional. Ele não está na lista de feriados da lei federal (Lei 9.093/1995 e Lei 662/1949).
2. Pode ser feriado se uma lei estadual ou municipal disser.
3. Em muitos lugares é só ponto facultativo, que vale para órgãos públicos.

Na prática:
Se na sua cidade não é feriado, a empresa pode exigir o trabalho, e o dia é normal. Se a empresa dá a folga, ótimo, mas não pode descontar depois sem acordo.

Confira a lei da sua cidade e a convenção da sua categoria. Ficou na dúvida? Procure uma advogada de confiança.""",
         "Lei 9.093/1995; Lei 662/1949", "Na sua empresa o Carnaval é folga?",
         ["carnaval", "feriado", "direitotrabalhista", "clt", "vitoriaes"],
         obs="Conferir se Vitória ou o ES têm lei local sobre o Carnaval de 2027 (09/02)."),

    # ter 09/02
    flagrante("2027-02-09", "2027-02-09-flagrante-story-de-madrugada",
              "Story de madrugada como prova", "01:20", "Colega", "Kkkk olha o story da gerente: a equipe ainda no escritório 1h da manhã",
              "Story serve como prova?",
              "Pode servir. Print, foto e vídeo entram como prova.",
              "Um story mostrando a equipe trabalhando de madrugada ajuda a provar hora extra. Salve com data, hora e perfil visíveis.",
              "Faça print e grave a tela antes de o story sumir.",
              """A gerente postou um story: a equipe ainda no escritório, uma da manhã. Para ela, é dedicação. Para você, pode ser prova.

1. A lei aceita todos os meios de prova legítimos, inclusive prints, fotos, vídeos e mensagens (CPC, art. 369, aplicado no processo do trabalho).
2. Um story que mostra o horário e as pessoas trabalhando ajuda a provar hora extra.
3. O que dá força à prova: data, hora, perfil de quem postou e o contexto.

Na prática, essa é a parte decisiva:
Faça print e gravação da tela antes de o story sumir em 24 horas. Salve o link do perfil. Junte com outras provas: mensagens, e-mails, testemunhas.

Se as horas extras não aparecem no seu holerite, procure uma advogada de confiança.""",
              "CPC, art. 369; CLT, art. 818", "Você guarda prints do seu trabalho?",
              ["horaextra", "provas", "direitotrabalhista", "clt", "vitoriaes"]),

    # qua 10/02
    mito("2027-02-10", "2027-02-10-lei-pai-consultas-pre-natal",
         "O pai pode faltar para acompanhar as consultas do pré-natal", "lei",
         "Lei. São até 2 dias para acompanhar consultas e exames da gravidez.",
         ["A CLT garante ao pai ou ao companheiro até 2 dias para acompanhar consultas e exames durante a gravidez.",
          "A falta é sem desconto no salário, com o comprovante do atendimento."],
         "Peça a declaração de acompanhante na consulta e entregue na empresa.",
         """Gravidez se cuida a dois. E a lei dá espaço para isso.

1. O empregado pode faltar até 2 dias para acompanhar consultas médicas e exames durante a gravidez da esposa ou companheira (CLT, art. 473, X).
2. A falta é sem desconto no salário.
3. É preciso comprovar com a declaração de acompanhante.

E depois do nascimento, o pai tem a licença-paternidade.

Na prática: peça a declaração no consultório ou no laboratório no dia e entregue na empresa.

Mande esse vídeo para o pai que acha que não pode ir às consultas.""",
         "CLT, art. 473, X", "O pai do seu filho foi às consultas do pré-natal?",
         ["prenatal", "paternidade", "direitotrabalhista", "gestante", "vitoriaes"]),

    # sex 12/02
    flagrante("2027-02-12", "2027-02-12-flagrante-fgts-nao-depositado",
              "FGTS sem depósito", "23:30", "Você mesma", "Abri o app do FGTS: nada depositado desde agosto.",
              "E se a empresa não depositou o FGTS?",
              "O depósito é obrigatório todo mês: 8% do salário.",
              "Falta de depósito do FGTS é falta grave da empresa. Pode ser cobrada na Justiça e pode permitir a rescisão indireta.",
              "Tire print do extrato do aplicativo e guarde.",
              """Você abre o aplicativo do FGTS e descobre: nada depositado há meses.

Isso é mais comum do que parece. E tem solução.

1. A empresa deve depositar todo mês 8% do seu salário no FGTS (Lei 8.036/1990, art. 15).
2. A falta de depósito pode ser cobrada, com juros e correção.
3. Deixar de depositar é falta grave e pode permitir a rescisão indireta: você sai recebendo tudo (CLT, art. 483, "d").

Na prática:
Baixe o extrato pelo aplicativo FGTS e tire print dos meses sem depósito. Guarde também os holerites, que mostram o desconto informado.

Se o FGTS está atrasado, procure uma advogada de confiança.""",
              "Lei 8.036/1990, art. 15; CLT, art. 483, \"d\"", "Você confere o seu FGTS com que frequência?",
              ["fgts", "rescisaoindireta", "direitotrabalhista", "clt", "vitoriaes"]),

    # sáb 13/02
    mito("2027-02-13", "2027-02-13-lei-faltar-levar-filho-medico",
         "Você pode faltar 1 dia por ano para levar o filho ao médico", "lei",
         "Lei. É 1 dia por ano, para filho de até 6 anos.",
         ["A CLT garante 1 dia por ano, sem desconto, para acompanhar filho de até 6 anos em consulta médica.",
          "Convenções coletivas podem garantir mais dias. Vale conferir a da sua categoria."],
         "Peça a declaração de acompanhante e entregue na empresa.",
         """Criança doente não escolhe dia. E muita mãe tem medo do desconto quando precisa levar o filho ao médico.

1. A CLT garante 1 dia por ano, sem desconto, para acompanhar filho de até 6 anos em consulta médica (art. 473, XI).
2. Precisa de comprovante: a declaração de acompanhante do consultório.
3. A convenção coletiva da sua categoria pode garantir mais dias. Confira.

E para internação ou doença mais longa, existem outras saídas, como acordo de compensação e banco de horas.

Peça sempre a declaração e guarde uma cópia. Se descontarem, procure uma advogada de confiança.""",
         "CLT, art. 473, XI", "Você já precisou faltar para levar o filho ao médico?",
         ["maternidade", "maequetrabalha", "direitotrabalhista", "clt", "vitoriaes"]),

    # dom 14/02
    domingo("2027-02-14", "2027-02-14-dra-gravida-com-medo-de-contar",
            "Grávida e com medo de contar no trabalho",
            "Grávida e com medo *de contar no trabalho?*",
            "Descobriu a gravidez e está com medo de contar no trabalho? Isso aqui é para você.",
            ["A sua estabilidade começa na confirmação da gravidez. Não começa quando você conta para a empresa.",
             "Então, mesmo que ninguém saiba, a empresa não pode demitir você sem justa causa até 5 meses depois do parto.",
             "Contar cedo tem uma vantagem: você já pode faltar para as consultas do pré-natal sem desconto.",
             "Quando contar, conte por escrito. Uma mensagem ou um e-mail com o exame. Assim fica a data registrada.",
             "Salva esse vídeo e manda para uma amiga que acabou de descobrir."],
            """Você descobriu a gravidez e travou: "e se me mandarem embora quando eu contar?".

Respira. A lei protege você antes mesmo de alguém saber.

1. A estabilidade começa na confirmação da gravidez e vai até 5 meses depois do parto (ADCT, art. 10, II, "b").
2. Vale mesmo se a empresa não sabia da gravidez na hora da demissão (Súmula 244 do TST).
3. Você pode faltar para consultas e exames do pré-natal, sem desconto (CLT, art. 392, § 4º, II).

Na prática: quando contar, faça por escrito, com o exame anexado. Assim a data fica registrada.

Se for dispensada grávida, procure uma advogada de confiança.""",
            "ADCT, art. 10, II, \"b\"; Súmula 244 do TST; CLT, art. 392, § 4º, II",
            "Como foi contar da gravidez no seu trabalho?",
            ["gestante", "estabilidade", "direitotrabalhista", "maternidade", "vitoriaes"]),

    # seg 15/02
    mito("2027-02-15", "2027-02-15-mito-pede-demissao-saca-fgts",
         "Quem pede demissão saca o FGTS", "mito",
         "Mito. No pedido de demissão, o FGTS fica na conta.",
         ["O saque do FGTS acontece em situações da lei, como a demissão sem justa causa. O pedido de demissão não está entre elas.",
          "O dinheiro não some: fica rendendo e pode ser sacado depois, em outra situação prevista, como a compra da casa ou a aposentadoria."],
         "Antes de pedir demissão, confira se o seu caso não é de rescisão indireta.",
         """"Vou pedir demissão e sacar o meu FGTS." Cuidado. Não funciona assim.

1. O saque do FGTS só acontece nas situações da lei (Lei 8.036/1990, art. 20).
2. A demissão sem justa causa está na lista. O pedido de demissão não está.
3. No pedido de demissão, você também não recebe a multa de 40% nem o seguro-desemprego.

O dinheiro não some. Fica na conta, rendendo, e pode ser sacado depois, por exemplo na compra da casa própria, na aposentadoria ou em doença grave.

Se você quer sair porque a empresa está errando com você, a saída pode ser a rescisão indireta. Procure uma advogada de confiança antes de pedir demissão.""",
         "Lei 8.036/1990, art. 20", "Você sabia que o FGTS fica preso no pedido de demissão?",
         ["fgts", "pedidodedemissao", "direitotrabalhista", "clt", "vitoriaes"]),

    # ter 16/02
    flagrante("2027-02-16", "2027-02-16-flagrante-controle-de-banheiro",
              "Controle de ida ao banheiro", "10:12", "Supervisor", "Você já foi ao banheiro 3 vezes hoje. A partir de agora, só com autorização.",
              "A empresa pode controlar a ida ao banheiro?",
              "Restringir o uso do banheiro pode gerar indenização.",
              "A Justiça do Trabalho tem condenado empresas que limitam ou expõem quem vai ao banheiro. É uma necessidade básica, ligada à dignidade.",
              "Guarde a mensagem e anote as vezes em que foi barrada.",
              """"Você já foi ao banheiro 3 vezes hoje. Agora, só com autorização." Isso já virou processo, muitas vezes.

1. Ir ao banheiro é uma necessidade básica. Limitar, controlar com fila de autorização ou expor quem vai fere a dignidade de quem trabalha.
2. A Justiça do Trabalho tem condenado empresas a indenizar por esse tipo de controle (CLT, arts. 223-B e 223-C).
3. Para gestantes e pessoas com problemas de saúde, a situação é ainda mais grave.

A prova é a parte que decide: guarde mensagens, regras afixadas, e-mails. Anote dia, hora e quem impediu. Lembre os colegas que viram.

Se isso acontece no seu trabalho, procure uma advogada de confiança.""",
              "CF, art. 1º, III; CLT, arts. 223-B e 223-C", "No seu trabalho tem controle de ida ao banheiro?",
              ["danomoral", "assediomoral", "direitotrabalhista", "clt", "vitoriaes"]),

    # qua 17/02
    mito("2027-02-17", "2027-02-17-mito-aviso-previo-sempre-30",
         "O aviso prévio é sempre de 30 dias", "mito",
         "Mito. Na dispensa pela empresa, o aviso cresce com o tempo de casa.",
         ["São 30 dias, mais 3 dias por ano trabalhado na mesma empresa, até chegar a 90.",
          "Essa soma vale quando a empresa dispensa. Quem pede demissão continua com os 30 dias."],
         "Faça a conta dos anos completos de casa e confira na rescisão.",
         """Trabalhou 8 anos na mesma empresa e recebeu só 30 dias de aviso? Pode estar faltando dinheiro aí.

1. O aviso prévio começa em 30 dias (CF, art. 7º, XXI).
2. Somam-se 3 dias por ano completo de trabalho na mesma empresa, até o limite de 90 dias (Lei 12.506/2011).
3. Essa soma vale quando a empresa dispensa. Quem pede demissão cumpre 30 dias.

Exemplo: 8 anos de casa são 30 mais 24, ou seja, 54 dias de aviso.

E o aviso conta como tempo de serviço: ele entra no cálculo de férias e 13º.

Confira essa linha na rescisão. Se veio menor, procure uma advogada de confiança.""",
         "CF, art. 7º, XXI; Lei 12.506/2011", "Quantos anos você tem na sua empresa?",
         ["avisoprevio", "rescisao", "direitotrabalhista", "clt", "vitoriaes"]),

    # sex 19/02
    flagrante("2027-02-19", "2027-02-19-flagrante-almoco-de-20-minutos",
              "Almoço de 20 minutos", "12:20", "Chefe", "Come rapidinho aí que o movimento tá grande. Volta em 20 min.",
              "Pode almoçar só 20 minutos?",
              "Não. Em jornada de mais de 6 horas, o intervalo é de pelo menos 1 hora.",
              "Só um acordo ou convenção coletiva pode reduzir para 30 minutos. O tempo de intervalo que foi tirado é pago com 50% a mais.",
              "Anote os horários reais de saída e volta do almoço.",
              """"Come rapidinho que o movimento tá grande." Todo dia. E o almoço vira 20 minutos.

1. Em jornada de mais de 6 horas, o intervalo é de no mínimo 1 hora e no máximo 2 (CLT, art. 71).
2. Só acordo ou convenção coletiva pode reduzir esse intervalo, até o mínimo de 30 minutos (CLT, art. 611-A, III).
3. O tempo de intervalo que não foi dado é pago com 50% a mais (CLT, art. 71, § 4º).

Atenção: o ponto que marca 1 hora "cheia" todo dia, sempre igual, também pode ser questionado.

A prova decide: anote saídas e voltas reais, guarde mensagens chamando você de volta e lembre quem almoçava com você.

Se o seu almoço encolheu, procure uma advogada de confiança.""",
              "CLT, art. 71, caput e § 4º, e art. 611-A, III", "Quanto tempo de almoço você tem de verdade?",
              ["intervalo", "horaextra", "direitotrabalhista", "clt", "vitoriaes"]),

    # sáb 20/02
    mito("2027-02-20", "2027-02-20-lei-hora-extra-aumenta-13-e-ferias",
         "Hora extra frequente aumenta o 13º e as férias", "lei",
         "Lei. Hora extra habitual entra no cálculo do 13º e das férias.",
         ["Quando a hora extra é frequente, ela passa a fazer parte da sua remuneração.",
          "Por isso a média das horas extras entra no 13º, nas férias com o terço, no FGTS e no descanso semanal."],
         "Compare as horas do holerite com o valor do 13º e das férias.",
         """Você faz hora extra todo mês, mas o 13º e as férias vêm só com o salário base? Tem diferença aí.

1. A hora extra feita com frequência entra no cálculo do 13º (Súmula 45 do TST).
2. Também entra nas férias, com o terço (CLT, art. 142, § 5º).
3. E reflete no FGTS e no descanso semanal remunerado.

O cálculo usa a média das horas extras do período.

Na prática: separe os holerites do ano, some as horas extras e compare com o valor do 13º e das férias. Se a média não aparece, o pagamento veio menor.

Para conferir o seu caso, procure uma advogada de confiança.""",
         "Súmula 45 do TST; CLT, art. 142, § 5º", "A sua hora extra entra no 13º?",
         ["horaextra", "13salario", "direitotrabalhista", "clt", "vitoriaes"]),

    # dom 21/02
    domingo("2027-02-21", "2027-02-21-dra-como-juntar-provas-de-assedio",
            "Assédio moral: como juntar provas",
            "Assédio no trabalho: *como provar?*",
            "Você sofre assédio no trabalho e acha que não tem como provar? Tem, sim. E começa hoje.",
            ["Primeiro: um caderno ou uma nota no celular. Data, hora, o que foi dito e quem estava perto. Toda vez.",
             "Segundo: guarde tudo o que vem por escrito. Mensagem, e-mail, áudio. Faça print com a data aparecendo.",
             "Terceiro: você pode gravar uma conversa da qual você participa. A Justiça aceita como prova.",
             "Quarto: procure atendimento médico ou psicológico se estiver adoecendo, e guarde os laudos.",
             "É na prova que muita gente desiste. Eu não quero que você desista. Salva esse vídeo."],
            """Assédio moral quase nunca acontece por escrito. Por isso, muita mulher acha que não tem como provar. Tem. E a prova começa hoje.

1. Anote tudo: data, hora, o que foi dito, quem estava perto. Toda vez.
2. Guarde mensagens, e-mails e áudios, com print mostrando a data.
3. A gravação de uma conversa da qual você participa é aceita como prova (STF, Tema 237).
4. Se está adoecendo, procure atendimento e guarde os laudos.
5. Lembre quem viu: colegas podem ser testemunhas.

A humilhação repetida pode permitir a rescisão indireta e a indenização (CLT, arts. 483 e 223-C).

É na prova que muita gente desiste. Não desista. Procure uma advogada de confiança.""",
            "CLT, arts. 483, \"e\", e 223-C; STF, Tema 237 (RE 583.937); CPC, art. 369",
            "O que mais dificulta provar o assédio, na sua opinião?",
            ["assediomoral", "provas", "direitotrabalhista", "mulheresnotrabalho", "vitoriaes"]),

    # seg 22/02
    mito("2027-02-22", "2027-02-22-mito-desconto-de-uniforme",
         "A empresa pode descontar o uniforme do salário", "mito",
         "Mito. Uniforme exigido pela empresa é fornecido por ela.",
         ["A CLT só permite descontos previstos em lei, em acordo coletivo ou por dano causado pela pessoa.",
          "Quando a empresa exige uniforme, ele faz parte do trabalho, e o custo é dela."],
         "Confira o holerite e guarde o comprovante dos descontos.",
         """Começou no emprego e veio no holerite: "desconto uniforme". Isso, em regra, não pode.

1. A empresa só pode descontar do salário o que a lei, o acordo coletivo ou um dano causado por você permitem (CLT, art. 462).
2. Quando a empresa exige o uniforme, o custo é dela. Ele é ferramenta de trabalho.
3. Se a lavagem do uniforme exige produto ou cuidado especial, isso também é responsabilidade da empresa (CLT, art. 456-A, parágrafo único).

Atenção: a convenção da sua categoria pode tratar do assunto. Vale conferir.

Guarde os holerites com o desconto. Se ele aparece todo mês, procure uma advogada de confiança.""",
         "CLT, art. 462, e art. 456-A, parágrafo único", "Já descontaram uniforme do seu salário?",
         ["uniforme", "descontonosalario", "direitotrabalhista", "clt", "vitoriaes"]),

    # ter 23/02
    flagrante("2027-02-23", "2027-02-23-flagrante-preventivo-negado",
              "Folga para o preventivo negada", "15:40", "Coordenadora", "Preventivo você marca no sábado. Dia de semana não dá pra liberar.",
              "A empresa pode negar a falta para o preventivo?",
              "Não. São até 3 dias por ano para exames preventivos de câncer.",
              "A falta é sem desconto, desde que você comprove o exame. O papanicolau está entre esses exames.",
              "Avise com antecedência, por escrito, e guarde o comprovante do exame.",
              """"Preventivo você marca no sábado." Só que a lei garante esse dia para você.

1. A CLT garante até 3 dias, a cada 12 meses de trabalho, para exames preventivos de câncer, sem desconto (art. 473, XII).
2. O papanicolau, a mamografia e outros exames de rastreio entram nessa regra.
3. É preciso comprovar a realização do exame.

Na prática:
Avise a empresa por escrito, com antecedência, informando a data do exame. Leve a declaração de comparecimento e guarde uma cópia.

Cuidar da saúde é direito. Se negarem ou descontarem, procure uma advogada de confiança.""",
              "CLT, art. 473, XII", "Quando foi o seu último preventivo?",
              ["preventivo", "saudedamulher", "direitotrabalhista", "clt", "vitoriaes"]),

    # qua 24/02
    mito("2027-02-24", "2027-02-24-lei-vale-transporte-ate-6",
         "O desconto do vale-transporte pode chegar a 6% do salário", "lei",
         "Lei. O desconto é de até 6% do salário base.",
         ["A empresa pode descontar até 6% do salário base. O que passar disso no custo da passagem é pago pela empresa.",
          "Se a passagem custa menos que 6%, o desconto é só o valor do transporte, nunca mais do que isso."],
         "Compare o desconto do holerite com o gasto real de passagem.",
         """O desconto do vale-transporte assusta no holerite? Vamos conferir se ele está certo.

1. A empresa pode descontar até 6% do seu salário base (Lei 7.418/1985, art. 4º, parágrafo único).
2. O que passar de 6% no custo da passagem é pago pela empresa.
3. Se o seu gasto com passagem é menor que 6% do salário, o desconto é só o valor gasto.
4. O cálculo é sobre o salário base, sem horas extras e adicionais.

Exemplo: salário base de R$ 2.000 tem desconto máximo de R$ 120.

Você pode recusar o vale se não precisa dele. Confira o holerite e, se o desconto vier errado, procure uma advogada de confiança.""",
         "Lei 7.418/1985, art. 4º, parágrafo único; Decreto 10.854/2021",
         "Quanto é descontado de vale-transporte no seu holerite?",
         ["valetransporte", "holerite", "direitotrabalhista", "clt", "vitoriaes"]),

    # sex 26/02
    flagrante("2027-02-26", "2027-02-26-flagrante-preco-diferente-no-caixa",
              "Preço diferente no caixa", "19:05", "Você, para a amiga", "A prateleira dizia R$ 8,90 e no caixa passou R$ 11,50. Paguei a mais?",
              "Qual preço vale?",
              "Vale o menor. Preço diferente entre prateleira e caixa: você paga o menor.",
              "Essa é uma regra de lei. A oferta anunciada obriga a loja, e a diferença paga a mais pode ser devolvida.",
              "Fotografe a etiqueta e peça a correção no caixa.",
              """A prateleira dizia R$ 8,90. No caixa passou R$ 11,50. Qual vale?

Vale o menor.

1. Quando há preços diferentes para o mesmo produto na loja, o consumidor paga o menor (Lei 10.962/2004, art. 5º).
2. O preço anunciado obriga quem anunciou (CDC, art. 30).
3. Se já pagou a mais, pode pedir a devolução da diferença.

Na prática:
Fotografe a etiqueta da prateleira antes de ir ao caixa. Mostre ao atendente e peça a correção. Guarde a nota fiscal.

Se a loja se recusar, registre a reclamação no Procon com a foto e a nota. Mande para quem faz as compras da casa.""",
              "Lei 10.962/2004, art. 5º; CDC, arts. 30 e 35", "Já pagou mais caro no caixa do que na prateleira?",
              ["direitodoconsumidor", "procon", "supermercado", "consumidor", "vitoriaes"], trabalhista=False),

    # sáb 27/02
    mito("2027-02-27", "2027-02-27-lei-domestica-fgts-obrigatorio",
         "Empregada doméstica tem FGTS obrigatório", "lei",
         "Lei. Desde 2015, o FGTS da doméstica é obrigatório.",
         ["A lei das domésticas tornou obrigatório o depósito de 8% de FGTS todo mês.",
          "Além disso, o empregador recolhe 3,2% por mês para a indenização em caso de demissão sem justa causa."],
         "Confira o extrato do FGTS no aplicativo e as guias do eSocial.",
         """Quem trabalha em casa de família também tem FGTS. E não é opcional.

1. Desde 2015, o empregador doméstico é obrigado a depositar o FGTS todo mês (LC 150/2015, art. 21).
2. São 8% do salário, recolhidos pelo eSocial Doméstico.
3. O empregador recolhe também 3,2% por mês, que funcionam como a indenização em caso de demissão sem justa causa (LC 150/2015, art. 22).
4. A doméstica também tem seguro-desemprego, férias com o terço e 13º.

Na prática: baixe o aplicativo FGTS e confira os depósitos. Peça ao empregador os comprovantes do eSocial.

Se o FGTS não está sendo depositado, procure uma advogada de confiança.""",
         "LC 150/2015, arts. 21 e 22", "Você conhece alguém que trabalha como doméstica sem FGTS?",
         ["empregadadomestica", "fgts", "direitotrabalhista", "esocial", "vitoriaes"]),

    # dom 28/02
    domingo("2027-02-28", "2027-02-28-dra-como-provar-hora-extra",
            "Hora extra: como provar",
            "Hora extra: *como provar?*",
            "Você faz hora extra e ela não aparece no holerite? Então presta atenção em como se prova isso.",
            ["Primeiro: o ponto. Se a empresa tem mais de 20 empregados, ela tem que controlar a jornada. Num processo, ela precisa mostrar esse controle.",
             "Segundo: as suas anotações. Escreva todo dia a hora em que entrou e saiu. Parece pouco, mas ajuda muito.",
             "Terceiro: mensagens e e-mails mandados fora do horário. Eles mostram que você estava trabalhando.",
             "Quarto: colegas que viam você ficar. Testemunha conta muito na Justiça do Trabalho.",
             "Comece hoje. Salva esse vídeo e manda para quem vive saindo tarde."],
            """Você sai tarde todo dia, mas no holerite a hora extra não aparece. Como provar? Essa é a parte decisiva.

1. O ponto: empresa com mais de 20 empregados tem que controlar a jornada (CLT, art. 74, § 2º). Se não apresentar o controle num processo, a jornada que você contar pode ser presumida verdadeira (Súmula 338 do TST).
2. Suas anotações: entrada e saída, todo dia.
3. Mensagens, e-mails e acessos a sistemas fora do horário.
4. Testemunhas: colegas que viam você ficar.

A hora extra é paga com pelo menos 50% a mais e reflete em férias, 13º e FGTS.

Comece a documentar hoje. Se as horas não são pagas, procure uma advogada de confiança.""",
            "CLT, art. 74, § 2º; Súmula 338 do TST; CF, art. 7º, XVI",
            "Quantas horas extras você faz por semana?",
            ["horaextra", "provas", "direitotrabalhista", "clt", "vitoriaes"]),
]
