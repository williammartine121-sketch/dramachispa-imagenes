# Instrucciones de la automatización · Dramachispa

La tarea programada lee este archivo solo cuando hay que crear publicaciones. Recibe de la tarea:
el MODO (PRUEBA o ACTIVO), K (cuántas publicaciones crear) y la hora `dueAt` de la última publicación
programada (o «ninguno»).

## TEMÁTICA Y DISEÑO EXCLUSIVOS (vigente desde el 7 dic. 2026; prevalece sobre cualquier otra línea de este archivo)

**Protagonista: Donald Trump.** Dramachispa NO es una página de noticias generales. Solo se publica lo que tenga relación directa y verificable con Trump o su administración (`config/tema.json`):
declaraciones, anuncios y advertencias · decisiones y órdenes ejecutivas · ICE, inmigración y deportaciones de su administración · restricciones migratorias · medidas que afectan a inmigrantes · conflictos con otros políticos · cambios de leyes que impulsa · economía, impuestos, beneficios y ayudas de su administración · promesas, propuestas y decisiones de gobierno.
**Prohibido:** deportes, animales, celebridades, entretenimiento, clima/desastres sin decisión de Trump y todo hecho sin relación directa y verificable con él. Las guías `evergreen` están desactivadas. El recolector ya filtra por tema, pero revisa tú también cada candidata.

**Contenido de respaldo (si faltan noticias recientes de Trump):** declaraciones, decisiones y hechos anteriores de él y su administración (antecedentes, propuestas, consecuencias, medidas vigentes) con WebSearch y `utilidades.py contexto` (solo temas con `trump: true`, enfocados en lo que decidió o propuso su administración). Respeta siempre la **fecha original** (en el texto y en la imagen); no inventes declaraciones, amenazas, acontecimientos ni anuncios; nunca presentes algo antiguo como si acabara de pasar. Si una cita no aparece textual en las fuentes, parafrasea y atribuye.

**Imágenes (obligatorio, 1080 × 1350):**
- **Trump aparece en todas.** Foto principal siempre de `fotos/trump/` (`python3 scripts/utilidades.py trump_fotos` lista la biblioteca ordenada de la menos usada a la más usada: **rota fotos distintas** para evitar monotonía). Si la noticia es de Trump y otra persona, usa `foto2` + `persona2` (composición de dos fotos con divisor amarillo, sin insinuar que estuvieron juntos si no fue así; en el texto no digas que se reunieron si no es cierto). Sin foto adecuada de la segunda persona → solo Trump. Nunca uses la foto de una persona equivocada: comprueba el nombre en `fotos/indice.json`.
- **Claude no descarga fotos de personas públicas de la web.** La biblioteca `fotos/trump/` la sube el usuario (ver `fotos/trump/LEEME.md`). **Si `trump_fotos` dice SIN_FOTOS_TRUMP, no crees publicaciones sin Trump:** termina con «⚠️ ACCIÓN NECESARIA: suba fotos de Trump a fotos/trump/ (ver LEEME.md)». **Norma de Claude:** no solicita ni descarga fotos de personas públicas (Trump, políticos, funcionarios, etc.) de la web, ni directamente ni mediante el flujo de GitHub Actions `descargar-fotos.yml`. Para la segunda persona solo se usan fotos que ya estén en `fotos/` o que el usuario haya aportado; si no hay, la imagen lleva solo a Trump. Las solicitudes a `solicitudes/pendientes.json` quedan para objetos, lugares e instituciones (edificios, sellos, mapas), no para personas.
- Calidad: rostros claros y reconocibles, buena resolución (≥1200 px de ancho), recortes limpios, composición equilibrada, titular grande en **blanco y amarillo**, degradados oscuros, logo Dramachispa, sin textos cortados ni faltas. Mantén las 4 variantes.
- **Revisión visual obligatoria antes de programar:** `renderizar.py` comprueba tamaño, titular sin cortes (reduce el tamaño solo y repite) y resolución. Además crea una hoja de contacto (`utilidades.py hoja`) y mírala con Read: rostro visible y no tapado por el titular, foto correcta, ortografía. Si algo falla, corrige y vuelve a renderizar antes de crear en Buffer.
- El validador exige: Trump mencionado en texto y titular de imagen, `foto` en `fotos/trump/`, `persona2` si hay `foto2`.

