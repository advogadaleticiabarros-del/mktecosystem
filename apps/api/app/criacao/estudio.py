"""Núcleo do módulo Criação: do assunto à peça pronta para aprovar.

Interface (o painel e, depois, o MCP usam a mesma):
    estudio = Estudio(ia, buscador, fotos, desenhista, pasta, base_url)
    pesquisa = await estudio.pesquisar(tema, area)
    textos   = await estudio.escrever(tema, area, estilo_id, pesquisa, voz, licoes)
    fotos    = await estudio.buscar_fotos(textos["busca_foto"])
    url      = await estudio.desenhar(estilo_id, textos, marca, foto_url, nome)
    previa   = await estudio.previa(estilo_id, marca)   # o modelo com o texto de exemplo, desenhado uma vez

Tudo que vem de fora (IA, busca na web, banco de fotos, navegador) entra pelo construtor,
para testar sem rede. Nada aqui grava no banco: quem guarda a peça é a rota.
"""
import asyncio
import base64
import hashlib
import json
import uuid
from functools import lru_cache
from pathlib import Path
from typing import Protocol

from app.criacao import estilos as cat
from app.criacao.arte import AQUI, Desenhista, caminhos_das_paginas, montar_html
from app.criacao.pesquisa import Pesquisadora
from app.criacao.tipos import Estilo
from app.nicho import JURIDICO


class Buscador(Protocol):
    async def search(self, query: str, max_results: int = 5, topic: str = "general",
                     days: int | None = None, include_domains: list[str] | None = None) -> list[dict]: ...


class BancoFotos(Protocol):
    async def buscar(self, consulta: str, quantidade: int = 15, evitar=(), orientacao: str = "portrait") -> list: ...


REGRAS_GERAIS = JURIDICO.regras_escrita  # cada cliente usa as do seu nicho (app/nicho.py)

PROMPT_ESCRITA = """\
Você escreve conteúdo de Instagram para {marca}, na área de {area}.
{voz}
{regras}
Tema: "{tema}"

PESQUISA (fonte principal; não invente nada além dela):
{pesquisa}

O QUE FAZ O POST NÃO SER GENÉRICO (obrigatório):
- A arte traz pelo menos um dado concreto da pesquisa (prazo, número, requisito, exceção, súmula) ou um mito
  desmentido; nunca uma frase que serviria para qualquer tema.
- A legenda usa pelo menos dois fatos da pesquisa e abre com uma das situações ou perguntas reais do público.
- Proibido: {proibido} como conteúdo.

FORMATO DA ARTE: estilo "{estilo_nome}". {estilo_descricao}
Campos da arte (respeite o limite de caracteres; *asteriscos* = itálico):
{campos}
Exemplo de preenchimento (mostra só a forma e o tamanho; NUNCA copie palavras dele, nem a legenda da figura): {exemplo}

Devolva JSON com exatamente estas chaves:
{chaves}
"legenda": str (de 600 a 1200 caracteres; abre com um gancho, explica em parágrafos curtos, fecha com convite
  à reflexão, sem oferecer atendimento; até 5 hashtags no fim),
"primeiro_comentario": str (até 300 caracteres; linha 1 "{rotulo_fonte}" + {o_que_citar}, só com certeza;
  linha 2 "💬 " + pergunta de conversa; sem hashtag nem link),
"alt": str (texto alternativo da imagem, até 200 caracteres),
"busca_foto": str (2 a 4 palavras em INGLÊS para o banco de fotos: {foto_dica})
{licoes}"""


_PREVIAS = asyncio.Semaphore(2)


@lru_cache(maxsize=1)
def _fotos_da_previa() -> list[str]:
    """Fotos de exemplo fixas (Pexels, já conferidas), embutidas no HTML. Não usa o banco de fotos: a busca
    genérica pode trazer imagem imprópria. A peça de verdade usa a foto do tema."""
    pasta = AQUI.parent / "assets"
    return [f"data:image/jpeg;base64,{base64.b64encode((pasta / f'previa-foto-{i}.jpg').read_bytes()).decode()}"
            for i in (1, 2, 3)]


