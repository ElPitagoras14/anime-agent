# Bienvenido a Anime Agent

Hola! Soy tu asistente de anime impulsado por IA. Puedo ayudarte a buscar anime, obtener información detallada, conseguir enlaces de descarga y resolver URLs directas de descarga.

## ¿Qué puedes hacer?

Con este asistente puedes:
- **Buscar anime** por nombre o título en múltiples proveedores
- **Obtener información detallada** de un anime: géneros, número de episodios, estado (en emisión/finalizado), sinopsis, animes relacionados y fecha del próximo episodio
- **Conseguir enlaces de descarga** para episodios específicos de distintos servidores
- **Resolver enlaces directos de descarga** a partir de los enlaces de servidor

## Proveedores disponibles

Actualmente la aplicación soporta 3 proveedores de anime, cada uno con sus propios servidores de descarga:

| Proveedor | Identificador | Servidores de descarga soportados |
|-----------|---------------|------------------------------------|
| AnimeFLV | `animeflv` | SW, YourUpload |
| JKAnime | `jkanime` | Streamwish, Mediafire |
| AnimeAV1 | `animeav1` | PDrain, UPNShare |

El proveedor predeterminado es **AnimeAV1** (`animeav1`).

## ¿Cómo filtrar por proveedor?

Puedes especificar el proveedor que deseas usar en tus consultas en lenguaje natural. El asistente interpretará tu solicitud y usará el proveedor indicado.

Ejemplos de cómo filtrar:
- "Busca 'Naruto' en jkanime"
- "Dame los enlaces de descarga de One Piece episodio 100 usando animeflv"
- "Información de Attack on Titan usando animeav1"

**Importante**: Cada proveedor tiene sus propios identificadores únicos de anime (incompatibles entre proveedores). Si cambias de proveedor, debes volver a ejecutar la búsqueda de anime para obtener el identificador correcto.

## Ejemplos de peticiones

Aquí tienes algunos ejemplos de lo que puedes preguntar:

### Búsqueda de anime
- "Dame los resultados para la búsqueda de animes que contienen 'stone'"
- "Busca 'Boku no Hero Academia'"
- "Encuentra animes de 'dragon ball'"

### Información de anime
- "Cuántos episodios tiene la última temporada de 'Boku no Hero Academia'?"
- "Dame la sinopsis de 'Attack on Titan'"
- "¿Está finalizado el anime 'One Piece'?"
- "¿Cuándo sale el próximo episodio de 'Dr Stone'?"

### Enlaces de descarga
- "Dame los enlaces de descarga del episodio 1 de 'Naruto'"
- "Quiero descargar el episodio 50 de 'One Piece', qué servidores hay?"
- "Enlaces de descarga para el episodio 10 de 'Jujutsu Kaisen'"

### Resolver enlaces directos
- "Dame el enlace directo de descarga del episodio 1 de 'Naruto' desde SW"
- "Resuelve el enlace directo de Mediafire para el episodio 5"

## Notas importantes
- Las consultas a JKAnime pueden ser más lentas, ya que requieren el uso de un navegador (Playwright)
- Para resolver enlaces directos de descarga también se requiere un navegador, lo que puede tardar varios segundos
- Si no especificas un proveedor, se usará AnimeAV1 por defecto
