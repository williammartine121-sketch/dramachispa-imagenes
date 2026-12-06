#!/usr/bin/env python3
"""Utilidades de la automatización de Dramachispa.

  horarios ULTIMO_ISO CANTIDAD   -> horas de publicación cada 48 min (zona America/El_Salvador, -06:00)
  revisar "titular" [url ...]    -> avisa si la noticia ya está en el historial
  hoja SALIDA.jpg img1 img2 ...  -> hoja de contacto para revisar varias imágenes de un vistazo
  historial LOTE.json            -> añade al historial las noticias de un lote publicado
  variante                       -> siguiente variante de diseño (rota 1, 2, 3, 4)
  bloquear / liberar             -> evita dos ejecuciones a la vez (bloqueo de 55 min en estado/bloqueo.json)
  fotos palabra1 palabra2 ...    -> busca en fotos/indice.json sin leerlo entero
  credito ID_FOTO [archivo]      -> línea de crédito lista para el texto de Facebook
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


def historial(lote):
    datos = json.loads(pathlib.Path(lote).read_text(encoding="utf-8"))
    hist = json.loads(HIST.read_text(encoding="utf-8")) if HIST.exists() else []
    for p in datos:
        hist.append({"fecha": datetime.now(TZ).isoformat(timespec="minutes"), "titular": re.sub(r"<[^>]+>", "", p["h"]),
                     "fuentes": p.get("urls_fuentes", []), "foto": p["foto"], "variante": p.get("variante"),
                     "buffer_id": p.get("buffer_id"), "programada": p.get("programada")})
    HIST.write_text(json.dumps(hist[-3000:], ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"historial: {len(hist)} noticias")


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


def credito(fid, archivo="si"):
    v = json.loads((RAIZ / "fotos" / "indice.json").read_text(encoding="utf-8"))[fid]
    pref = "📷 Foto de archivo" if archivo in ("si", "true", "1") else "📷 Foto"
    lic = v["licencia"]
    if re.search(r"public domain|dominio|pdm|cc0|government work", lic, re.I):
        print(f"{pref}: {v['autor']} / {NOMBRES.get(v['proveedor'], v['proveedor'])} (dominio público). {v.get('pagina','')}")
    else:
        print(f"{pref}: {v['autor']} / {NOMBRES.get(v['proveedor'], v['proveedor'])}, licencia {lic} ({v.get('url_licencia','')}). Original: {v.get('pagina','')}")


if __name__ == "__main__":
    c, a = sys.argv[1], sys.argv[2:]
    {"horarios": lambda: horarios(a[0], a[1]), "revisar": lambda: revisar(a[0], a[1:]),
     "hoja": lambda: hoja(a[0], a[1:]), "historial": lambda: historial(a[0]), "variante": variante,
     "bloquear": bloquear, "liberar": liberar, "fotos": lambda: fotos(a), "credito": lambda: credito(a[0], *(a[1:2] or ["si"]))}[c]()
