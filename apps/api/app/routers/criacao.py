"""Módulo Criação: gerar conteúdo de ponta a ponta pelo painel (pedido de 30/11/2026).

Assunto → pesquisa com fontes → textos no estilo escolhido → foto → arte → peça "estatico" em rascunho.
A aprovação usa o caminho que já existe (PATCH /content/{id} com status "aprovado"), que agenda e publica.
Módulo novo e separado: não altera nenhuma rota ou serviço anterior.
"""
import re
from datetime import UTC, datetime
import uuid
from typing import Annotated, Literal

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.core.deps import get_current_user
from app.criacao import estilos as cat
from app.criacao import prova_social
from app.criacao.arte import DesenhistaPlaywright
from app.criacao.estudio import Estudio, conferir
from app.db import get_db
from app.models.content_piece import ContentPiece
from app.models.pauta import Pauta
from app.models.scheduled_post import ScheduledPost
from app.models.tenant import Tenant, TenantConfig
from app.models.user import User
from app.nicho import nicho_do_cliente
from app.criacao.estilos_conta import ErroModelo, apagar_modelo, estilos_do_cliente, salvar_modelo
from app.routers.media import MEDIA_DIR
from app.services import instagram_publisher
from app.services.agenda import agendar_conteudo_aprovado
from app.services.agendamento_horario import FUSO_PADRAO
from app.services.midia_instagram import publicavel

router = APIRouter(prefix="/criacao", tags=["criacao"])

Banco = Annotated[AsyncSession, Depends(get_db)]
Usuario = Annotated[User, Depends(get_current_user)]


async def get_estudio(db: Banco, user: Usuario) -> Estudio:
    from app.integrations.ai.fabrica import criar_ia
    from app.integrations.ai.gemini import GeminiClient
    from app.integrations.imagens.banco import criar_banco_de_fotos
    from app.integrations.search.busca_web import criar_busca_web
    from app.services.chaves_api import obter_chave

    chave_openai = await obter_chave(db, user.tenant_id, "openai")
    ia = criar_ia(chave_openai) or GeminiClient(api_key=settings.GEMINI_API_KEY)
    buscador = criar_busca_web(chave_openai)  # Tavily com a pesquisa web da OpenAI de reserva (04/12/2026)
    fotos = criar_banco_de_fotos(pexels=await obter_chave(db, user.tenant_id, "pexels") or settings.PEXELS_API_KEY,
                                 pixabay=await obter_chave(db, user.tenant_id, "pixabay"))
    from app.integrations.noticias.google_news import GoogleNewsRSS

    return Estudio(ia, buscador, fotos, DesenhistaPlaywright(), MEDIA_DIR, f"{settings.PUBLIC_API_URL}/media",
                   noticias=GoogleNewsRSS(limite=8))


EstudioDep = Annotated[Estudio, Depends(get_estudio)]


class PesquisarIn(BaseModel):
    tema: str = Field(min_length=3, max_length=300)
    area: str = Field(default="", max_length=100)


class RascunhoIn(PesquisarIn):
    estilo: str
    pesquisa: dict | None = None
    pauta_id: uuid.UUID | None = None  # assunto escolhido (Planejamento ou pesquisado): a peça fica ligada a ele
    gancho: str = Field(default="", max_length=300)  # gancho escolhido na apuração: a peça abre com ele


class ReescreverIn(BaseModel):
    pedido: str | None = Field(default=None, max_length=2000)


class RedesenharIn(BaseModel):
    estilo: str | None = None
    textos: dict | None = None
    foto_url: str | None = None
    foco: str | None = Field(default=None, pattern=r"^\d{1,3}% \d{1,3}%$")


async def _config(db: AsyncSession, tenant_id: uuid.UUID) -> tuple[Tenant | None, TenantConfig | None]:
    tenant = (await db.execute(select(Tenant).where(Tenant.id == tenant_id))).scalar_one_or_none()
    cfg = (await db.execute(select(TenantConfig).where(TenantConfig.tenant_id == tenant_id))).scalar_one_or_none()
    return tenant, cfg


def nicho_de(tenant: Tenant | None, cfg: TenantConfig | None):
    """Regras, pesquisa e conferência do ramo do cliente (app/nicho.py)."""
    return nicho_do_cliente(tenant.nicho if tenant else None, cfg.regras_compliance if cfg else None,
                            cfg.voz if cfg else None, tenant.nome if tenant else "")


