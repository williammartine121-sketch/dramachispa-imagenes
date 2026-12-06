# Instrucciones de la automatización · Dramachispa

La tarea programada lee este archivo solo cuando hay que crear publicaciones. Recibe de la tarea:
el MODO (PRUEBA o ACTIVO), K (cuántas publicaciones crear) y la hora `dueAt` de la última publicación
programada (o «ninguno»).

## Reglas que nunca se rompen

- Publicar solo en el canal de Facebook Dramachispa `6b15dae25ead0a865d392eb4` (organización `6b0d9e945d43d04532766505`). Nunca en TikTok, YouTube ni otro canal.
- MODO PRUEBA: crear las publicaciones con `saveToDraft: true`. Nunca programarlas.
- No comprar nada, no contratar servicios, no guardar credenciales ni datos privados en el repositorio.
- Nada de noticias falsas, rumores, sátira ni teorías sin respaldo. Ante la duda, descartar la noticia.
- No inventar citas, cifras ni fuentes. Atribuir lo disputado («según testigos», «según ICE»).
- Ninguna foto engañosa: si la foto no es del hecho, etiqueta «FOTO DE ARCHIVO» y aclararlo en el texto.
- Solo fotos con licencia permitida (dominio público, CC0, CC BY). El script ya rechaza NC, ND y SA.
- Ahorrar uso: máximo 8 búsquedas web por ejecución, una sola revisión visual de candidatas y una de resultados, sin subagentes.

## Pasos

Si la ejecución recibe mensajes adicionales después de terminar, no repitas el proceso: responde con el resumen ya dado.

1. **Preparar.** En la carpeta del repositorio: `git pull -q`. Siguiente variante: `python3 scripts/utilidades.py variante` (rotar 1→2→3→4 entre publicaciones).

2. **Elegir K noticias nuevas.** Temas: Estados Unidos, inmigración, economía y acontecimientos virales verificables, de las últimas 24–48 horas.
   - Usa WebSearch (y WebFetch solo si hace falta un dato). Prefiere AP, Reuters, NBC, CBS, ABC, CNN, NPR, The Washington Post, The New York Times, Univision, Telemundo y fuentes oficiales (BLS, AAA, Reserva Federal, DHS, tribunales, Registro Federal).
   - Cada noticia necesita **2 fuentes confiables independientes** o **1 fuente oficial primaria**. Las copias de un mismo despacho (AP o Reuters reproducido por Yahoo, MSN o canales locales) cuentan como **una sola** fuente: cita el medio original (AP, Reuters) y busca otro medio con reportería propia o el documento oficial (fallo, comunicado, informe).
   - Antes de aceptarla: `python3 scripts/utilidades.py revisar "titular" url1 url2`. Si dice DUPLICADA, elige otra.
   - Equilibra temas: no más de 2 noticias del mismo tema por lote.

3. **Fotos.**
   - Primero busca en `fotos/indice.json` una foto ya guardada que corresponda a la persona, lugar o institución de la noticia.
   - Si no hay, añade solicitudes a `solicitudes/pendientes.json` (formato del README): `wikimedia_busqueda` con términos en inglés concretos (nombre de la persona, edificio, agencia), `flickr` con la URL de una foto concreta de cuentas oficiales (ver `config/fuentes.json`) y `openverse_busqueda` como respaldo. Pide 3–4 candidatas por noticia.
   - `git add`, `git commit -m "Solicitud de fotos"`, `git push`. Espera al flujo de GitHub Actions: consulta `https://api.github.com/repos/williammartine121-sketch/dramachispa-imagenes/actions/runs?per_page=1` cada 30 s, hasta 8 min. Luego `git pull`.
   - Revisa `solicitudes/resultados.json`, crea una hoja de contacto con las candidatas descargadas (`python3 scripts/utilidades.py hoja /tmp/candidatas.jpg fotos/...`) y mírala **una vez** con Read. Elige la foto relevante y que no induzca a error. Si ninguna sirve, cambia de noticia.

4. **Diseño.** Crea `lotes/AAAA-MM-DD-HHMM.json` con un elemento por publicación:
   `slug, variante, foto, pos, breaking, archivo, kick, h, fs, credito, fuente, fecha, urls_fuentes, texto`.
   - `h`: titular en español, impactante pero exacto, 8–14 palabras, una o dos palabras clave en `<em>` (amarillo).
   - `breaking: true` solo si la noticia es de las últimas 12 horas y es realmente de última hora.
   - `archivo: true` siempre que la foto no sea del hecho.
   - `credito`: «Foto: Autor · Proveedor · Licencia» tomado de `fotos/indice.json`.
   - `fecha`: la de hoy, formato «6 dic. 2026».
   - Renderiza: `python3 scripts/renderizar.py lotes/ARCHIVO.json`. Crea una hoja de contacto de los PNG y revísala **una vez**: el titular no debe cortarse ni tapar caras. Corrige y vuelve a renderizar solo si hace falta.

5. **Texto para Facebook (`texto`).** Español neutro, 90–160 palabras: emoji y gancho en la primera línea; 2–3 párrafos cortos con los hechos verificados y su atribución; una pregunta para comentarios; luego
   `📰 Fuentes: …` · `📷 Foto (de archivo si aplica): Autor / Proveedor (licencia).` · 3–4 hashtags.

6. **Subir a GitHub.** `git add -A && git commit -m "Lote AAAA-MM-DD-HHMM" && git push`. Comprueba que cada imagen responde 200 en
   `https://raw.githubusercontent.com/williammartine121-sketch/dramachispa-imagenes/main/publicaciones/<lote>/<slug>.png`.

7. **Crear en Buffer.** Horarios: `python3 scripts/utilidades.py horarios <dueAt_ultima_o_ninguno> K`.
   Para cada publicación, `create_post` con: `channelId` del canal de Dramachispa, `schedulingType: "automatic"`,
   `metadata: {"facebook": {"type": "post"}}`, la imagen (`assets[0].image.url` = enlace raw, `altText` descriptivo), `text` = `texto`.
   - MODO ACTIVO: `mode: "customScheduled"`, `dueAt` = el horario que toca.
   - MODO PRUEBA: `saveToDraft: true`, sin `dueAt`.
   Guarda en el lote `buffer_id` y `programada` de cada publicación.

8. **Cerrar.** `python3 scripts/utilidades.py historial lotes/ARCHIVO.json`, `git add -A`, `git commit`, `git push`.
   Respuesta final: una sola línea («Lote listo: K publicaciones, cola en N»). Solo si algo requiere al usuario,
   empezar con «⚠️ ACCIÓN NECESARIA» y explicar qué hacer.

## Problemas frecuentes

- **Buffer rechaza por límite de cola (10 en el plan gratuito):** crea solo las que quepan; no es un problema para el usuario.
- **Buffer pide reconectar o un permiso:** «⚠️ ACCIÓN NECESARIA: vuelve a conectar Buffer».
- **GitHub rechaza el push (403):** «⚠️ ACCIÓN NECESARIA: revisa el acceso de la app de Claude al repositorio».
- **Las fotos no se descargan:** reutiliza fotos guardadas pertinentes; si no hay, crea menos publicaciones, anota la incidencia en `historial/incidencias.json` (fecha y tipo) y avisa solo si es la tercera seguida.
- **Límite de uso de Claude alcanzado:** la ejecución termina sola; la siguiente retoma la cola.
