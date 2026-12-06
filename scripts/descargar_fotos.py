#!/usr/bin/env python3
"""Descarga fotos con licencia comercial verificada desde varias fuentes.

Lee solicitudes/pendientes.json, verifica la licencia de cada foto con la API
oficial de su proveedor, descarga solo las permitidas y las guarda en fotos/
junto con sus datos de crédito. Mantiene fotos/indice.json para reutilizarlas.

Fuentes: Wikimedia Commons, Flickr (oEmbed) y Openverse.
Respeta los límites de cada proveedor (pausas y cabecera Retry-After).
"""
import json, re, sys, time, pathlib, urllib.request, urllib.parse, urllib.error

RAIZ = pathlib.Path(__file__).resolve().parent.parent
CFG = json.loads((RAIZ / "config" / "fuentes.json").read_text(encoding="utf-8"))
UA = CFG["user_agent"]
FOTOS = RAIZ / "fotos"; FOTOS.mkdir(exist_ok=True)
INDICE = FOTOS / "indice.json"
PEND = RAIZ / "solicitudes" / "pendientes.json"
REG = RAIZ / "solicitudes" / "resultados.json"
_ultimo = {}


def esperar(proveedor):
    pausa = CFG["proveedores"][proveedor]["pausa_segundos"]
    t = _ultimo.get(proveedor, 0) + pausa - time.time()
    if t > 0:
        time.sleep(t)
    _ultimo[proveedor] = time.time()


def pedir(url, proveedor, binario=False, intentos=4):
    for n in range(intentos):
        esperar(proveedor)
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                data = r.read()
                return data if binario else json.loads(data.decode("utf-8"))
        except urllib.error.HTTPError as e:
            if e.code in (429, 503) and n < intentos - 1:
                espera = int(e.headers.get("Retry-After", "30") or 30)
                print(f"  {proveedor}: {e.code}, espero {espera}s", flush=True)
                time.sleep(min(espera, 120))
                continue
            raise


def licencia_permitida(nombre):
    n = (nombre or "").lower().replace("-", " ")
    if any(re.search(r"\b" + re.escape(x) + r"\b", n) for x in CFG["licencias_prohibidas"]):
        return False
    return any(re.search(p, n) for p in CFG["licencias_permitidas"])


def limpiar_html(s):
    t = re.sub(r"<[^>]+>", "", s or "")
    t = next((l.strip() for l in t.splitlines() if l.strip()), "")
    return t[:90]


def wikimedia(ref):
    titulo = ref if ref.startswith("File:") else "File:" + ref
    q = urllib.parse.urlencode({"action": "query", "titles": titulo, "prop": "imageinfo",
                                "iiprop": "url|extmetadata|size", "iiurlwidth": "2048", "format": "json"})
    d = pedir("https://commons.wikimedia.org/w/api.php?" + q, "wikimedia")
    p = next(iter(d["query"]["pages"].values()))
    ii = p["imageinfo"][0]; m = ii["extmetadata"]
    g = lambda k: limpiar_html(m.get(k, {}).get("value", ""))
    return {"url_imagen": ii.get("thumburl") or ii["url"], "licencia": g("LicenseShortName"),
            "url_licencia": g("LicenseUrl"), "autor": g("Artist") or g("Credit"),
            "pagina": ii.get("descriptionurl"), "titulo": p["title"]}


def flickr(ref):
    q = urllib.parse.urlencode({"format": "json", "url": ref})
    d = pedir("https://www.flickr.com/services/oembed/?" + q, "flickr")
    m = re.search(r"/photos/([^/]+)/(\d+)", ref)
    url = d.get("url")
    # Intenta el tamaño grande (_k, 2048 px) desde la página de tamaños.
    try:
        esperar("flickr")
        req = urllib.request.Request(f"https://www.flickr.com/photos/{m.group(1)}/{m.group(2)}/sizes/k/",
                                     headers={"User-Agent": UA})
        html = urllib.request.urlopen(req, timeout=60).read().decode("utf-8", "ignore")
        k = re.search(r"https://live\.staticflickr\.com/\d+/" + m.group(2) + r"_[a-z0-9]+_k\.jpg", html)
        if k:
            url = k.group(0)
    except Exception as e:
        print("  flickr: sin tamaño grande:", e)
    return {"url_imagen": url, "licencia": d.get("license", ""), "url_licencia": d.get("license_url", ""),
            "autor": d.get("author_name", ""), "pagina": d.get("web_page", ref), "titulo": d.get("title", "")}