def area_padrao(tenant: Tenant | None) -> str:
    n = nicho_do_cliente(tenant.nicho if tenant else None)
    return "Direito" if n.id == "juridico" else n.redacao.areas_padrao[0]


def marca_do_cliente(tenant: Tenant | None, cfg: TenantConfig | None, area: str = "") -> dict:
    """Nome, registro e área que aparecem na arte. `identidade_visual.marca` vale mais que o resto."""
    propria = ((cfg.identidade_visual if cfg else None) or {}).get("marca") or {}
    nome = propria.get("nome") or re.sub(r"^(Advogad[oa]|Dra?\.)\s+", "", tenant.nome if tenant else "")
    registro = propria.get("registro") or ((cfg.voz if cfg else None) or {}).get("oab", "")
    return {"nome": nome, "registro": registro, "area": area or propria.get("area", ""),
            "retrato": propria.get("retrato", ""),  # fecho do carrossel: retrato real da profissional
            "logo": propria.get("logo", "")}  # arquivo em app/assets ou endereço; sem ele, iniciais no círculo


async def _peca(db: AsyncSession, piece_id: uuid.UUID, tenant_id: uuid.UUID) -> ContentPiece:
    peca = (await db.execute(select(ContentPiece).where(
        ContentPiece.id == piece_id, ContentPiece.tenant_id == tenant_id))).scalar_one_or_none()
    if peca is None or (peca.corpo or {}).get("origem") != "criacao":
        raise HTTPException(status_code=404, detail="Peça da Criação não encontrada")
    return peca


def _extras(corpo: dict) -> list[str]:
    """Fotos do miolo do carrossel: as duas primeiras opções que não são a foto da capa."""
    capa = (corpo.get("foto") or {}).get("url")
    return [f["url"] for f in corpo.get("fotos_opcoes") or [] if f.get("url") and f.get("url") != capa][:2]


def _saida(peca: ContentPiece, fotos: list[dict] | None = None) -> dict:
    saida = {"id": str(peca.id), "status": peca.status, "tipo": peca.tipo, "corpo": peca.corpo,
             "fotos": fotos if fotos is not None else (peca.corpo or {}).get("fotos_opcoes", [])}
    estilo_id = (peca.corpo or {}).get("estilo")
    if prova_social.e_prova_social(estilo_id):  # fora da lista de estilos: a tela recebe o modelo junto
        saida["estilo"] = prova_social.resumo(estilo_id)
    return saida


async def estilos_de(db: AsyncSession, tenant: Tenant | None, cfg: TenantConfig | None) -> dict:
    """Os do ramo do cliente no código + os modelos da própria conta (app/criacao/estilos_conta.py)."""
    if tenant is None:
        return {}
    return await estilos_do_cliente(db, tenant.id, nicho_de(tenant, cfg).id)


async def _estilo_do_cliente(db: AsyncSession, tenant_id: uuid.UUID, estilo_id: str):
    """O estilo, se for do cliente; senão 422 (cliente novo não usa os estilos da Dra. Letícia).
    Prova social: o modelo é de todas as contas, pintado com a identidade visual de cada uma."""
    tenant, cfg = await _config(db, tenant_id)
    if prova_social.e_prova_social(estilo_id):
        return prova_social.estilo(estilo_id, cfg.identidade_visual if cfg else {})
    estilo = (await estilos_de(db, tenant, cfg)).get(estilo_id)
    if estilo is None:
        raise HTTPException(status_code=422, detail="Este estilo não está disponível para este cliente.")
    return estilo


@router.get("/estilos")
async def listar_estilos(db: Banco, user: Usuario) -> list[dict]:
    return [e.resumo() for e in (await estilos_de(db, *await _config(db, user.tenant_id))).values()]


@router.get("/estilos/{estilo_id}/previa")
async def previa_do_estilo(estilo_id: str, db: Banco, user: Usuario, estudio: EstudioDep) -> dict:
    """O modelo com o texto e a foto de exemplo, para ver antes de gerar a peça."""
    tenant, cfg = await _config(db, user.tenant_id)
    estilo = (await estilos_de(db, tenant, cfg)).get(estilo_id)
    if estilo is None:
        raise HTTPException(status_code=404, detail="Estilo não encontrado")
    return await estudio.previa(estilo, marca_do_cliente(tenant, cfg))


