"""Gestão do Perfil da Empresa pelo Orbit: tudo que ESCREVE no Google passa por aqui.

Interface (todas recebem um `GoogleApi` já autenticado):
- `publicar_post(api, conta, local, texto, botao, link, imagem_url)` -> {"name", "link"}
- `responder_avaliacao(api, review_name, texto)`
- `editar_perfil(api, local, descricao=, site=, servicos=)`: só os campos passados mudam
- `enviar_foto(api, conta, local, url_publica, categoria)`
- `definir_botao(api, local, tipo, url)`: botões "Agendar" etc. (cria ou atualiza)
E os rascunhos por IA, que nunca publicam sozinhos:
- `sugerir_resposta(ia, avaliacao, quem)`, `sugerir_descricao(ia, perfil, palavras, quem)`, `sugerir_post(ia, tema, quem)`,
  escritos em nome do cliente da conta: `quem = quem_escreve(nicho_do_cliente(...), nome, registro)`.

Todo texto passa por `verificar_texto_oab` antes de ir para o Google; se houver
problema que bloqueia, levanta `TextoBloqueadoOab` e nada é enviado.
"""
import re
from collections.abc import Callable
from dataclasses import dataclass
from urllib.parse import quote

from app.integrations.ai.base import AIClient
from app.integrations.social.google_api import GoogleApi
from app.services.conformidade_oab import bloqueia, verificar_texto_oab
from app.services.presenca_google import GA_ADMIN_URL, GSC_URL, INFO_URL, PLACE_URL, V4_URL

BOTOES_POST = {"LEARN_MORE", "BOOK", "CALL", "SIGN_UP"}
CATEGORIAS_FOTO = {"COVER", "PROFILE", "LOGO", "EXTERIOR", "INTERIOR", "AT_WORK", "TEAMS", "ADDITIONAL"}
LIMITE_POST = 1500
LIMITE_DESCRICAO = 750


class TextoBloqueadoOab(Exception):
    def __init__(self, problemas: list[dict]) -> None:
        super().__init__("; ".join(f"\"{p['trecho']}\": {p['motivo']}" for p in problemas))
        self.problemas = problemas


Verificador = Callable[[str, str], list[dict]]


def _conferir(texto: str, contexto: str = "geral", verificar: Verificador | None = None) -> None:
    """Regras do ramo do cliente (`QuemEscreve.verificar`); sem elas, as da OAB (o comportamento de antes)."""
    problemas = (verificar or verificar_texto_oab)(texto, contexto)
    if bloqueia(problemas):
        raise TextoBloqueadoOab([p for p in problemas if p["nivel"] == "bloqueia"])


async def publicar_post(
    api: GoogleApi, conta: str, local: str, texto: str,
    botao: str | None = None, link: str | None = None, imagem_url: str | None = None,
    verificar: Verificador | None = None,
) -> dict:
    if len(texto) > LIMITE_POST:
        raise ValueError(f"O post passa de {LIMITE_POST} caracteres.")
    _conferir(texto, "geral", verificar)
    corpo: dict = {"languageCode": "pt-BR", "summary": texto, "topicType": "STANDARD"}
    if botao:
        if botao not in BOTOES_POST:
            raise ValueError(f"Botão inválido: {botao}")
        corpo["callToAction"] = {"actionType": botao} if botao == "CALL" else {"actionType": botao, "url": link}
    if imagem_url:
        corpo["media"] = [{"mediaFormat": "PHOTO", "sourceUrl": imagem_url}]
    resultado = await api.chamar("POST", f"{V4_URL}/{conta}/{local}/localPosts", json=corpo)
    return {"name": resultado.get("name"), "link": resultado.get("searchUrl")}


async def responder_avaliacao(api: GoogleApi, review_name: str, texto: str, verificar: Verificador | None = None) -> None:
    _conferir(texto, "resposta_avaliacao", verificar)
    await api.chamar("PUT", f"{V4_URL}/{review_name}/reply", json={"comment": texto})


