"""Nicho do cliente: tudo o que muda de um ramo para outro, num lugar só.

O Orbit atende clientes de ramos diferentes (advocacia, estética, software para empresas). Quem
escreve, quais regras valem, onde pesquisar e o que bloqueia a aprovação dependem do ramo. Os módulos de
produção (Criação, pesquisa, Jornalista) perguntam aqui em vez de ter um ramo escrito dentro deles.

Interface:
    nicho = nicho_do_cliente(tenant.nicho, cfg.regras_compliance)
    nicho.regras_escrita              # bloco de regras do prompt de escrita
    nicho.consultas_pesquisa(tema, area) -> [(texto, so_site_oficial)]
    nicho.verificar(texto)            # avisos {"trecho", "motivo", "nivel"}; "bloqueia" impede aprovar
    nicho.redacao                     # o que o Jornalista precisa (quem é, público, áreas, buscas)

Ramo novo = um `Nicho` novo em `NICHOS`, só com o que vale para qualquer cliente do ramo. **Nada de um cliente
específico entra aqui** (regra da Jessica, 03/12/2026: nada se mistura): nome, cidade, público, áreas, provas e
regras próprias ficam na conta do cliente (`TenantConfig.regras_compliance` e `voz["redacao"]`, ver
`nicho_do_cliente`), gravadas pelo projeto dele.
"""
import re
from dataclasses import dataclass, field, replace

from app.services.conformidade_oab import REGRAS as REGRAS_OAB, REGRAS_SIGILO

Regra = tuple[str, str, str]  # (padrão, motivo, nível)


@dataclass(frozen=True)
class Redacao:
    """O que o Jornalista usa para apurar pautas do cliente."""
    quem: str                     # "a jornalista da redação de X, ..."
    publico: str
    areas_padrao: tuple[str, ...]
    instrucao_area: str           # como classificar a área de cada pauta
    criterio: str                 # o que faz um fato valer editorial
    relevancia: str               # "quanto atrai cliente para ..."
    consultas_por_area: dict[str, tuple[str, ...]]
    consultas_locais: tuple[str, ...]
    consultas_foco: tuple[str, ...]  # sufixos da busca de um assunto pedido
    quem_pede: str                # "a advogada", "a esteticista"
    areas_canonicas: dict[str, str] = field(default_factory=dict)  # pedaço do nome → área


@dataclass(frozen=True)
class Nicho:
    id: str
    regras_escrita: str           # bloco REGRAS do prompt da Criação
    proibido_generico: str        # frases vazias típicas do ramo
    pesquisadora: str             # "a pesquisadora jurídica"
    regras_verificacao: tuple[Regra, ...]
    redacao: Redacao
    sites_oficiais: tuple[str, ...] = ()
    termo_tribunais: dict[str, str] = field(default_factory=dict)
    consulta_oficial: str = "lei artigo"
    consulta_publico: str = "posso tenho direito prazo requisitos exceções"
    consulta_padrao: str = "notícia"
    rotulo_fonte: str = "📚 Base legal: "
    regras_sigilo: tuple[Regra, ...] = ()
    regras_foto: str = ""         # o que a foto pode e não pode mostrar neste ramo (busca_foto e escolha)

    def consultas_pesquisa(self, tema: str, area: str) -> list[tuple[str, bool]]:
        """Buscas focadas: a regra oficial, o que o setor discute e o que o público pergunta."""
        tema = tema.strip()
        termo = next((v for k, v in self.termo_tribunais.items() if k in area.lower()), self.consulta_padrao)
        oficial = "Constituição artigo" if self.id == "juridico" and "constitu" in area.lower() else self.consulta_oficial
        return [(f"{tema} {oficial}", True), (f"{tema} {area} {termo}", False), (f"{tema} {self.consulta_publico}", False)]

    def verificar(self, texto: str, contexto: str = "geral", extras: tuple[Regra, ...] = ()) -> list[dict]:
        regras = self.regras_verificacao + extras + (self.regras_sigilo if contexto == "resposta_avaliacao" else ())
        return [{"trecho": a.group(0), "motivo": motivo, "nivel": nivel}
                for padrao, motivo, nivel in regras for a in re.finditer(padrao, texto or "", re.IGNORECASE)]


# ---------------------------------------------------------------- advocacia (Dra. Letícia; o comportamento de sempre)