class ModeloIn(BaseModel):
    """Modelo de arte da conta (ver app/criacao/estilos_conta.py)."""
    definicao: dict
    html: str


@router.put("/modelos/{estilo_id}")
async def salvar_modelo_da_conta(estilo_id: str, payload: ModeloIn, db: Banco, user: Usuario) -> dict:
    """Cria ou troca um modelo de arte desta conta. Fica só nela; nada vai para o código do Orbit."""
    try:
        estilo = await salvar_modelo(db, user.tenant_id, estilo_id, payload.definicao, payload.html)
    except ErroModelo as e:
        raise HTTPException(status_code=422, detail=str(e)) from None
    return estilo.resumo()


@router.delete("/modelos/{estilo_id}", status_code=204)
async def apagar_modelo_da_conta(estilo_id: str, db: Banco, user: Usuario) -> None:
    if not await apagar_modelo(db, user.tenant_id, estilo_id):
        raise HTTPException(status_code=404, detail="Modelo não encontrado nesta conta")


@router.get("/guia")
async def guia(db: Banco, user: Usuario) -> dict:
    """Tudo que quem escreve de fora (o Claude, pelo MCP) precisa: marca, voz, regras e estilos."""
    tenant, cfg = await _config(db, user.tenant_id)
    voz = (cfg.voz if cfg else None) or {}
    return {"marca": marca_do_cliente(tenant, cfg), "voz": {k: voz.get(k) for k in ("principios", "proibicoes", "oab")},
            "regras": nicho_de(tenant, cfg).regras_escrita, "nicho": nicho_de(tenant, cfg).id, "estilos": [e.resumo() for e in (await estilos_de(db, tenant, cfg)).values()]}


class MontarIn(BaseModel):
    """Peça com o texto já escrito (pelo Claude, via MCP): o Orbit só desenha, confere e guarda."""
    tema: str = Field(min_length=3, max_length=300)
    area: str = Field(default="", max_length=100)
    estilo: str
    textos: dict[str, str]
    legenda: str = Field(min_length=1, max_length=2200)
    primeiro_comentario: str = Field(default="", max_length=600)
    alt: str = Field(default="", max_length=400)
    foto_url: str | None = None
    foto_autor: str = ""
    foto_pagina: str = ""
    foco: str = Field(default="50% 40%", pattern=r"^\d{1,3}% \d{1,3}%$")
    fotos_extras: list[str] = Field(default=[], max_length=4)  # carrossel: fotos das páginas do miolo
    fontes: list[dict] = []
    autor: str = Field(default="mcp", max_length=40)


@router.post("/montar", status_code=201)
async def montar(payload: MontarIn, db: Banco, user: Usuario, estudio: EstudioDep) -> dict:
    estilo = await _estilo_do_cliente(db, user.tenant_id, payload.estilo)
    tenant, cfg = await _config(db, user.tenant_id)
    marca = marca_do_cliente(tenant, cfg, payload.area)
    textos = {c.nome: payload.textos.get(c.nome, "") for c in estilo.campos}
    textos.update({"legenda": payload.legenda, "primeiro_comentario": payload.primeiro_comentario, "alt": payload.alt})
    foto = {"url": payload.foto_url, "autor": payload.foto_autor, "pagina": payload.foto_pagina} if payload.foto_url else None
    extras = [u for u in payload.fotos_extras if u and u != payload.foto_url]
    arte = await estudio.desenhar_peca(estilo, textos, marca, payload.foto_url, payload.foco, extras=extras)
    opcoes = ([foto] if foto else []) + [{"url": u} for u in extras]  # os ajustes redesenham com as mesmas fotos
    pauta = Pauta(tenant_id=user.tenant_id, titulo=payload.tema[:300], angulo="direitos",
                  area=(payload.area or area_padrao(tenant))[:100], origem="criacao", fonte=f"Orbit · Criação ({payload.autor})",
                  relevante_para_conteudo=True, status="em_producao")
    db.add(pauta)
    await db.flush()
    peca = ContentPiece(tenant_id=user.tenant_id, pauta_id=pauta.id, tipo=estilo.tipo_peca, status="rascunho", versao=1,
                        corpo={
                            "origem": "criacao", "autor": payload.autor, "estilo": estilo.id, "textos": textos,
                            "marca": marca, "foto": foto, "foco": payload.foco, "fotos_opcoes": opcoes,
                            **arte, "legenda": payload.legenda,
                            "primeiro_comentario": payload.primeiro_comentario, "alt": payload.alt,
                            "texto_overlay": " ".join(textos.get(c.nome, "") for c in estilo.campos[:2]),
                            "pesquisa": {"tema": payload.tema, "fontes": payload.fontes},
                            "avisos": conferir(estilo, textos, nicho_de(tenant, cfg)),
                        })
    db.add(peca)
    await db.commit()
    await db.refresh(peca)
    return _saida(peca)