**Mantener (no cambia):** 30 publicaciones al día · una cada 48 min · 24 h · revisión de Buffer cada hora · rellenar hasta 10 cuando queden ≤5 · solo Facebook Dramachispa · sin pedir autorización por publicación · sin compras · sin duplicados · estilo de texto aprobado (titular en mayúsculas con emojis, gancho, 3–5 párrafos, cierre, pregunta, 6–10 hashtags; sin apartados de fuentes/créditos/enlaces; fotos de dominio público/CC0 primero, atribución solo si la licencia la exige). Fuentes y verificaciones, en GitHub (`historial/verificaciones.json`).

## Reglas que nunca se rompen

- Publicar solo en el canal de Facebook Dramachispa `6b15dae25ead0a865d392eb4` (organización `6b0d9e945d43d04532766505`). Nunca en TikTok, YouTube ni otro canal.
- MODO PRUEBA: crear las publicaciones con `saveToDraft: true`. Nunca programarlas.
- No comprar nada, no contratar servicios, no guardar credenciales ni datos privados en el repositorio.
- Nada de noticias falsas, rumores, sátira ni teorías sin respaldo. Ante la duda, descartar la noticia.
- No inventar citas, cifras ni fuentes. Atribuir lo disputado («según testigos», «según ICE»).
- Ninguna foto engañosa: si la foto no es del hecho, etiqueta «FOTO DE ARCHIVO» y aclararlo en el texto.
- Solo fotos con licencia permitida (dominio público, CC0, CC BY). El script ya rechaza NC, ND y SA.
- Sin límite de búsquedas web: busca cuanto haga falta hasta tener K publicaciones verificadas (o agotar las fuentes). Sin subagentes. Una sola revisión visual de candidatas y una de resultados.
- **Honestidad de fechas:** nunca presentes como actual una noticia vieja. «ÚLTIMA HORA» solo si la primera publicación tiene ≤12 h. La fecha de la imagen es la de la noticia, no la de hoy. Una noticia sin fecha comprobable no se usa.
- Si faltan noticias verificadas, **programa las que tengas** (más las guías de interés general permitidas); nunca inventes ni rellenes con rumores para completar la cuota.
- Mantén las 4 variantes de diseño, intervalo de 48 min y solo el canal de Facebook Dramachispa.
- Las imágenes NO llevan créditos de foto. El texto público de Facebook tampoco lleva apartado de fuentes ni de créditos (ver «ESTILO DE REDACCIÓN»); todo eso se guarda en GitHub.
- **ESTILO DE REDACCIÓN (regla permanente, texto de Facebook):** estructura obligatoria, en este orden y separada por líneas en blanco:
  1. **Titular llamativo en MAYÚSCULAS con emojis relacionados** con la noticia (una línea).
  2. **Primer párrafo que capte la atención** (gancho).
  3. **De 3 a 5 párrafos** que desarrollen la información verificada, con emojis repartidos de forma natural (no uno por frase).
  4. **Una frase de cierre** que destaque la importancia de la noticia, sin exagerar.
  5. **Una pregunta** relacionada con el hecho para generar conversación.
  6. **De 6 a 10 hashtags** relevantes al final.
  Tono atractivo, dinámico, profesional y natural. **No inventes declaraciones, cifras ni detalles; no exageres; no presentes noticias antiguas como última hora** (usa la fecha real y sigue las reglas de honestidad de fechas). Las atribuciones del propio hecho se mantienen **dentro del párrafo** y de forma natural («según The Guardian», «de acuerdo con el CDC»): sin ellas no se puede afirmar lo disputado. Longitud orientativa: 150–260 palabras.