JURIDICO = Nicho(
    id="juridico",
    regras_escrita="""\
REGRAS (inegociáveis):
- Publicidade da advocacia (Provimento 205/2021 da OAB): caráter informativo, sobriedade; nunca prometer
  resultado, nunca "garantia", nunca autoelogio, comparação, preço, "grátis" ou urgência ("ligue já").
- Não use "especialista". Não cite caso real nem dados de cliente; fale sempre em tese.
- Base legal (lei e artigo) só se tiver certeza absoluta e estiver na pesquisa; na dúvida, deixe vazio.
- Instagram: no máximo 5 hashtags, todas no fim da legenda. Nada de travessão dramático (—).
- Português do Brasil, segunda pessoa (você), sem juridiquês.
""",
    proibido_generico='"é importante conhecer seus direitos", "procure um advogado", "cada caso é um caso"',
    regras_foto="a situação real da pessoa no tema (trabalho, casa, família, documentos, celular); nunca martelo "
                "de juiz, balança da justiça, estátua, tribunal ou toga estrangeira",
    pesquisadora="a pesquisadora jurídica",
    regras_verificacao=tuple(REGRAS_OAB),
    regras_sigilo=tuple(REGRAS_SIGILO),
    sites_oficiais=("planalto.gov.br", "gov.br", "tst.jus.br", "stj.jus.br", "stf.jus.br", "cnj.jus.br",
                    "camara.leg.br", "senado.leg.br", "lexml.gov.br"),
    termo_tribunais={"trabalh": "súmula OR tese OR jurisprudência TST", "previd": "tese OR tema STJ TNU STF",
                     "famíl": "tese OR jurisprudência STJ", "famil": "tese OR jurisprudência STJ",
                     "constitu": "STF tese repercussão geral OR ADI OR ADPF OR direito fundamental",
                     "consum": "tese OR súmula STJ", "empres": "tese OR jurisprudência STJ"},
    consulta_padrao="súmula OR tese OR jurisprudência TST STJ",
    redacao=Redacao(
        quem="a jornalista da redação da Dra. Letícia Barros, advogada em Vitória/ES",
        publico="O público é leigo, majoritariamente mulheres de 25 a 44 anos da Grande Vitória.",
        areas_padrao=("Trabalhista", "Previdenciário", "Família", "Consumidor", "Constitucional"),
        instrucao_area="exatamente uma destas: Trabalhista, Previdenciário, Família, Consumidor ou Constitucional "
                       "(gestante e licença-maternidade = Trabalhista; decisão do STF sobre direito fundamental, "
                       "Constituição, ADI ou ADPF = Constitucional, a menos que o assunto seja de uma das outras áreas)",
        criterio="muda a vida da pessoa comum, é novo, gera dúvida, é explicável sem juridiquês. Varie as áreas. "
                 "Descarte fofoca, política partidária e tecnicalidade processual.",
        relevancia="quanto atrai cliente para o escritório",
        consultas_por_area={
            "trabalh": ("TST decisão trabalhador", "direitos trabalhistas nova regra", "CLT mudança empregado"),
            "previd": ("INSS nova regra benefício", "aposentadoria decisão STF STJ", "BPC LOAS mudança"),
            "famíl": ("pensão alimentícia decisão STJ", "guarda dos filhos nova lei", "divórcio herança decisão"),
            "constitu": ("STF decide direito fundamental", "STF repercussão geral tese", "STF julga ADI ADPF"),
            "consum": ("direito do consumidor decisão STJ", "golpe Pix banco devolução justiça", "plano de saúde decisão"),
            "gestante": ("gestante estabilidade decisão", "licença-maternidade decisão"),
        },
        consultas_locais=("Espírito Santo justiça decisão trabalhador", "TJES TRT-17 decisão"),
        consultas_foco=("decisão justiça", "lei nova regra"),
        quem_pede="a advogada",
        areas_canonicas={"trabalh": "Trabalhista", "gestante": "Trabalhista", "previd": "Previdenciário",
                         "famíl": "Família", "famil": "Família", "consum": "Consumidor", "constitu": "Constitucional"},
    ),
)

# ---------------------------------------------------------------- estética (qualquer esteticista)
# Lei 13.643/2018 (profissão de esteticista): nada de procedimento injetável, nunca resultado garantido, esteticista
# não diagnostica nem trata doença. O que é de um estúdio (nome, cidade, público, regras próprias) fica na conta dele.

