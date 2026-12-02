"""Cada cliente escreve, pesquisa e é conferido pelas regras do seu ramo (app/nicho.py).
A Dra. Letícia (jurídico) continua exatamente como antes."""
import pytest

from app.criacao.estudio import REGRAS_GERAIS, Estudio, conferir
from app.models.tenant import Tenant, TenantConfig
from app.nicho import ESTETICA, JURIDICO, SOFTWARE, nicho_do_cliente
from app.services.conformidade_oab import verificar_texto_oab
from app.services.jornalista import _consultas, apurar
from tests.test_criacao import PESQUISA_IA, TEXTOS_IA, BuscadorFalso, DesenhistaFalso, IAFalsa
from tests.test_jornalista import GESTANTE_TST, BuscadorFalso as NoticiasFalsas, RedatorFalso


def _motivos(avisos):
    return " | ".join(a["motivo"] for a in avisos)


def test_ramo_desconhecido_ou_vazio_continua_juridico():
    assert nicho_do_cliente(None).id == "juridico"
    assert nicho_do_cliente("qualquer").id == "juridico"
    assert nicho_do_cliente("Estetica").id == "estetica"


def test_juridico_mantem_as_regras_e_a_conferencia_de_antes():
    assert "Provimento 205/2021" in REGRAS_GERAIS and REGRAS_GERAIS == JURIDICO.regras_escrita
    texto = "Garantimos a vitória. Consulta grátis!"
    assert JURIDICO.verificar(texto) == verificar_texto_oab(texto)
    assert JURIDICO.consultas_pesquisa("justa causa", "Trabalhista")[0] == ("justa causa lei artigo", True)
    assert _consultas(["Trabalhista"], None)[0] == "TST decisão trabalhador"


def test_estetica_bloqueia_injetavel_e_promessa_mas_aceita_preco():
    avisos = conferir("feed_frase", {"frase": "Colágeno injetável com resultado garantido"}, nicho_do_cliente("estetica"))
    assert sum(a["nivel"] == "bloqueia" for a in avisos) >= 2
    assert "Lei 13.643" in _motivos(avisos)
    # promoção com preço é normal na estética (na advocacia bloqueia)
    assert not ESTETICA.verificar("Drenagem por R$ 90 nesta quinta")
    assert JURIDICO.verificar("Consulta por R$ 90")


def test_software_bloqueia_24_horas_e_nao_usa_regra_da_oab():
    assert "7h às 22h" in _motivos(SOFTWARE.verificar("Suporte 24 horas para sua farmácia"))
    assert not SOFTWARE.verificar("Especialista em gestão de padarias")  # na OAB "especialista" avisa


def test_frases_proibidas_do_cliente_somam_as_do_ramo():
    nicho = nicho_do_cliente("estetica", {"frases_proibidas": ["pele de porcelana"], "termos_atencao": ["laser"]})
    avisos = nicho.verificar("Pele de porcelana com laser")
    assert [a["nivel"] for a in avisos] == ["bloqueia", "atencao"]


@pytest.mark.anyio
async def test_escrita_e_pesquisa_da_estetica_nao_falam_de_advocacia(tmp_path):
    ia = IAFalsa([PESQUISA_IA, TEXTOS_IA])
    estudio = Estudio(ia, BuscadorFalso(), None, DesenhistaFalso(), tmp_path, "https://api/media")
    nicho = nicho_do_cliente("estetica")
    pesquisa = await estudio.pesquisar("melasma no verão", "Pele", nicho)
    await estudio.escrever("melasma no verão", "Pele", "palavra_de_ouro", pesquisa, {}, nicho=nicho)
    for prompt in ia.prompts:
        assert "OAB" not in prompt and "advogad" not in prompt.lower() and "jurídica" not in prompt
    assert "pesquisadora de estética" in ia.prompts[0]
    assert "Lei 13.643/2018" in ia.prompts[1] and "📚 Fonte: " in ia.prompts[1]


@pytest.mark.anyio
async def test_jornalista_da_prosystem_busca_farmacia_e_padaria(db_session):
    tenant = Tenant(nome="ProSystem Sistemas", slug="prosystem", nicho="software")
    db_session.add(tenant)
    await db_session.flush()
    db_session.add(TenantConfig(tenant_id=tenant.id, voz={}, identidade_visual={}, ctas={},
                                regras_compliance={}, canais={}))
    await db_session.commit()
    buscador, redator = NoticiasFalsas([GESTANTE_TST]), RedatorFalso([])
    from datetime import date
    await apurar(db_session, tenant.id, buscador, redator, date(2026, 12, 2))
    consultas = [c for c, _ in buscador.consultas]
    assert "Anvisa farmácia nova regra" in consultas and "padaria panificação mercado" in consultas
    assert not any("TST" in c or "INSS" in c for c in consultas)
    assert "ProSystem Sistemas" in redator.prompts[0] and "advogada" not in redator.prompts[0]
