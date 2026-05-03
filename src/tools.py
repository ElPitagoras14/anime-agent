from dataclasses import asdict, is_dataclass
from datetime import datetime
from enum import Enum
from ani_scrapy.core import (
    AnimeInfo,
    DownloadLinkInfo,
    EpisodeDownloadInfo,
    SearchAnimeInfo,
    BaseScraper,
)
from ani_scrapy.providers.animeav1.constants import (
    SUPPORTED_SERVERS as ANIMEAV1_SUPPORTED_SERVERS,
)
from ani_scrapy.providers.animeflv.constants import (
    SUPPORTED_SERVERS as ANIMEFLV_SUPPORTED_SERVERS,
)
from ani_scrapy.providers.jkanime.constants import (
    SUPPORTED_SERVERS as JKANIME_SUPPORTED_SERVERS,
)
from ani_scrapy import AnimeAV1Scraper, AnimeFLVScraper, AsyncBrowser, JKAnimeScraper
from langchain.tools import tool

from config import general_settings

BRAVE_PATH = general_settings.BRAVE_PATH


def get_browser() -> AsyncBrowser | None:
    if BRAVE_PATH:
        return AsyncBrowser(executable_path=BRAVE_PATH)
    return None


class Provider(Enum):
    ANIMEFLV = "animeflv"
    ANIMEAV1 = "animeav1"
    JKANIME = "jkanime"


SUPPORTED_SERVERS = {
    Provider.ANIMEFLV: ANIMEFLV_SUPPORTED_SERVERS,
    Provider.ANIMEAV1: ANIMEAV1_SUPPORTED_SERVERS,
    Provider.JKANIME: JKANIME_SUPPORTED_SERVERS,
}


def serialize(obj):
    if is_dataclass(obj):
        return {k: serialize(v) for k, v in asdict(obj).items()}
    elif isinstance(obj, dict):
        return {k: serialize(v) for k, v in obj.items()}
    elif isinstance(obj, list):
        return [serialize(v) for v in obj]
    elif isinstance(obj, Enum):
        return obj.value
    elif isinstance(obj, datetime):
        return obj.isoformat()
    else:
        return obj


def _get_scraper(
    provider: Provider | None, external_browser: AsyncBrowser = None
) -> BaseScraper:
    if provider is None:
        provider = Provider.ANIMEAV1
    return {
        Provider.ANIMEFLV: AnimeFLVScraper,
        Provider.ANIMEAV1: AnimeAV1Scraper,
        Provider.JKANIME: JKAnimeScraper,
    }[provider](external_browser=external_browser)


async def search_anime_helper(
    scraper: BaseScraper, query: str, provider: Provider | None
) -> list[SearchAnimeInfo]:
    return await scraper.search_anime(query)


async def get_anime_info_helper(
    scraper: BaseScraper, anime_id: str, provider: Provider | None
) -> AnimeInfo:
    return await scraper.get_anime_info(anime_id, include_episodes=True)


async def get_download_links_helper(
    scraper: BaseScraper, anime_id: str, episode_id: int, provider: Provider | None
) -> EpisodeDownloadInfo:
    table_download = await scraper.get_table_download_links(anime_id, episode_id)
    iframe_download = await scraper.get_iframe_download_links(anime_id, episode_id)

    download_links = []
    if type(table_download) is EpisodeDownloadInfo:
        download_links.extend(table_download.download_links)
    if type(iframe_download) is EpisodeDownloadInfo:
        download_links.extend(iframe_download.download_links)

    effective_provider = provider if provider else Provider.ANIMEAV1
    supported_servers = SUPPORTED_SERVERS[effective_provider]
    filtered_download_links = []
    for download_link in download_links:
        if download_link.server in supported_servers:
            filtered_download_links.append(download_link)
    result = EpisodeDownloadInfo(
        episode_number=episode_id, download_links=filtered_download_links
    )
    return result


async def get_file_download_link_helper(
    scraper: BaseScraper, download_info: DownloadLinkInfo, provider: Provider | None
) -> str:
    return await scraper.get_file_download_link(download_info)


