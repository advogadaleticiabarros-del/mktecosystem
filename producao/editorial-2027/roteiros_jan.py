"""Reels de janeiro de 2027 (02/01 a 31/01): 13 Mito ou Lei, 8 Flagrantes e 5 Domingos com a Dra.
Temas da grade aprovada (docs/EDITORIAL_DO_FEED.md), com roteiro e copy novos no visual 2027."""
from modelo import domingo, flagrante, mito

JAN = [
    # sáb 02/01
    mito("2027-01-02", "2027-01-02-mito-gritar-na-frente-de-todos",
         "Gritar com funcionário na frente de todos é só jeito do chefe", "mito",
         "Mito. Humilhar alguém na frente da equipe pode ser assédio moral.",
         ["Grito, apelido, bronca em público para expor a pessoa. Quando isso se repete, tem nome: assédio moral.",
          "A CLT deixa a pessoa sair da empresa recebendo tudo quando o empregador ofende a honra dela. É a rescisão indireta."],
         "Anote as datas, guarde as mensagens e peça a quem viu para lembrar com você.",
         """O chefe grita com você na frente de todo mundo. Os colegas baixam a cabeça. E você sai do expediente achando que o problema é você.

Não é frescura e não é coisa da sua cabeça. Humilhar alguém em público, com repetição, pode ser assédio moral.

O que a lei diz, sem juridiquês:
1. Ofender a honra de quem trabalha é falta grave da empresa (CLT, art. 483, "e").
2. Essa falta permite a rescisão indireta: você sai e recebe como se tivesse sido demitida.
3. O dano à honra pode gerar indenização (CLT, art. 223-C).

A prova é a parte que decide. Anote data, hora e o que foi dito. Guarde áudios e mensagens. Lembre quem estava perto.

Se isso acontece com você, procure uma advogada de confiança antes de pedir demissão.""",
         "CLT, art. 483, \"e\", e art. 223-C", "Você já viu um chefe gritar com alguém na frente da equipe?",
         ["assediomoral", "direitotrabalhista", "clt", "mulheresnotrabalho", "vitoriaes"]),

    # dom 03/01
    domingo("2027-01-03", "2027-01-03-dra-tres-coisas-para-conferir-em-janeiro",
            "Três coisas para conferir na primeira semana de 2027",
            "Três coisas para conferir *antes de fevereiro*",
            "Começou o ano? Antes de qualquer meta, confere essas três coisas do seu trabalho.",
            ["A primeira é o FGTS. Abre o aplicativo e vê se a empresa depositou todos os meses de 2026. Falta de depósito é comum e quase ninguém olha.",
             "A segunda são as suas férias. Se você já tem um ano de casa e a empresa não marcou, anota. Férias que passam do prazo são pagas em dobro.",
             "A terceira é guardar os holerites de 2026. Todos. Eles são a sua prova de salário, de hora extra e de desconto.",
             "Se encontrar alguma coisa errada, anota a data e guarda o print. É assim que se começa qualquer conversa sobre direito.",
             "Salva esse vídeo para conferir com calma e manda para quem começou o ano trabalhando."],
            """Ano novo, e a gente já entra pensando em meta. Antes disso, separe dez minutos para conferir três coisas do seu trabalho.

1. FGTS: abra o aplicativo e confira se a empresa depositou todos os meses de 2026. O depósito é obrigatório todo mês.
2. Férias: se você tem mais de um ano de casa e ainda não tirou, preste atenção. Férias dadas depois do prazo são pagas em dobro (CLT, art. 137).
3. Holerites: guarde todos de 2026. Eles provam salário, horas extras e descontos.

Achou algo errado? Anote, tire print e guarde. Prova organizada faz diferença.

Se a empresa não resolver, procure uma advogada de confiança.""",
            "Lei 8.036/1990, art. 15 (FGTS); CLT, art. 137 (férias em dobro)",
            "Você já conferiu o seu FGTS este ano?",
            ["fgts", "ferias", "direitotrabalhista", "clt", "vitoriaes"],
            obs="Cena de apoio: celular com o app do FGTS aberto (sem mostrar dados)."),

    # seg 04/01
    mito("2027-01-04", "2027-01-04-mito-aposentada-perde-pensao",
         "Aposentada perde a pensão por morte", "mito",
         "Mito. Dá para receber as duas, com uma redução na menor.",
         ["Quem é aposentada e fica viúva pode receber a aposentadoria e a pensão por morte ao mesmo tempo.",
          "Desde 2019, uma delas vem inteira e a outra vem com um percentual que diminui conforme o valor."],
         "Peça a pensão no INSS mesmo já sendo aposentada e confira o cálculo da redução.",
         """Ela se aposentou depois de anos de contribuição. O marido faleceu. E alguém disse: "agora você escolhe, ou a aposentadoria ou a pensão".

Isso não é verdade.

A aposentada pode receber a pensão por morte junto com a aposentadoria. A regra mudou em 2019 e ficou assim:
1. O benefício de maior valor vem inteiro.
2. O outro vem com um percentual, que diminui por faixa de salário mínimo.
3. A redução vale para quem passou a ter os dois benefícios depois da Reforma da Previdência.

O pedido da pensão é feito no INSS, pelo Meu INSS ou pelo telefone 135. Guarde a certidão de óbito e os documentos da união.

Se a pensão foi negada ou o cálculo parece errado, procure uma advogada de confiança.""",
         "EC 103/2019, art. 24, §§ 1º e 2º", "Você conhece alguém que deixou de pedir a pensão por achar que perderia a aposentadoria?",
         ["pensaopormorte", "aposentadoria", "inss", "direitoprevidenciario", "vitoriaes"], trabalhista=False),

    # ter 05/01
    flagrante("2027-01-05", "2027-01-05-flagrante-ferias-amanha",
              "Férias avisadas na véspera", "21:40", "RH", "Suas férias começam amanhã, ok? Bom descanso!",
              "Pode avisar as férias na véspera?",
              "Não. A empresa tem que avisar com 30 dias de antecedência.",
              "E o pagamento das férias, com o terço, sai até 2 dias antes de começar. Elas também não podem começar nos 2 dias antes de feriado ou folga.",
              "Guarde a mensagem e confira a data do depósito no extrato.",
              """O RH manda mensagem de noite: "suas férias começam amanhã". Sem aviso, sem dinheiro na conta, sem planejamento nenhum.

Isso está errado. Férias têm regra.

1. Aviso por escrito com pelo menos 30 dias de antecedência (CLT, art. 135).
2. Pagamento das férias com o terço até 2 dias antes do início (CLT, art. 145).
3. Elas não podem começar nos 2 dias que antecedem feriado ou o dia de folga (CLT, art. 134, § 3º).
4. Dá para dividir em até 3 partes, se você concordar: uma com pelo menos 14 dias e as outras com pelo menos 5.

Guarde a mensagem do aviso e confira no extrato o dia em que o pagamento caiu. Essa é a sua prova.

Se as férias vierem sempre assim, procure uma advogada de confiança.""",
              "CLT, arts. 134, § 1º e § 3º, 135 e 145", "Você já recebeu aviso de férias em cima da hora?",
              ["ferias", "direitotrabalhista", "clt", "trabalho", "vitoriaes"]),

    # qua 06/01
    mito("2027-01-06", "2027-01-06-mito-bpc-tem-13",
         "BPC dá direito a 13º", "mito",
         "Mito. O BPC não paga 13º.",
         ["O BPC é um benefício assistencial, para quem não contribuiu. Por isso tem regras próprias.",
          "Ele paga um salário mínimo por mês para o idoso com 65 anos ou mais e para a pessoa com necessidades especiais, em família de baixa renda. Mas não tem abono de fim de ano."],
         "Mantenha o CadÚnico atualizado: é ele que segura o benefício.",
         """Muita família conta com o 13º do BPC em dezembro e leva um susto quando ele não cai.

O BPC não paga 13º. E não é erro do INSS.

Entenda a diferença:
1. Aposentadoria e pensão são benefícios de quem contribuiu. Elas pagam o abono anual, o 13º.
2. O BPC é assistencial: paga um salário mínimo por mês ao idoso com 65 anos ou mais e à pessoa com necessidades especiais, quando a renda da família é baixa (LOAS, art. 20).
3. Por ser assistencial, o regulamento diz que ele não gera abono anual.

O que protege o benefício é o cadastro em dia. Atualize o CadÚnico sempre que a renda ou as pessoas da casa mudarem.

Se o BPC foi cortado ou negado, procure uma advogada de confiança.""",
         "Lei 8.742/1993 (LOAS), art. 20; Decreto 6.214/2007, art. 22",
         "Na sua família alguém recebe o BPC?",
         ["bpc", "loas", "inss", "direitoprevidenciario", "vitoriaes"], trabalhista=False),

    # sex 08/01
    flagrante("2027-01-08", "2027-01-08-flagrante-atestado-do-posto",
              "Atestado do posto recusado", "07:12", "Supervisora", "Atestado de posto não vale aqui. Só aceito de médico particular.",
              "Atestado do posto de saúde não vale?",
              "Vale. Atestado de médico do SUS é atestado.",
              "A lei até coloca o médico do serviço público na lista de quem pode dar o atestado. Falta por doença comprovada é justificada e não sai do salário.",
              "Entregue no prazo, peça comprovante e guarde uma foto do atestado.",
              """Você passa a noite no pronto-atendimento, pega o atestado e escuta no dia seguinte: "atestado de posto não vale".

Vale, sim.

1. A falta por doença comprovada é justificada e não pode ser descontada (Lei 605/1949, art. 6º).
2. O médico do serviço público está entre os que podem atestar a doença (Lei 605/1949, art. 6º, § 2º).
3. A empresa pode conferir o atestado. O que ela não pode é recusar só porque veio do SUS.

Na prática:
Entregue no prazo que a empresa usa. Peça comprovante de entrega ou mande por mensagem. Tire foto do atestado antes de entregar.

Se descontarem o dia, procure uma advogada de confiança.""",
              "Lei 605/1949, art. 6º, § 1º, \"f\", e § 2º; Súmula 15 do TST",
              "Já recusaram o seu atestado?", ["atestadomedico", "sus", "direitotrabalhista", "clt", "vitoriaes"]),

    # sáb 09/01
    mito("2027-01-09", "2027-01-09-mito-gestante-pede-demissao-sozinha",
         "Gestante estável pode pedir demissão sozinha", "mito",
         "Mito. O pedido de demissão de quem tem estabilidade precisa de assistência do sindicato.",
         ["Grávida tem estabilidade da confirmação da gravidez até 5 meses depois do parto.",
          "Para quem é estável, a CLT exige que o pedido de demissão seja feito com assistência do sindicato. Sem isso, a Justiça do Trabalho costuma anular o pedido."],
         "Pressionada a pedir demissão? Não assine nada sozinha.",
         """"Assina aqui o seu pedido de demissão, é melhor para você." Grávida, com medo, muita mulher assina.

Esse pedido, feito sozinha, pode ser NULO.

1. A gestante tem estabilidade desde a confirmação da gravidez até 5 meses após o parto (ADCT, art. 10, II, "b").
2. Para quem tem estabilidade, o pedido de demissão só vale com assistência do sindicato (CLT, art. 500).
3. Sem essa assistência, a Justiça do Trabalho tem anulado o pedido e garantido a volta ou a indenização do período.

Se a empresa insistir, não assine na hora. Leve o papel para casa. Guarde mensagens que mostrem a pressão.

Grávida e sendo pressionada? Procure uma advogada de confiança antes de assinar.""",
         "ADCT, art. 10, II, \"b\"; CLT, art. 500", "Você conhece alguém que assinou a demissão grávida?",
         ["gestante", "estabilidade", "direitotrabalhista", "mulheresnotrabalho", "vitoriaes"]),

    # dom 10/01
    domingo("2027-01-10", "2027-01-10-dra-ferias-de-janeiro",
            "Férias de janeiro: o que a empresa não pode fazer",
            "Férias de janeiro: *o que a empresa não pode*",
            "Vai tirar férias em janeiro? Tem três coisas que a empresa não pode fazer com você.",
            ["A primeira: avisar em cima da hora. O aviso é por escrito, com 30 dias de antecedência.",
             "A segunda: pagar depois. O dinheiro das férias, com o terço, cai até 2 dias antes de você sair.",
             "A terceira: começar as férias numa quinta antes do feriado ou do seu dia de folga. A lei proíbe começar nos 2 dias antes.",
             "E se você quiser dividir em três partes, pode, desde que concorde. Uma delas precisa ter pelo menos 14 dias.",
             "Manda esse vídeo para quem vai viajar e não quer surpresa na volta."],
            """Janeiro é o mês de quem viaja. E é também o mês em que mais aparecem dúvidas sobre férias aqui no escritório.

O que a empresa não pode fazer:
1. Avisar em cima da hora. O aviso é por escrito, 30 dias antes (CLT, art. 135).
2. Pagar depois. Férias e terço caem até 2 dias antes do início (CLT, art. 145).
3. Marcar o início nos 2 dias antes de feriado ou da sua folga (CLT, art. 134, § 3º).

E o que você pode pedir: dividir em até 3 partes, com uma de pelo menos 14 dias.

Guarde o aviso e o comprovante do pagamento. Se algo vier fora da regra, procure uma advogada de confiança.""",
            "CLT, arts. 134, 135 e 145", "Suas férias já começaram sem o dinheiro na conta?",
            ["ferias", "direitotrabalhista", "clt", "janeiro", "vitoriaes"]),

    # seg 11/01
    mito("2027-01-11", "2027-01-11-mito-nunca-contribuiu-nao-recebe",
         "Quem nunca contribuiu não recebe nada do INSS", "mito",
         "Mito. Existe o BPC, pago pelo INSS a quem nunca contribuiu.",
         ["O BPC paga um salário mínimo por mês para o idoso com 65 anos ou mais e para a pessoa com necessidades especiais.",
          "A condição é a renda da família ser baixa e o cadastro no CadÚnico estar em dia. Contribuição não é exigida."],
         "Faça ou atualize o CadÚnico no CRAS da sua cidade antes de pedir.",
         """"Nunca paguei INSS, então não tenho direito a nada." Ouço isso toda semana. E muita gente deixa de pedir um benefício que é dela.

Existe o BPC, o Benefício de Prestação Continuada.

1. Paga um salário mínimo por mês.
2. É para o idoso a partir de 65 anos e para a pessoa com necessidades especiais de longo prazo.
3. A família precisa ter renda baixa, e o cadastro no CadÚnico tem que estar atualizado (LOAS, art. 20).
4. Não exige contribuição ao INSS.

O primeiro passo é o CadÚnico, feito no CRAS. Depois, o pedido é pelo Meu INSS ou pelo 135.

Se o BPC foi negado, procure uma advogada de confiança: negativa tem recurso.""",
         "Lei 8.742/1993 (LOAS), art. 20", "Você conhece alguém que nunca pediu o BPC por achar que não tinha direito?",
         ["bpc", "loas", "inss", "direitoprevidenciario", "vitoriaes"], trabalhista=False),

    # ter 12/01
    flagrante("2027-01-12", "2027-01-12-flagrante-salario-dia-15",
              "Salário só no dia 15", "18:05", "Financeiro", "Esse mês o pagamento sai dia 15, beleza? Problema no caixa.",
              "Pode pagar o salário dia 15?",
              "Não. O salário mensal tem que cair até o 5º dia útil.",
              "Problema no caixa da empresa não muda o prazo. Atraso repetido pode até permitir a rescisão indireta.",
              "Guarde a mensagem e anote, mês a mês, o dia em que o salário caiu.",
              """"O pagamento atrasa esse mês, problema no caixa." E no mês seguinte também. E no outro.

O salário tem data.

1. Quem recebe por mês tem que receber até o 5º dia útil do mês seguinte (CLT, art. 459, § 1º).
2. Dificuldade financeira da empresa não muda esse prazo. O risco do negócio é do empregador.
3. Atraso repetido é falta grave da empresa e pode permitir a rescisão indireta (CLT, art. 483, "d").

Na prática:
Anote o dia em que cada salário caiu. Guarde os extratos e as mensagens com as desculpas. É assim que se prova atraso.

Se o atraso virou rotina, procure uma advogada de confiança.""",
              "CLT, art. 459, § 1º, e art. 483, \"d\"", "O seu salário já atrasou mais de uma vez?",
              ["salario", "holerite", "direitotrabalhista", "clt", "vitoriaes"]),

    # qua 13/01
    mito("2027-01-13", "2027-01-13-mito-demitido-nao-recebe-13",
         "Quem foi demitido não recebe 13º", "mito",
         "Mito. Na demissão sem justa causa, o 13º proporcional entra na rescisão.",
         ["O 13º é calculado por mês trabalhado no ano. Cada mês com 15 dias ou mais conta um doze avos.",
          "Demitida sem justa causa ou que pediu demissão recebe o proporcional. Só a justa causa tira esse direito."],
         "Confira o 13º proporcional no termo de rescisão antes de assinar.",
         """Foi demitida em março e acha que perdeu o 13º do ano? Não perdeu.

1. O 13º é contado por mês trabalhado. Cada mês com 15 dias ou mais vale um doze avos (Lei 4.090/1962, art. 1º, § 2º).
2. Na demissão sem justa causa, o proporcional entra na rescisão (Lei 4.090/1962, art. 3º).
3. Quem pede demissão também recebe o proporcional.
4. Só a demissão por justa causa tira o 13º proporcional.

Exemplo: trabalhou de janeiro até 20 de abril? São 4 meses, 4/12 do salário.

Confira essa linha no termo de rescisão antes de assinar. Se não estiver lá, procure uma advogada de confiança.""",
         "Lei 4.090/1962, arts. 1º, § 2º, e 3º", "Você conferiu o 13º na sua última rescisão?",
         ["13salario", "rescisao", "direitotrabalhista", "clt", "vitoriaes"]),

    # sex 15/01
    flagrante("2027-01-15", "2027-01-15-flagrante-bate-o-ponto-e-volta",
              "Bater o ponto e continuar trabalhando", "18:02", "Gerente", "Bate o ponto e volta pra terminar o relatório, tá?",
              "Pode bater o ponto e continuar trabalhando?",
              "Não. O ponto tem que mostrar a jornada real.",
              "Trabalho depois do ponto é hora extra, com pelo menos 50% a mais. E empresa com mais de 20 empregados é obrigada a controlar a jornada.",
              "Anote os horários reais e guarde as mensagens com a ordem.",
              """"Bate o ponto e volta para terminar." Parece um favor rápido. Mas, todo dia, vira hora extra que ninguém paga.

1. O registro de ponto tem que mostrar a jornada real.
2. A empresa com mais de 20 empregados é obrigada a controlar a jornada (CLT, art. 74, § 2º).
3. O tempo trabalhado depois do ponto é hora extra, paga com pelo menos 50% a mais (CF, art. 7º, XVI).
4. Se a empresa não apresenta o ponto num processo, a jornada que você contar pode ser presumida verdadeira (Súmula 338 do TST).

A prova é a parte decisiva. Anote seus horários reais, guarde e-mails e mensagens enviados depois do ponto e lembre quem ficava com você.

Se isso é rotina, procure uma advogada de confiança.""",
              "CLT, art. 74, § 2º; CF, art. 7º, XVI; Súmula 338 do TST",
              "Já te pediram para bater o ponto e continuar?",
              ["horaextra", "pontoeletronico", "direitotrabalhista", "clt", "vitoriaes"]),

    # sáb 16/01
    mito("2027-01-16", "2027-01-16-mito-atestado-reduz-13",
         "Atestado médico reduz o 13º", "mito",
         "Mito. Falta justificada não diminui o 13º.",
         ["O 13º conta os meses em que você trabalhou 15 dias ou mais.",
          "As faltas legais e justificadas, como a do atestado, contam como dias trabalhados para esse cálculo."],
         "Guarde os atestados e confira o valor do 13º com o holerite.",
         """Ficou uns dias afastada com atestado e veio menos 13º? Vale conferir.

1. O 13º é contado por mês: cada mês com 15 dias ou mais de trabalho vale um doze avos (Lei 4.090/1962, art. 1º, § 2º).
2. As faltas legais e justificadas não são descontadas desse cálculo (Decreto 57.155/1965, art. 2º).
3. A falta por doença comprovada com atestado é justificada (Lei 605/1949, art. 6º).

Atenção: afastamento longo pelo INSS, depois dos primeiros 15 dias, tem outra regra. Nesse período quem paga é o INSS.

Guarde cópia de todos os atestados que entregar. Se o 13º veio menor por causa deles, procure uma advogada de confiança.""",
         "Lei 4.090/1962, art. 1º, § 2º; Decreto 57.155/1965, art. 2º; Lei 605/1949, art. 6º",
         "O seu 13º já veio menor do que você esperava?",
         ["13salario", "atestadomedico", "direitotrabalhista", "clt", "vitoriaes"]),

    # dom 17/01
    domingo("2027-01-17", "2027-01-17-dra-material-escolar",
            "Lista de material: o que a escola não pode pedir",
            "Lista de material: *o que a escola não pode pedir*",
            "Chegou a lista de material da escola? Antes de comprar, olha se tem isso aqui nela.",
            ["Papel higiênico, copo descartável, material de limpeza, giz e pincel de quadro. Tudo isso é de uso coletivo.",
             "Desde 2013 a lei proíbe a escola particular de pedir material de uso coletivo na lista. Isso já está no valor da mensalidade.",
             "A escola pode pedir o material que o seu filho usa: caderno, lápis, livro.",
             "Se a lista vier com itens coletivos, você pode questionar por escrito e não comprar. Se insistirem, procure o Procon.",
             "Salva esse vídeo e mostra para a mãe que está montando a lista agora."],
            """A lista de material chegou e o valor assustou? Antes de ir à papelaria, confira se não tem item que a escola não pode pedir.

A escola particular não pode exigir material de uso coletivo (Lei 9.870/1999, art. 1º, § 7º). Por exemplo:
1. Papel higiênico, copos e guardanapos descartáveis.
2. Material de limpeza e de higiene da escola.
3. Giz, pincel de quadro, tinta para impressora, resma de papel para a secretaria.

Esses custos já fazem parte da mensalidade.

O que pode: material de uso individual do aluno, como caderno, lápis e livros.

Questione por escrito e guarde a resposta. Se a escola insistir, procure o Procon ou uma advogada de confiança.""",
            "Lei 9.870/1999, art. 1º, § 7º (incluído pela Lei 12.886/2013)",
            "A lista de material do seu filho veio com algum desses itens?",
            ["materialescolar", "voltaasaulas", "direitodoconsumidor", "procon", "vitoriaes"], trabalhista=False),

    # seg 18/01
    mito("2027-01-18", "2027-01-18-mito-mamografia-desconta",
         "Faltar para fazer mamografia dá desconto no salário", "mito",
         "Mito. São até 3 dias por ano para exames preventivos de câncer, sem desconto.",
         ["A CLT garante até 3 dias, a cada 12 meses de trabalho, para exames preventivos de câncer.",
          "Vale para mamografia, preventivo e outros exames de rastreio, com comprovante."],
         "Avise antes e entregue o comprovante do exame.",
         """Muita mulher adia a mamografia porque tem medo do desconto no salário. Não precisa.

1. A CLT garante até 3 dias de falta, a cada 12 meses de trabalho, para exames preventivos de câncer (CLT, art. 473, XII).
2. A falta é sem desconto no salário.
3. Precisa de comprovante do exame.

Vale para mamografia, papanicolau e outros exames de rastreio.

Na prática: avise a empresa com antecedência, leve a declaração de comparecimento e guarde uma cópia.

Cuidar da saúde não é motivo para perder dinheiro. Se descontarem, procure uma advogada de confiança.""",
         "CLT, art. 473, XII", "Quando foi a sua última mamografia?",
         ["mamografia", "saudedamulher", "direitotrabalhista", "clt", "vitoriaes"]),

    # ter 19/01
    flagrante("2027-01-19", "2027-01-19-flagrante-experiencia-renovada",
              "Experiência renovada pela segunda vez", "17:50", "RH", "Vamos renovar sua experiência por mais 90 dias, ok?",
              "Pode renovar a experiência de novo?",
              "Não. Experiência tem no máximo 90 dias, somando tudo.",
              "Ela só pode ser prorrogada uma vez, dentro desses 90 dias. Passou disso, o contrato vira por prazo indeterminado.",
              "Guarde o contrato e a mensagem da nova renovação.",
              """Você entrou na empresa, fez a experiência e ouviu: "vamos renovar por mais 90 dias". Isso não existe.

1. O contrato de experiência tem no máximo 90 dias (CLT, art. 445, parágrafo único).
2. Ele pode ser prorrogado só uma vez, e a soma não passa de 90 dias.
3. Prorrogou mais de uma vez ou passou de 90 dias? O contrato vira por prazo indeterminado (CLT, art. 451).

Na prática, isso muda a demissão: no contrato por prazo indeterminado, a dispensa sem justa causa tem aviso prévio e multa de 40% do FGTS.

Guarde o contrato assinado e qualquer mensagem sobre a renovação. Se você foi dispensada depois disso, procure uma advogada de confiança.""",
              "CLT, art. 445, parágrafo único, e art. 451", "Você ficou mais de 90 dias em experiência?",
              ["contratodeexperiencia", "direitotrabalhista", "clt", "primeiroemprego", "vitoriaes"]),

    # qua 20/01
    mito("2027-01-20", "2027-01-20-lei-cancer-sem-carencia",
         "Quem tem câncer pode receber do INSS sem cumprir carência", "lei",
         "Lei. Para câncer, o INSS não exige os 12 meses de carência.",
         ["Normalmente, o auxílio por incapacidade exige 12 contribuições. Para algumas doenças graves, essa carência é dispensada.",
          "A neoplasia maligna está nessa lista. A pessoa só precisa ter qualidade de segurada quando a doença começou."],
         "Reúna laudos, exames e a data do diagnóstico antes de pedir.",
         """Receber um diagnóstico de câncer já é muito. Ouvir "você não tem carência" no INSS não deveria fazer parte disso.

1. O auxílio por incapacidade temporária normalmente exige 12 contribuições.
2. Para algumas doenças graves, a lei dispensa essa carência. A neoplasia maligna, o câncer, está na lista (Lei 8.213/1991, art. 26, II, e art. 151).
3. A condição é ter qualidade de segurada: estar contribuindo, ou dentro do período de graça, quando a doença começou.

O que separar: laudo com o diagnóstico e a data, exames, relatório do tratamento e a carteira ou os carnês.

Se o benefício foi negado por falta de carência, procure uma advogada de confiança.""",
         "Lei 8.213/1991, art. 26, II, e art. 151", "Você sabia dessa regra?",
         ["cancer", "inss", "auxiliodoenca", "direitoprevidenciario", "vitoriaes"], trabalhista=False),

    # sex 22/01
    flagrante("2027-01-22", "2027-01-22-flagrante-sem-folga",
              "Doze dias sem folga", "20:30", "Escala", "Semana que vem você cobre a Ana, aí emenda com a sua escala. Folga só dia 30.",
              "Pode trabalhar 12 dias sem folga?",
              "Não. Toda semana tem que ter 24 horas seguidas de descanso.",
              "O descanso semanal é obrigatório, de preferência no domingo. Trabalhar no sétimo dia seguido sem folga dá direito a receber em dobro.",
              "Fotografe a escala e anote os dias trabalhados.",
              """"Você cobre a colega e emenda com a sua escala." Resultado: 12 dias seguidos sem folga.

1. Toda semana você tem direito a 24 horas seguidas de descanso, de preferência no domingo (Lei 605/1949, art. 1º, e CLT, art. 67).
2. Trabalhar depois do sexto dia seguido, sem folga, dá direito a receber esse dia em dobro (OJ 410 da SDI-1 do TST).
3. A escala pode variar, mas a folga semanal não some.

Na prática:
Fotografe a escala do mês. Anote os dias em que trabalhou. Guarde mensagens pedindo para cobrir alguém.

Se as folgas sumiram, procure uma advogada de confiança.""",
              "Lei 605/1949, art. 1º; CLT, art. 67; OJ 410 da SDI-1 do TST",
              "Qual foi a maior sequência que você já trabalhou sem folga?",
              ["folga", "escala", "direitotrabalhista", "clt", "vitoriaes"]),

    # sáb 23/01
    mito("2027-01-23", "2027-01-23-lei-medida-protetiva-afastamento",
         "Com medida protetiva, a mulher pode se afastar do trabalho sem perder o emprego", "lei",
         "Lei. A Lei Maria da Penha garante manter o emprego por até 6 meses de afastamento.",
         ["Quando a mulher em situação de violência precisa se afastar para se proteger, o juiz pode garantir a manutenção do vínculo de trabalho.",
          "O afastamento pode durar até 6 meses. Quem paga esse período ainda gera discussão na Justiça, por isso vale orientação."],
         "Peça a medida ao juiz e informe a empresa por escrito.",
         """Sair de casa, mudar de rotina, às vezes de cidade. Para muita mulher, a proteção depende de se afastar também do trabalho. E o medo de perder o emprego faz ela ficar.

A Lei Maria da Penha prevê essa proteção.

1. O juiz pode garantir a manutenção do vínculo de trabalho quando for necessário o afastamento (Lei 11.340/2006, art. 9º, § 2º, II).
2. O afastamento pode durar até 6 meses.
3. Quem paga esse período ainda é discutido na Justiça. Por isso, cada caso precisa de orientação.

Se você está em perigo, ligue 180 ou 190. Guarde a medida protetiva e informe a empresa por escrito.

Procure uma advogada de confiança ou a Defensoria Pública. Você não está sozinha.""",
         "Lei 11.340/2006 (Maria da Penha), art. 9º, § 2º, II",
         "Você sabia que a medida protetiva também protege o emprego?",
         ["mariadapenha", "violenciacontraamulher", "direitotrabalhista", "mulheresnotrabalho", "vitoriaes"],
         obs="Tema sensível: sem foto de violência; capa só tipográfica."),

    # dom 24/01
    domingo("2027-01-24", "2027-01-24-dra-viagem-com-os-filhos",
            "Viagem de férias com os filhos: quando precisa de autorização",
            "Viagem com os filhos: *precisa de autorização?*",
            "Vai viajar com seu filho nessas férias? Dependendo do destino, você precisa de uma autorização.",
            ["Viagem dentro do Brasil, com o pai ou com a mãe: não precisa de autorização do outro genitor.",
             "Criança ou adolescente com menos de 16 anos viajando sozinho ou com outra pessoa: aí precisa de autorização, com exceção de alguns parentes próximos.",
             "Viagem para fora do país com só um dos pais: precisa da autorização do outro genitor, com firma reconhecida.",
             "Se o outro genitor se recusa sem motivo, dá para pedir a autorização ao juiz. Mas isso leva tempo, então se organize antes.",
             "Salva esse vídeo e confere antes de comprar a passagem."],
            """Férias, passagem comprada, mala pronta. E na hora do embarque aparece a pergunta: "cadê a autorização?".

Como funciona:
1. Dentro do Brasil, viajando com o pai ou a mãe, não precisa de autorização do outro genitor.
2. Menor de 16 anos viajando sozinho ou com quem não é pai nem mãe precisa de autorização, com exceção de alguns parentes próximos maiores de idade (ECA, art. 83).
3. Para fora do país com só um dos pais, precisa de autorização do outro genitor, com firma reconhecida (ECA, art. 84, e Resolução 131/2011 do CNJ).

Se o outro genitor nega sem motivo, a autorização pode ser pedida ao juiz. Faça isso com antecedência.

Dúvida no seu caso? Procure uma advogada de confiança antes de comprar a passagem.""",
            "ECA, arts. 83 e 84; Resolução CNJ 131/2011", "Vai viajar com as crianças nessas férias?",
            ["guarda", "viagemcomfilhos", "direitodefamilia", "ferias", "vitoriaes"], trabalhista=False),

    # seg 25/01
    mito("2027-01-25", "2027-01-25-lei-adocao-120-dias",
         "Mãe por adoção tem os mesmos 120 dias de licença da mãe biológica", "lei",
         "Lei. A licença-maternidade por adoção também é de 120 dias.",
         ["Quem adota ou obtém a guarda judicial para adoção tem direito à licença-maternidade, como a mãe biológica.",
          "A licença vale para criança ou adolescente, e o salário-maternidade é pago normalmente."],
         "Entregue à empresa o termo de guarda ou a certidão da adoção.",
         """Adotar é ser mãe desde o primeiro dia. E a lei reconhece isso.

1. Quem adota ou obtém guarda judicial para fins de adoção tem direito à licença-maternidade (CLT, art. 392-A).
2. São 120 dias, como na licença da mãe biológica.
3. Vale para a adoção de criança ou adolescente.
4. O salário-maternidade também é garantido (Lei 8.213/1991, art. 71-A).

Para pedir, entregue à empresa o termo judicial de guarda ou a nova certidão de nascimento.

Se a empresa negar ou reduzir a licença, procure uma advogada de confiança.""",
         "CLT, art. 392-A; Lei 8.213/1991, art. 71-A", "Você conhece uma mãe por adoção?",
         ["adocao", "licencamaternidade", "direitotrabalhista", "maternidade", "vitoriaes"]),

    # ter 26/01
    flagrante("2027-01-26", "2027-01-26-flagrante-aviso-em-casa",
              "Aviso prévio cumprido em casa", "16:45", "Gerente", "Pode ir embora hoje. Você cumpre o aviso em casa e a gente acerta depois.",
              "Cumprir aviso prévio em casa existe?",
              "Não. Aviso em casa conta como aviso indenizado.",
              "E o acerto não é depois: a empresa tem 10 dias, a partir do fim do contrato, para pagar a rescisão e entregar os papéis.",
              "Anote o último dia trabalhado e guarde a mensagem.",
              """"Você cumpre o aviso em casa e a gente acerta depois." Parece um favor. Não é o que a lei prevê.

1. O aviso prévio é trabalhado ou indenizado. "Em casa" não existe e é tratado como aviso indenizado (OJ 14 da SDI-1 do TST).
2. No aviso trabalhado, quando a empresa dispensa, você tem 2 horas a menos por dia ou 7 dias corridos de folga (CLT, art. 488).
3. A empresa tem 10 dias, contados do fim do contrato, para pagar a rescisão e entregar os documentos (CLT, art. 477, § 6º).
4. Atrasou? Tem multa de um salário.

Anote o seu último dia de trabalho e guarde a mensagem. Se o pagamento atrasar, procure uma advogada de confiança.""",
              "CLT, art. 477, § 6º, e art. 488; OJ 14 da SDI-1 do TST",
              "Já te mandaram cumprir aviso em casa?",
              ["avisoprevio", "rescisao", "direitotrabalhista", "clt", "vitoriaes"]),

    # qua 27/01
    mito("2027-01-27", "2027-01-27-mito-salario-nunca-penhorado",
         "Salário nunca pode ser penhorado", "mito",
         "Mito. A regra é proteger o salário, mas há exceções.",
         ["O salário é impenhorável como regra. Mas a lei abre exceção para pagar pensão alimentícia.",
          "Também pode haver penhora da parte que passa de 50 salários mínimos, e a Justiça tem admitido outras situações."],
         "Recebeu bloqueio na conta? Junte o holerite e o extrato e peça o desbloqueio.",
         """"Salário não pode ser penhorado, então essa dívida nunca vai me alcançar." Cuidado: não é bem assim.

1. A regra é que salário não pode ser penhorado (CPC, art. 833, IV).
2. A exceção mais comum é a pensão alimentícia: para pagar pensão, o salário pode ser penhorado (CPC, art. 833, § 2º).
3. Também cabe penhora do que passar de 50 salários mínimos por mês.
4. Os tribunais vêm admitindo penhora de parte do salário em casos específicos, sem comprometer o sustento.

Teve bloqueio na conta onde cai o salário? Junte holerite e extrato, que mostram a origem do dinheiro, e peça o desbloqueio no processo.

Para entender o seu caso, procure uma advogada de confiança.""",
         "CPC, art. 833, IV e § 2º", "Você já teve bloqueio de dinheiro na conta?",
         ["penhora", "dividas", "salario", "direitocivil", "vitoriaes"], trabalhista=False),

    # sex 29/01
    flagrante("2027-01-29", "2027-01-29-flagrante-salario-por-fora",
              "Parte do salário por Pix", "19:15", "Dono", "Mandei sua parte por fora no Pix. Na carteira fica o mínimo, tá?",
              "Pode pagar parte do salário por fora?",
              "Não. Tudo que é pago com regularidade é salário.",
              "O que vem por fora não entra no FGTS, no INSS, nas férias nem no 13º. Você perde hoje e perde na aposentadoria.",
              "Guarde os comprovantes do Pix e as mensagens.",
              """"Na carteira fica o mínimo e o resto vai no Pix." Parece igual no fim do mês. Mas não é.

O que você perde com salário por fora:
1. FGTS menor e multa de 40% menor numa demissão.
2. Férias, terço e 13º calculados só sobre o valor da carteira.
3. Contribuição ao INSS menor, que vai pesar na aposentadoria.

A lei considera salário tudo o que é pago com habitualidade pelo trabalho (CLT, art. 457, § 1º). O valor por fora pode ser reconhecido e incluído nos cálculos.

A prova é decisiva: guarde comprovantes de Pix e transferências e as mensagens sobre o pagamento.

Se é o seu caso, procure uma advogada de confiança.""",
              "CLT, art. 457, § 1º", "Você recebe ou já recebeu salário por fora?",
              ["salarioporfora", "fgts", "direitotrabalhista", "clt", "vitoriaes"]),

    # sáb 30/01
    mito("2027-01-30", "2027-01-30-mito-casamento-depois-dos-70",
         "Depois dos 70, o casamento é sempre com separação de bens", "mito",
         "Mito. Desde 2024, o casal pode escolher outro regime.",
         ["O Código Civil manda a separação de bens para quem casa com mais de 70 anos.",
          "Mas o Supremo decidiu que essa regra pode ser afastada por escritura pública, com a vontade dos dois."],
         "Quer outro regime? Faça a escritura no cartório antes do casamento ou da união.",
         """Casar depois dos 70 é cada vez mais comum. E a dúvida aparece logo: "a gente é obrigado a casar com separação de bens?"

Não mais.

1. O Código Civil prevê a separação obrigatória para quem casa com mais de 70 anos (art. 1.641, II).
2. Em 2024, o Supremo decidiu que essa regra pode ser afastada pela vontade do casal (STF, Tema 1.236).
3. Para isso, é preciso escritura pública no cartório, escolhendo o regime.
4. A decisão vale também para a união estável.

Quem já casou no regime obrigatório pode pedir a mudança na Justiça.

Antes de escolher, procure uma advogada de confiança para entender o que cada regime significa para a família.""",
         "Código Civil, art. 1.641, II; STF, Tema 1.236 (ARE 1.309.642)",
         "Você conhece algum casal que casou depois dos 70?",
         ["casamento", "regimedebens", "direitodefamilia", "terceiraidade", "vitoriaes"], trabalhista=False),

    # dom 31/01
    domingo("2027-01-31", "2027-01-31-dra-salario-maternidade-desempregada",
            "Demitida e grávida: o salário-maternidade continua",
            "Demitida e grávida: *quem paga a licença?*",
            "Você foi demitida e descobriu que está grávida? O salário-maternidade pode continuar sendo seu.",
            ["Depois que você sai da empresa, continua segurada do INSS por um tempo. Em geral, até 12 meses.",
             "Se o bebê nascer nesse período, você pode pedir o salário-maternidade direto no INSS.",
             "E tem mais: se você já estava grávida na demissão sem justa causa, você tinha estabilidade. Vale conversar sobre isso também.",
             "Para pedir, guarde a carteira de trabalho, a rescisão e a certidão de nascimento.",
             "Manda esse vídeo para uma amiga que está passando por isso."],
            """Demitida e grávida. Muita mulher acha que, sem emprego, perdeu a licença. Nem sempre.

1. Depois de sair da empresa, você continua segurada do INSS por um período, em geral de 12 meses (Lei 8.213/1991, art. 15).
2. Se o parto acontecer nesse período, você pode pedir o salário-maternidade direto ao INSS (Lei 8.213/1991, art. 71).
3. Se a gravidez já existia na demissão sem justa causa, você tinha estabilidade. Isso pode dar direito à volta ou à indenização (ADCT, art. 10, II, "b").

O que guardar: carteira de trabalho, termo de rescisão, exames com a data da gravidez e a certidão de nascimento.

O pedido é pelo Meu INSS ou pelo 135. Se for negado, procure uma advogada de confiança.""",
            "Lei 8.213/1991, arts. 15 e 71; ADCT, art. 10, II, \"b\"",
            "Você sabia que dá para receber o salário-maternidade mesmo sem emprego?",
            ["salariomaternidade", "gestante", "inss", "maternidade", "vitoriaes"], trabalhista=False),
]
