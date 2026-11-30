"""Núcleo do módulo Criação: do assunto à peça pronta para aprovar.

Interface (o painel e, depois, o MCP usam a mesma):
    estudio = Estudio(ia, buscador, fotos, desenhista, pasta, base_url)
    pesquisa = await estudio.pesquisar(tema, area)
    textos   = await estudio.escrever(tema, area, estilo_id, pesquisa, voz, licoes)
    fotos    = await estudio.buscar_fotos(textos["busca_foto"])
    url      = await estudio.desenhar(estilo_id, textos, marca, foto_url, nome)

Tudo que vem de fora (IA, busca na web, banco de fotos, navegador) entra pelo construtor,
para testar sem rede. Nada aqui grava no banco: quem guarda a peça é a rota.
"""
import json
import uuid
from pathlib import Path
from typing import Protocol

from app.criacao import estilos as cat
from app.criacao.arte import Desenhista, montar_html
from app.services.conformidade_oab import verificar_texto_oab


class Buscador(Protocol):
    async def search(self, query: str, max_results: int = 5, topic: str = "general",
                     days: int | None = None) -> list[dict]: ...


class BancoFotos(Protocol):
    async def buscar(self, consulta: str, quantidade: int = 15, evitar=(), orientacao: str = "portrait") -> list: ...


REGRAS_GERAIS = """\
REGRAS (inegociáveis):
- Publicidade da advocacia (Provimento 205/2021 da OAB): caráter informativo, sobriedade; nunca prometer
  resultado, nunca "garantia", nunca autoelogio, comparação, preço, "grátis" ou urgência ("ligue já").
- Não use "especialista". Não cite caso real nem dados de cliente; fale sempre em tese.
- Base legal (lei e artigo) só se tiver certeza absoluta e estiver na pesquisa; na dúvida, deixe vazio.
- Instagram: no máximo 5 hashtags, todas no fim da legenda. Nada de travessão dramático (—).
- Português do Brasil, segunda pessoa (você), sem juridiquês.
"""

PROMPT_PESQUISA = """\
Você é a pesquisadora jurídica de um perfil de Instagram de {area}.
Tema: "{tema}"

Resultados de busca na web (podem ter ruído; use só o que for confiável e atual):
{resultados}

Devolva JSON:
{{"resumo": str (3 a 5 frases, o que a pessoa comum precisa saber),
  "base_legal": [{{"lei": str (ex.: "CLT, art. 482"), "o_que_diz": str}}] (só o que tiver certeza),
  "pontos": [str] (3 a 6 ângulos para posts, cada um em uma frase),
  "cuidados": [str] (o que pode estar desatualizado ou é controverso)}}
"""

PROMPT_ESCRITA = """\
Você escreve conteúdo de Instagram para {marca}, na área de {area}.
{voz}
{regras}
Tema: "{tema}"

PESQUISA (fonte principal; não invente nada além dela):
{pesquisa}

FORMATO DA ARTE: estilo "{estilo_nome}". {estilo_descricao}
Campos da arte (respeite o limite de caracteres; *asteriscos* = itálico):
{campos}
Exemplo de preenchimento (mostra só a forma e o tamanho; NUNCA copie palavras dele, nem a legenda da figura): {exemplo}

Devolva JSON com exatamente estas chaves:
{chaves}
"legenda": str (de 600 a 1200 caracteres; abre com um gancho, explica em parágrafos curtos, fecha com convite
  à reflexão, sem oferecer atendimento; até 5 hashtags no fim),
"primeiro_comentario": str (até 300 caracteres; linha 1 "📚 Base legal: " + lei e artigo, só com certeza;
  linha 2 "💬 " + pergunta de conversa; sem hashtag nem link),
"alt": str (texto alternativo da imagem, até 200 caracteres),
"busca_foto": str (2 a 4 palavras em INGLÊS para o banco de fotos: {foto_dica})
{licoes}"""


