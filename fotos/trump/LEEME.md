# Biblioteca de fotos de Donald Trump

Desde el 7 dic. 2026 **todas las imágenes de Dramachispa llevan a Donald Trump**. Para que la automatización las genere,
esta carpeta necesita fotos con licencia verificada (dominio público —p. ej. fotos oficiales de la Casa Blanca o del gobierno federal—, CC0 o CC BY).

Cómo añadir fotos:
1. Sube los archivos `.jpg` a `fotos/trump/` (ancho mínimo 1200 px, rostro nítido y centrado, sin marcas de agua).
2. Registra cada una en `fotos/trump/indice.json`:
   `"trump-2025-01": {"archivo": "fotos/trump/trump-2025-01.jpg", "licencia": "Public domain", "autor": "…", "pagina": "URL original", "descripcion": "Trump en el Despacho Oval, 2025", "pos": "center 18%"}`
3. Para composiciones con otra persona, sube su foto a `fotos/` (con índice en `fotos/indice.json`).

Regla: si no hay fotos aquí, la automatización NO publica imágenes sin Trump; avisa con «⚠️ ACCIÓN NECESARIA».
Claude no descarga fotos de personas públicas de la web: las aporta el usuario.
