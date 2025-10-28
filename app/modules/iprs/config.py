import os
from pydantic_settings import BaseSettings

class IPRSSettings(BaseSettings):
    auth_url: str = os.getenv("IPRS_AUTH_URL")
    iprs_url: str = os.getenv("IPRS_IPRS_URL")
    kra_url: str = os.getenv("IPRS_KRA_URL")
    username: str = os.getenv("IPRS_USER")
    password: str = os.getenv("IPRS_PASS")

    max_concurrency: int = int(os.getenv("IPRS_MAX_CONCURRENCY"))
    log_requests: bool = os.getenv("IPRS_LOG_REQUESTS").lower() == "true"

    class Config:
        env_file = ".env"
        case_sensitive = False
        extra = "allow"

settings = IPRSSettings()
