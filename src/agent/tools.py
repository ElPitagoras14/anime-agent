from enum import Enum
from ani_scrapy.core import AnimeInfo, SearchAnimeInfo
from ani_scrapy import AnimeAV1Scraper, AnimeFLVScraper, JKAnimeScraper
from langchain.tools import tool


class Provider(Enum):
    ANIMEFLV = "animeflv"
    ANIMEAV1 = "animeav1"
    JKANIME = "jkanime"


@tool
def search_anime(query: str, provider: Provider | None = None) -> list[SearchAnimeInfo]:
    """
    Busca anime por nombre o título (completo o parcial). Úsala siempre antes de otras tools
    para obtener el anime_id correcto — nunca inventes un id.

    El campo 'id' es el que debes pasar a get_anime_info.

    Args:
        query (str): Nombre o título del anime (completo o parcial).
        provider (Provider | None, optional): Provider de la API.
    """

    pass


@tool
def get_anime_info(anime_id: str, provider: Provider | None = None) -> AnimeInfo:
    """
    Obtiene metadata completa de un anime: géneros, episodios totales,
    estado (en emisión o finalizado), relacionados y fecha del próximo episodio.

    Úsala cuando el usuario pregunte por información general, sinopsis,
    cantidad de episodios, si tiene segunda temporada o cuándo sale el siguiente.

    Args:
        anime_id (str): ID del anime. Obtenido de search_anime.
        provider (Provider | None, optional): Provider de la API.
    """
    pass


TOOL_REGISTRY = {
    "search_anime": lambda s, args: s.search_anime(args["query"]),
    "get_anime_info": lambda s, args: s.get_anime_info(args["anime_id"]),
}


def _get_scraper(provider: str):
    return {
        Provider.ANIMEFLV: AnimeFLVScraper,
        Provider.ANIMEAV1: AnimeAV1Scraper,
        Provider.JKANIME: JKAnimeScraper,
    }[provider]()


def run_tool(tool_name: str, args: dict) -> dict | list | str:
    provider = args.pop("provider")
    scraper = _get_scraper(provider)
    result = TOOL_REGISTRY[tool_name](scraper, args)

    if hasattr(result, "model_dump"):
        return result.model_dump()
    if isinstance(result, list):
        return [x.model_dump() if hasattr(x, "model_dump") else x for x in result]
    return result


ALL_TOOLS = [
    search_anime,
    get_anime_info,
]