class Estudio:
    def __init__(self, ia, buscador: Buscador | None, fotos: BancoFotos | None, desenhista: Desenhista,
                 pasta: Path, base_url: str) -> None:
        self._ia = ia
        self._buscador = buscador
        self._fotos = fotos
        self._desenhista = desenhista
        self._pasta = Path(pasta)
        self._base_url = base_url.rstrip("/")

    async def pesquisar(self, tema: str, area: str) -> dict:
        fontes: list[dict] = []
        aviso = ""
        if self._buscador is not None:
            try:
                brutos = await self._buscador.search(f"{tema} {area} lei direito Brasil", max_results=6)
                fontes = [{"titulo": r.get("title", ""), "url": r.get("url", ""),
                           "trecho": (r.get("content") or "")[:700]} for r in brutos]
            except Exception as erro:  # sem busca a IA ainda resume, mas avisa
                aviso = f"A busca na web falhou ({str(erro)[:80]}); o resumo veio só da IA. Confira a lei."
        else:
            aviso = "Busca na web desligada; o resumo veio só da IA. Confira a lei."
        resultados = "\n\n".join(f"[{i + 1}] {f['titulo']} ({f['url']})\n{f['trecho']}" for i, f in enumerate(fontes))
        analise = await self._ia.generate_json(PROMPT_PESQUISA.format(
            area=area, tema=tema, resultados=resultados or "(nenhum resultado; use só o que tiver certeza)"))
        return {
            "tema": tema,
            "resumo": analise.get("resumo", ""),
            "base_legal": analise.get("base_legal") or [],
            "pontos": analise.get("pontos") or [],
            "cuidados": analise.get("cuidados") or [],
            "fontes": fontes,
            "aviso": aviso,
        }

    async def escrever(self, tema: str, area: str, estilo_id: str, pesquisa: dict, voz: dict | None = None,
                       licoes: str = "", marca: str = "") -> dict:
        estilo = cat.obter(estilo_id)
        voz = voz or {}
        voz_txt = ""
        if voz.get("principios") or voz.get("proibicoes"):
            voz_txt = "VOZ:\n" + "\n".join(f"- {p}" for p in voz.get("principios", [])) + "\nPROIBIÇÕES:\n" + \
                      "\n".join(f"- {p}" for p in voz.get("proibicoes", []))
        campos = "\n".join(f'- "{c.nome}" ({c.limite} caracteres{"" if c.obrigatorio else ", opcional"}): {c.dica}'
                           for c in estilo.campos)
        chaves = "\n".join(f'"{c.nome}": str,' for c in estilo.campos)
        pesquisa_txt = json.dumps({k: pesquisa.get(k) for k in ("resumo", "base_legal", "pontos", "cuidados")},
                                  ensure_ascii=False, indent=1)
        prompt = PROMPT_ESCRITA.format(
            marca=marca or "o perfil", area=area, voz=voz_txt, regras=REGRAS_GERAIS, tema=tema,
            pesquisa=pesquisa_txt, estilo_nome=estilo.nome, estilo_descricao=estilo.descricao, campos=campos,
            exemplo=json.dumps(estilo.exemplo, ensure_ascii=False), chaves=chaves, foto_dica=estilo.foto_dica,
            licoes=("\nLIÇÕES DE EDIÇÕES ANTERIORES (evite repetir):\n" + licoes) if licoes else "",
        )
        bruto = await self._ia.generate_json(prompt)
        textos = {c.nome: str(bruto.get(c.nome) or "").strip() for c in estilo.campos}
        for chave in ("legenda", "primeiro_comentario", "alt", "busca_foto"):
            textos[chave] = str(bruto.get(chave) or "").strip()
        return textos

    async def buscar_fotos(self, consulta: str, quantidade: int = 8, evitar=()) -> list[dict]:
        if self._fotos is None or not consulta:
            return []
        try:
            achadas = await self._fotos.buscar(consulta, quantidade, evitar=evitar)
        except Exception:
            return []
        return [{"url": f.url, "autor": f.autor, "pagina": f.pagina, "descricao": f.descricao,
                 "fonte": f.fonte, "licenca": f.licenca} for f in achadas]

    async def desenhar(self, estilo_id: str, textos: dict, marca: dict, foto_url: str | None = None,
                       foco: str = "50% 40%") -> str:
        """Desenha e devolve a URL pública. Cada desenho é um arquivo novo (material pronto nunca some)."""
        self._pasta.mkdir(parents=True, exist_ok=True)
        nome = f"criacao-{estilo_id}-{uuid.uuid4().hex[:12]}.jpg"
        await self._desenhista.desenhar(montar_html(estilo_id, textos, marca, foto_url, foco), self._pasta / nome)
        return f"{self._base_url}/{nome}"


def conferir(estilo_id: str, textos: dict) -> list[dict]:
    """Avisos da peça: limites de texto do estilo e regras da OAB em tudo que vai ao ar."""
    avisos = [{"nivel": "atencao", "motivo": m} for m in cat.conferir_textos(cat.obter(estilo_id), textos)]
    tudo = "\n".join(str(v) for k, v in textos.items() if k not in ("busca_foto", "alt"))
    for p in verificar_texto_oab(tudo):
        avisos.append({"nivel": p["nivel"], "motivo": f'{p["motivo"]} Trecho: "{p["trecho"]}".'})
    hashtags = [p for p in (textos.get("legenda") or "").split() if p.startswith("#")]
    if len(hashtags) > 5:
        avisos.append({"nivel": "bloqueia", "motivo": f"A legenda tem {len(hashtags)} hashtags; o máximo é 5."})
    return avisos