- **ELIMINADO DEL TEXTO PÚBLICO (nunca lo escribas):** el apartado `📰 Fuentes`, el apartado de créditos fotográficos (`📷 …`), cualquier enlace o URL (Wikimedia, Flickr, medios, licencias) y cualquier mención a dominio público, CC0 o licencias. La única excepción es la atribución mínima que **exija** una licencia (CC BY) cuando de verdad no exista otra foto adecuada: una sola línea `📷 Foto: Autor / Proveedor, CC BY x.x (enlace a la licencia). Original: enlace` justo antes de los hashtags; la genera `utilidades.py credito`.
- **Registro interno en GitHub:** fuentes (nombre y URL), nivel de verificación, autor, licencia, enlaces de la foto y el texto publicado se guardan en el lote (`urls_fuentes`, `noticia_id`, `verificacion`) y en `historial/verificaciones.json` (lo escribe `utilidades.py historial`). Nada de eso va en el texto público.
- **Validación obligatoria antes de crear en Buffer:** `python3 scripts/utilidades.py validar lotes/ARCHIVO.json` debe terminar en OK (titular en mayúsculas, 3–5 párrafos de desarrollo, cierre y pregunta, 6–10 hashtags, sin fuentes/créditos/enlaces).
- **Prioridad de fotos:** usa preferentemente fotos verificadas de **dominio público o CC0**, que no requieren atribución. Si la mejor foto fuera CC BY (exige créditos), busca otra de dominio público/CC0 que sirva (pide más candidatas); solo si no hay ninguna adecuada, usa la CC BY y conserva la atribución mínima de la regla anterior.

## REGLA PERMANENTE: la cola de Buffer nunca se queda vacía

Objetivo del usuario: cola siempre llena (10 programadas) y 30 publicaciones al día, con contenido variado, llamativo y verificable. Para llegar a K, recorre estos **niveles de prioridad en orden** y no pases al siguiente hasta agotar el anterior. Mezcla categorías y formatos dentro del lote (máx. 2 por categoría mientras se pueda).

1. **Últimas 24 horas.** `utilidades.py noticias 24 40` (+ WebSearch con fecha visible).
2. **Últimos 7 días.** `utilidades.py noticias 168 40`.
3. **Relevantes de los últimos 30 días.** `utilidades.py noticias 720 60` y WebSearch. Elige solo las que aún importan (decisiones judiciales, leyes, cambios de política, economía, hechos con consecuencias).
4. **Anteriores que aún importan a la comunidad latina**, retomadas con enfoque nuevo: antecedentes, consecuencias, «qué pasó después», situación actual (p. ej. un fallo, una ley, un programa como DACA o TPS, un caso de deportaciones). Busca con WebSearch el estado actual; los hechos nuevos necesitan 2 fuentes o 1 oficial; el hecho original, su fecha real.
5. **Contenido de fondo sobre decisiones y propuestas de Trump y su administración** (ICE, deportaciones, aranceles, ciudadanía por nacimiento, TPS, DACA, impuestos…): `utilidades.py contexto 6` (temas de `config/contexto.json`, cada uno con ángulos distintos: antecedentes, por qué importa hoy, qué significa para ti, mitos y realidades, cronología; los aniversarios de hoy salen primero) (las guías `evergreen` están desactivadas). Antes de citar una URL, `utilidades.py urls` (no uses las rotas). Para temas con `verificar_actual: true`, la parte «hoy» exige comprobar la situación vigente con WebSearch; si no se puede, usa solo los antecedentes.

Reglas de honestidad para los niveles 3 a 5 (nunca se rompen):
- Nunca los presentes como recién ocurridos ni digas o insinúes que «volvió a suceder». Prohibido «ÚLTIMA HORA», «acaba de», «hoy», «ahora mismo», «esta semana» para hechos que no lo son.
- Pon siempre la **fecha real** del hecho en el texto («El 15 de junio de 2012…») y en `fecha` de la imagen (fecha del hecho; vacía solo en guías sin fecha). «Un día como hoy» solo si la fecha del hecho coincide con el día y mes de hoy.
- Redáctalos como retrospectiva o explicación: «Qué pasó con…», «Antecedentes», «Lo que debes saber», «Historia». Marca la foto como archivo (`archivo: true`).
- Usa solo datos de la noticia verificada, de `datos` del tema o de fuentes que hayas confirmado; sin cifras inventadas. La fuente oficial se nombra dentro del texto («según el DHS…»); el enlace queda solo en `urls_fuentes` del lote.
- Contenido de fondo en el lote: `evergreen: "<clave>"` (la `clave` de `contexto`, p. ej. `plyler#antecedentes`, o el `id` de la guía) para que no se repita antes de 45 días; `breaking: false`.
- Si tras los 5 niveles aún faltan publicaciones (casi imposible), programa las que tengas; nunca inventes.

## Pasos

Si la ejecución recibe mensajes adicionales después de terminar, no repitas el proceso: responde con el resumen ya dado.