ROTULO_ORIGEM = {"criacao": "Pesquisado aqui", "jornalista": "Jornalista", "jornalista_manchete": "Jornalista",
                 "radar_juridico": "Radar Jurídico", "referencia_instagram": "Referência", "manual": "Manual",
                 "search_console": "Google", "prova_social": "Prova social"}


def pesquisa_da_pauta(pauta: Pauta) -> dict:
    """A pesquisa de uma pauta no formato da Criação, venha ela da Criação, do Jornalista ou do Radar."""
    ap = pauta.apuracao or {}
    if "resumo" in ap:  # pesquisa feita na Criação
        return {**ap, "tema": ap.get("tema") or pauta.titulo}
    resumo = " ".join(p for p in (ap.get("gancho"), ap.get("fatos"), ap.get("o_que_muda")) if p)
    fontes = [{"titulo": f.get("titulo") or f.get("nome", ""), "url": f.get("url", ""), "trecho": ""}
              for f in ap.get("fontes") or [] if isinstance(f, dict)]
    verif = (ap.get("verificacao") or {}).get("nivel")
    return {"tema": pauta.titulo, "resumo": resumo or (pauta.conteudo_bruto or "")[:1500], "base_legal": [],
            "pontos": [], "cuidados": [f"Verificação das fontes: {verif}."] if verif else [], "fontes": fontes,
            "aviso": "" if fontes or resumo else "Esta pauta não tem pesquisa guardada; pesquise de novo."}


def _assunto(p: Pauta, pecas: int) -> dict:
    return {"id": str(p.id), "titulo": p.titulo, "area": p.area, "origem": p.origem,
            "rotulo": ROTULO_ORIGEM.get(p.origem, p.origem), "status": p.status, "relevancia": p.relevancia,
            "urgencia": p.urgencia, "data": (p.data_editorial or p.criado_em.date()).isoformat(), "pecas": pecas,
            "resumo": (pesquisa_da_pauta(p)["resumo"] or "")[:220]}


@router.get("/assuntos")
async def assuntos(db: Banco, user: Usuario, grupo: str = "pesquisados", busca: str = "", limite: int = 40) -> list[dict]:
    """Assuntos para começar uma peça: os pesquisados na Criação ou tudo que está no Planejamento
    (Radar, Jornalista, manuais, referências, Search Console), menos o descartado."""
    from sqlalchemy import func

    if grupo not in ("pesquisados", "planejamento"):
        raise HTTPException(status_code=422, detail="grupo deve ser pesquisados ou planejamento")
    q = select(Pauta).where(Pauta.tenant_id == user.tenant_id, Pauta.status != "descartada")
    q = q.where(Pauta.origem == "criacao") if grupo == "pesquisados" else q.where(Pauta.origem.notin_(("criacao", "prova_social")))
    if busca.strip():
        q = q.where(Pauta.titulo.ilike(f"%{busca.strip()}%"))
    q = q.order_by(Pauta.criado_em.desc())
    pautas = (await db.execute(q.limit(max(1, min(limite, 100))))).scalars().all()
    contagem = dict((await db.execute(select(ContentPiece.pauta_id, func.count()).where(
        ContentPiece.pauta_id.in_([p.id for p in pautas])).group_by(ContentPiece.pauta_id))).all()) if pautas else {}
    return [_assunto(p, contagem.get(p.id, 0)) for p in pautas]


@router.get("/assuntos/{pauta_id}")
async def assunto(pauta_id: uuid.UUID, db: Banco, user: Usuario) -> dict:
    pauta = (await db.execute(select(Pauta).where(Pauta.id == pauta_id, Pauta.tenant_id == user.tenant_id))
             ).scalar_one_or_none()
    if pauta is None:
        raise HTTPException(status_code=404, detail="Assunto não encontrado")
    formatos = (pauta.apuracao or {}).get("formatos")
    return {"assunto": _assunto(pauta, 0), "pesquisa": pesquisa_da_pauta(pauta),
            "formatos": formatos if isinstance(formatos, dict) else {}}


