from pydantic_settings import BaseSettings, SettingsConfigDict
from dotenv import find_dotenv


class GeneralSettings(BaseSettings):
    LANGCHAIN_TRACING_V2: bool
    LANGCHAIN_API_KEY: str
    LANGCHAIN_PROJECT: str
    LANGSMITH_ENDPOINT: str

    MODEL_PROVIDER: str
    MODEL_TEMPERATURE: str

    OPENAI_API_KEY: str
    OPENAI_MODEL: str

    OLLAMA_BASE_URL: str = "http://localhost:11434"
    OLLANA_MODEL: str
    
    BRAVE_PATH: str

    model_config = SettingsConfigDict(
        env_file=find_dotenv(filename=".env", usecwd=True),
        env_file_encoding="utf-8",
        extra="ignore",
    )


general_settings = GeneralSettings()