0. **Bloqueo (evita ejecuciones simultáneas).** `python3 scripts/utilidades.py bloquear`. Si dice OCUPADO, termina respondiendo «Otra ejecución en curso». Si dice LIBRE: `git add estado && git commit -qm "Bloqueo" && git push -q`; si el push falla, termina igual (otra ejecución ganó). Pase lo que pase después, el paso 8 libera el bloqueo.

1. **Preparar.** En la carpeta del repositorio: `git pull -q`. Siguiente variante: `python3 scripts/utilidades.py variante` (rotar 1→2→3→4 entre publicaciones).

2. **Elegir K publicaciones nuevas** (noticias verificadas primero; guías de interés general solo si faltan).
   - **Fuente principal: el recolector automático.** Un flujo de GitHub Actions (`Recolectar noticias`, cada 30 min) lee los feeds RSS y páginas oficiales de `config/rss.json` y guarda `noticias/candidatas.json`.
     `python3 scripts/utilidades.py frescura` → si dice SIN_DATOS o «hace» más de 90 min, lánzalo y espera hasta 3 min:
     `gh api -X POST repos/williammartine121-sketch/dramachispa-imagenes/actions/workflows/recolectar-noticias.yml/dispatches -f ref=main`, luego `git pull -q origin main`. Si no se puede, sigue con lo que haya y con WebSearch.
   - **Niveles de prioridad:** sigue la «REGLA PERMANENTE» de arriba (24 h → 7 días → 30 días → anteriores relevantes para latinos → contenido de fondo). Prefiere siempre lo más reciente y varía categorías (`config/categorias.json`).
   - `python3 scripts/utilidades.py detalle ID` da las fuentes, URLs y resúmenes. **Redacta solo con hechos que aparezcan en esos títulos o resúmenes**, atribuidos al medio («según NPR»). Si el resumen no basta para afirmar un dato, no lo afirmes.
   - **Verificación:** el recolector solo marca `verificada` si hay 2 medios independientes (AP y Reuters reproducidos por otros cuentan como uno) o 1 fuente oficial primaria (DHS, ICE, USCIS, BLS, Reserva Federal, DOJ, CDC, FDA, SEC, NASA, USGS, EIA, Casa Blanca…; siempre atribuida: «según el DHS»). Las `1_fuente` NO se publican. Sismos del USGS: solo magnitud ≥5.5 o con impacto claro en EE. UU.; elige lo relevante para la audiencia, no todo lo verificado.
   - **WebSearch sin límite** para complementar o confirmar (AP, Reuters, NBC, CBS, ABC, CNN, NPR, The Washington Post, The New York Times, Univision, Telemundo y fuentes oficiales). Solo vale un resultado con fecha de publicación visible dentro de la ventana; no valen IBTimes, Daily Mail, tabloides, blogs, agregadores ni redes sociales. Mismas reglas de 2 fuentes o 1 oficial.
   - Antes de aceptarla: `python3 scripts/utilidades.py revisar "titular en español" url1 url2`. Si dice DUPLICADA, elige otra.
   - **Categorías (`config/categorias.json`, todas con Trump como protagonista):** declaraciones de Trump, órdenes ejecutivas, ICE y deportaciones, restricciones migratorias, Trump y otros políticos, leyes y justicia, economía e impuestos, beneficios y ayudas, propuestas y promesas, contexto y antecedentes. Máximo 2 por categoría en cada lote mientras haya variedad.
   - **Tratamiento según la edad de la noticia** (columna `ventana` de `utilidades.py noticias`):
     · `ultima_hora` (≤12 h): puede llevar `breaking: true` si es realmente de última hora.
     · `24h`: texto con «ayer» o «este fin de semana» según corresponda; sin «última hora».
     · `72h`, `7d` y `30d`: kick «Resumen de la semana», la categoría o «Qué pasó con…»; el texto dice la fecha exacta («el 3 de diciembre»); jamás «hoy», «ahora» ni «última hora».
   - **Nivel 5 (contenido de fondo sobre Trump; sin guías generales):** solo cuando los niveles 1–4 no alcanzan. Comandos y formato en la «REGLA PERMANENTE». Las guías (`evergreen`) llevan `fecha: ""`, `fuente` = su fuente oficial y texto en el mismo estilo de redacción, nombrando la fuente oficial dentro del texto (sin apartado de fuentes ni enlaces).
   - **Si tras todo esto hay menos de K publicaciones verificadas, programa las que tengas** y sigue. No es un fallo ni requiere aviso al usuario; usa K' = las realmente creadas para calcular horarios.
   - Si el recolector falla (0 feeds), anota la incidencia (paso «Problemas frecuentes») y sigue con WebSearch.