@router.post("/pesquisar")
async def pesquisar(payload: PesquisarIn, db: Banco, user: Usuario, estudio: EstudioDep) -> dict:
    """Pesquisa e guarda o assunto (pauta da Criação), para reabrir depois sem pesquisar de novo."""
    tenant, cfg = await _config(db, user.tenant_id)
    area = payload.area or area_padrao(tenant)
    pesquisa = await estudio.pesquisar(payload.tema, area, nicho_de(tenant, cfg))
    pauta = Pauta(tenant_id=user.tenant_id, titulo=payload.tema[:300], angulo="direitos", area=area[:100],
                  origem="criacao", fonte="Orbit · Criação", relevante_para_conteudo=True, status="sugerida",
                  conteudo_bruto=pesquisa.get("resumo") or None, apuracao=pesquisa)
    db.add(pauta)
    await db.commit()
    return {**pesquisa, "pauta_id": str(pauta.id)}


@router.post("/rascunho", status_code=201)
async def criar_rascunho(payload: RascunhoIn, db: Banco, user: Usuario, estudio: EstudioDep) -> dict:
    from app.services.cerebro import memorias_de_edicao

    estilo = await _estilo_do_cliente(db, user.tenant_id, payload.estilo)
    tenant, cfg = await _config(db, user.tenant_id)
    pauta = None
    if payload.pauta_id:
        pauta = (await db.execute(select(Pauta).where(Pauta.id == payload.pauta_id,
                                                      Pauta.tenant_id == user.tenant_id))).scalar_one_or_none()
        if pauta is None:
            raise HTTPException(status_code=404, detail="Assunto não encontrado")
    nicho = nicho_de(tenant, cfg)
    area = payload.area or (pauta.area if pauta else "") or area_padrao(tenant)
    marca = marca_do_cliente(tenant, cfg, payload.area)
    pesquisa = payload.pesquisa or (pesquisa_da_pauta(pauta) if pauta else None) \
        or await estudio.pesquisar(payload.tema, area, nicho)
    textos = await estudio.escrever(payload.tema, area, estilo, pesquisa, cfg.voz if cfg else {},
                                    await memorias_de_edicao(db, user.tenant_id), marca["nome"], nicho=nicho,
                                    gancho=payload.gancho)
    fotos = await estudio.buscar_fotos(textos.get("busca_foto", "")) if estilo.usa_foto else []
    foto = fotos[0] if fotos else None
    arte = await estudio.desenhar_peca(estilo, textos, marca, foto["url"] if foto else None,
                                       extras=[f["url"] for f in fotos[1:3]])

    if pauta is None:
        pauta = Pauta(tenant_id=user.tenant_id, titulo=payload.tema[:300], angulo="direitos", area=area[:100],
                      origem="criacao", fonte="Orbit · Criação", relevante_para_conteudo=True, status="em_producao",
                      conteudo_bruto=pesquisa.get("resumo") or None, apuracao=pesquisa)
        db.add(pauta)
        await db.flush()
    elif pauta.status in ("sugerida", "aprovada", "guardada"):
        pauta.status = "em_producao"  # mesmo caminho do gerar antigo
    peca = ContentPiece(tenant_id=user.tenant_id, pauta_id=pauta.id, tipo=estilo.tipo_peca, status="rascunho", versao=1,
                        corpo={
                            "origem": "criacao", "estilo": estilo.id, "textos": textos, "marca": marca,
                            "foto": foto, "foco": "50% 40%", "fotos_opcoes": fotos, **arte,
                            "legenda": textos.get("legenda", ""), "primeiro_comentario":
                                textos.get("primeiro_comentario", ""), "alt": textos.get("alt", ""),
                            "texto_overlay": " ".join(textos.get(c.nome, "") for c in estilo.campos[:2]),
                            "pesquisa": pesquisa, "avisos": conferir(estilo, textos, nicho),
                        })
    db.add(peca)
    await db.commit()
    await db.refresh(peca)
    return _saida(peca, fotos)


class ProvaSocialIn(BaseModel):
    avaliacao: str = Field(min_length=3, max_length=400)  # `name` da avaliação no Google (accounts/../reviews/..)
    formato: Literal["feed", "stories"] = "feed"