async def editar_perfil(
    api: GoogleApi, local: str, *, descricao: str | None = None, site: str | None = None,
    servicos: list[dict] | None = None, verificar: Verificador | None = None,
) -> list[str]:
    """Muda só os campos passados. Devolve os campos alterados (`updateMask`)."""
    corpo: dict = {}
    mascara: list[str] = []
    if descricao is not None:
        if len(descricao) > LIMITE_DESCRICAO:
            raise ValueError(f"A descrição passa de {LIMITE_DESCRICAO} caracteres.")
        _conferir(descricao, "geral", verificar)
        corpo["profile"] = {"description": descricao}
        mascara.append("profile.description")
    if site is not None:
        corpo["websiteUri"] = site
        mascara.append("websiteUri")
    if servicos is not None:
        _conferir(" ".join(f"{s['nome']} {s.get('descricao', '')}" for s in servicos), "geral", verificar)
        atual = await api.get(f"{INFO_URL}/{local}", {"readMask": "serviceItems,categories"})
        categoria = atual.get("categories", {}).get("primaryCategory", {}).get("name")
        estruturados = [i for i in atual.get("serviceItems", []) if "structuredServiceItem" in i]
        livres = [
            {"freeFormServiceItem": {
                "category": categoria,
                "label": {"displayName": s["nome"].strip(), "description": (s.get("descricao") or "").strip(),
                          "languageCode": "pt"},
            }}
            for s in servicos if s.get("nome", "").strip()
        ]
        corpo["serviceItems"] = estruturados + livres
        mascara.append("serviceItems")
    if not mascara:
        return []
    await api.chamar("PATCH", f"{INFO_URL}/{local}", params={"updateMask": ",".join(mascara)}, json=corpo)
    return mascara


async def enviar_foto(api: GoogleApi, conta: str, local: str, url_publica: str, categoria: str = "ADDITIONAL") -> dict:
    if categoria not in CATEGORIAS_FOTO:
        raise ValueError(f"Categoria de foto inválida: {categoria}")
    corpo = {"mediaFormat": "PHOTO", "locationAssociation": {"category": categoria}, "sourceUrl": url_publica}
    resultado = await api.chamar("POST", f"{V4_URL}/{conta}/{local}/media", json=corpo)
    return {"name": resultado.get("name"), "url": resultado.get("googleUrl")}


async def enviar_sitemap(api: GoogleApi, site_search_console: str, url_sitemap: str) -> None:
    """Avisa o Search Console do sitemap (idempotente: reenviar só pede nova leitura)."""
    await api.chamar(
        "PUT", f"{GSC_URL}/sites/{quote(site_search_console, safe='')}/sitemaps/{quote(url_sitemap, safe='')}"
    )


async def garantir_eventos_principais(api: GoogleApi, propriedade: str, nomes: list[str]) -> dict:
    """Marca os eventos como "principais" (conversões) no Google Analytics 4. Idempotente: só cria os que
    faltam e funciona mesmo antes de o evento aparecer na lista do Analytics. Precisa do escopo analytics.edit."""
    url = f"{GA_ADMIN_URL}/{propriedade}/keyEvents"
    existentes = {k.get("eventName") for k in (await api.get(url)).get("keyEvents", [])}
    criados = []
    for nome in nomes:
        if nome not in existentes:
            await api.chamar("POST", url, json={"eventName": nome, "countingMethod": "ONCE_PER_EVENT"})
            criados.append(nome)
    return {"ja_existiam": sorted(existentes & set(nomes)), "criados": criados}


async def definir_botao(api: GoogleApi, local: str, tipo: str, url: str) -> dict:
    existentes = (await api.get(f"{PLACE_URL}/{local}/placeActionLinks")).get("placeActionLinks", [])
    meu = next((b for b in existentes if b.get("placeActionType") == tipo and b.get("isEditable", True)), None)
    if meu:
        return await api.chamar("PATCH", f"{PLACE_URL}/{meu['name']}", params={"updateMask": "uri"}, json={"uri": url})
    return await api.chamar("POST", f"{PLACE_URL}/{local}/placeActionLinks",
                            json={"uri": url, "placeActionType": tipo, "isPreferred": True})


# ---------------------------------------------------------------- Rascunhos por IA

