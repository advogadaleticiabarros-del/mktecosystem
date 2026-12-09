"""Aniversariantes de cada cliente: equipe, a própria empresa e empresas parceiras (data de fundação), clientes.

Interface pequena e sem banco (testável à parte):
- `proxima_data(dia, mes, hoje)`: a próxima vez que a data cai (hoje conta); 29/02 vira 28/02 em ano comum.
- `completa(ano, proxima)`: quantos anos a pessoa (ou a empresa) completa nessa data; sem ano, None.
- `ler_lote(texto)`: lê uma lista colada, uma linha por pessoa: `Nome | categoria | dd/mm[/aaaa] | contato | observação`.
  Devolve (itens, erros); o contato com "@" vira e-mail, senão telefone.
"""
import calendar
import re
from datetime import date

CATEGORIAS: dict[str, str] = {
    "equipe": "Equipe",
    "empresa": "Empresa",
    "cliente": "Cliente",
    "parceiro": "Parceiro",
    "outro": "Outro",
}

# Nomes que as pessoas escrevem na lista colada → categoria.
_SINONIMOS = {
    "equipe": "equipe", "time": "equipe", "colaborador": "equipe", "colaboradora": "equipe", "funcionario": "equipe",
    "funcionaria": "equipe", "empresa": "empresa", "empresas": "empresa", "fundacao": "empresa",
    "cliente": "cliente", "clientes": "cliente", "parceiro": "parceiro", "parceira": "parceiro",
    "parceiros": "parceiro", "fornecedor": "parceiro", "fornecedora": "parceiro", "outro": "outro", "outros": "outro",
}


def data_valida(dia: int, mes: int) -> bool:
    """Dia e mês existem em algum ano (29/02 vale)."""
    return 1 <= mes <= 12 and 1 <= dia <= calendar.monthrange(2000, mes)[1]


def _no_ano(dia: int, mes: int, ano: int) -> date:
    if mes == 2 and dia == 29 and not calendar.isleap(ano):
        return date(ano, 2, 28)
    return date(ano, mes, dia)


def proxima_data(dia: int, mes: int, hoje: date) -> date:
    esta = _no_ano(dia, mes, hoje.year)
    return esta if esta >= hoje else _no_ano(dia, mes, hoje.year + 1)


def completa(ano: int | None, proxima: date) -> int | None:
    if not ano:
        return None
    anos = proxima.year - ano
    return anos if anos >= 0 else None


def _categoria(texto: str) -> str | None:
    chave = texto.strip().lower()
    for a, b in (("á", "a"), ("ã", "a"), ("â", "a"), ("ç", "c"), ("é", "e"), ("ê", "e"), ("í", "i"), ("ó", "o"), ("ú", "u")):
        chave = chave.replace(a, b)
    if not chave:
        return "outro"
    return _SINONIMOS.get(chave)


_DATA = re.compile(r"^\s*(\d{1,2})\s*[/.-]\s*(\d{1,2})(?:\s*[/.-]\s*(\d{2,4}))?\s*$")


def ler_lote(texto: str) -> tuple[list[dict], list[str]]:
    itens: list[dict] = []
    erros: list[str] = []
    for n, linha in enumerate(texto.splitlines(), start=1):
        linha = linha.strip()
        if not linha or linha.startswith("#"):
            continue
        partes = [p.strip() for p in linha.split("|")]
        partes += [""] * (5 - len(partes))
        nome, cat, data_txt, contato, obs = partes[:5]
        if not nome:
            erros.append(f"Linha {n}: falta o nome ({linha})")
            continue
        categoria = _categoria(cat)
        if categoria is None:
            erros.append(f"Linha {n}: categoria \"{cat}\" desconhecida; use equipe, empresa, cliente, parceiro ou outro ({linha})")
            continue
        m = _DATA.match(data_txt)
        if not m:
            erros.append(f"Linha {n}: falta a data no formato dd/mm ou dd/mm/aaaa ({linha})")
            continue
        dia, mes = int(m.group(1)), int(m.group(2))
        ano = int(m.group(3)) if m.group(3) else None
        if ano is not None and ano < 100:
            ano += 1900 if ano > 30 else 2000
        if not data_valida(dia, mes):
            erros.append(f"Linha {n}: a data {data_txt} não existe ({linha})")
            continue
        itens.append({
            "nome": nome[:200],
            "categoria": categoria,
            "dia": dia,
            "mes": mes,
            "ano": ano,
            "telefone": "" if "@" in contato else contato[:40],
            "email": contato[:320] if "@" in contato else "",
            "observacao": obs[:500],
        })
    return itens, erros
