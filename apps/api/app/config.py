from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    ENVIRONMENT: str = "development"
    DATABASE_URL: str = "sqlite+aiosqlite:///./dev.db"
    JWT_SECRET: str = "dev-secret-change-in-production"
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRE_MINUTES: int = 60 * 24
    GEMINI_API_KEY: str = ""
    CORS_ORIGINS: str = "http://localhost:3000"
    RESEND_API_KEY: str = ""
    EMAIL_FROM: str = "Orbit <onboarding@resend.dev>"
    RESEND_WEBHOOK_SECRET: str = ""
    PUBLIC_API_URL: str = "http://localhost:8000"
    INSTAGRAM_LOCATION_ID: str = ""  # id da página do Facebook com endereço, usada como local dos posts
    ENABLE_SCHEDULER: bool = False
    ENCRYPTION_KEY: str = "SV3ckJiDIf0XnoXjm-CJt6qXS3Ia-6S69PKds0L8sX4="
    META_APP_ID: str = ""
    META_APP_SECRET: str = ""
    META_REDIRECT_URI: str = "http://localhost:8000/integracoes/instagram/callback"
    FRONTEND_URL: str = "http://localhost:3000"
    GOOGLE_CLIENT_ID: str = ""
    GOOGLE_CLIENT_SECRET: str = ""
    GOOGLE_REDIRECT_URI: str = "http://localhost:8000/integracoes/google-business/callback"
    GROQ_API_KEY: str = ""
    TAVILY_API_KEY: str = ""
    OPENAI_API_KEY: str = ""
    OPENAI_RADAR_MODEL: str = "gpt-4.1-mini"
    # APIs públicas (lista public-apis, 11/11/2026). Todas opcionais: sem chave, o recurso fica desligado.
    PEXELS_API_KEY: str = ""
    PIXABAY_API_KEY: str = ""
    NEWSDATA_API_KEY: str = ""
    GOOGLE_API_KEY: str = ""  # PageSpeed Insights e Safe Browsing (mesma chave do Google Cloud)
    BITLY_TOKEN: str = ""
    REMOVEBG_API_KEY: str = ""
    BLOG_SFTP_HOST: str = ""
    BLOG_SFTP_PORT: int = 22
    BLOG_SFTP_USER: str = ""
    BLOG_SFTP_PASSWORD: str = ""
    BLOG_SFTP_PATH: str = ""
    # Domínio do site que mora nessa hospedagem: a checagem do site e a conferência "artigo no ar" só leem
    # o SFTP para o cliente com este domínio (os outros clientes não têm site nessa hospedagem).
    BLOG_SFTP_DOMINIO: str = "advogadaleticiabarros.com.br"


settings = Settings()
