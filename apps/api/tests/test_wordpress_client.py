import httpx
import pytest

from app.integrations.publish.wordpress_client import FalhaWordPress, publicar_no_wordpress, separar_credencial


def test_separa_usuario_da_senha_de_aplicativo_com_espacos():
    assert separar_credencial(" orbit abcd efgh ijkl ") == ("orbit", "abcd efgh ijkl")
    with pytest.raises(ValueError):
        separar_credencial("so-o-usuario")


@pytest.mark.anyio
async def test_publica_na_rota_do_plugin_com_a_senha_e_devolve_o_link():
    vistos = []

    def responder(req: httpx.Request) -> httpx.Response:
        vistos.append(req)
        return httpx.Response(200, json={"id": 7, "link": "https://site.com/blog/a/"})

    link = await publicar_no_wordpress("https://site.com/", "orbit abcd efgh", {"slug": "a"},
                                       transport=httpx.MockTransport(responder))
    assert link == "https://site.com/blog/a/"
    assert str(vistos[0].url) == "https://site.com/wp-json/psb/v1/artigos"
    assert vistos[0].headers["authorization"] == httpx.BasicAuth("orbit", "abcd efgh")._auth_header


@pytest.mark.anyio
async def test_recusa_do_wordpress_vira_erro_com_o_motivo():
    transport = httpx.MockTransport(lambda req: httpx.Response(401, json={"code": "rest_forbidden"}))
    with pytest.raises(FalhaWordPress, match="401"):
        await publicar_no_wordpress("https://site.com", "orbit x", {"slug": "a"}, transport=transport)
