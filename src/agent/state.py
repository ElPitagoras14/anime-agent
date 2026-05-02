from typing import Annotated
from langgraph.graph import add_messages
from pydantic import BaseModel, Field
from langchain_core.messages import BaseMessage

from .tools import Provider

PROVIDER_FALLBACK = [Provider.ANIMEFLV, Provider.ANIMEAV1, Provider.JKANIME]


class AgenState(BaseModel):
    messages: Annotated[list[BaseMessage], add_messages] = Field(default_factory=list)
    current_provider: str = Field(
        default=PROVIDER_FALLBACK[0].value,
        description="Provider activo en este ciclo del grafo",
    )
    providers_tried: list[Provider] = Field(
        default_factory=list,
        description="Providers que se han intentado - evita reintentos duplicados",
    )
    last_error: str | None = Field(
        default=None,
        description="Último ScraperError capturado. None = éxito",
    )
    tool_name: str | None = Field(
        default=None,
        description="Nombre de la tool a ejecutar en este ciclo del grafo",
    )
    tool_call_id: str | None = Field(
        default=None,
        description="ID de la llamada a la tool a ejecutar en este ciclo del grafo",
    )
    tool_args: dict | None = Field(
        default=None,
        description="Argumentos de la tool a ejecutar en este ciclo del grafo sin el campo 'provider' (se inyecta desde estado)",
    )
    forced_provider: str | None = Field(
        default=None,
        description="Si el usuario especificó un provider, no se hace retry con otros",
    )
