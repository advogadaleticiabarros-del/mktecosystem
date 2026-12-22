"""Confere e envia os 50 roteiros de Reels (02/01 a 28/02/2027) para o módulo Roteiros do Orbit, na conta da Letícia.

Uso (PowerShell ou bash), com o login do projeto da Letícia:
    ORBIT_CREDENCIAIS=~/.orbit/leticia.env python enviar.py            # confere e envia
    python enviar.py --so-conferir                                      # só confere, sem enviar
    python enviar.py --json saida.json                                  # grava os roteiros em JSON

Reenviar é seguro: o mesmo código atualiza o roteiro, e um texto diferente do aprovado volta a rascunho."""
import asyncio
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "apps" / "mcp-orbit"))

from modelo import conferir  # noqa: E402
from roteiros_fev import FEV  # noqa: E402
from roteiros_jan import JAN  # noqa: E402

TODOS = JAN + FEV


def problemas() -> dict[str, list[str]]:
    vistos, erros = set(), {}
    for r in TODOS:
        lista = conferir(r)
        if r["codigo"] in vistos:
            lista.append("código repetido")
        vistos.add(r["codigo"])
        if lista:
            erros[r["codigo"]] = lista
    return erros


async def enviar() -> None:
    from orbit_mcp.cliente import OrbitCliente

    cliente = OrbitCliente.do_ambiente()
    marca = await cliente._pedir("GET", "/auth/eu")
    nome = marca["cliente"]["nome"]
    if "Letícia" not in nome and "Leticia" not in nome:
        raise SystemExit(f"O login aponta para {nome!r}, não para a Letícia. Nada foi enviado.")
    for r in TODOS:
        ficha = {k: v for k, v in r.items() if k != "codigo"}
        item = await cliente.salvar_roteiro(r["codigo"], ficha)
        print(f"{item['codigo']}: {item['status']}")
    print(f"{len(TODOS)} roteiros enviados para {nome}.")


def main() -> None:
    erros = problemas()
    if erros:
        for codigo, lista in erros.items():
            print(codigo, "→", "; ".join(lista))
        raise SystemExit("Corrija antes de enviar.")
    print(f"{len(TODOS)} roteiros conferidos, sem problemas.")
    if "--json" in sys.argv:
        destino = Path(sys.argv[sys.argv.index("--json") + 1])
        destino.write_text(json.dumps(TODOS, ensure_ascii=False, indent=1), encoding="utf-8")
        print("JSON em", destino)
    if "--so-conferir" not in sys.argv and "--json" not in sys.argv:
        asyncio.run(enviar())


if __name__ == "__main__":
    main()
