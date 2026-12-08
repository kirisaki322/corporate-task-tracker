from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")
    database_url: str = "postgresql+asyncpg://tracker:change-me@127.0.0.1:5432/task_tracker"
    secret_key: SecretStr = SecretStr("")
    debug: bool = False


class TestSettings(Settings):
    __test__ = False
    model_config = SettingsConfigDict(env_file=None, env_prefix="TRACKER_TEST_")
    database_url: str = "sqlite+aiosqlite:///:memory:"
