"""Números do painel da administradora: volume de trabalho e horas de cada cliente num mês.

Interface:
    await resumo_do_mes(db, mes)        → {"mes", "clientes": [...], "totais": {...}}
    await historico(db, ate, meses=6)   → [{"mes", "clientes": {slug: {"pecas", "publicacoes", "horas"}}}, ...]

`mes` é o primeiro dia do mês (date). O mês é contado no horário de Brasília. O que conta:
- volume: pautas e peças criadas, publicações feitas (Instagram e demais canais da agenda, Google, LinkedIn) e
  e-mails enviados;
- horas: tempo com o Orbit em uso (janelas de 5 min, `app/services/uso.py`), separado em painel e Claude, mais as
  horas lançadas à mão (trabalho fora do Orbit).
"""
from datetime import date, datetime, time, timedelta, timezone

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.content_piece import ContentPiece
from app.models.email_send import EmailSend
from app.models.pauta import Pauta
from app.models.presenca_google import GooglePost, LinkedInPost
from app.models.scheduled_post import ScheduledPost
from app.models.tenant import Tenant
from app.models.user import User
from app.models.uso import Atividade, HorasLancadas
from app.services.uso import JANELA_MIN

BRASILIA = timezone(timedelta(hours=-3))


def primeiro_dia(d: date) -> date:
    return d.replace(day=1)


def mes_seguinte(d: date) -> date:
    return (d.replace(day=28) + timedelta(days=4)).replace(day=1)


def _limites(mes: date) -> tuple[datetime, datetime]:
    return (datetime.combine(mes, time(), BRASILIA).astimezone(timezone.utc),
            datetime.combine(mes_seguinte(mes), time(), BRASILIA).astimezone(timezone.utc))


def _horas(janelas: int) -> float:
    return round(janelas * JANELA_MIN / 60, 1)


def _utc(d: datetime | None) -> str | None:
    if d is None:
        return None
    return (d if d.tzinfo else d.replace(tzinfo=timezone.utc)).isoformat()


async def _por_cliente(db: AsyncSession, consulta) -> dict:
    return {linha[0]: linha[1:] if len(linha) > 2 else linha[1] for linha in (await db.execute(consulta)).all()}


