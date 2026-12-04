import httpx
import pytest

from app.integrations.search.tavily_client import TavilyClient
from app.services.verificacao_atualidade import verificar_atualidade


class FakeAI:
    def __init__(self, resposta: dict) -> None:
        self._resposta = resposta

    async def generate_json(self, prompt: str) -> dict:
        return self._resposta

    async def generate_text(self, prompt: str) -> str:
        return ""


def _tavily_com_resultados(resultados: list[dict]) -> TavilyClient:
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json={"results": resultados})

    return TavilyClient(api_key="chave", transport=httpx.MockTransport(handler))


@pytest.mark.anyio
async def test_marca_alerta_quando_ia_diz_desatualizado():
    tavily = _tavily_com_resultados([{"title": "STF encerra tema", "content": "..."}])
    ai = FakeAI({"desatualizado": True, "alerta": "Tema encerrado pelo STF."})

    alerta, verificado_em = await verificar_atualidade("Tema X", "Previdenciário", ai, tavily)

    assert alerta == "Tema encerrado pelo STF."
    assert verificado_em is not None


@pytest.mark.anyio
async def test_sem_alerta_quando_ia_diz_atualizado():
    tavily = _tavily_com_resultados([{"title": "Notícia qualquer", "content": "..."}])
    ai = FakeAI({"desatualizado": False, "alerta": None})

    alerta, _ = await verificar_atualidade("Tema X", "Previdenciário", ai, tavily)

    assert alerta is None


@pytest.mark.anyio
async def test_sem_resultados_de_busca_nao_gera_alerta():
    tavily = _tavily_com_resultados([])
    ai = FakeAI({"desatualizado": True, "alerta": "não deveria chamar a IA"})

    alerta, _ = await verificar_atualidade("Tema X", "Previdenciário", ai, tavily)

    assert alerta is None


@pytest.mark.anyio
async def test_falha_na_busca_nao_levanta_excecao():
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(500)

    tavily = TavilyClient(api_key="chave", transport=httpx.MockTransport(handler))
    ai = FakeAI({"desatualizado": True, "alerta": "x"})

    alerta, verificado_em = await verificar_atualidade("Tema X", "Previdenciário", ai, tavily)

    assert alerta is None
    assert verificado_em is not None


# Economia de buscas (04/12/2026): a verificação diária conferia 542 pautas + 452 peças por dia (~1.000 buscas, o
# plano do mês inteiro). Agora só o que vai ao ar logo e as pautas aprovadas, cada pauta no máximo 1 vez por semana.
@pytest.mark.anyio
async def test_verifica_so_o_que_vai_ao_ar_logo_e_pautas_aprovadas(db_session):
    from datetime import date, datetime, timedelta, timezone

    from app.models.content_piece import ContentPiece
    from app.models.pauta import Pauta
    from app.models.scheduled_post import ScheduledPost
    from app.models.tenant import Tenant
    from app.services.verificacao_atualidade import pautas_para_verificar

    hoje = date(2026, 12, 4)
    agora = datetime(2026, 12, 4, 8, tzinfo=timezone.utc)
    t = Tenant(nome="X", slug="x", nicho="juridico")
    db_session.add(t)
    await db_session.flush()

    def pauta(titulo, status="sugerida", verificado=None):
        p = Pauta(tenant_id=t.id, titulo=titulo, angulo="direitos", area="Trabalhista", origem="x", fonte="x",
                  status=status, verificado_em=verificado)
        db_session.add(p)
        return p

    def agendar(p, dias, status="planejado"):
        peca = ContentPiece(tenant_id=t.id, pauta_id=p.id, tipo="estatico", corpo={}, status="aprovado")
        db_session.add(peca)
        return peca, dias, status

    amanha, longe, ontem_pub = pauta("vai ao ar amanhã"), pauta("vai ao ar daqui a 20 dias"), pauta("já saiu")
    aprovada, sugerida = pauta("aprovada", "aprovada"), pauta("só sugerida")
    recente = pauta("aprovada e conferida ontem", "aprovada", agora - timedelta(days=1))
    antiga = pauta("aprovada e conferida há 10 dias", "aprovada", agora - timedelta(days=10))
    await db_session.flush()
    for p, dias, status in (agendar(amanha, 1), agendar(longe, 20), agendar(ontem_pub, 0, "publicado"),
                            agendar(amanha, 2)):
        await db_session.flush()
    pecas = (await db_session.execute(__import__("sqlalchemy").select(ContentPiece))).scalars().all()
    for peca, (dias, status) in zip(pecas, ((1, "planejado"), (20, "planejado"), (0, "publicado"), (2, "agendado"))):
        db_session.add(ScheduledPost(tenant_id=t.id, content_piece_id=peca.id, titulo="x", canal="instagram",
                                     formato="feed", data_agendada=hoje + timedelta(days=dias), status=status))
    await db_session.commit()

    titulos = [p.titulo for p in await pautas_para_verificar(db_session, hoje, agora)]
    assert sorted(titulos) == sorted(["vai ao ar amanhã", "aprovada", "aprovada e conferida há 10 dias"])
    assert len(await pautas_para_verificar(db_session, hoje, agora, limite=1)) == 1