def _assinatura(estilo, marca: dict) -> str:
    """Muda quando muda o desenho do modelo (ou as partes comuns), as fotos de exemplo, o exemplo ou a marca."""
    h = hashlib.sha1()
    pasta = AQUI / "modelos"
    fotos = sorted((AQUI.parent / "assets").glob("previa-foto-*.jpg")) if estilo.usa_foto else []
    modelos = [] if estilo.html else [pasta / f"{estilo.id}.html", *sorted(pasta.glob("_*.html"))]
    if estilo.html:
        h.update(estilo.html.encode())
        h.update(json.dumps(estilo.resumo(), ensure_ascii=False, sort_keys=True).encode())
    for arquivo in [*modelos, *fotos]:
        h.update(arquivo.read_bytes())
    h.update(json.dumps([estilo.exemplo, marca], ensure_ascii=False, sort_keys=True).encode())
    return h.hexdigest()[:10]


class Estudio:
    def __init__(self, ia, buscador: Buscador | None, fotos: BancoFotos | None, desenhista: Desenhista,
                 pasta: Path, base_url: str, noticias=None) -> None:
        self._ia = ia
        self._buscador = buscador
        self._noticias = noticias  # GoogleNewsRSS na produção: notícias recentes do tema, sem chave
        self._fotos = fotos
        self._desenhista = desenhista
        self._pasta = Path(pasta)
        self._base_url = base_url.rstrip("/")

    async def pesquisar(self, tema: str, area: str, nicho=None) -> dict:
        return await Pesquisadora(self._ia, self._buscador, self._noticias, nicho).pesquisar(tema, area)

    async def escrever(self, tema: str, area: str, estilo_id: str, pesquisa: dict, voz: dict | None = None,
                       licoes: str = "", marca: str = "", pedido: str = "", atuais: dict | None = None,
                       nicho=None, gancho: str = "") -> dict:
        nicho = nicho or JURIDICO
        estilo = _estilo(estilo_id)
        voz = voz or {}
        voz_txt = ""
        if voz.get("principios") or voz.get("proibicoes"):
            voz_txt = "VOZ:\n" + "\n".join(f"- {p}" for p in voz.get("principios", [])) + "\nPROIBIÇÕES:\n" + \
                      "\n".join(f"- {p}" for p in voz.get("proibicoes", []))
        campos = "\n".join(f'- "{c.nome}" ({c.limite} caracteres{"" if c.obrigatorio else ", opcional"}): {c.dica}'
                           for c in estilo.campos)
        chaves = "\n".join(f'"{c.nome}": str,' for c in estilo.campos)
        chaves_pesquisa = ("resumo", "fatos", "base_legal", "jurisprudencia", "novidades", "mitos", "situacoes",
                           "perguntas", "pontos", "cuidados")
        pesquisa_txt = json.dumps({k: pesquisa.get(k) for k in chaves_pesquisa if pesquisa.get(k)},
                                  ensure_ascii=False, indent=1)
        prompt = PROMPT_ESCRITA.format(
            marca=marca or "o perfil", area=area, voz=voz_txt, regras=nicho.regras_escrita, tema=tema,
            proibido=nicho.proibido_generico, rotulo_fonte=nicho.rotulo_fonte,
            o_que_citar="lei e artigo" if nicho.id == "juridico" else "a fonte ou a regra oficial",
            pesquisa=pesquisa_txt, estilo_nome=estilo.nome, estilo_descricao=estilo.descricao, campos=campos,
            exemplo=json.dumps(estilo.exemplo, ensure_ascii=False), chaves=chaves, foto_dica=estilo.foto_dica,
            licoes=("\nLIÇÕES DE EDIÇÕES ANTERIORES (evite repetir):\n" + licoes) if licoes else "",
        )
        if gancho.strip():
            # Gancho que a usuária escolheu na apuração (03/12/2026): a peça abre com ele.
            # 07/12/2026: ela escolhe gancho E estilo juntos; a IA não troca nenhum dos dois.
            prompt += ("\n\nGANCHO ESCOLHIDO PELA USUÁRIA (obrigatório, junto com o estilo que ela também escolheu): "
                       f"use esta frase no primeiro campo do estilo \"{estilo.nome}\", com as mesmas palavras sempre "
                       "que couber no limite de caracteres; só encurte se passar do limite, sem mudar o sentido. "
                       "Não troque o gancho por outro nem mude o formato da peça: os campos são os do estilo acima. "
                       "Desenvolva o resto a partir dele:\n" + gancho.strip())
        if pedido.strip():
            # Correção pedida pela usuária (Pedir ajuste): a IA corrige em cima do texto atual, sem recomeçar.
            prompt += ("\n\nCORREÇÃO PEDIDA PELA USUÁRIA (aplique com prioridade, mude só o que ela pede e mantenha "
                       f"{'as regras da OAB' if nicho.id == 'juridico' else 'as regras'}, a voz e os limites de caracteres):\n" + pedido.strip()
                       + "\nTEXTO ATUAL DA PEÇA (corrija em cima dele):\n"
                       + json.dumps(atuais or {}, ensure_ascii=False, indent=1))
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

    async def desenhar_peca(self, estilo_id: str, textos: dict, marca: dict, foto_url: str | None = None,
                            foco: str = "50% 40%", extras: list[str] | tuple = ()) -> dict:
        """Desenha e devolve o que a peça guarda: `imagem` (a primeira) e, no carrossel, `imagens` (todas).
        Cada desenho é um arquivo novo (material pronto nunca some)."""
        estilo = _estilo(estilo_id)
        nome = f"criacao-{estilo.id}-{uuid.uuid4().hex[:12]}.jpg"
        html = montar_html(estilo, textos, marca, foto_url, foco, extras)
        return self._urls(estilo, await self._fotografar(estilo, html, nome))

    async def previa(self, estilo_id: str, marca: dict) -> dict:
        """O modelo preenchido com o texto de exemplo, para escolher o estilo antes de gerar (pedido de 01/12/2026).
        Desenha uma vez e guarda: o nome do arquivo muda sozinho quando o desenho do modelo, o exemplo ou a marca mudam."""
        estilo = _estilo(estilo_id)
        nome = f"previa-{estilo.id}-{_assinatura(estilo, marca)}.jpg"
        prontas = caminhos_das_paginas(self._pasta / nome, estilo.paginas)
        if all(c.exists() for c in prontas):
            return self._urls(estilo, prontas)
        async with _PREVIAS:  # o painel pede várias de uma vez; o navegador é pesado
            if not all(c.exists() for c in prontas):
                fotos = _fotos_da_previa() if estilo.usa_foto else []
                html = montar_html(estilo, estilo.exemplo, marca, fotos[0] if fotos else None, extras=fotos[1:])
                prontas = await self._fotografar(estilo, html, nome)
        return self._urls(estilo, prontas)

    async def _fotografar(self, estilo, html: str, nome: str) -> list[Path]:
        self._pasta.mkdir(parents=True, exist_ok=True)
        if estilo.formato == "feed" and estilo.paginas == 1 and estilo.acabamento:
            await self._desenhista.desenhar(html, self._pasta / nome)
            return [self._pasta / nome]
        largura, altura = estilo.tamanho
        return await self._desenhista.desenhar(html, self._pasta / nome, largura, altura, estilo.paginas,
                                               estilo.acabamento)

    def _urls(self, estilo, caminhos) -> dict:
        urls = [f"{self._base_url}/{Path(c).name}" for c in caminhos]
        saida = {"imagem": urls[0]}
        if estilo.paginas > 1:
            saida["imagens"] = urls
        return saida

    async def desenhar(self, estilo_id: str, textos: dict, marca: dict, foto_url: str | None = None,
                       foco: str = "50% 40%") -> str:
        """Atalho para peça de uma imagem: devolve a URL pública."""
        return (await self.desenhar_peca(estilo_id, textos, marca, foto_url, foco))["imagem"]


def _estilo(estilo) -> "cat.Estilo":
    """Aceita o estilo pronto (modelo da conta) ou o id de um estilo do código."""
    return estilo if isinstance(estilo, Estilo) else cat.obter(estilo)


def conferir(estilo_id, textos: dict, nicho=None) -> list[dict]:
    """Avisos da peça: limites de texto do estilo e as regras do nicho do cliente (OAB na advocacia) em tudo que
    vai ao ar."""
    avisos = [{"nivel": "atencao", "motivo": m} for m in cat.conferir_textos(_estilo(estilo_id), textos)]
    tudo = "\n".join(str(v) for k, v in textos.items() if k not in ("busca_foto", "alt"))
    for p in (nicho or JURIDICO).verificar(tudo):
        avisos.append({"nivel": p["nivel"], "motivo": f'{p["motivo"]} Trecho: "{p["trecho"]}".'})
    hashtags = [p for p in (textos.get("legenda") or "").split() if p.startswith("#")]
    if len(hashtags) > 5:
        avisos.append({"nivel": "bloqueia", "motivo": f"A legenda tem {len(hashtags)} hashtags; o máximo é 5."})
    return avisos
