from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    anthropic_api_key: str = ""
    headless: bool = True
    sportybet_base_url: str = "https://sportybet.com/ng/"
    request_timeout_seconds: int = 90

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}


settings = Settings()