ESTETICA = Nicho(
    id="estetica",
    regras_escrita="""\
REGRAS (inegociáveis):
- Estética com responsabilidade (Lei 13.643/2018): nunca prometer resultado ("garantido", "definitivo",
  "100%", "sem dor", "milagre"); cada pele responde de um jeito, diga isso com naturalidade.
- Esteticista não diagnostica, não trata doença e não indica remédio: fale em cuidado, avaliação e protocolo.
- Não divulgue procedimento injetável ou com agulha (colágeno injetável, mesoterapia, enzimas) nem jato de plasma
  em pálpebras: se o tema pedir, fale do cuidado em geral e sinalize na legenda que depende de avaliação.
- Antes e depois, nome ou foto de cliente: nunca. Nada de comparação com outros estúdios.
- Dado técnico (ativo, porcentagem, tempo de recuperação) só se estiver na pesquisa; na dúvida, deixe de fora.
- Instagram: no máximo 5 hashtags, todas no fim da legenda. Nada de travessão dramático (—).
- Português do Brasil, segunda pessoa (você), acolhedora na forma e técnica no conteúdo.
""",
    proibido_generico='"cuide da sua pele", "você merece", "autoestima lá em cima", "agende já sua avaliação"',
    regras_foto="pele, mãos, cabine de estética ou produto sem marca ligados ao cuidado do tema; nunca agulha, "
                "seringa, sangue, antes e depois ou maquiagem pesada",
    pesquisadora="a pesquisadora de estética e cuidados com a pele",
    regras_verificacao=(
        (r"\bgarant(o|imos|ido|ida|idos|idas)\b|\bresultado (garantido|certo|imediato)", "Nunca prometer resultado.", "bloqueia"),
        (r"\b100\s?%|\bdefinitiv[oa]s?\b|\bmilagr\w*", "Nunca prometer resultado.", "bloqueia"),
        (r"\bsem dor\b|\bindolor\b", "Não prometa ausência de dor; diga que o desconforto costuma ser leve.", "atencao"),
        (r"\bcol[áa]geno injet[áa]vel|\bmesoterapia\b|\bpreenchimento\b|\btoxina botul\w*|\bbotox\b",
         "Procedimento injetável: fora do escopo confirmado da esteticista (Lei 13.643/2018).", "bloqueia"),
        (r"\bjato de plasma\b.{0,40}\bp[áa]lpebra|\bp[áa]lpebra\w*.{0,40}\bjato de plasma",
         "Jato de plasma em pálpebras não está liberado.", "bloqueia"),
        (r"\b(diagn[óo]stic\w*|cura(r|mos)?|tratamento da doen[çc]a|receit(o|amos|ar))\b",
         "Esteticista não diagnostica nem trata doença.", "atencao"),
        (r"\bantes e depois\b", "Antes e depois só com autorização escrita da cliente.", "atencao"),
        (r"\bmelhor(es)? (est[ée]tica|esteticista|cl[íi]nica|est[úu]dio) d", "Sem comparação com outros estúdios.", "bloqueia"),
    ),
    sites_oficiais=("gov.br", "anvisa.gov.br", "planalto.gov.br", "sbd.org.br"),
    consulta_oficial="Anvisa OR lei OR regra",
    consulta_publico="dúvidas cuidados quantas sessões contraindicação",
    consulta_padrao="estudo OR dermatologia OR tendência",
    termo_tribunais={"corpo": "estudo OR dermatologia OR tendência corporal",
                     "rosto": "dermatologia estudo OR tendência pele", "pele": "dermatologia estudo OR tendência pele",
                     "lei": "Anvisa OR conselho OR projeto de lei esteticista"},
    rotulo_fonte="📚 Fonte: ",
    redacao=Redacao(
        quem="a jornalista da redação de {cliente}, esteticista",
        publico="O público são mulheres adultas que cuidam da pele e do corpo.",
        areas_padrao=("Pele", "Corpo", "Bem-estar", "Profissão e lei"),
        instrucao_area="exatamente uma destas: Pele, Corpo, Bem-estar ou Profissão e lei (Anvisa, regras da "
                       "profissão, vigilância sanitária)",
        criterio="ajuda a mulher comum a cuidar da pele ou do corpo, é novo, desfaz mito ou alerta sobre risco. "
                 "Varie as áreas. Descarte fofoca de famosos, cirurgia plástica e procedimento injetável.",
        relevancia="quanto atrai cliente para o estúdio de estética",
        consultas_por_area={
            "pele": ("melasma manchas pele novidade", "protetor solar estudo", "cuidados com a pele dermatologia"),
            "corpo": ("celulite flacidez tratamento estético estudo", "drenagem linfática benefícios", "estética corporal tendência"),
            "bem": ("autocuidado bem-estar pesquisa mulheres", "sono estresse pele estudo"),
            "lei": ("Anvisa estética procedimento", "esteticista lei profissão", "vigilância sanitária estética"),
        },
        consultas_locais=(),
        consultas_foco=("estudo pele", "cuidados recomendação"),
        quem_pede="a esteticista",
    ),
)