async def _avaliacoes_do_google(db: AsyncSession, tenant_id: uuid.UUID) -> tuple[list[dict], datetime | None]:
    """As avaliações guardadas no último painel do Google desta conta (tela Google e site)."""
    from app.services import central_google

    painel, quando = await central_google.ultimo_painel(db, tenant_id)
    return list(((painel or {}).get("avaliacoes") or {}).get("lista") or []), quando


def _serve_de_prova(a: dict) -> bool:
    return (a.get("nota") or 0) >= 4 and bool((a.get("comentario") or "").strip())


@router.get("/prova-social/avaliacoes")
async def avaliacoes_para_prova_social(db: Banco, user: Usuario) -> dict:
    """Avaliações de 4 e 5 estrelas com texto, prontas para virar peça (pedido de 09/12/2026)."""
    tenant, cfg = await _config(db, user.tenant_id)
    lista, quando = await _avaliacoes_do_google(db, user.tenant_id)
    bloqueada = nicho_de(tenant, cfg).id == "juridico"
    return {
        "avaliacoes": [{"name": a["name"], "autor": prova_social.nome_curto(a.get("autor")), "nota": a.get("nota"),
                        "comentario": a.get("comentario", ""), "criada_em": a.get("criada_em")}
                       for a in lista if a.get("name") and _serve_de_prova(a)],
        "atualizado_em": quando.isoformat() if quando else None,
        "bloqueada": bloqueada, "motivo": prova_social.MOTIVO_OAB if bloqueada else "",
    }


@router.post("/prova-social", status_code=201)
async def produzir_prova_social(payload: ProvaSocialIn, db: Banco, user: Usuario, estudio: EstudioDep) -> dict:
    """Avaliação do Google → peça de feed ou Stories nas cores e fontes da conta. O texto vem do painel guardado
    no servidor (nunca da tela), para ninguém publicar um "depoimento" que não está no Google."""
    tenant, cfg = await _config(db, user.tenant_id)
    lista, _ = await _avaliacoes_do_google(db, user.tenant_id)
    avaliacao = next((a for a in lista if a.get("name") == payload.avaliacao), None)
    if avaliacao is None:
        raise HTTPException(status_code=404, detail="Não achei esta avaliação no Google desta conta. Atualize a "
                                                    "tela Google e site e tente de novo.")
    if not _serve_de_prova(avaliacao):
        raise HTTPException(status_code=422, detail="Prova social só com avaliação de 4 ou 5 estrelas e com texto.")
    estilo = prova_social.estilo(prova_social.IDS[payload.formato], cfg.identidade_visual if cfg else {})
    nicho = nicho_de(tenant, cfg)
    marca = marca_do_cliente(tenant, cfg)
    textos = prova_social.textos(avaliacao, estilo)
    textos.update(await prova_social.legenda(estudio.ia, textos, marca["nome"], nicho, cfg.voz if cfg else {}))
    arte = await estudio.desenhar_peca(estilo, textos, marca)
    pauta = Pauta(tenant_id=user.tenant_id, titulo=f"Prova social: avaliação de {textos['autor']} no Google"[:300],
                  angulo="prova_social", area=area_padrao(tenant)[:100], origem="prova_social",
                  fonte="Google · avaliações", relevante_para_conteudo=True, status="em_producao")
    db.add(pauta)
    await db.flush()
    peca = ContentPiece(tenant_id=user.tenant_id, pauta_id=pauta.id, tipo=estilo.tipo_peca, status="rascunho", versao=1,
                        corpo={
                            "origem": "criacao", "autor": "prova_social", "estilo": estilo.id, "textos": textos,
                            "marca": marca, "foto": None, "foco": "50% 40%", "fotos_opcoes": [], **arte,
                            "legenda": textos["legenda"], "primeiro_comentario": textos["primeiro_comentario"],
                            "alt": textos["alt"], "texto_overlay": textos["depoimento"][:200],
                            "prova_social": {"avaliacao": avaliacao["name"], "nota": avaliacao.get("nota"),
                                             "criada_em": avaliacao.get("criada_em")},
                            "avisos": conferir(estilo, textos, nicho),
                        })
    db.add(peca)
    await db.commit()
    await db.refresh(peca)
    return _saida(peca)


