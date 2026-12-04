from datetime import date

from app.nicho import nicho_do_cliente
from app.services.diagnostico_presenca import diagnosticar, palavra_suspeita
from app.services.gestao_google import quem_escreve

HOJE = date(2026, 10, 22)
ADVOGADA = quem_escreve(nicho_do_cliente("juridico"), "Letícia Barros", "OAB/ES 39.948")
ESTETICISTA = quem_escreve(nicho_do_cliente("estetica"), "Rafaela Diniz")


def _painel(**mudancas) -> dict:
    painel = {
        "dominio": "advogadaleticiabarros.com.br",
        "erros": {},
        "perfil": {
            "titulo": "Letícia Barros | Advocacia", "cidade": "Vitória",
            "descricao": "Advocacia trabalhista em Vitória. " + "x" * 500,
            "site": "https://advogadaleticiabarros.com.br/?utm_source=google",
            "servicos": [{"nome": "Rescisão indireta", "descricao": "Quando a empresa descumpre."}],
            "link_avaliar": "https://review",
        },
        "avaliacoes": {"media": 4.9, "total": 20, "sem_resposta": 0, "ultimos_30d": 2, "lista": []},
        "posts": {"ultimo_em": "2026-10-20T10:00:00Z", "total": 5},
        "midia": {"fotos": 30, "ultima_em": "2026-10-01T00:00:00Z"},
        "botoes": [{"tipo": "APPOINTMENT"}],
        "desempenho": {"totais_30d": {"buscas": 100, "maps": 50}, "totais_30d_anterior": {"buscas": 100, "maps": 50}},
        "palavras_chave": [{"termo": "advogada gestante"}],
        "search_console": {"consultas": [], "paginas": []},
        "analytics": {"ia": {"total_90d": 3}},
        "site": {"dominio": "advogadaleticiabarros.com.br", "paginas_sem_analytics": [], "paginas_sem_descricao": [], "robos_ia_bloqueados": [],
                 "llms_txt": True, "home": {"schemas": ["LegalService"]}},
    }
    painel.update(mudancas)
    return painel


def _chaves(painel, cliente=ADVOGADA) -> list[str]:
    return [r["chave"] for r in diagnosticar(painel, HOJE, cliente)]


def test_perfil_em_dia_nao_gera_recomendacao():
    assert _chaves(_painel()) == []


def test_problemas_do_perfil_real():
    perfil = {
        "titulo": "Letícia Barros | Advocacia", "cidade": "Vitória",
        "descricao": "Advogada Especialista em Direito do Trabalho. Todo Brasil",
        "site": "https://contato.advogadaleticiabarros.com.br/",
        "servicos": [
            {"nome": "Advogado trabalhista", "descricao": "assedíio moral e verbas"},
            {"nome": "RescÏsão indireta", "descricao": "x"},
            {"nome": "Advogada Penal", "descricao": ""},
        ],
    }
    recs = {r["chave"]: r for r in diagnosticar(_painel(perfil=perfil), HOJE, ADVOGADA)}
    assert recs["perfil-site-utm"]["itens"] == [
        "https://contato.advogadaleticiabarros.com.br/?utm_source=google&utm_medium=organic&utm_campaign=perfil-empresa"]
    assert recs["perfil-descricao-oab"]["prioridade"] == "media"
    assert "perfil-descricao-cidade" in recs and "perfil-descricao-curta" in recs
    assert recs["perfil-servicos-digitacao"]["itens"] == ["RescÏsão", "assedíio"]
    assert recs["perfil-servicos-sem-descricao"]["itens"] == ["Advogada Penal"]


def test_avaliacoes_posts_fotos_e_ordem_por_prioridade():
    recs = diagnosticar(_painel(
        avaliacoes={"media": 4.2, "total": 10, "sem_resposta": 3, "ultimos_30d": 0, "lista": []},
        posts={"ultimo_em": "2026-09-01T00:00:00Z"},
        midia={"fotos": 4, "ultima_em": "2026-05-01T00:00:00Z"},
        botoes=[],
    ), HOJE, ADVOGADA)
    chaves = [r["chave"] for r in recs]
    assert chaves[0] == "avaliacoes-sem-resposta"
    assert {"avaliacoes-ritmo", "avaliacoes-media", "posts-frequencia", "fotos-poucas", "fotos-recentes",
            "botoes-agendar"} <= set(chaves)
    assert next(r for r in recs if r["chave"] == "avaliacoes-ritmo")["link"] == "https://review"


def test_busca_quase_no_topo_ctr_baixo_queda_e_marca():
    recs = {r["chave"]: r for r in diagnosticar(_painel(
        desempenho={"totais_30d": {"buscas": 40, "maps": 10}, "totais_30d_anterior": {"buscas": 80, "maps": 20}},
        palavras_chave=[{"termo": "leticia barros"}, {"termo": "barros advocacia"}, {"termo": "advogada gestante"}],
        search_console={
            "consultas": [{"termo": "estabilidade gestante", "posicao": 7.4, "impressoes": 90},
                          {"termo": "x", "posicao": 2.0, "impressoes": 500}],
            "paginas": [{"pagina": "https://a/blog", "impressoes": 300, "ctr": 0.5}],
        },
    ), HOJE, ADVOGADA)}
    assert recs["desempenho-queda"]["prioridade"] == "alta"
    assert recs["palavras-so-marca"]["itens"] == ["advogada gestante"]
    assert recs["gsc-quase-primeira-pagina"]["itens"] == ["estabilidade gestante: posição 7.4, 90 aparições"]
    assert "gsc-ctr-baixo" in recs


