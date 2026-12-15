from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    jwt_secret_key: str = "development-only-change-this-secret"
    access_token_expire_minutes: int = 720
    cors_origins: str = "http://127.0.0.1:8002,http://localhost:8002"
    upload_dir: str = "./private_uploads"
    max_upload_bytes: int = 10 * 1024 * 1024
    smtp_host: str = ""
    smtp_port: int = 587
    smtp_username: str = ""
    smtp_password: str = ""
    smtp_from: str = ""
    smtp_use_tls: bool = True

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")


settings = Settings()