@router.post("/{piece_id}/redesenhar")
async def redesenhar(piece_id: uuid.UUID, payload: RedesenharIn, db: Banco, user: Usuario,
                     estudio: EstudioDep) -> dict:
    """Troca estilo, textos, foto ou enquadramento e desenha de novo (a arte anterior fica no histórico)."""
    peca = await _peca(db, piece_id, user.tenant_id)
    nicho = nicho_de(*await _config(db, user.tenant_id))
    corpo = dict(peca.corpo or {})
    estilo_id = payload.estilo or corpo["estilo"]
    e_prova = prova_social.e_prova_social(corpo.get("estilo"))
    if e_prova != prova_social.e_prova_social(estilo_id) or (e_prova and estilo_id != corpo.get("estilo")):
        raise HTTPException(status_code=422, detail="A prova social fica no modelo dela. Para outro formato, "
                                                    "produza de novo a partir da avaliação.")
    estilo = await _estilo_do_cliente(db, user.tenant_id, estilo_id)
    novos = {k: v for k, v in (payload.textos or {}).items() if not (e_prova and k in prova_social.TRAVADOS)}
    textos = {**corpo.get("textos", {}), **novos}  # o depoimento do Google nunca é editado
    if payload.foto_url is not None:
        opcoes = corpo.get("fotos_opcoes") or []
        corpo["foto"] = next((f for f in opcoes if f.get("url") == payload.foto_url), {"url": payload.foto_url})
    foco = payload.foco or corpo.get("foco", "50% 40%")
    foto = corpo.get("foto") or {}
    corpo.pop("imagens", None)  # trocar de carrossel para post único não deixa páginas velhas
    corpo.update({
        "estilo": estilo_id, "textos": textos, "foco": foco,
        **await estudio.desenhar_peca(estilo, textos, corpo.get("marca") or {}, foto.get("url"), foco,
                                      extras=_extras(corpo)),
        "legenda": textos.get("legenda", corpo.get("legenda", "")),
        "primeiro_comentario": textos.get("primeiro_comentario", corpo.get("primeiro_comentario", "")),
        "avisos": conferir(estilo, textos, nicho),
    })
    peca.corpo = corpo
    peca.tipo = estilo.tipo_peca
    peca.versao = (peca.versao or 1) + 1
    await db.commit()
    await db.refresh(peca)
    return _saida(peca)


@router.get("/{piece_id}")
async def abrir_peca(piece_id: uuid.UUID, db: Banco, user: Usuario) -> dict:
    """Abre na Criação uma peça feita aqui (o "Pedir ajuste" da Programação Editorial traz para cá)."""
    return _saida(await _peca(db, piece_id, user.tenant_id))


@router.post("/{piece_id}/reescrever")
async def reescrever(piece_id: uuid.UUID, db: Banco, user: Usuario, estudio: EstudioDep,
                     payload: ReescreverIn | None = None) -> dict:
    """Pede à IA outro texto para a mesma peça (mesmo estilo, mesma pesquisa e foto) e desenha de novo.
    Com `pedido`, a IA corrige o texto atual conforme o pedido; a peça corrigida volta para aprovar."""
    peca = await _peca(db, piece_id, user.tenant_id)
    corpo = dict(peca.corpo or {})
    pedido = (payload.pedido or "").strip() if payload else ""
    pauta = (await db.execute(select(Pauta).where(Pauta.id == peca.pauta_id))).scalar_one_or_none()
    tenant, cfg = await _config(db, user.tenant_id)
    nicho = nicho_de(tenant, cfg)
    marca = corpo.get("marca") or {}
    estilo = await _estilo_do_cliente(db, user.tenant_id, corpo["estilo"])
    if prova_social.e_prova_social(estilo.id):  # o depoimento fica; a IA refaz só a legenda
        textos = {**(corpo.get("textos") or {}), **await prova_social.legenda(
            estudio.ia, corpo.get("textos") or {}, marca.get("nome", ""), nicho, cfg.voz if cfg else {},
            pedido=pedido, atual={k: corpo.get(k) for k in ("legenda", "primeiro_comentario")})}
    else:
        textos = await estudio.escrever(pauta.titulo if pauta else "", pauta.area if pauta else area_padrao(tenant),
                                        estilo, corpo.get("pesquisa") or {}, cfg.voz if cfg else {},
                                        "", marca.get("nome", ""), pedido=pedido, atuais=corpo.get("textos") or {},
                                        nicho=nicho)
    foto = corpo.get("foto") or {}
    if pedido:
        corpo["ajustes"] = [*(corpo.get("ajustes") or []), {"texto": pedido, "em": datetime.now(UTC).isoformat()}]
        if peca.status == "ajuste":
            peca.status = "rascunho"
    corpo.update({
        "textos": textos, "legenda": textos.get("legenda", ""), "alt": textos.get("alt", ""),
        "primeiro_comentario": textos.get("primeiro_comentario", ""),
        **await estudio.desenhar_peca(estilo, textos, marca, foto.get("url"), corpo.get("foco", "50% 40%"),
                                      extras=_extras(corpo)),
        "avisos": conferir(estilo, textos, nicho),
    })
    peca.corpo = corpo
    peca.versao = (peca.versao or 1) + 1
    await db.commit()
    await db.refresh(peca)
    return _saida(peca)


