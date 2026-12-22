"""MCP do Orbit: o Claude escreve, o Orbit desenha, confere, guarda e agenda (pedido de 30/11/2026).

Roda no computador de quem usa (stdio), junto com o Claude Code ou o Claude Desktop, e fala com a API do
Orbit com o login da pessoa. Não usa IA paga: quem escreve é o Claude da assinatura.
"""
import io
import json
from pathlib import Path
import logging

from mcp.server.mcpserver import Image, MCPServer
from PIL import Image as PIL

from orbit_mcp.cliente import ErroOrbit, OrbitCliente

INSTRUCOES = """\
Ferramentas do Orbit, o sistema de marketing da Jessica. Este conector entra com o login de UM cliente (o do
projeto aberto): tudo o que você lê e grava é só desse cliente. Nunca leve material de um cliente para outro.
orbit_ver_marca diz qual é o cliente e o ramo dele (advocacia, estética, software...).

Marca do cliente: orbit_ver_marca mostra o que já está no Orbit; orbit_salvar_marca grava voz, identidade visual,
chamadas, regras e canais a partir do caderno de marca do projeto (só dados confirmados; nada inventado);
orbit_enviar_imagem sobe logotipo ou retrato e devolve o endereço para pôr na identidade visual.
Modelos de arte: cada conta tem os seus (orbit_guia lista em "estilos"); orbit_salvar_modelo cria um a partir do
design system do projeto do cliente e devolve a prévia; nunca copie modelo de outra conta.

Inspirações: catálogo de estilos de vídeo da conta (tela Inspirações, com prévia e botão de copiar o pedido). Quando a
usuária mandar o link de um vídeo de referência: assista, dê um nome próprio ao estilo, confira em
orbit_listar_inspiracoes se não repete e grave com orbit_salvar_inspiracao.
Vozes e efeitos: biblioteca de áudio da conta (tela Vozes e efeitos). Voz ou efeito novo entra com orbit_salvar_som;
efeito só com licença livre (CC0 ou equivalente), com crédito e fonte.
Roteiros: roteiro e copy de cada Reels do editorial (tela Roteiros). Grave um por Reels com orbit_salvar_roteiro
(código "AAAA-MM-DD-assunto"); a equipe aprova na tela. Regravar com texto diferente volta o roteiro a rascunho.

Fluxo de uma peça para o Instagram:
1. orbit_guia: leia a marca, a voz, as regras e os campos de cada estilo ANTES de escrever.
2. Pesquise o tema (sua busca na web ou orbit_pesquisar). Base legal só com certeza e fonte.
3. Escreva os campos do estilo dentro dos limites; *asteriscos* = itálico. Escreva também legenda (600 a 1200
   caracteres, até 5 hashtags no fim), primeiro comentário ("📚 Base legal: ..." + "💬 pergunta") e texto alternativo.
4. orbit_buscar_fotos: siga o bloco FOTO das regras; escolha pelo número na prancha só foto do assunto do post (objeto, mãos, cena; sem marca de terceiros).
5. orbit_criar_peca: o Orbit desenha e devolve a arte (carrossel: todas as páginas; mande fotos_miolo). Olhe a arte: corte, quebra de linha, foto. Use
   orbit_ajustar_peca para corrigir (cada ajuste gera arte nova; a anterior fica guardada).
6. Mostre a arte e os textos à usuária. orbit_aprovar_peca SÓ quando ela pedir com todas as letras: aprovar agenda a
   publicação automática no Instagram.
Regras: as do ramo do cliente vêm em orbit_guia ("regras") e valem acima de tudo (na advocacia, a OAB). Avisos com
nível "bloqueia" impedem aprovar: corrija antes.
"""

logging.getLogger("httpx").setLevel(logging.WARNING)  # cada pedido HTTP poluía o registro do Claude
orbit = MCPServer("orbit", instructions=INSTRUCOES, log_level="WARNING")
_cliente: OrbitCliente | None = None