# ---------------------------------------------------------------- software para empresas (qualquer fornecedor)
# Fala com o dono do negócio sobre o dinheiro dele, sem autoelogio sem prova. Segmentos atendidos, provas
# confirmadas e regras próprias de um fornecedor ficam na conta dele.

SOFTWARE = Nicho(
    id="software",
    regras_escrita="""\
REGRAS (inegociáveis):
- Fale com o dono do negócio sobre o dinheiro dele: frases curtas, "você", termos do dia a dia do setor dele.
- Só provas confirmadas pelo cliente: não invente número, cliente, prazo ou depoimento.
- Regra fiscal ou sanitária só se estiver na pesquisa; diga para confirmar com o contador quando depender do regime
  (Simples etc.).
- Instagram: no máximo 5 hashtags, todas no fim da legenda. Nada de travessão dramático (—).
- Português do Brasil, segunda pessoa (você).
""",
    proibido_generico='"a tecnologia é sua aliada", "leve seu negócio ao próximo nível", "solução completa"',
    regras_foto="o lugar real do negócio do público (balcão, caixa, estoque, prateleira) com o dono ou a equipe "
                "trabalhando; nunca código, robô, gráfico abstrato, escritório de vidro, terno ou aperto de mão",
    pesquisadora="a pesquisadora de gestão para pequenas e médias empresas",
    regras_verificacao=(
        (r"\bgarant(o|imos|ido|ida)\b|\b100\s?%", "Sem promessa de resultado.", "atencao"),
        (r"\b(n[ºo°]\.?\s?1|n[úu]mero 1|l[íi]der)\b|\bmelhor sistema\b", "Sem autoelogio sem prova.", "bloqueia"),
    ),
    sites_oficiais=("gov.br", "receita.economia.gov.br", "planalto.gov.br"),
    consulta_oficial="Receita OR lei regra",
    consulta_publico="dono como fazer controle custo erro comum",
    consulta_padrao="mercado varejo notícia",
    termo_tribunais={"gest": "gestão pequena empresa varejo", "impost": "reforma tributária varejo"},
    rotulo_fonte="📚 Fonte: ",
    redacao=Redacao(
        quem="a jornalista da redação de {cliente}, que faz sistema de gestão para empresas",
        publico="O público são donos e gerentes de pequenas e médias empresas.",
        areas_padrao=("Mercado", "Gestão e impostos"),
        instrucao_area="exatamente uma destas: Mercado ou Gestão e impostos",
        criterio="mexe no dinheiro, no estoque, na fiscalização ou na rotina do dono do negócio, é novo e tem prazo "
                 "ou número. Varie as áreas. Descarte política partidária e notícia de grande empresa sem efeito "
                 "no pequeno.",
        relevancia="quanto interessa a um dono de negócio que pode precisar de sistema de gestão",
        consultas_por_area={
            "gest": ("reforma tributária varejo 2027", "NFC-e mudança regra", "pequeno varejo gestão estoque"),
            "merc": ("pequeno varejo mercado notícia", "pequenas empresas pesquisa"),
        },
        consultas_locais=(),
        consultas_foco=("regra nova", "mercado notícia"),
        quem_pede="a equipe do cliente",
    ),
)