def openverse(ref):
    d = pedir(f"https://api.openverse.org/v1/images/{ref}/", "openverse")
    lic = f"CC {d['license'].upper()} {d.get('license_version','')}".strip()
    if d["license"] in ("pdm", "cc0"):
        lic = "Public Domain Mark" if d["license"] == "pdm" else "CC0"
    return {"url_imagen": d["url"], "licencia": lic, "url_licencia": d.get("license_url", ""),
            "autor": d.get("creator", ""), "pagina": d.get("foreign_landing_url", ""), "titulo": d.get("title", "")}


FUENTES = {"wikimedia": wikimedia, "flickr": flickr, "openverse": openverse}


def buscar_wikimedia(texto, n):
    """Devuelve hasta n títulos de archivos de Commons (la licencia se verifica después, al descargar)."""
    q = urllib.parse.urlencode({"action": "query", "list": "search", "srsearch": texto + " filetype:bitmap",
                                "srnamespace": "6", "srlimit": max(n * 3, 10), "format": "json"})
    d = pedir("https://commons.wikimedia.org/w/api.php?" + q, "wikimedia")
    return [r["title"] for r in d["query"]["search"]][: n * 2]


def buscar_openverse(texto, n):
    """Devuelve hasta n identificadores de Openverse con licencia comercial (CC BY, CC0, PDM)."""
    q = urllib.parse.urlencode({"q": texto, "license": "by,cc0,pdm", "page_size": max(n * 3, 10),
                                "mature": "false"})
    d = pedir("https://api.openverse.org/v1/images/?" + q, "openverse")
    ids = [r["id"] for r in d.get("results", []) if not r.get("width") or r["width"] >= 1200]
    return ids[:n]


def main():
    pendientes = json.loads(PEND.read_text(encoding="utf-8")) if PEND.exists() else []
    indice = json.loads(INDICE.read_text(encoding="utf-8")) if INDICE.exists() else {}
    resultados = json.loads(REG.read_text(encoding="utf-8")) if REG.exists() else []
    quedan = []
    expandidas = []
    for s in pendientes:
        if s["proveedor"] in ("openverse_busqueda", "wikimedia_busqueda"):
            prov = s["proveedor"].split("_")[0]
            buscar = buscar_openverse if prov == "openverse" else buscar_wikimedia
            try:
                encontrados = buscar(s["ref"], s.get("n", 3))
                resultados.append({"id": s["id"], "estado": "busqueda", "encontrados": len(encontrados)})
                for k, ref in enumerate(encontrados, 1):
                    expandidas.append({"id": f"{s['id']}-{k}", "proveedor": prov, "ref": ref,
                                       "etiquetas": s.get("etiquetas", [])})
            except Exception as e:
                print(f"{s['id']}: búsqueda fallida: {e}")
                resultados.append({"id": s["id"], "estado": "error_busqueda", "motivo": str(e)[:200]})
        else:
            expandidas.append(s)
    for s in expandidas:
        fid, prov, ref = s["id"], s["proveedor"], s["ref"]
        if fid in indice:
            print(f"{fid}: ya está guardada, se reutiliza"); continue
        print(f"{fid}: {prov} {ref}", flush=True)
        try:
            meta = FUENTES[prov](ref)
            if not licencia_permitida(meta["licencia"]):
                resultados.append({"id": fid, "estado": "rechazada", "motivo": f"licencia {meta['licencia']}", **s})
                print(f"  rechazada: {meta['licencia']}"); continue
            meta["autor"] = limpiar_html(meta.get("autor", "")) or CFG["proveedores"][prov]["nombre"]
            datos = pedir(meta["url_imagen"], prov, binario=True)
            if not datos[:3] == b"\xff\xd8\xff" and not datos[:8] == b"\x89PNG\r\n\x1a\n":
                raise ValueError("la respuesta no es una imagen")
            ext = ".png" if datos[:4] == b"\x89PNG" else ".jpg"
            (FOTOS / f"{fid}{ext}").write_bytes(datos)
            meta.update({"archivo": f"fotos/{fid}{ext}", "proveedor": prov, "ref": ref,
                         "etiquetas": s.get("etiquetas", []), "descargada": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                         "credito": f"Foto: {meta['autor']} / {CFG['proveedores'][prov]['nombre']} ({meta['licencia']})"})
            indice[fid] = meta
            resultados.append({"id": fid, "estado": "descargada", "licencia": meta["licencia"]})
            print(f"  descargada: {meta['licencia']} · {len(datos)//1024} KB")
        except Exception as e:
            print(f"  error: {e}")
            s["intentos"] = s.get("intentos", 0) + 1
            if s["intentos"] < 5:
                quedan.append(s)
            resultados.append({"id": fid, "estado": "error", "motivo": str(e)[:200]})
    INDICE.write_text(json.dumps(indice, ensure_ascii=False, indent=1), encoding="utf-8")
    PEND.write_text(json.dumps(quedan, ensure_ascii=False, indent=1), encoding="utf-8")
    REG.write_text(json.dumps(resultados[-300:], ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
