import os
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    JWT_SECRET_KEY: str = "supersecret"
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRES_SECONDS: int = 3600  # matches your env variable

    DATABASE_URL: str = "postgresql://ekyc_user:password@10.152.1.9:5432/jverify"

    POSTGRES_USER: str = "postgres"
    POSTGRES_PASSWORD: str = "postgres"
    POSTGRES_DB: str = "ekyc_db"
    POSTGRES_HOST: str = "localhost"
    POSTGRES_PORT: str = "5432"
    auth_url: str = os.getenv("IPRS_AUTH_URL")
    iprs_url: str = os.getenv("IPRS_IPRS_URL")
    kra_url: str = "IPRS_KRA_URL"
    JUBIUSER: str = os.getenv("IPRS_USER")
    JUBIPASS: str = os.getenv("IPRS_PASS")

    max_concurrency: int = 5
    log_requests: bool = True

    class Config:
        env_file = ".env"
        case_sensitive = False
        extra = "allow"

settings = Settings()