# Regras da foto (09/12/2026: a busca trazia imagem sem relação com o tema). Entram no bloco de regras, então valem
# no prompt da Criação e no guia do conector. O que é de um cliente vem de regras_compliance["regras_foto"].
FOTO_GERAL = """\
FOTO (busca_foto e escolha da foto):
- busca_foto descreve o que aparece na foto: objeto ou cena concreta do tema + o lugar, ex. "pharmacist counter
  customer", "bread bakery display"; nunca palavra abstrata (success, growth, concept, technology, business).
- A foto mostra o assunto do post, no ambiente do público do cliente; se não tiver relação clara com o tema, não serve.
- Sem texto, logotipo ou marca de terceiros na foto, sem ilustração, 3D ou banco de imagem "posado" de propaganda.
"""

NICHOS: dict[str, Nicho] = {n.id: n for n in (JURIDICO, ESTETICA, SOFTWARE)}

# Campos da redação que a conta do cliente pode trocar (TenantConfig.voz["redacao"]).
_REDACAO_DO_CLIENTE = ("quem", "publico", "areas_padrao", "instrucao_area", "criterio", "relevancia",
                       "consultas_por_area", "consultas_locais", "consultas_foco", "quem_pede")


def nicho_do_cliente(nicho: str | None, regras_compliance: dict | None = None, voz: dict | None = None,
                     cliente: str = "") -> "NichoDoCliente":
    """O ramo do cliente com o que é só dele somado, tirado da conta dele (nunca escrito no código):
    - `regras_compliance`: `frases_proibidas` (bloqueiam), `termos_atencao` (avisam), `regras_escrita` (linhas a
      mais no prompt) e `verificacao` ([{"padrao", "motivo", "nivel"}], expressões próprias);
    - `voz["redacao"]`: quem é, público, áreas e buscas do Jornalista; `voz["areas"]` vale como áreas;
    - `cliente`: o nome que entra no lugar de {cliente}.
    Ramo desconhecido cai no jurídico (o padrão antigo)."""
    base = NICHOS.get((nicho or "").strip().lower(), JURIDICO)
    regras = regras_compliance or {}
    extras: list[Regra] = []
    for frase in regras.get("frases_proibidas") or []:
        extras.append((re.escape(frase), f"Frase proibida para este cliente: \"{frase}\".", "bloqueia"))
    for termo in regras.get("termos_atencao") or []:
        extras.append((re.escape(termo), f"Confira o uso de \"{termo}\" com a Jessica.", "atencao"))
    for r in regras.get("verificacao") or []:
        if isinstance(r, dict) and r.get("padrao"):
            extras.append((str(r["padrao"]), str(r.get("motivo") or "Regra do cliente."), r.get("nivel") or "atencao"))

    escrita = base.regras_escrita
    linhas = [str(l).strip() for l in regras.get("regras_escrita") or [] if str(l).strip()]
    if linhas:
        escrita = escrita.rstrip("\n") + "\n" + "\n".join(f"- {l.lstrip('- ')}" for l in linhas) + "\n"
    foto = [base.regras_foto] if base.regras_foto else []
    foto += [str(l).strip().lstrip("- ") for l in regras.get("regras_foto") or [] if str(l).strip()]
    escrita = escrita.rstrip("\n") + "\n" + FOTO_GERAL + "".join(f"- {l}\n" for l in foto)

    voz = voz or {}
    proprio = {k: v for k, v in (voz.get("redacao") or {}).items() if k in _REDACAO_DO_CLIENTE and v}
    if voz.get("areas") and "areas_padrao" not in proprio and base.id != "juridico":
        proprio["areas_padrao"] = voz["areas"]
    for k in ("areas_padrao", "consultas_locais", "consultas_foco"):
        if k in proprio:
            proprio[k] = tuple(proprio[k])
    if "consultas_por_area" in proprio:
        proprio["consultas_por_area"] = {str(k): tuple(v) for k, v in proprio["consultas_por_area"].items()}
    redacao = replace(base.redacao, **proprio)
    if "{cliente}" in redacao.quem:
        redacao = replace(redacao, quem=redacao.quem.replace("{cliente}", cliente or "um cliente"))
    return NichoDoCliente(base, tuple(extras), escrita, redacao)


@dataclass(frozen=True)
class NichoDoCliente:
    """`Nicho` + o que é só do cliente. Tem a mesma interface do `Nicho`."""
    base: Nicho
    extras: tuple[Regra, ...] = ()
    regras_escrita: str = ""
    redacao: Redacao | None = None

    def __getattr__(self, nome):
        return getattr(self.base, nome)

    def verificar(self, texto: str, contexto: str = "geral") -> list[dict]:
        return self.base.verificar(texto, contexto, self.extras)