def test_site_ia_e_configuracao():
    chaves = _chaves(_painel(
        erros={"avaliacoes": {"tipo": "api_desativada", "ativar_em": "https://console"},
               "analytics": {"tipo": "reconectar"}},
        analytics={"ia": {"total_90d": 0}},
        site={"dominio": "advogadaleticiabarros.com.br", "paginas_sem_analytics": ["lp/guia.html"], "paginas_sem_descricao": [], "robos_ia_bloqueados": ["GPTBot"],
              "llms_txt": False, "home": {"schemas": []}},
    ))
    assert chaves[:2] == ["config-ativar-avaliacoes", "config-reconectar"]
    assert {"site-sem-analytics", "site-robos-ia", "site-llms-txt", "site-schema", "ia-sem-visitas"} <= set(chaves)


def test_palavra_suspeita():
    assert palavra_suspeita("RescÏsão") and palavra_suspeita("assedíio")
    assert not palavra_suspeita("rescisão") and not palavra_suspeita("previdenciária") and not palavra_suspeita("saúde")
    assert not palavra_suspeita("3º") and not palavra_suspeita("13º") and not palavra_suspeita("1ª")


def test_teste_mensal_nas_ias_aparece_a_partir_do_dia_24_com_chave_do_mes():
    assert not any(r["chave"].startswith("ia-teste-mensal") for r in diagnosticar(_painel(), date(2026, 11, 23), ADVOGADA))
    recs = {r["chave"]: r for r in diagnosticar(_painel(), date(2026, 11, 24), ADVOGADA)}
    assert recs["ia-teste-mensal-2026-11"]["itens"] == [
        "Advogada em Vitória", "Melhor advogada em Vitória", "Rescisão indireta em Vitória"]
    assert recs["ia-teste-mensal-2026-11"]["link"] is None
    assert "ia-teste-mensal-2026-12" in {r["chave"] for r in diagnosticar(_painel(), date(2026, 12, 30), ADVOGADA)}


def _painel_rafa(**mudancas) -> dict:
    return _painel(**{
        "dominio": "rafaeladiniz.vercel.app",
        "perfil": {"titulo": "Rafaela Diniz Estética", "cidade": "Serra",
                "descricao": "Estética facial e corporal em Serra. " + "x" * 500,
                "site": "https://rafaeladiniz.vercel.app/bio",
                "servicos": [{"nome": "Limpeza de pele", "descricao": "3º passo do protocolo"}],
                "link_avaliar": "https://review"},
        "avaliacoes": {"media": 5.0, "total": 37, "sem_resposta": 37, "ultimos_30d": 2, "lista": []},
        **mudancas,
    })


def test_conta_de_estetica_nao_recebe_nada_da_advocacia():
    """Caso real (04/12/2026): a conta da Rafa mostrava páginas do site da Letícia, "tom da Dra." e link quebrado."""
    site_da_leticia = {"dominio": "advogadaleticiabarros.com.br",
                       "paginas_sem_analytics": ["bio/index.html", "lp/calculadora-13-salario.html"],
                       "paginas_sem_descricao": [], "robos_ia_bloqueados": [], "llms_txt": True,
                       "home": {"schemas": ["LegalService"]}}
    recs = {r["chave"]: r for r in diagnosticar(_painel_rafa(site=site_da_leticia), date(2026, 12, 24), ESTETICISTA)}
    assert "site-sem-analytics" not in recs and "site-schema" not in recs
    # coleta antiga: domínio da plataforma gravado no painel e na checagem
    antiga = _painel_rafa(dominio="vercel.app", site={**site_da_leticia, "dominio": "vercel.app"})
    assert "site-sem-analytics" not in {r["chave"] for r in diagnosticar(antiga, HOJE, ESTETICISTA)}
    assert "perfil-servicos-digitacao" not in recs
    assert recs["perfil-site-utm"]["itens"] == [
        "https://rafaeladiniz.vercel.app/bio?utm_source=google&utm_medium=organic&utm_campaign=perfil-empresa"]
    assert recs["avaliacoes-sem-resposta"]["acao"] == "O Orbit escreve a resposta no tom de Rafaela Diniz e você aprova."
    assert recs["ia-teste-mensal-2026-12"]["itens"] == [
        "Esteticista em Serra", "Melhor esteticista em Serra", "Limpeza de pele em Serra"]
    texto = str(list(recs.values())).lower()
    for palavra in ("dra.", "oab", "escritório", "advoca", "leticia", "letícia", "vitória", "gestante", "calculadora"):
        assert palavra not in texto, palavra


def test_site_do_proprio_cliente_continua_valendo():
    site = {"dominio": "rafaeladiniz.vercel.app", "paginas_sem_analytics": ["index.html"],
            "paginas_sem_descricao": [], "robos_ia_bloqueados": [], "llms_txt": True, "home": {"schemas": []}}
    recs = {r["chave"]: r for r in diagnosticar(_painel_rafa(site=site), HOJE, ESTETICISTA)}
    assert recs["site-sem-analytics"]["itens"] == ["index.html"]
    assert recs["site-schema"]["titulo"] == "Identificar o negócio com dados estruturados"
