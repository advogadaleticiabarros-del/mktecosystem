"""Modelos de arte de cada conta: o cliente traz os próprios modelos (desenho + campos), sem nada no código.

Interface:
    estilos = await estilos_do_cliente(db, tenant_id, nicho)    # {id: Estilo}: os do ramo no código + os da conta
    estilo = await salvar_modelo(db, tenant_id, estilo_id, definicao, html)   # cria ou troca (ErroModelo se inválido)
    await apagar_modelo(db, tenant_id, estilo_id)               # False se não existia

`definicao` (JSON): nome, descricao, familia, tema ("claro"/"escuro"), formato ("feed45" 1080×1350, "feed"
1080×1440 ou "vertical" 1080×1920), paginas (carrossel: 2 a 10), tipo_peca (estatico, frase, pergunta, carrossel,
stories, capa_reels), usa_foto, foto_dica, campos [{nome, rotulo, limite, dica, obrigatorio}], exemplo {campo: texto}.

`html`: modelo Jinja (rodado em caixa de areia). Recebe W, H, N (páginas), t (textos; use `t.campo|enfase` para o
*itálico*), marca (nome, registro, area, logo, retrato), foto, extras (fotos do miolo), foco. Fontes: o próprio
modelo carrega (ex.: Google Fonts). Modelo da conta nunca leva o acabamento dourado da advocacia.
"""
import re
import uuid
from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.criacao import estilos as cat
from app.criacao.tipos import Campo, Estilo
from app.models.estilo_conta import EstiloConta

FORMATOS = ("feed45", "feed", "vertical")
TIPOS = ("estatico", "frase", "pergunta", "carrossel", "stories", "capa_reels")
_ID = re.compile(r"^[a-z0-9][a-z0-9_-]{1,59}$")
LIMITE_HTML = 400_000


class ErroModelo(ValueError):
    """Modelo que não dá para usar; a mensagem vai para quem enviou."""


def estilo_de(estilo_id: str, definicao: dict, html: str) -> Estilo:
    d = definicao or {}
    if not _ID.match(estilo_id or ""):
        raise ErroModelo("Id do modelo: letras minúsculas, números, - ou _ (2 a 60).")
    if estilo_id in cat.ESTILOS:
        raise ErroModelo("Este id é de um modelo do Orbit; escolha outro.")
    if not (html or "").strip() or len(html) > LIMITE_HTML:
        raise ErroModelo("O desenho (html) está vazio ou grande demais.")
    formato = d.get("formato") or "feed45"
    if formato not in FORMATOS:
        raise ErroModelo(f"Formato: use {', '.join(FORMATOS)}.")
    tipo = d.get("tipo_peca") or "estatico"
    if tipo not in TIPOS:
        raise ErroModelo(f"Tipo da peça: use {', '.join(TIPOS)}.")
    paginas = int(d.get("paginas") or 1)
    if not 1 <= paginas <= 10 or (tipo == "carrossel") != (paginas > 1):
        raise ErroModelo("Páginas: 1 para peça única; 2 a 10 para carrossel (tipo_peca carrossel).")
    try:
        campos = tuple(Campo(str(c["nome"]), str(c.get("rotulo") or c["nome"]), int(c.get("limite") or 80),
                             str(c.get("dica") or ""), bool(c.get("obrigatorio", True))) for c in d.get("campos") or [])
    except (KeyError, TypeError, ValueError):
        raise ErroModelo("Campos: lista de {nome, rotulo, limite, dica, obrigatorio}.") from None
    if not campos:
        raise ErroModelo("O modelo precisa de pelo menos um campo de texto.")
    return Estilo(
        id=estilo_id, nome=str(d.get("nome") or estilo_id), descricao=str(d.get("descricao") or ""),
        tema="escuro" if d.get("tema") == "escuro" else "claro", usa_foto=bool(d.get("usa_foto")),
        foto_dica=str(d.get("foto_dica") or ""), campos=campos, exemplo=dict(d.get("exemplo") or {}),
        familia=str(d.get("familia") or "Modelos da conta"), formato=formato, paginas=paginas, tipo_peca=tipo,
        acabamento=False, html=html,
    )


async def _linha(db: AsyncSession, tenant_id: uuid.UUID, estilo_id: str) -> EstiloConta | None:
    return (await db.execute(select(EstiloConta).where(
        EstiloConta.tenant_id == tenant_id, EstiloConta.estilo_id == estilo_id))).scalar_one_or_none()


async def estilos_do_cliente(db: AsyncSession, tenant_id: uuid.UUID, nicho: str) -> dict[str, Estilo]:
    proprios = (await db.execute(select(EstiloConta).where(EstiloConta.tenant_id == tenant_id)
                                 .order_by(EstiloConta.estilo_id))).scalars().all()
    saida = dict(cat.estilos_do_nicho(nicho))
    for linha in proprios:
        try:
            saida[linha.estilo_id] = estilo_de(linha.estilo_id, linha.definicao, linha.html)
        except ErroModelo:
            continue
    return saida


async def salvar_modelo(db: AsyncSession, tenant_id: uuid.UUID, estilo_id: str, definicao: dict, html: str) -> Estilo:
    estilo = estilo_de(estilo_id, definicao, html)  # valida antes de gravar
    linha = await _linha(db, tenant_id, estilo_id)
    if linha is None:
        linha = EstiloConta(tenant_id=tenant_id, estilo_id=estilo_id)
        db.add(linha)
    linha.definicao, linha.html, linha.atualizado_em = dict(definicao), html, datetime.now(timezone.utc)
    await db.commit()
    return estilo


async def apagar_modelo(db: AsyncSession, tenant_id: uuid.UUID, estilo_id: str) -> bool:
    linha = await _linha(db, tenant_id, estilo_id)
    if linha is None:
        return False
    await db.delete(linha)
    await db.commit()
    return True

