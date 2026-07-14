from decimal import Decimal

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env")

    secret_key: str = "painel-comercial-dev-secret-change-in-prod"
    access_token_expire_minutes: int = 60 * 12
    jwt_algorithm: str = "HS256"
    database_url: str = "sqlite:///./painel.db"
    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"
    default_page_size: int = 20
    max_page_size: int = 100
    default_weekly_goal: Decimal = Decimal("15000.00")
    default_monthly_goal: Decimal = Decimal("60000.00")
    app_name: str = "Painel Comercial API"
    app_version: str = "2.0.0"
    auto_migrate: bool = True
    run_seed_on_startup: bool = False


settings = Settings()