@router.post("/{piece_id}/mais-fotos")
async def mais_fotos(piece_id: uuid.UUID, db: Banco, user: Usuario, estudio: EstudioDep,
                     consulta: str | None = None) -> dict:
    peca = await _peca(db, piece_id, user.tenant_id)
    corpo = dict(peca.corpo or {})
    vistas = [f.get("url") for f in corpo.get("fotos_opcoes") or []]
    novas = await estudio.buscar_fotos(consulta or corpo.get("textos", {}).get("busca_foto", ""), 8, evitar=vistas)
    corpo["fotos_opcoes"] = [*(corpo.get("fotos_opcoes") or []), *novas]
    peca.corpo = corpo
    await db.commit()
    await db.refresh(peca)
    return _saida(peca)


@router.post("/{piece_id}/postar-agora")
async def postar_agora(piece_id: uuid.UUID, db: Banco, user: Usuario) -> dict:
    """Publica a peça aprovada no Instagram na hora, sem esperar a data da grade (pedido de 07/12/2026).
    O agendamento passa para agora com status "publicando", fora da fila do robô, para não sair em dobro.
    Se o Instagram recusar, volta para a data de antes e a peça continua aprovada."""
    peca = await _peca(db, piece_id, user.tenant_id)
    if peca.status == "publicado":
        raise HTTPException(status_code=422, detail="Esta peça já foi publicada.")
    if peca.status != "aprovado":
        raise HTTPException(status_code=422, detail="Aprove a peça antes de postar.")
    if any(a.get("nivel") == "bloqueia" for a in (peca.corpo or {}).get("avisos") or []):
        raise HTTPException(status_code=422, detail="Corrija o que bloqueia antes de postar.")
    if not publicavel(peca.tipo):
        raise HTTPException(status_code=422, detail="Este formato não sai sozinho no feed. Baixe e publique à mão.")
    sp = (await db.execute(select(ScheduledPost).where(ScheduledPost.content_piece_id == peca.id))).scalar_one_or_none()
    if sp is None:
        sp = await agendar_conteudo_aprovado(db, peca)
        if sp is None:
            raise HTTPException(status_code=422, detail="Não achei o lugar desta peça na agenda.")
    if sp.status in ("publicado", "publicando"):
        raise HTTPException(status_code=409, detail="Esta peça já está sendo publicada.")
    antes = (sp.data_agendada, sp.horario, sp.status)
    agora = datetime.now(UTC).astimezone(FUSO_PADRAO)
    sp.data_agendada, sp.horario, sp.status = agora.date(), agora.strftime("%H:%M"), "publicando"
    await db.commit()
    try:
        post_id = await instagram_publisher.publicar_agora(db, sp, peca)
    except instagram_publisher.NaoPublicou as erro:
        await db.rollback()
        sp.data_agendada, sp.horario, sp.status = antes
        await db.commit()
        raise HTTPException(status_code=502, detail=f"{erro} A peça continua aprovada, em "
                                                    f"{antes[0].strftime('%d/%m')} às {antes[1]}.") from None
    return {"post_id": post_id, "data": sp.data_agendada.isoformat(), "hora": sp.horario}


@router.get("")
async def listar(db: Banco, user: Usuario) -> list[dict]:
    pecas = (await db.execute(select(ContentPiece).where(ContentPiece.tenant_id == user.tenant_id)
                              .order_by(ContentPiece.criado_em.desc()).limit(200))).scalars().all()
    return [_saida(p) for p in pecas if (p.corpo or {}).get("origem") == "criacao"][:30]
