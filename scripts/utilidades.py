#!/usr/bin/env python3
"""Utilidades de la automatización de Dramachispa.

  horarios ULTIMO_ISO CANTIDAD   -> horas de publicación cada 48 min (zona America/El_Salvador, -06:00)
  revisar "titular" [url ...]    -> avisa si la noticia ya está en el historial
  hoja SALIDA.jpg img1 img2 ...  -> hoja de contacto para revisar varias imágenes de un vistazo
  historial LOTE.json            -> añade al historial las noticias de un lote publicado
  variante                       -> siguiente variante de diseño (rota 1, 2, 3, 4)
  bloquear / liberar             -> evita dos ejecuciones a la vez (bloqueo de 55 min en estado/bloqueo.json)
  fotos palabra1 palabra2 ...    -> busca en fotos/indice.json sin leerlo entero
  credito ID_FOTO                -> comprueba que la foto no exige atribución (si la exige, error: buscar otra)
  auditar                        -> lista fotos del índice con atribución obligatoria (no usar)
  noticias [horas] [max] [cat]   -> lista compacta de noticias VERIFICADAS de noticias/candidatas.json (horas: 24, 168 o 720 = 30 días)
  detalle ID                     -> fuentes, URLs y resúmenes de una noticia candidata (para redactar sin inventar)
  evergreen [cantidad]           -> guías de interés general disponibles (config/evergreen.json), sin repetir
  contexto [cantidad]            -> temas de fondo (inmigración, ICE, leyes, economía, historia) con ángulo nuevo y aniversarios de hoy
  urls                           -> URL de guías y temas de fondo que NO respondieron (no citarlas)
  frescura                       -> hace cuánto se recolectaron las noticias y cuántos feeds funcionaron
"""
import json, re, sys, pathlib, unicodedata
from datetime import datetime, timedelta, timezone

RAIZ = pathlib.Path(__file__).resolve().parent.parent
HIST = RAIZ / "historial" / "noticias.json"
TZ = timezone(timedelta(hours=-6))
INTERVALO = timedelta(minutes=48)
MARGEN = timedelta(minutes=20)


def horarios(ultimo, cantidad):
    ahora = datetime.now(TZ)
    base = datetime.fromisoformat(ultimo).astimezone(TZ) if ultimo not in ("", "ninguno", "none") else None
    t = max(base + INTERVALO, ahora + MARGEN) if base else ahora + MARGEN
    t = t.replace(second=0, microsecond=0)
    for _ in range(int(cantidad)):
        print(t.isoformat())
        t += INTERVALO


def normalizar(s):
    s = unicodedata.normalize("NFKD", re.sub(r"<[^>]+>", "", s.lower()))
    s = "".join(c for c in s if not unicodedata.combining(c))
    vacias = {"de", "la", "el", "los", "las", "en", "a", "y", "que", "un", "una", "por", "con", "del", "al", "se", "su", "para"}
    return {w for w in re.findall(r"[a-z0-9$.%]+", s) if w not in vacias and len(w) > 2}


def revisar(titular, urls):
    hist = json.loads(HIST.read_text(encoding="utf-8")) if HIST.exists() else []
    t = normalizar(titular)
    for h in hist[-600:]:
        mismo_url = set(urls) & set(h.get("fuentes", []))
        parecido = len(t & normalizar(h["titular"])) / max(1, len(t | normalizar(h["titular"])))
        if mismo_url or parecido >= 0.45:
            print(f"DUPLICADA ({h['fecha']}): {h['titular']}")
            return
    print("NUEVA")


def hoja(salida, imagenes):
    from PIL import Image, ImageDraw
    ims = [Image.open(i).convert("RGB") for i in imagenes]
    ims = [i.resize((int(i.width * 360 / i.height), 360)) for i in ims]
    cols = 4
    filas = [ims[k:k + cols] for k in range(0, len(ims), cols)]
    ancho = max(sum(i.width for i in f) + 10 * len(f) for f in filas)
    lienzo = Image.new("RGB", (ancho, len(filas) * 400), "white")
    d = ImageDraw.Draw(lienzo)
    n = 0
    for r, f in enumerate(filas):
        x = 0
        for i in f:
            lienzo.paste(i, (x, r * 400))
            d.text((x + 6, r * 400 + 366), pathlib.Path(imagenes[n]).name[:48], fill="black")
            x += i.width + 10; n += 1
    lienzo.save(salida, quality=80)
    print(salida)


VERIF = RAIZ / "historial" / "verificaciones.json"


