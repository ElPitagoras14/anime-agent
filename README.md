# Anime Agent

Agente de IA para buscar información de anime y obtener enlaces de descarga. Interfaz de chat construida con Chainlit y LangGraph.

## Características

- **Búsqueda de anime** por nombre o título
- **Información detallada**: géneros, episodios, estado, sinopsis, relacionados
- **Enlaces de descarga** con múltiples servidores
- **Persistencia de conversación** con SQLite
- **Soporte para múltiples modelos**: OpenAI y Ollama

## Arquitectura

```mermaid
graph TB
    User["Usuario"] -->|HTTP| Chainlit["Chainlit<br/>Frontend"]
    Chainlit -->|Mensajes| Agent["LangGraph Agent"]
    Agent -->|Tool Calls| Tools["Tools"]
    Tools -->|Scraping| Scrapers["ani-scrapy<br/>animeflv<br/>animeav1<br/>jkanime"]
    Agent -->|Checkpoints| DB[(SQLite)]
    Agent -->|API| LLM["OpenAI / Ollama"]
```

## Requisitos

- Python 3.13+
- [uv](https://github.com/astral-sh/uv) (gestor de paquetes)
- Ollama (opcional, si usas modelos locales)
- Brave Browser (opcional, para scraping avanzado)

## Instalación

```bash
# Crear entorno virtual e instalar dependencias
uv sync
```

## Configuración

Copia el archivo de ejemplo de configuración:

```bash
cp .env.example .env
```

Edita `.env` con tus credenciales:

```env
# LangSmith (opcional, para tracing)
LANGCHAIN_TRACING_V2=true
LANGCHAIN_API_KEY=your_langchain_api_key
LANGCHAIN_PROJECT=anime-agent
LANGSMITH_ENDPOINT=https://api.smith.langchain.com

# Modelo: "openai" o "ollama"
MODEL_PROVIDER=ollama
MODEL_TEMPERATURE=0

# OpenAI (si usas MODEL_PROVIDER=openai)
OPENAI_API_KEY=your_openai_key
OPENAI_MODEL=gpt-4o-mini

# Ollama (si usas MODEL_PROVIDER=ollama)
OLLAMA_BASE_URL=http://localhost:11434
OLLANA_MODEL=llama3.2

# Ruta a Brave Browser (opcional)
BRAVE_PATH=/usr/bin/brave-browser
```

## Uso

```bash
cd src
uv run chainlit run app.py
```

El servidor estará disponible en `http://localhost:8000`.

## Docker

```bash
# Construir y ejecutar
docker compose up --build

# El servicio estará en http://localhost:8000
```

## Herramientas Disponibles

| Herramada | Descripción |
|-----------|-------------|
| `search_anime` | Busca anime por nombre |
| `get_anime_info` | Obtiene información (géneros, episodios, sinopsis) |
| `get_download_links` | Lista servidores de descarga por episodio |
| `get_file_download_link` | Resuelve URL directa de descarga |

## Tech Stack

- **Chainlit** - Interfaz de chat
- **LangGraph** - Orquestación del agente
- **ani-scrapy** - Scraping de sitios de anime
- **SQLite** - Persistencia de checkpoints
- **Pydantic** - Validación de configuración