def cliente() -> OrbitCliente:
    global _cliente
    if _cliente is None:
        _cliente = OrbitCliente.do_ambiente()
    return _cliente


def _jpg(dados: bytes, largura: int = 540) -> Image:
    im = PIL.open(io.BytesIO(dados)).convert("RGB")
    im.thumbnail((largura, largura * 2))
    saida = io.BytesIO()
    im.save(saida, "JPEG", quality=82)
    return Image(data=saida.getvalue(), format="jpeg")


def _resumo(peca: dict) -> str:
    c = peca.get("corpo", {})
    avisos = c.get("avisos") or []
    paginas = c.get("imagens") or []
    linhas = [f"Peça {peca['id']} · estilo {c.get('estilo')} · status {peca.get('status')}",
              f"Carrossel com {len(paginas)} páginas: " + " ".join(paginas) if paginas else f"Arte: {c.get('imagem')}",
              "Textos da arte: " + json.dumps({k: v for k, v in (c.get("textos") or {}).items()
                                               if k not in ("legenda", "primeiro_comentario", "alt")}, ensure_ascii=False)]
    linhas.append("Avisos: " + ("; ".join(f"[{a['nivel']}] {a['motivo']}" for a in avisos) if avisos else "nenhum"))
    return "\n".join(linhas)


