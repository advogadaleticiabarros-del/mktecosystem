"""Cadastra os clientes novos do Orbit e a administradora (pedido da Jessica, 02/12/2026).

- Rafaela Diniz (estética) e ProSystem Sistemas (ERP para farmácias e padarias) entram **desativados**
  (`ativo=False`): o agendador só roda Jornalista, newsletter e radar para cliente ativo. Ligar só quando os estilos
  e a publicação de cada um estiverem aprovados (o publicador antigo de cada um para nesse dia).
- A administradora (role "admin") fica no tenant da Letícia e troca de cliente pelo seletor do menu.

Idempotente: rodar de novo não duplica nada nem troca senha de quem já existe.
E-mails e senhas vêm do ambiente (nunca do código):
    ORBIT_ADMIN_EMAIL, ORBIT_ADMIN_SENHA, RAFA_EMAIL, RAFA_SENHA, PROSYSTEM_EMAIL, PROSYSTEM_SENHA
    python -m app.seed.seed_clientes
"""
import asyncio
import os

from sqlalchemy import select

from app.core.security import hash_password
from app.db import SessionLocal
from app.models.tenant import Tenant, TenantConfig
from app.models.user import User

RAFA = {
    "nome": "Rafaela Diniz Esteticista",
    "slug": "rafaela-diniz",
    "nicho": "estetica",
    "voz": {
        "principios": [
            "Acolhedora na forma, técnica no conteúdo: explica o porquê de cada cuidado com a pele.",
            "Sinceridade acima de tudo: só indica o que vai funcionar para aquela pele (palavra da marca: Sincera; "
            "assinatura: Verdade na pele.).",
            "Território: manchas, melasma e renovação da pele; no verão, foco no corpo (ácidos no rosto só a partir do "
            "outono).",
            "Delicada e elegante; frases curtas, segunda pessoa (você).",
        ],
        "proibicoes": [
            "prometer resultado garantido",
            "procedimento injetável ou com agulha sem liberação da Jessica",
            "antes e depois sem autorização escrita da cliente",
            "travessão dramático (—)",
            "'resultado de verdade' / 'resultados reais' (usado por concorrente)",
        ],
        "areas": ["Pele", "Corpo", "Bem-estar", "Profissão e lei"],
    },
    "identidade_visual": {
        "marca": {"nome": "Rafaela Diniz", "registro": "Esteticista", "area": "Estética"},
        "cores": {"blush": "#FFF5F5", "petala": "#FBE6E8", "rosa_po": "#F3CDD4", "rose": "#BF7266",
                  "vinho": "#6E3B47", "dourado": "#C9A66B", "dourado_texto": "#80663A", "pink_oferta": "#E0558C",
                  "texto": "#4B3B3E", "texto_suave": "#786568"},
        "fontes": {"marca": "Cormorant Garamond", "titulo": "Playfair Display", "cursiva": "Great Vibes",
                   "corpo": "Montserrat"},
        "feed": {"largura": 1080, "altura": 1350},
        "logotipo": "Lótus (opção C, escolhida em 14/10/2026)",
    },
    "ctas": {"site": "https://rafaeladiniz.vercel.app/bio/"},
    "regras_compliance": {"estetica": True, "termos_atencao": ["carboxiterapia", "jato de plasma"]},
    "canais": {"instagram": "@esteticarafaeladiniz", "um_post_por_dia": True},
}