@tool
async def search_anime(
    query: str, provider: Provider | None = None
) -> list[SearchAnimeInfo]:
    """
    Busca anime que contiene 'query' en su nombre o título. Úsala siempre antes de otras tools
    para obtener el anime_id correcto — nunca inventes un id.

    El campo 'id' es el que debes pasar a get_anime_info.

    Args:
        query (str): Nombre o título del anime (completo o parcial).
        provider (Provider | None, optional): Provider de la API.
    """

    browser = get_browser()
    if browser:
        async with browser as b:
            scraper = _get_scraper(provider, b)
            async with scraper as s:
                result = await search_anime_helper(s, query, provider)
    else:
        scraper = _get_scraper(provider)
        async with scraper as s:
            result = await search_anime_helper(s, query, provider)
    return result


@tool
async def get_anime_info(anime_id: str, provider: Provider | None = None) -> AnimeInfo:
    """
    Obtiene metadata completa de un anime: géneros, episodios totales,
    estado (en emisión o finalizado), relacionados y fecha del próximo episodio.

    Úsala cuando el usuario pregunte por información general, sinopsis,
    cantidad de episodios, si tiene segunda temporada o cuándo sale el siguiente.

    Args:
        anime_id (str): ID del anime. Obtenido de search_anime.
        provider (Provider | None, optional): Provider de la API.
    """
    browser = get_browser()
    if browser:
        async with browser as b:
            scraper = _get_scraper(provider, b)
            async with scraper as s:
                result = await get_anime_info_helper(s, anime_id, provider)
    else:
        scraper = _get_scraper(provider)
        async with scraper as s:
            result = await get_anime_info_helper(s, anime_id, provider)
    return serialize(result)


@tool
async def get_download_links(
    anime_id: str, episode_id: int, provider: Provider | None = None
) -> EpisodeDownloadInfo:
    """
    Obtiene los servidores descarga de un episodio específico.
    Devuelve lista de servidores disponibles de acuerdo al provider.

    Úsala cuando el usuario quieras obtener los enlaces de los servidores de descarga de un episodio.
    Llama primero a search_anime si no tienes el anime_id.

    Si el usuario especifica un provider, inclúyelo en el argumento provider.
    Esto evita que se intente descargar de otro provider.

    Args:
        anime_id (str): ID del anime. Obtenido de search_anime.
        episode_id (str): ID posicional del episodio. Si el anime tiene un episodio 0 entonces su ID es 0.
        provider (Provider | None, optional): Provider de la API.
    """
    browser = get_browser()
    if browser:
        async with browser as b:
            scraper = _get_scraper(provider, b)
            async with scraper as s:
                result = await get_download_links_helper(
                    s, anime_id, episode_id, provider
                )
    else:
        scraper = _get_scraper(provider)
        async with scraper as s:
            result = await get_download_links_helper(s, anime_id, episode_id, provider)

    return result


@tool
async def get_file_download_link(
    download_info: DownloadLinkInfo, provider: Provider | None = None
) -> str:
    """
    Resuelve la URL directa de descarga a partir de un servidor y URL
    obtenidos de get_download_links. Requiere browser — puede tardar varios segundos.

    AVISA al usuario antes de llamar esta tool que puede tardar unos segundos.
    Úsala solo si el usuario quiere el link directo, no solo los servidores disponibles.

    Args
        download_info (DownloadLinkInfo): Objeto con el servidor y URL obtenidos de get_download_links.
        provider (Provider | None, optional): Provider de la API.
    """
    browser = get_browser()
    if browser:
        async with browser as b:
            scraper = _get_scraper(provider, b)
            try:
                async with scraper as s:
                    result = await get_file_download_link_helper(
                        s, download_info, provider
                    )
                if result is None:
                    return f"ERROR: No se pudo resolver el enlace con el provider {provider.value if provider else 'None'}"
                return result
            except Exception as e:
                return f"ERROR: Fallo con el provider {provider.value if provider else 'None'}: {str(e)}"
    else:
        scraper = _get_scraper(provider)
        try:
            async with scraper as s:
                result = await get_file_download_link_helper(s, download_info, provider)
            if result is None:
                return f"ERROR: No se pudo resolver el enlace con el provider {provider.value if provider else 'None'}"
            return result
        except Exception as e:
            return f"ERROR: Fallo con el provider {provider.value if provider else 'None'}: {str(e)}"


ALL_TOOLS = [
    search_anime,
    get_anime_info,
    get_download_links,
    get_file_download_link,
]