@dataclass(frozen=True)
class QuemEscreve:
    """Em nome de quem as sugestões saem e com que regras são conferidas: tirado da conta do cliente
    (nome, registro, ramo), nunca escrito aqui. Monte com `quem_escreve`."""
    nome: str
    profissao: str               # "a advogada", "a esteticista"
    voz: str                     # abertura do prompt: quem é, tom e regras do ramo
    juridico: bool
    verificar: Verificador

    @property
    def um_profissional(self) -> str:
        """"a esteticista" -> "uma esteticista", para o convite impessoal do fim do post."""
        return re.sub(r"^(a|o)\s", lambda m: "uma " if m.group(1) == "a" else "um ", self.profissao)


def _lista(titulo: str, itens) -> str:
    itens = [str(i).strip() for i in itens or [] if str(i).strip()]
    return f"{titulo}\n" + "\n".join(f"- {i}" for i in itens) + "\n" if itens else ""


def quem_escreve(nicho, nome: str, registro: str = "", voz: dict | None = None) -> QuemEscreve:
    """`nicho` é o do cliente (`nicho_do_cliente`): dá a profissão, as regras de escrita e a conferência.
    `voz` é o `TenantConfig.voz` da conta: princípios, proibições e frases de exemplo entram no prompt."""
    voz = voz or {}
    profissao = nicho.redacao.quem_pede
    sem_artigo = re.sub(r"^(a|o|as|os)\s", "", profissao)
    quem = f"{nome}, {sem_artigo}" + (f" ({registro})" if registro else "")
    texto = (f"Você escreve em nome de {quem}, em primeira pessoa (\"eu\"), falando com \"você\".\n"
             "Tom: acolhedor, direto, frases curtas, sem jargão técnico.\n"
             + _lista("Como esta conta fala:", voz.get("principios"))
             + _lista("Exemplos do jeito de falar (só para sentir o tom; não use estas frases nem pedaços delas):", voz.get("frases_exemplo"))
             + _lista("Nunca faça:", voz.get("proibicoes"))
             + nicho.regras_escrita)
    return QuemEscreve(nome, profissao, texto, nicho.id == "juridico", nicho.verificar)


async def _escrever(ia: AIClient, prompt: str, quem: QuemEscreve, contexto: str = "geral") -> str:
    texto = (await ia.generate_text(prompt)).strip().strip('"')
    problemas = [p for p in quem.verificar(texto, contexto) if p["nivel"] == "bloqueia"]
    if problemas:
        motivos = "; ".join(f"\"{p['trecho']}\" ({p['motivo']})" for p in problemas)
        texto = (await ia.generate_text(f"{prompt}\n\nA versão anterior foi recusada por: {motivos}. Reescreva sem isso.")).strip().strip('"')
    return texto


def _comentario_original(texto: str) -> str:
    """O Google junta a tradução ao comentário ("Ótimo (Translated by Google) Great" ou "... (Original) Ótimo"):
    fica só o que a pessoa escreveu."""
    texto = texto or ""
    if "(Original)" in texto:
        return texto.split("(Original)", 1)[1].strip()
    return texto.split("(Translated by Google)", 1)[0].strip()


def _lugares(perfil: dict) -> list[str]:
    """Cidade e bairros atendidos, limpos ("São Pedro, Vitória - ES, Brasil" -> "São Pedro")."""
    brutos = [perfil.get("cidade") or "", *(perfil.get("area_atendimento") or [])]
    return list(dict.fromkeys(l for l in (re.split(r",| - ", b)[0].strip() for b in brutos) if l))