def _registro_verificacion(p):
    """Registro permanente (en GitHub) de enlaces originales y verificación de una publicación.
    Los enlaces ya NO van en el texto de Facebook: se guardan aquí."""
    fid = pathlib.Path(p["foto"]).stem
    idx = json.loads((RAIZ / "fotos" / "indice.json").read_text(encoding="utf-8")) if (RAIZ / "fotos" / "indice.json").exists() else {}
    f = idx.get(fid, {})
    cand = {}
    if p.get("noticia_id") and NOT.exists():
        cand = next((c for c in json.loads(NOT.read_text(encoding="utf-8")).get("noticias", []) if c.get("id") == p["noticia_id"]), {})
    return {"fecha": datetime.now(TZ).isoformat(timespec="minutes"),
            "titular": re.sub(r"<[^>]+>", "", p["h"]), "slug": p.get("slug"), "buffer_id": p.get("buffer_id"),
            "programada": p.get("programada"), "noticia_id": p.get("noticia_id"),
            "verificacion": {"nivel": cand.get("nivel") or p.get("verificacion"), "verificada": cand.get("verificada"),
                             "primera_publicacion": cand.get("primera_publicacion"),
                             "fuentes": [{"medio": x.get("medio"), "tipo": x.get("tipo"), "url": x.get("url"),
                                          "publicado": x.get("publicado")} for x in cand.get("fuentes", [])] or p.get("urls_fuentes", []),
                             "nota": p.get("verificacion")},
            "urls_fuentes": p.get("urls_fuentes", []),
            "foto": {"id": fid, "archivo": p["foto"], "autor": f.get("autor"), "licencia": f.get("licencia"),
                     "url_licencia": f.get("url_licencia"), "pagina_original": f.get("pagina"), "proveedor": f.get("proveedor")},
            "texto_facebook": p.get("texto")}


