from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    openai_api_key: str = Field(default="", validation_alias="OPENAI_API_KEY")
    openai_model: str = Field(default="gpt-4o", validation_alias="OPENAI_MODEL")

    @property
    def model_name(self) -> str:
        return f"openai:{self.openai_model}"

    def validate_api_key(self) -> None:
        if not self.openai_api_key.strip():
            raise ValueError(
                "OPENAI_API_KEY fehlt. Bitte setze den Key in der .env-Datei "
                "(siehe .env.example)."
            )


def get_settings() -> Settings:
    return Settings()
