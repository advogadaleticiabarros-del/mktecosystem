"""O que é um estilo da Criação: os campos de texto da arte, seus limites e como a IA deve escrevê-los.

Texto entre *asteriscos* sai em itálico na arte. O desenho de cada estilo fica em `modelos/<id>.html`.
"""
from dataclasses import dataclass, field


@dataclass(frozen=True)
class Campo:
    nome: str
    rotulo: str
    limite: int
    dica: str
    obrigatorio: bool = True


@dataclass(frozen=True)
class Estilo:
    id: str
    nome: str
    descricao: str
    tema: str  # "claro" ou "escuro", para alternar a grade do feed
    usa_foto: bool
    foto_dica: str
    campos: tuple[Campo, ...] = field(default_factory=tuple)
    exemplo: dict = field(default_factory=dict)
    familia: str = ""  # agrupa os layouts na tela (Manchete, Papel e Ouro, Referências...)

    def resumo(self) -> dict:
        return {
            "id": self.id, "nome": self.nome, "descricao": self.descricao, "tema": self.tema, "familia": self.familia,
            "usa_foto": self.usa_foto, "foto_dica": self.foto_dica, "exemplo": self.exemplo,
            "campos": [{"nome": c.nome, "rotulo": c.rotulo, "limite": c.limite, "dica": c.dica,
                        "obrigatorio": c.obrigatorio} for c in self.campos],
        }


def campos(*linhas: tuple) -> tuple[Campo, ...]:
    """Atalho: cada linha é (nome, rótulo, limite, dica[, obrigatório])."""
    return tuple(Campo(*linha) for linha in linhas)