def historial(lote):
    datos = json.loads(pathlib.Path(lote).read_text(encoding="utf-8"))
    hist = json.loads(HIST.read_text(encoding="utf-8")) if HIST.exists() else []
    verif = json.loads(VERIF.read_text(encoding="utf-8")) if VERIF.exists() else []
    for p in datos:
        hist.append({"fecha": datetime.now(TZ).isoformat(timespec="minutes"), "titular": re.sub(r"<[^>]+>", "", p["h"]),
                     "fuentes": p.get("urls_fuentes", []), "foto": p["foto"], "variante": p.get("variante"),
                     "categoria": p.get("categoria"), "evergreen": p.get("evergreen"),
                     "buffer_id": p.get("buffer_id"), "programada": p.get("programada")})
        verif = [v for v in verif if not (v.get("buffer_id") and v["buffer_id"] == p.get("buffer_id"))]
        verif.append(_registro_verificacion(p))
    HIST.write_text(json.dumps(hist[-3000:], ensure_ascii=False, indent=1), encoding="utf-8")
    VERIF.write_text(json.dumps(verif[-3000:], ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"historial: {len(hist)} noticias · verificaciones: {len(verif)}")


def variante():
    hist = json.loads(HIST.read_text(encoding="utf-8")) if HIST.exists() else []
    ultima = next((h["variante"] for h in reversed(hist) if h.get("variante")), 0)
    print(ultima % 4 + 1)


BLOQ = RAIZ / "estado" / "bloqueo.json"
NOMBRES = {"wikimedia": "Wikimedia Commons", "flickr": "Flickr", "openverse": "Openverse"}


def bloquear():
    if BLOQ.exists():
        inicio = datetime.fromisoformat(json.loads(BLOQ.read_text())["inicio"])
        if datetime.now(TZ) - inicio < timedelta(minutes=55):
            print(f"OCUPADO desde {inicio.isoformat(timespec='minutes')}"); sys.exit(3)
    BLOQ.parent.mkdir(exist_ok=True)
    BLOQ.write_text(json.dumps({"inicio": datetime.now(TZ).isoformat(timespec="seconds")}))
    print("LIBRE: bloqueo creado (haz commit y push ya; si el push falla, otra ejecución ganó: termina)")


def liberar():
    if BLOQ.exists():
        BLOQ.unlink()
    print("bloqueo liberado")


def fotos(palabras):
    idx = json.loads((RAIZ / "fotos" / "indice.json").read_text(encoding="utf-8"))
    ps = [normalizar(w) for w in palabras]
    for k, v in idx.items():
        texto = normalizar(" ".join([k, v.get("titulo", ""), " ".join(v.get("etiquetas", []))]))
        if all(p & texto for p in ps if p):
            print(f"{k} | {v['archivo']} | {v['licencia']} | {v.get('titulo','')[:60]}")


def _autor(a):
    """Limpia el autor para el texto: sin «(talk)», sin duplicados ni «Unknown»."""
    a = re.sub(r"\s*\((talk|discusión)[^)]*\)", "", a or "", flags=re.I).strip()
    a = re.sub(r"(?i)unknown (author|photographer)\s*(unknown (author|photographer))?", "autor desconocido", a).strip(" /")
    return a or "autor desconocido"


def licencia_libre(lic):
    """True solo si la licencia NO exige atribución (dominio público, CC0, PDM, obra del gobierno de EE. UU.)."""
    n = (lic or "").lower().replace("-", " ")
    if re.search(r"\b(by|nc|nd|sa|attribution|all rights reserved|fair use)\b", n):
        return False
    return bool(re.search(r"public domain|dominio p|\bpdm\b|\bcc0\b|government work|no known copyright", n))


def credito(fid, archivo="si"):
    """REGLA PERMANENTE: el texto público NO lleva créditos ni enlaces. Solo se aceptan fotos de dominio público / CC0
    (sin atribución). Si la foto exige atribución (CC BY u otra), termina con error: hay que buscar otra foto."""
    v = json.loads((RAIZ / "fotos" / "indice.json").read_text(encoding="utf-8"))[fid]
    if not licencia_libre(v.get("licencia", "")):
        print(f"RECHAZADA: {fid} tiene licencia «{v.get('licencia')}» y exige atribución. Busca otra foto de dominio público o CC0.")
        sys.exit(1)


def auditar_fotos():
    """Lista las fotos del índice cuya licencia exige atribución (no deben usarse)."""
    idx = json.loads((RAIZ / "fotos" / "indice.json").read_text(encoding="utf-8"))
    malas = [k for k, v in idx.items() if not licencia_libre(v.get("licencia", ""))]
    for k in malas:
        print(f"{k} | {idx[k].get('licencia')}")
    print(f"{len(malas)} fotos con atribución obligatoria de {len(idx)}")


def validar(lote):
    """Comprueba el ESTILO DE REDACCIÓN del texto de Facebook de cada publicación del lote."""
    datos = json.loads(pathlib.Path(lote).read_text(encoding="utf-8"))
    malos = 0
    for p in datos:
        if p.get("validar") is False:
            continue
        t = p.get("texto", ""); errs = []
        bloques = [b.strip() for b in t.strip().split("\n\n") if b.strip()]
        hashtags = bloques[-1] if bloques else ""
        n_h = len(re.findall(r"#\w+", hashtags))
        if not (6 <= n_h <= 10) or not all(w.startswith("#") for w in hashtags.split()):
            errs.append(f"hashtags {n_h} (deben ser 6-10, en el último bloque)")
        cuerpo = bloques[:-1]
        if re.search(r"📷|Foto:|Photo:", t):
            errs.append("el texto público no puede llevar créditos fotográficos (📷)")
        if len(cuerpo) < 7:
            errs.append("faltan bloques: titular, gancho, 3-5 de desarrollo, cierre y pregunta")
        else:
            letras = re.sub(r"[^A-Za-zÁÉÍÓÚÜÑáéíóúüñ]", "", cuerpo[0])
            if len(letras) < 15 or letras != letras.upper() or "\n" in cuerpo[0]:
                errs.append("el titular debe ser una línea en MAYÚSCULAS")
            if not re.search(r"[\U0001F300-\U0001FAFF☀-➿]", cuerpo[0]):
                errs.append("el titular necesita emojis")
            desarrollo = len(cuerpo) - 4  # titular, gancho, cierre, pregunta
            if not 3 <= desarrollo <= 5:
                errs.append(f"{desarrollo} párrafos de desarrollo (deben ser 3-5)")
            if "¿" not in cuerpo[-1] or "?" not in cuerpo[-1]:
                errs.append("el último bloque antes de los hashtags debe ser la pregunta (¿…?)")
        # Temática (config/tema.json) y honestidad de la foto
        if not p.get("muestra"):
            if re.search(r"(?i)\b(nfl|nba|mlb|grammy|oscar|tibur[oó]n|celebridad|cantante|f[uú]tbol)\b", t.split("\n")[0]):
                errs.append("tema fuera de línea (deportes/entretenimiento/animales)")
            if "archivo" not in p:
                errs.append("falta `archivo` (true si la foto no es del hecho real; la imagen lleva «FOTO DE ARCHIVO»)")
            if p.get("archivo") is False and re.search(r"(?i)foto de archivo|imagen de archivo", t):
                errs.append("el texto dice «de archivo» pero archivo=false")
        publico = t
        if re.search(r"https?://|www\.|\b\w+\.(com|org|net|gov|edu)\b|commons\.", publico, re.I):
            errs.append("hay enlaces o dominios en el texto público")
        if re.search(r"📰|Fuentes?:|Créditos?|dominio público|\bCC0\b|\bCC BY|Creative Commons|Wikimedia|Flickr|Openverse|licencia|Original:", publico, re.I):
            errs.append("apartado de fuentes/créditos/licencia en el texto público")
        # Licencia de la foto: debe existir en el índice y no exigir atribución
        if not p.get("muestra") and p.get("foto"):
            try:
                idx = json.loads((RAIZ / "fotos" / "indice.json").read_text(encoding="utf-8"))
                fid = pathlib.Path(p["foto"]).stem
                reg = idx.get(fid) or next((v for v in idx.values() if v.get("archivo") == p["foto"]), None)
                if reg is None:
                    errs.append(f"la foto {p['foto']} no está en fotos/indice.json (licencia sin verificar)")
                elif not licencia_libre(reg.get("licencia", "")):
                    errs.append(f"foto con licencia «{reg.get('licencia')}» que exige atribución: usa dominio público o CC0")
            except Exception as e:
                errs.append(f"no se pudo verificar la licencia de la foto: {e}")
        if errs:
            malos += 1
            print(f"✗ {p.get('slug')}: " + "; ".join(errs))
    print("OK" if not malos else f"{malos} publicaciones con errores")
    sys.exit(1 if malos else 0)


NOT = RAIZ / "noticias" / "candidatas.json"


def _cand():
    if not NOT.exists():
        print("SIN_DATOS: aún no hay noticias/candidatas.json (ejecuta el workflow «Recolectar noticias»)"); sys.exit(4)
    return json.loads(NOT.read_text(encoding="utf-8"))


def _edad(x):
    return (datetime.now(timezone.utc) - datetime.fromisoformat(x["primera_publicacion"]).astimezone(timezone.utc)).total_seconds() / 3600


def _ventana(h):
    return "ultima_hora" if h <= 12 else "24h" if h <= 24 else "72h" if h <= 72 else "7d" if h <= 168 else "30d"


def noticias(horas="168", maximo="40", cat=None):
    d = _cand()
    lim = float(horas)
    print(f"# generado {d['generado']} · feeds {d['feeds_ok']}/{d['feeds_total']} · verificadas {d['verificadas']} (ventana máx {lim:.0f} h)")
    n = 0
    usados = set()
    for h in (json.loads(HIST.read_text(encoding="utf-8")) if HIST.exists() else []):
        usados.update(h.get("fuentes", []))
    for x in sorted(d["noticias"], key=lambda z: z["primera_publicacion"], reverse=True):
        edad = _edad(x)
        if not x["verificada"] or edad > lim or (cat and cat.lower() not in x["categoria"].lower()):
            continue
        if any(f["url"] in usados for f in x["fuentes"]):
            continue
        print(f"{x['id']} | {x['primera_publicacion'][:10]} | {edad:>5.1f} h | {_ventana(edad):<11} | {x['nivel']:<9} | {x['categoria']:<18} | {x['titular_en'][:110]} | {', '.join(f['medio'] for f in x['fuentes'])}")
        n += 1
        if n >= int(maximo):
            break
    if n == 0:
        print("NINGUNA verificada en esa ventana")


def detalle(nid):
    for x in _cand()["noticias"]:
        if x["id"] == nid:
            print(json.dumps(x, ensure_ascii=False, indent=1)); return
    print("no encontrada")


def evergreen(cantidad="5"):
    cfg = json.loads((RAIZ / "config" / "evergreen.json").read_text(encoding="utf-8"))
    hist = json.loads(HIST.read_text(encoding="utf-8")) if HIST.exists() else []
    ultimo = {h["evergreen"]: h["fecha"] for h in hist if h.get("evergreen")}
    ahora = datetime.now(TZ)
    libres = []
    for g in cfg["guias"]:
        if not g.get("en_tematica"):
            continue  # solo guías dentro de la temática (inmigración, fraudes, ayudas, impuestos)
        u = ultimo.get(g["id"])
        dias = (ahora - datetime.fromisoformat(u)).days if u else 10**6
        if dias >= cfg["repetir_cada_dias"]:
            libres.append((dias, g))
    libres.sort(key=lambda t: -t[0])
    print(f"# máx. {cfg['max_por_lote']} guías por lote; se ofrecen las que llevan más tiempo sin usarse")
    for _, g in libres[: int(cantidad)]:
        print(json.dumps(g, ensure_ascii=False))
    if not libres:
        print("NINGUNA guía disponible (todas usadas hace menos de %d días)" % cfg["repetir_cada_dias"])


def contexto(cantidad="6"):
    cfg = json.loads((RAIZ / "config" / "contexto.json").read_text(encoding="utf-8"))
    hist = json.loads(HIST.read_text(encoding="utf-8")) if HIST.exists() else []
    ultimo = {h["evergreen"]: h["fecha"] for h in hist if h.get("evergreen")}
    hoy = datetime.now(TZ)
    filas = []
    for t in cfg["temas"]:
        if not t.get("en_tematica"):
            continue  # solo temas dentro de la temática
        f = datetime.fromisoformat(t["fecha_hecho"]) if t.get("fecha_hecho") else None
        aniv = None
        if f:
            try:
                prox = f.replace(year=hoy.year, tzinfo=TZ)
            except ValueError:
                prox = None
            if prox is not None:
                d = (prox.date() - hoy.date()).days
                aniv = d if -3 <= d <= 3 else None
        for ang in cfg["angulos"]:
            if ang in t.get("angulos_no", []):
                continue
            clave = f"{t['id']}#{ang}"
            u = ultimo.get(clave)
            dias = (hoy - datetime.fromisoformat(u)).days if u else 10**6
            if dias >= cfg["repetir_cada_dias"]:
                filas.append((aniv is None, dias * -1, t, ang, aniv))
    filas.sort(key=lambda r: (r[0], r[1]))
    print("# prioridad: aniversarios de ±3 días, luego lo menos usado. Un tema por lote como máximo por ángulo; varía temas.")
    vistos, n = set(), 0
    for _, _, t, ang, aniv in filas:
        if t["id"] in vistos:
            continue
        vistos.add(t["id"])
        nota = f" ANIVERSARIO (en {aniv} días; fecha real {t['fecha_hecho']})" if aniv is not None else ""
        print(json.dumps({"clave": f"{t['id']}#{ang}", "angulo": ang, "tema": t["tema"], "kick": t["kick"], "fecha_hecho": t.get("fecha_hecho", ""),
                          "fecha_texto": t.get("fecha_texto", ""), "verificar_actual": t.get("verificar_actual", False),
                          "datos": t["datos"], "fuente": t["fuente"], "url": t["url"], "nota": nota.strip()}, ensure_ascii=False))
        n += 1
        if n >= int(cantidad):
            break
    if n == 0:
        print("NINGÚN tema disponible (todos usados hace menos de %d días)" % cfg["repetir_cada_dias"])


def urls():
    f = RAIZ / "noticias" / "estado_urls.json"
    if not f.exists():
        print("SIN_DATOS: aún no se han validado las URL"); return
    rotas = {u: v for u, v in json.loads(f.read_text(encoding="utf-8"))["urls"].items() if not v["ok"]}
    for u, v in rotas.items():
        print(f"ROTA {v['id']} {u} ({v['codigo']})")
    print(f"{len(rotas)} URL rotas")


def frescura():
    d = _cand()
    edad = (datetime.now(timezone.utc) - datetime.fromisoformat(d["generado"])).total_seconds() / 60
    print(f"recolectado hace {edad:.0f} min · feeds {d['feeds_ok']}/{d['feeds_total']} · verificadas {d['verificadas']}")


if __name__ == "__main__":
    c, a = sys.argv[1], sys.argv[2:]
    {"horarios": lambda: horarios(a[0], a[1]), "revisar": lambda: revisar(a[0], a[1:]),
     "hoja": lambda: hoja(a[0], a[1:]), "historial": lambda: historial(a[0]), "variante": variante,
     "bloquear": bloquear, "liberar": liberar, "fotos": lambda: fotos(a), "credito": lambda: credito(a[0], *(a[1:2] or ["si"])), "auditar": auditar_fotos, "validar": lambda: validar(a[0]),
     "noticias": lambda: noticias(*a), "detalle": lambda: detalle(a[0]), "evergreen": lambda: evergreen(*a), "contexto": lambda: contexto(*a), "urls": urls, "frescura": frescura}[c]()