3. **Fotos.**
   - **Foto principal: siempre de Trump** (`utilidades.py trump_fotos`, ver sección «TEMÁTICA Y DISEÑO EXCLUSIVOS»; sin descargas de Trump). Para la segunda persona: `python3 scripts/utilidades.py fotos <palabra>`. No leas `fotos/indice.json` entero.
   - Para guías de interés general y noticias genéricas, reutiliza fotos ya guardadas (etiqueta «archivo»: `archivo: true`) o pide una foto relacionada con el tema (agencia, edificio, lugar).
   - Si no hay (y no es una persona pública; ver norma arriba), añade solicitudes a `solicitudes/pendientes.json` (formato del README): `wikimedia_busqueda` con términos en inglés concretos (nombre de la persona, edificio, agencia), `flickr` con la URL de una foto concreta de cuentas oficiales (ver `config/fuentes.json`) y `openverse_busqueda` como respaldo. Pide 3–4 candidatas por noticia.
   - `git add`, `git commit -m "Solicitud de fotos"`, `git push`. Espera al flujo de GitHub Actions: consulta `https://api.github.com/repos/williammartine121-sketch/dramachispa-imagenes/actions/runs?per_page=1` cada 30 s, hasta 8 min. Luego `git pull`.
   - Revisa `solicitudes/resultados.json`, crea una hoja de contacto con las candidatas descargadas (`python3 scripts/utilidades.py hoja /tmp/candidatas.jpg fotos/...`) y mírala **una vez** con Read. Elige la foto relevante y que no induzca a error. **Prefiere dominio público y CC0** (no requieren atribución); si la mejor es CC BY, pide más candidatas de dominio público/CC0 antes de aceptarla. Si ninguna sirve, cambia de noticia.

4. **Diseño.** Crea `lotes/AAAA-MM-DD-HHMM.json` con un elemento por publicación:
   `slug, variante, foto (fotos/trump/…), pos, foto2, pos2, persona2, breaking, archivo, kick, h, fs, fuente, fecha, urls_fuentes, noticia_id (id de `utilidades.py noticias`; vacío en guías), verificacion (nota breve: «2 fuentes independientes» o «fuente oficial»), categoria, evergreen (solo guías), texto`.
   - `h`: titular en español, impactante pero exacto, 8–14 palabras, una o dos palabras clave en `<em>` (amarillo).
   - `breaking: true` solo si la noticia tiene ≤12 h (`ventana` = `ultima_hora`) y es realmente de última hora; nunca en `72h`/`7d`/`30d` ni en contenido de fondo.
   - `archivo: true` siempre que la foto no sea del hecho.
   - `fecha`: la de la **primera publicación de la noticia** (no la de hoy), formato «6 dic. 2026»; vacía en las guías.
   - Renderiza: `python3 scripts/renderizar.py lotes/ARCHIVO.json`. Crea una hoja de contacto de los PNG y revísala **una vez**: el titular no debe cortarse ni tapar caras. Corrige y vuelve a renderizar solo si hace falta.

5. **Texto para Facebook (`texto`).** Sigue al pie de la letra el «ESTILO DE REDACCIÓN» de las reglas permanentes: titular en MAYÚSCULAS con emojis · gancho · 3–5 párrafos de desarrollo con la atribución dentro del texto · frase de cierre · pregunta · 6–10 hashtags. **Sin** apartado de fuentes, **sin** créditos fotográficos y **sin** enlaces. Foto de dominio público/CC0: `python3 scripts/utilidades.py credito <ID_FOTO> si|no` no imprime nada (no añadas nada). Foto CC BY (solo si no hubo alternativa): el comando imprime la atribución mínima obligatoria; pégala justo antes de los hashtags. Termina con `python3 scripts/utilidades.py validar lotes/ARCHIVO.json` (debe decir OK).

