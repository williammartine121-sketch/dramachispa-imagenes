# Dramachispa · imágenes

Sistema de producción de imágenes de noticias para la página de Facebook Dramachispa.

## Carpetas

- `fotos/` — fotos con licencia comercial verificada, con `indice.json` (autor, licencia, enlace) para reutilizarlas.
- `solicitudes/` — fotos pendientes de descargar (`pendientes.json`) y resultado de cada intento (`resultados.json`).
- `publicaciones/` — imágenes terminadas (1080 × 1350) y su texto para Facebook.
- `plantillas/` — diseño de las imágenes.
- `historial/noticias.json` — noticias ya publicadas, para evitar duplicados.
- `config/fuentes.json` — proveedores de fotos, pausas entre descargas y licencias permitidas.
- `config/modo.json` — datos fijos del canal y de la cola.
- `lotes/` — diseño y texto de cada lote de publicaciones.
- `assets/fonts/` — fuentes con licencia OFL.
- `noticias/` — `candidatas.json` (noticias recolectadas y verificadas) y `estado_fuentes.json`; lo genera GitHub Actions cada 30 min.
- `config/rss.json`, `config/categorias.json`, `config/evergreen.json` — feeds RSS/oficiales, categorías y guías de interés general.
- `INSTRUCCIONES.md` — pasos que sigue la tarea programada.

## Variantes de diseño

1. Clásica · 2. Banda · 3. Titular arriba · 4. Marco. Se rotan en orden.

## Licencias

Solo se usan fotos de dominio público o CC0 (sin atribución). Se rechazan CC BY, NC, ND y SA. Las imágenes y los textos públicos no llevan créditos; autor, licencia y enlaces se guardan solo en GitHub.

## Descarga de fotos

Al actualizar `solicitudes/pendientes.json`, GitHub Actions ejecuta `scripts/descargar_fotos.py`, verifica la licencia con la API de cada proveedor, respeta sus límites y guarda las fotos en `fotos/`.

## Recolección de noticias

`.github/workflows/recolectar-noticias.yml` ejecuta `scripts/recolectar_noticias.py`: lee los feeds, agrupa los hechos y marca como verificados los que cuentan 2 medios independientes o 1 fuente oficial. Ventana de hasta 7 días; la edad se mide desde la primera publicación.

## Regla permanente: cola siempre llena

`INSTRUCCIONES.md` define cinco niveles de prioridad: noticias de 24 h, de 7 días, de 30 días, antecedentes que aún importan a la comunidad latina y contenido de fondo (`config/contexto.json`, `config/evergreen.json`). Los hechos antiguos siempre con su fecha real y nunca como si acabaran de ocurrir.


## Temática (desde 2026-12-07)

EE. UU., inmigración, frontera y comunidad latina (Trump, ICE, Patrulla Fronteriza, migrantes, leyes, ayudas, empleo, estados). Ver `config/tema.json` y «TEMÁTICA E IMÁGENES» en `INSTRUCCIONES.md`.