async def sugerir_resposta(ia: AIClient, avaliacao: dict, quem: QuemEscreve, perfil: dict | None = None,
                           ja_publicadas: list[str] | None = None) -> str:
    """Resposta pública no tom da conta, a partir do que a pessoa escreveu. `perfil` (do painel) dá o lugar e os
    serviços para a busca local; `ja_publicadas` evita repetir aberturas e fechos."""
    perfil = perfil or {}
    primeiro_nome = (avaliacao.get("autor") or "").split(" ")[0]
    lugares = _lugares(perfil)
    cidade = lugares[0] if lugares else ""
    profissao = re.sub(r"^(a|o)\s", "", quem.profissao)
    busca = f"{profissao} em {cidade}" if cidade else ""
    onde = (f"o bairro que a pessoa citou ou, se ela não citou, a cidade ({cidade})"
            + (f"; bairros atendidos: {', '.join(lugares[1:15])}" if len(lugares) > 1 else "")) if cidade else ""
    servicos = ", ".join(s["nome"] for s in perfil.get("servicos") or [] if s.get("nome"))
    if quem.juridico:
        sigilo = ("SIGILO PROFISSIONAL: não confirme que a pessoa é cliente, não fale de processo, causa, acordo, "
                  "valores ou do caso.")
        seo = f"- Busca local no Google: cite uma vez, com naturalidade, {onde}." if onde else ""
    else:
        sigilo = ("DISCRIÇÃO: não revele procedimento, tratamento, saúde ou valores da pessoa. Só fale de um serviço "
                  "se ela mesma o citou no comentário.")
        seo = ("- Busca local no Google, numa frase só e sem soar como anúncio: "
               + (f"use a expressão \"{busca}\" ou cite {onde}" if onde else "cite o lugar do atendimento")
               + (f"; se a pessoa citou um serviço, use o nome dele como está no perfil ({servicos})" if servicos else "")
               + ". Nunca liste serviços nem repita palavras-chave.")
    anteriores = "\n".join(f"- {t.strip()}" for t in (ja_publicadas or [])[:8] if t and t.strip())
    prompt = f"""{quem.voz}

Escreva a resposta pública de {quem.nome} a esta avaliação do Google.
- Leia o comentário e responda ao que a pessoa disse de fato (o elogio, o detalhe, a emoção), com palavras dela
  quando couber. Nada de agradecimento genérico que serviria para qualquer avaliação.
- Chame pelo primeiro nome ({primeiro_nome or "sem nome: não invente"}). De 2 a 4 frases, gentil, mostrando
  cuidado com a pessoa. No máximo 1 emoji, e só se combinar.
{seo}
- {sigilo}
- Nota baixa: agradeça a sinceridade, reconheça a experiência sem discutir e convide a conversar pelos canais de
  contato.
- Evite frases de resposta pronta ("de portas abertas", "enche meu coração", "é o que me move", "fico imensamente
  feliz"): cada resposta precisa soar escrita só para esta pessoa.
- Termine como uma pessoa terminaria (um convite para voltar, um carinho); não assine "eu" nem repita o próprio nome.
- Responda só com o texto da resposta.
""" + (f"""
Respostas já publicadas (não repita aberturas, fechos nem frases delas):
{anteriores}
""" if anteriores else "") + f"""
Autor: {avaliacao.get('autor', '')}
Nota: {avaliacao.get('nota')} estrelas
Comentário: {_comentario_original(avaliacao.get('comentario', '')) or '(sem comentário: agradeça a nota com carinho, sem inventar elogio)'}"""
    return await _escrever(ia, prompt, quem, "resposta_avaliacao")


async def sugerir_descricao(ia: AIClient, perfil: dict, palavras: list[str], quem: QuemEscreve) -> str:
    padrao = "direitos da gestante, demissão, rescisão" if quem.juridico else "os serviços oferecidos"
    prompt = f"""{quem.voz}

Reescreva a descrição do Perfil da Empresa no Google de {quem.nome}.
- Até 700 caracteres, em parágrafos curtos, sem emojis e sem links.
- Cite a cidade ({perfil.get('cidade')}) e a região atendida de forma natural.
- Use naturalmente os assuntos que as pessoas buscam: {', '.join(palavras[:12]) or padrao}.
- Não use "especialista" (a não ser que já esteja na descrição atual e seja título dela).
- Responda só com o texto.

Descrição atual:
{perfil.get('descricao', '')}

Serviços: {', '.join(s['nome'] for s in perfil.get('servicos', []))}"""
    texto = await _escrever(ia, prompt, quem)
    return texto[:LIMITE_DESCRICAO]


async def sugerir_post(ia: AIClient, tema: str, quem: QuemEscreve) -> str:
    prompt = f"""{quem.voz}

Escreva um post para o Perfil da Empresa no Google sobre: {tema}
- De 400 a 900 caracteres. Abra com a situação concreta da pessoa, explique o direito em linguagem simples,
  termine com uma frase impessoal como "Se esse é o seu caso, procure {quem.um_profissional} de confiança."
- Sem hashtags, sem links no texto, no máximo 1 emoji.
- Responda só com o texto do post."""
    return (await _escrever(ia, prompt, quem))[:LIMITE_POST]