PROSYSTEM = {
    "nome": "ProSystem Sistemas",
    "slug": "prosystem",
    "nicho": "software",
    "voz": {
        "principios": [
            "Fale com o dono do negócio, sobre o dinheiro dele: a capa provoca em vez de explicar.",
            "Frases curtas, 'você', termos do setor (lote, validade, giro, ruptura, ficha técnica, fornada, SNGPC).",
            "No máximo 3 blocos de texto por peça: título, complemento e pílula.",
            "Assina 'ProSystem Sistemas'.",
        ],
        "proibicoes": [
            "'24 horas' (o suporte é das 7h às 22h, inclusive sábado e domingo)",
            "número, cliente ou depoimento não confirmado (confirmados: +600 clientes, +16 anos)",
            "emoji na arte",
            "farmácia e padaria na mesma peça",
            "amarelo ou âmbar",
        ],
        "areas": ["Farmácia", "Padaria", "Gestão e impostos"],
    },
    "identidade_visual": {
        "marca": {"nome": "ProSystem Sistemas", "registro": "", "area": "Gestão para farmácias e padarias"},
        "cores": {"azul_noite": "#081330", "azul_profundo": "#2E6DB4", "azul_marca": "#417ABC",
                  "azul_vivo": "#3898D8", "ciano": "#38C8F8", "branco": "#FFFFFF", "laranja_queimado": "#C2410C",
                  "laranja_forte": "#EA580C", "laranja_atencao": "#F88818"},
        "fontes": {"unica": "Montserrat", "pesos": "300 conduz, 800 marca a palavra"},
        "segmentos": {"farmacia": "azul até ciano; laranja só na pílula de atenção",
                      "padaria": "laranja; nunca azul"},
        "feed": {"largura": 1080, "altura": 1350},
    },
    "ctas": {"site": "https://prosystemnet.com/"},
    "regras_compliance": {},  # "24 horas" já bloqueia pelo nicho software
    "canais": {"blog": "https://prosystemnet.com/blog/"},
}


async def _cliente(session, dados: dict, email: str, senha: str) -> Tenant:
    tenant = (await session.execute(select(Tenant).where(Tenant.slug == dados["slug"]))).scalar_one_or_none()
    if tenant is None:
        tenant = Tenant(nome=dados["nome"], slug=dados["slug"], nicho=dados["nicho"], ativo=False)
        session.add(tenant)
        await session.flush()
        session.add(TenantConfig(tenant_id=tenant.id, voz=dados["voz"], identidade_visual=dados["identidade_visual"],
                                 ctas=dados["ctas"], regras_compliance=dados["regras_compliance"],
                                 canais=dados["canais"]))
        print(f"Cliente criado (desativado): {tenant.slug}")
    if (await session.execute(select(User).where(User.email == email))).scalar_one_or_none() is None:
        session.add(User(tenant_id=tenant.id, email=email, nome=dados["nome"], hashed_password=hash_password(senha),
                         role="owner"))
        print(f"Login criado para {tenant.slug}")
    return tenant


async def seed_clientes() -> None:
    env = {k: os.environ.get(k, "").strip() for k in ("ORBIT_ADMIN_EMAIL", "ORBIT_ADMIN_SENHA", "RAFA_EMAIL",
                                                     "RAFA_SENHA", "PROSYSTEM_EMAIL", "PROSYSTEM_SENHA")}
    faltam = [k for k, v in env.items() if not v]
    if faltam:
        raise SystemExit(f"Defina no ambiente: {', '.join(faltam)}")

    async with SessionLocal() as session:
        await _cliente(session, RAFA, env["RAFA_EMAIL"], env["RAFA_SENHA"])
        await _cliente(session, PROSYSTEM, env["PROSYSTEM_EMAIL"], env["PROSYSTEM_SENHA"])

        leticia = (await session.execute(select(Tenant).where(Tenant.slug == "leticia-barros"))).scalar_one()
        admin = (await session.execute(select(User).where(User.email == env["ORBIT_ADMIN_EMAIL"]))).scalar_one_or_none()
        if admin is None:
            session.add(User(tenant_id=leticia.id, email=env["ORBIT_ADMIN_EMAIL"], nome="Jessica",
                             hashed_password=hash_password(env["ORBIT_ADMIN_SENHA"]), role="admin"))
            print("Administradora criada")
        elif admin.role != "admin":
            admin.role = "admin"
            print("Usuário existente virou administradora")
        await session.commit()


if __name__ == "__main__":
    asyncio.run(seed_clientes())