def _prancha(paginas: list[bytes], largura: int = 270, colunas: int = 4) -> Image:
    """Todas as páginas do carrossel numa imagem só, numeradas, para conferir a sequência de uma vez."""
    from PIL import ImageDraw

    miniaturas = []
    for dados in paginas:
        im = PIL.open(io.BytesIO(dados)).convert("RGB")
        im.thumbnail((largura, largura * 2))
        miniaturas.append(im)
    colunas = min(colunas, len(miniaturas))
    alto = max(im.height for im in miniaturas)
    prancha = PIL.new("RGB", (colunas * (largura + 8), ((len(miniaturas) + colunas - 1) // colunas) * (alto + 8)), "white")
    desenho = ImageDraw.Draw(prancha)
    for i, im in enumerate(miniaturas):
        x, y = (i % colunas) * (largura + 8), (i // colunas) * (alto + 8)
        prancha.paste(im, (x, y))
        desenho.rectangle((x, y, x + 26, y + 22), fill="black")
        desenho.text((x + 8, y + 5), str(i + 1), fill="white")
    saida = io.BytesIO()
    prancha.save(saida, "JPEG", quality=80)
    return Image(data=saida.getvalue(), format="jpeg")


async def _com_arte(peca: dict) -> list:
    saida: list = [_resumo(peca)]
    corpo = peca.get("corpo") or {}
    try:
        if corpo.get("imagens"):
            saida.append(_prancha([await cliente().baixar(u) for u in corpo["imagens"]]))
        elif corpo.get("imagem"):
            saida.append(_jpg(await cliente().baixar(corpo["imagem"])))
    except Exception as erro:  # a peça foi criada; só a prévia falhou
        saida.append(f"(Não consegui baixar a prévia: {erro}. Abra o link da arte.)")
    return saida


def _erro(e: Exception) -> str:
    return f"Erro: {e}" if isinstance(e, ErroOrbit) else f"Erro inesperado: {e!r}"


@orbit.tool(structured_output=False)
async def orbit_guia() -> str:
    """Marca, voz, regras (OAB e Meta) e estilos com os campos e limites de cada um. Chame antes de escrever."""
    try:
        return json.dumps(await cliente().guia(), ensure_ascii=False, indent=1)
    except Exception as e:
        return _erro(e)


@orbit.tool(structured_output=False)
async def orbit_pesquisar(tema: str, area: str = "") -> str:
    """Pesquisa do Orbit sobre o tema: resumo, base legal, ângulos e fontes. Complementa a sua busca na web."""
    try:
        return json.dumps(await cliente().pesquisar(tema, area), ensure_ascii=False, indent=1)
    except Exception as e:
        return _erro(e)


@orbit.tool(structured_output=False)
async def orbit_buscar_fotos(consulta: str, quantidade: int = 8) -> list:
    """Busca fotos no banco do Orbit (Pexels e outros, uso comercial liberado). `consulta` em inglês, 3 a 5 palavras
    concretas (objeto ou cena do tema + o lugar, ex. "pharmacist counter customer"), seguindo o bloco FOTO das regras
    do orbit_guia. As que batem com a consulta vêm primeiro; descarte a que não mostra o assunto do post.
    Devolve a lista numerada e uma prancha com as miniaturas para você escolher olhando."""
    try:
        fotos = await cliente().fotos(consulta, max(1, min(quantidade, 12)))
    except Exception as e:
        return [_erro(e)]
    if not fotos:
        return ["Nenhuma foto encontrada; tente outras palavras."]
    texto = "\n".join(f"{i + 1}. {f['url']} · {f.get('autor', '')} · {f.get('descricao', '')[:80]} · página {f.get('pagina', '')}"
                      for i, f in enumerate(fotos))
    miniaturas = []
    for f in fotos:
        url = f["url"] + ("?auto=compress&w=240" if "pexels.com" in f["url"] and "?" not in f["url"] else "")
        try:
            miniaturas.append(PIL.open(io.BytesIO(await cliente().baixar(url))).convert("RGB"))
        except Exception:
            miniaturas.append(PIL.new("RGB", (180, 240), "#ccc"))
    colunas = 4
    prancha = PIL.new("RGB", (colunas * 188, ((len(miniaturas) + colunas - 1) // colunas) * 268), "white")
    from PIL import ImageDraw
    desenho = ImageDraw.Draw(prancha)
    for i, im in enumerate(miniaturas):
        im = im.copy()
        im.thumbnail((180, 240))
        x, y = (i % colunas) * 188, (i // colunas) * 268
        prancha.paste(im, (x, y))
        desenho.rectangle((x, y, x + 26, y + 22), fill="black")
        desenho.text((x + 6, y + 5), str(i + 1), fill="white")
    saida = io.BytesIO()
    prancha.save(saida, "JPEG", quality=80)
    return [texto, Image(data=saida.getvalue(), format="jpeg")]


@orbit.tool(structured_output=False)
async def orbit_criar_peca(tema: str, estilo: str, textos: dict[str, str], legenda: str, primeiro_comentario: str,
                           alt: str, area: str = "Direito Trabalhista", foto_url: str | None = None,
                           foto_autor: str = "", foto_pagina: str = "", foco: str = "50% 40%",
                           fontes: list[dict] | None = None, fotos_miolo: list[str] | None = None) -> list:
    """Cria a peça no Orbit com o texto que você escreveu: o Orbit desenha a arte no estilo, confere OAB e limites e
    guarda como rascunho (aparece em Criação no painel). `textos` = campos do estilo (veja orbit_guia).
    `foco` = enquadramento da foto, ex.: "50% 15%" (topo), "50% 40%" (centro), "50% 80%" (base).
    `fontes` = [{"titulo", "url"}] usadas na pesquisa.
    Carrossel (estilos com tipo_peca "carrossel" no guia): `foto_url` é a capa e `fotos_miolo` (1 ou 2 URLs de
    orbit_buscar_fotos, diferentes da capa) vão nas páginas de dentro; o fecho usa o retrato da profissional.
    Devolve o resumo e a arte (no carrossel, todas as páginas numeradas) para você conferir."""
    try:
        peca = await cliente().montar({
            "tema": tema, "area": area, "estilo": estilo, "textos": textos, "legenda": legenda,
            "primeiro_comentario": primeiro_comentario, "alt": alt, "foto_url": foto_url, "foto_autor": foto_autor,
            "foto_pagina": foto_pagina, "foco": foco, "fontes": fontes or [], "fotos_extras": fotos_miolo or []})
    except Exception as e:
        return [_erro(e)]
    return await _com_arte(peca)


@orbit.tool(structured_output=False)
async def orbit_ajustar_peca(peca_id: str, textos: dict[str, str] | None = None, estilo: str | None = None,
                             foto_url: str | None = None, foco: str | None = None, legenda: str | None = None,
                             primeiro_comentario: str | None = None) -> list:
    """Ajusta uma peça e desenha de novo: troca só os campos enviados (textos da arte, estilo, foto, enquadramento,
    legenda, primeiro comentário). A arte anterior fica guardada no histórico."""
    mudancas_textos = dict(textos or {})
    if legenda is not None:
        mudancas_textos["legenda"] = legenda
    if primeiro_comentario is not None:
        mudancas_textos["primeiro_comentario"] = primeiro_comentario
    corpo = {k: v for k, v in {"textos": mudancas_textos or None, "estilo": estilo, "foto_url": foto_url,
                               "foco": foco}.items() if v is not None}
    try:
        peca = await cliente().ajustar(peca_id, corpo)
    except Exception as e:
        return [_erro(e)]
    return await _com_arte(peca)


@orbit.tool(structured_output=False)
async def orbit_listar_pecas() -> str:
    """As últimas peças da Criação (id, estilo, status, tema da arte e link). Use o id para ver, ajustar ou aprovar."""
    try:
        pecas = await cliente().pecas()
    except Exception as e:
        return _erro(e)
    if not pecas:
        return "Nenhuma peça na Criação ainda."
    return "\n".join(f"{p['id']} · {p['corpo'].get('estilo')} · {p['status']} · "
                     f"{p['corpo'].get('texto_overlay', '')[:60]} · {p['corpo'].get('imagem')}" for p in pecas)


@orbit.tool(structured_output=False)
async def orbit_ver_peca(peca_id: str) -> list:
    """Mostra a arte, os textos, a legenda e os avisos de uma peça da Criação."""
    try:
        peca = next((p for p in await cliente().pecas() if p["id"] == peca_id), None)
    except Exception as e:
        return [_erro(e)]
    if peca is None:
        return ["Peça não encontrada entre as últimas da Criação."]
    c = peca["corpo"]
    saida = await _com_arte(peca)
    saida.insert(1, f"Legenda:\n{c.get('legenda', '')}\n\nPrimeiro comentário:\n{c.get('primeiro_comentario', '')}")
    return saida


@orbit.tool(structured_output=False)
async def orbit_aprovar_peca(peca_id: str) -> str:
    """Aprova a peça: ela entra na grade e é PUBLICADA SOZINHA no Instagram na data agendada (feed às 12h).
    Use só quando a usuária pedir explicitamente para aprovar esta peça, depois de ver a arte."""
    try:
        peca = next((p for p in await cliente().pecas() if p["id"] == peca_id), None)
        if peca is None:
            return "Peça não encontrada entre as últimas da Criação."
        bloqueios = [a for a in peca["corpo"].get("avisos") or [] if a.get("nivel") == "bloqueia"]
        if bloqueios:
            return "Não aprovei: há avisos que bloqueiam. " + "; ".join(a["motivo"] for a in bloqueios)
        await cliente().aprovar(peca_id)
    except Exception as e:
        return _erro(e)
    return f"Peça {peca_id} aprovada. Ela entrou na grade do Instagram; a data aparece no Calendário do painel."


@orbit.tool(structured_output=False)
async def orbit_ver_marca() -> str:
    """Qual é o cliente deste login e a marca dele no Orbit: voz, identidade visual (cores, fontes, logotipo),
    chamadas, regras e canais. Use antes de salvar, para completar em vez de repetir."""
    try:
        return json.dumps(await cliente().marca(), ensure_ascii=False, indent=1)
    except Exception as e:
        return _erro(e)


@orbit.tool(structured_output=False)
async def orbit_salvar_marca(voz: dict | None = None, identidade_visual: dict | None = None, ctas: dict | None = None,
                             regras_compliance: dict | None = None, canais: dict | None = None) -> str:
    """Grava a marca do cliente deste login. Cada chave enviada substitui a mesma chave da seção; as outras ficam.
    Chave com valor null é apagada. Seções:
    - voz: {"principios": [..], "proibicoes": [..], "areas": [..] (áreas de conteúdo), ...}
    - identidade_visual: {"marca": {"nome", "registro", "area", "logo", "retrato"}, "cores": {nome: "#hex"},
      "fontes": {papel: "Fonte"}, "feed": {"largura", "altura"}, ...}
    - ctas: {"whatsapp", "site", ...}; regras_compliance: {"frases_proibidas": [..], "termos_atencao": [..]};
      canais: {"instagram": "@...", ...}
    Use só dados confirmados do caderno de marca do projeto; mostre à usuária o que vai gravar antes."""
    secoes = {k: v for k, v in {"voz": voz, "identidade_visual": identidade_visual, "ctas": ctas,
                                "regras_compliance": regras_compliance, "canais": canais}.items() if v is not None}
    if not secoes:
        return "Nada para gravar: envie pelo menos uma seção."
    try:
        return json.dumps(await cliente().salvar_marca(secoes), ensure_ascii=False, indent=1)
    except Exception as e:
        return _erro(e)


@orbit.tool(structured_output=False)
async def orbit_enviar_imagem(caminho: str) -> str:
    """Sobe uma imagem deste computador (logotipo, retrato, textura da marca) para o Orbit e devolve o endereço
    público, para usar em orbit_salvar_marca (ex.: identidade_visual.marca.logo)."""
    try:
        return json.dumps(await cliente().enviar_imagem(caminho), ensure_ascii=False)
    except Exception as e:
        return _erro(e)


@orbit.tool(structured_output=False)
async def orbit_salvar_modelo(estilo_id: str, definicao: dict, html_arquivo: str) -> list:
    """Cria ou troca um MODELO DE ARTE desta conta (fica só nela; nada vai para o código do Orbit) e devolve a prévia.
    - estilo_id: letras minúsculas, números, - ou _ (ex.: "frase-lotus").
    - definicao: {"nome", "descricao", "familia", "tema": "claro"|"escuro", "formato": "feed45" (1080×1350) |
      "feed" (1080×1440) | "vertical" (1080×1920), "paginas" (1; carrossel 2 a 10), "tipo_peca": estatico|frase|
      pergunta|carrossel|stories|capa_reels, "usa_foto", "foto_dica", "campos": [{"nome", "rotulo", "limite",
      "dica", "obrigatorio"}], "exemplo": {campo: texto}}.
    - html_arquivo: caminho de um .html neste computador com o modelo Jinja. Variáveis: W, H, N (páginas), t
      (textos: `{{ t.titulo|enfase }}` põe *trecho* em itálico), marca (nome, registro, area, logo, retrato), foto,
      extras (fotos do miolo), foco. Carrossel: as N páginas lado a lado numa faixa de W×N. Fontes: o próprio
      modelo carrega (ex.: <link> do Google Fonts). Sem acabamento dourado: o desenho é todo do modelo.
    Mostre a prévia à usuária antes de usar o modelo em peças."""
    try:
        html = Path(html_arquivo).expanduser().read_text(encoding="utf-8")
        resumo = await cliente().salvar_modelo(estilo_id, definicao, html)
        previa = await cliente().previa(estilo_id)
        urls = previa.get("imagens") or [previa["imagem"]]
        imagens = [await cliente().baixar(u) for u in urls]
        return [json.dumps({"modelo": resumo["id"], "nome": resumo["nome"], "previa": urls}, ensure_ascii=False),
                _prancha(imagens) if len(imagens) > 1 else _jpg(imagens[0])]
    except Exception as e:
        return [_erro(e)]


@orbit.tool(structured_output=False)
async def orbit_apagar_modelo(estilo_id: str) -> str:
    """Apaga um modelo de arte desta conta (as peças já feitas com ele continuam)."""
    try:
        await cliente().apagar_modelo(estilo_id)
        return f"Modelo {estilo_id} apagado desta conta."
    except Exception as e:
        return _erro(e)


@orbit.tool(structured_output=False)
async def orbit_listar_inspiracoes() -> str:
    """Catálogo de estilos de vídeo desta conta: código, nome, o que define cada um, adaptação à marca e cuidados."""
    try:
        return json.dumps(await cliente().inspiracoes(), ensure_ascii=False, indent=1)
    except Exception as e:
        return _erro(e)


@orbit.tool(structured_output=False)
async def orbit_salvar_inspiracao(codigo: str, nome: str, resumo: str, tracos: list[str], adaptacao: str = "",
                                  cuidado: str = "", link: str = "", autor: str = "", filma: bool = False,
                                  fundo: str = "misto", previa_arquivo: str | None = None) -> str:
    """Cria ou atualiza (mesmo `codigo`) um estilo de vídeo nas Inspirações desta conta. Manda a ficha inteira.
    - codigo: o código do reel no link (letras, números, - e _), ou um apelido curto.
    - nome: nome próprio do estilo; resumo: uma frase; tracos: 3 a 5 coisas que definem o estilo.
    - adaptacao: como fica na marca deste cliente; cuidado: o que não copiar do original.
    - filma: precisa filmar alguém; fundo: claro | escuro | misto; autor: "@perfil".
    - previa_arquivo: MP4 neste computador, até 900 KB (12 s, sem som, ~360 px de largura). Sem ele, a prévia
      que já existe continua."""
    try:
        item = await cliente().salvar_inspiracao(codigo, {
            "nome": nome, "resumo": resumo, "tracos": tracos, "adaptacao": adaptacao, "cuidado": cuidado, "link": link,
            "autor": autor, "filma": filma, "fundo": fundo}, previa_arquivo)
        return f"Inspiração {item['nome']} gravada ({'com' if item['tem_previa'] else 'sem'} prévia)."
    except Exception as e:
        return _erro(e)


@orbit.tool(structured_output=False)
async def orbit_apagar_inspiracao(codigo: str) -> str:
    """Apaga um estilo das Inspirações desta conta, com a prévia. Só quando a usuária pedir."""
    try:
        await cliente().apagar_inspiracao(codigo)
        return f"Inspiração {codigo} apagada desta conta."
    except Exception as e:
        return _erro(e)


@orbit.tool(structured_output=False)
async def orbit_listar_sons() -> str:
    """Biblioteca de vozes e efeitos sonoros desta conta: código, tipo, nome, categoria, quando usar e crédito."""
    try:
        return json.dumps(await cliente().sons(), ensure_ascii=False, indent=1)
    except Exception as e:
        return _erro(e)


@orbit.tool(structured_output=False)
async def orbit_salvar_som(codigo: str, tipo: str, nome: str, categoria: str = "", quando_usar: str = "",
                           credito: str = "", licenca: str = "", fonte: str = "", audio_arquivo: str | None = None) -> str:
    """Cria ou atualiza (mesmo `codigo`) uma voz ou um efeito na biblioteca desta conta. Manda a ficha inteira.
    - codigo: nome do arquivo do efeito (ex.: "whoosh.ogg") ou da voz (ex.: "thalita", como no voz.txt).
    - tipo: "voz" ou "efeito"; categoria: Transição, Aparecer, Assentar, Clique, Impacto, Subida, Sucesso...
    - credito, licenca e fonte (link): obrigatórios na prática para efeito de terceiros.
    - audio_arquivo: MP3, OGG ou WAV neste computador, até 900 KB. Sem ele, o áudio que já existe continua."""
    try:
        item = await cliente().salvar_som(codigo, {
            "tipo": tipo, "nome": nome, "categoria": categoria, "quando_usar": quando_usar, "credito": credito,
            "licenca": licenca, "fonte": fonte}, audio_arquivo)
        return f"{'Voz' if item['tipo'] == 'voz' else 'Efeito'} {item['nome']} gravado ({'com' if item['tem_audio'] else 'sem'} áudio)."
    except Exception as e:
        return _erro(e)


@orbit.tool(structured_output=False)
async def orbit_apagar_som(codigo: str) -> str:
    """Apaga uma voz ou um efeito da biblioteca desta conta. Só quando a usuária pedir."""
    try:
        await cliente().apagar_som(codigo)
        return f"{codigo} apagado da biblioteca desta conta."
    except Exception as e:
        return _erro(e)


@orbit.tool(structured_output=False)
async def orbit_listar_roteiros(de: str | None = None, ate: str | None = None) -> str:
    """Roteiros de Reels desta conta, por data e hora, com status (rascunho, aprovado, produzido, publicado).
    de/ate: período opcional, AAAA-MM-DD, inclusivo."""
    try:
        return json.dumps(await cliente().roteiros(de, ate), ensure_ascii=False, indent=1)
    except Exception as e:
        return _erro(e)


@orbit.tool(structured_output=False)
async def orbit_salvar_roteiro(codigo: str, data: str, hora: str, serie: str, titulo: str, gancho: str,
                               cenas: list[dict], legenda: str, veredito: str = "", capa: str = "",
                               fechamento: str = "", primeiro_comentario: str = "", base_legal: str = "",
                               quem_grava: str = "motor", duracao: str = "", observacoes: str = "") -> str:
    """Cria ou atualiza (mesmo `codigo`) o roteiro e a copy de um Reels. Manda a ficha inteira.
    - codigo: "AAAA-MM-DD-assunto" (letras, números, - e _); data: AAAA-MM-DD; hora: "19:00".
    - serie: mito-ou-lei | flagrante | domingo-com-a-dra | outro; veredito (Mito ou Lei): mito | lei.
    - capa: texto da capa; gancho: os 3 primeiros segundos (escrito e falado).
    - cenas: [{"tempo": "0-3s", "tela": "o que aparece", "fala": "o que se diz"}], de 1 a 12.
    - legenda: 600 a 1200 caracteres, até 5 hashtags no fim (a API recusa mais); primeiro_comentario:
      "📚 Base legal: ..." + "💬 pergunta"; base_legal: a citação, para a Dra. conferir.
    - quem_grava: dra (ela grava) | motor (produzido no Orbit); observacoes: o que alguém precisa conferir."""
    try:
        item = await cliente().salvar_roteiro(codigo, {
            "data": data, "hora": hora, "serie": serie, "titulo": titulo, "veredito": veredito, "capa": capa,
            "gancho": gancho, "cenas": cenas, "fechamento": fechamento, "legenda": legenda,
            "primeiro_comentario": primeiro_comentario, "base_legal": base_legal, "quem_grava": quem_grava,
            "duracao": duracao, "observacoes": observacoes})
        return f"Roteiro {item['codigo']} gravado ({item['status']})."
    except Exception as e:
        return _erro(e)


@orbit.tool(structured_output=False)
async def orbit_apagar_roteiro(codigo: str) -> str:
    """Apaga um roteiro desta conta. Só quando a usuária pedir."""
    try:
        await cliente().apagar_roteiro(codigo)
        return f"Roteiro {codigo} apagado desta conta."
    except Exception as e:
        return _erro(e)


def main() -> None:
    orbit.run()


if __name__ == "__main__":
    main()