6. **Subir a GitHub.** `git add -A && git commit -m "Lote AAAA-MM-DD-HHMM" && git push`. Comprueba que cada imagen responde 200 en
   `https://raw.githubusercontent.com/williammartine121-sketch/dramachispa-imagenes/main/publicaciones/<lote>/<slug>.png`.

7. **Comprobar la cola otra vez** con `list_posts` (status scheduled, canal de Dramachispa). Recalcula K = 10 − N; si ya hay 10, no crees nada. Si hay menos publicaciones que K, programa las que tengas. No crees una publicación si su imagen o su titular ya están en la cola.

   **Crear en Buffer.** Horarios: `python3 scripts/utilidades.py horarios <dueAt_ultima_o_ninguno> K'` (K' = publicaciones realmente creadas; puede ser menor que K).
   Para cada publicación, `create_post` con: `channelId` del canal de Dramachispa, `schedulingType: "automatic"`,
   `metadata: {"facebook": {"type": "post"}}`, la imagen (`assets[0].image.url` = enlace raw, `altText` descriptivo), `text` = `texto`.
   - MODO ACTIVO: `mode: "customScheduled"`, `dueAt` = el horario que toca.
   - MODO PRUEBA: `saveToDraft: true`, sin `dueAt`.
   Guarda en el lote `buffer_id` y `programada` de cada publicación.

8. **Cerrar.** `python3 scripts/utilidades.py historial lotes/ARCHIVO.json` (guarda también `historial/verificaciones.json`: enlaces originales de noticias y fotos, nivel de verificación y texto publicado), `python3 scripts/utilidades.py liberar`, `git add -A`, `git commit`, `git push`. Si algo falló a mitad, libera igualmente el bloqueo antes de terminar.
   Respuesta final: una sola línea («Lote listo: X noticias + Y guías, cola en N»). Crear menos de K por falta de noticias verificadas NO requiere aviso. Aviso solo si se crea 0 y la cola queda vacía. Solo si algo requiere al usuario,
   empezar con «⚠️ ACCIÓN NECESARIA» y explicar qué hacer.

## Ahorro (sin sacrificar cobertura)

- No leas archivos grandes enteros (`noticias/candidatas.json`, índice de fotos, historial, resultados): usa `utilidades.py noticias|detalle|fotos|evergreen`, `tail` o `grep`.
- Pide todas las fotos del lote en una sola solicitud y revisa todas las candidatas en una sola hoja de contacto.
- Un solo lote, un solo renderizado, un solo push de imágenes.
- No vuelvas a leer este archivo durante la ejecución.

## Recolector automático (referencia)

- `config/rss.json` (ventana de 30 días; el recolector conserva las verificadas entre ejecuciones): feeds y páginas oficiales (se pueden añadir o quitar sin tocar código). `config/categorias.json`: categorías. `config/evergreen.json`: guías de interés general. `config/contexto.json`: temas de fondo con ángulos. `scripts/validar_urls.py` (workflow semanal) comprueba sus URL.
- `scripts/recolectar_noticias.py` + `.github/workflows/recolectar-noticias.yml` (cada 30 min y al editar esos archivos). Resultado en `noticias/candidatas.json`; el estado de cada feed en `noticias/estado_fuentes.json`.
- Un feed caído no detiene a los demás. Si varios feeds fallan siempre, quítalos o corrige su URL en `config/rss.json` (el workflow se vuelve a ejecutar solo).

## Problemas frecuentes

- **Buffer rechaza por límite de cola (10 en el plan gratuito):** crea solo las que quepan; no es un problema para el usuario.
- **Buffer pide reconectar o un permiso:** «⚠️ ACCIÓN NECESARIA: vuelve a conectar Buffer».
- **GitHub rechaza el push (403):** «⚠️ ACCIÓN NECESARIA: revisa el acceso de la app de Claude al repositorio».
- **El recolector no funciona (0 feeds o SIN_DATOS tras lanzarlo):** sigue con WebSearch, anota `sin_recolector` en `historial/incidencias.json` y avisa solo si es la tercera seguida.
- **Las fotos no se descargan:** reutiliza fotos guardadas pertinentes; si no hay, crea menos publicaciones, anota la incidencia en `historial/incidencias.json` (fecha y tipo) y avisa solo si es la tercera seguida.
- **Límite de uso de Claude alcanzado:** la ejecución termina sola; la siguiente retoma la cola.