async def resumo_do_mes(db: AsyncSession, mes: date) -> dict:
    mes = primeiro_dia(mes)
    ini, fim = _limites(mes)

    pautas = await _por_cliente(db, select(Pauta.tenant_id, func.count()).where(
        Pauta.criado_em >= ini, Pauta.criado_em < fim).group_by(Pauta.tenant_id))
    pecas_tipo = (await db.execute(select(ContentPiece.tenant_id, ContentPiece.tipo, func.count()).where(
        ContentPiece.criado_em >= ini, ContentPiece.criado_em < fim).group_by(ContentPiece.tenant_id,
                                                                            ContentPiece.tipo))).all()
    agenda = (await db.execute(select(ScheduledPost.tenant_id, ScheduledPost.canal, func.count()).where(
        ScheduledPost.status == "publicado", ScheduledPost.data_agendada >= mes,
        ScheduledPost.data_agendada < mes_seguinte(mes)).group_by(ScheduledPost.tenant_id, ScheduledPost.canal))).all()
    google = await _por_cliente(db, select(GooglePost.tenant_id, func.count()).where(
        GooglePost.status == "publicado", GooglePost.publicar_em >= ini, GooglePost.publicar_em < fim
    ).group_by(GooglePost.tenant_id))
    linkedin = await _por_cliente(db, select(LinkedInPost.tenant_id, func.count()).where(
        LinkedInPost.status == "publicado", LinkedInPost.publicar_em >= ini, LinkedInPost.publicar_em < fim
    ).group_by(LinkedInPost.tenant_id))
    emails = await _por_cliente(db, select(EmailSend.tenant_id, func.count()).where(
        EmailSend.criado_em >= ini, EmailSend.criado_em < fim).group_by(EmailSend.tenant_id))
    uso = (await db.execute(select(Atividade.tenant_id, Atividade.canal, func.count()).where(
        Atividade.janela >= ini, Atividade.janela < fim).group_by(Atividade.tenant_id, Atividade.canal))).all()
    uso_pessoa = (await db.execute(select(Atividade.tenant_id, Atividade.user_id, func.count()).where(
        Atividade.janela >= ini, Atividade.janela < fim).group_by(Atividade.tenant_id, Atividade.user_id))).all()
    ultimo_cliente = await _por_cliente(db, select(Atividade.tenant_id, func.max(Atividade.janela))
                                        .group_by(Atividade.tenant_id))
    ultimo_pessoa = await _por_cliente(db, select(Atividade.user_id, func.max(Atividade.janela))
                                       .group_by(Atividade.user_id))
    lancadas = (await db.execute(select(HorasLancadas).where(
        HorasLancadas.data >= mes, HorasLancadas.data < mes_seguinte(mes)).order_by(HorasLancadas.data))).scalars().all()

    pessoas = {u.id: u for u in (await db.execute(select(User).order_by(User.nome))).scalars().all()}
    clientes = []
    for t in (await db.execute(select(Tenant).order_by(Tenant.nome))).scalars().all():
        por_tipo = {tipo: n for tid, tipo, n in pecas_tipo if tid == t.id}
        por_canal = {canal: n for tid, canal, n in agenda if tid == t.id}
        if google.get(t.id):
            por_canal["google"] = google[t.id]
        if linkedin.get(t.id):
            por_canal["linkedin"] = por_canal.get("linkedin", 0) + linkedin[t.id]
        janelas = {canal: n for tid, canal, n in uso if tid == t.id}
        minha_lista = [h for h in lancadas if h.tenant_id == t.id]
        horas_lancadas = round(sum(h.minutos for h in minha_lista) / 60, 1)
        horas_painel, horas_claude = _horas(janelas.get("painel", 0)), _horas(janelas.get("claude", 0))
        tempo_pessoa = {uid: n for tid, uid, n in uso_pessoa if tid == t.id}
        usuarios = [
            {"id": str(u.id), "nome": u.nome, "email": u.email, "role": u.role,
             "ultimo_acesso": _utc(ultimo_pessoa.get(u.id)), "horas_no_mes": _horas(tempo_pessoa.get(u.id, 0))}
            for u in pessoas.values() if u.tenant_id == t.id
        ]
        # quem trabalhou neste cliente sem ser dele (a administradora, pelo seletor)
        visitantes = [
            {"nome": pessoas[uid].nome, "horas_no_mes": _horas(n)}
            for uid, n in tempo_pessoa.items() if uid in pessoas and pessoas[uid].tenant_id != t.id
        ]
        clientes.append({
            "id": str(t.id), "nome": t.nome, "slug": t.slug, "nicho": t.nicho, "ativo": t.ativo,
            "ultimo_acesso": _utc(ultimo_cliente.get(t.id)),
            "usuarios": usuarios, "visitantes": visitantes,
            "volume": {
                "pautas": pautas.get(t.id, 0),
                "pecas": sum(por_tipo.values()), "pecas_por_tipo": por_tipo,
                "publicacoes": sum(por_canal.values()), "publicacoes_por_canal": por_canal,
                "emails": emails.get(t.id, 0),
            },
            "horas": {"painel": horas_painel, "claude": horas_claude, "lancadas": horas_lancadas,
                      "total": round(horas_painel + horas_claude + horas_lancadas, 1)},
            "lancamentos": [
                {"id": str(h.id), "data": h.data.isoformat(), "minutos": h.minutos, "descricao": h.descricao,
                 "quem": h.quem} for h in minha_lista
            ],
        })

    def soma(f):
        return round(sum(f(c) for c in clientes), 1)

    totais = {
        "clientes": len(clientes), "ativos": sum(c["ativo"] for c in clientes),
        "usuarios": len(pessoas),
        "pecas": soma(lambda c: c["volume"]["pecas"]), "publicacoes": soma(lambda c: c["volume"]["publicacoes"]),
        "pautas": soma(lambda c: c["volume"]["pautas"]), "emails": soma(lambda c: c["volume"]["emails"]),
        "horas": soma(lambda c: c["horas"]["total"]),
    }
    return {"mes": mes.isoformat()[:7], "clientes": clientes, "totais": totais}


async def historico(db: AsyncSession, ate: date, meses: int = 6) -> list[dict]:
    """Os últimos `meses` meses até `ate` (inclusive), do mais antigo para o mais novo."""
    lista, mes = [], primeiro_dia(ate)
    for _ in range(max(1, min(meses, 24))):
        lista.append(mes)
        mes = primeiro_dia(mes - timedelta(days=1))
    saida = []
    for m in reversed(lista):
        r = await resumo_do_mes(db, m)
        saida.append({"mes": r["mes"], "clientes": {
            c["slug"]: {"nome": c["nome"], "pecas": c["volume"]["pecas"],
                        "publicacoes": c["volume"]["publicacoes"], "horas": c["horas"]["total"]}
            for c in r["clientes"]}})
    return saida
