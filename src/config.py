from pydantic_settings import BaseSettings, SettingsConfigDict
from dotenv import find_dotenv


class GeneralSettings(BaseSettings):
    OPENAI_API_KEY: str
    LANGCHAIN_TRACING_V2: str
    LANGCHAIN_API_KEY: str
    LANGCHAIN_PROJECT: str
    LANGSMITH_ENDPOINT: str

    APP_MODEL: str = "gpt-5-nano"
    APP_TEMPERATURE: float = 0.5
    APP_PROVIDER: str = "openai"

    model_config = SettingsConfigDict(
        env_file=find_dotenv(filename=".env", usecwd=True),
        env_file_encoding="utf-8",
        extra="ignore",
    )


general_settings = GeneralSettings()
