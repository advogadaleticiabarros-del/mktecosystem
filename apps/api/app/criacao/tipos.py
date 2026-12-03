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
    formato: str = "feed"  # "feed" = 1080×1440; "feed45" = 1080×1350 (4:5); "vertical" = 1080×1920 (Story, Reels)
    paginas: int = 1  # carrossel: quantas páginas a arte tem (cada uma vira uma imagem)
    tipo_peca: str = "estatico"  # o tipo da peça no Orbit: estatico, carrossel, story ou capa_reels
    acabamento: bool = True  # faixas douradas na borda; capa de Reels e Story têm as faixas no próprio desenho
    html: str = ""  # modelo da conta (estilos_conta): o desenho vem daqui, não de modelos/<id>.html

    @property
    def tamanho(self) -> tuple[int, int]:
        return (1080, {"vertical": 1920, "feed45": 1350}.get(self.formato, 1440))

    def resumo(self) -> dict:
        return {
            "id": self.id, "nome": self.nome, "descricao": self.descricao, "tema": self.tema, "familia": self.familia,
            "formato": self.formato, "paginas": self.paginas, "tipo_peca": self.tipo_peca,
            "usa_foto": self.usa_foto, "foto_dica": self.foto_dica, "exemplo": self.exemplo, "da_conta": bool(self.html),
            "campos": [{"nome": c.nome, "rotulo": c.rotulo, "limite": c.limite, "dica": c.dica,
                        "obrigatorio": c.obrigatorio} for c in self.campos],
        }


def campos(*linhas: tuple) -> tuple[Campo, ...]:
    """Atalho: cada linha é (nome, rótulo, limite, dica[, obrigatório])."""
    return tuple(Campo(*linha) for linha in linhas)
