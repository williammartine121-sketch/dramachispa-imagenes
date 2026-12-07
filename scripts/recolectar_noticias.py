#!/usr/bin/env python3
"""Recolecta noticias (solo las de EE. UU., inmigración, frontera y comunidad latina, ver config/tema.json) de feeds RSS/Atom (config/rss.json), las agrupa por hecho y marca cuáles están verificadas.

Uso:  python3 scripts/recolectar_noticias.py [--salida noticias/candidatas.json] [--local carpeta_con_xml]

Reglas de verificación (las mismas de INSTRUCCIONES.md):
  - «oficial»: la noticia viene de una fuente primaria (config/rss.json, tipo "oficial").
  - «2_fuentes»: al menos 2 medios independientes cuentan el mismo hecho. Los despachos de AP o Reuters
    reproducidos por varios medios cuentan como UNA sola fuente (grupo "ap" / "reuters").
  - «1_fuente»: una sola fuente de medio; NO está verificada y no debe publicarse.

Salida (noticias/candidatas.json): noticias de los últimos N días (ventana_dias = 30). Las verificadas se conservan
  entre ejecuciones (los feeds solo guardan unos días). La edad (ultima_hora <=12 h · 24h · 72h · 7d · 30d) la calcula
  utilidades.py desde primera_publicacion, para no presentar como reciente algo viejo. Solo biblioteca estándar; un feed caído no detiene al resto.
"""
import argparse, concurrent.futures as cf, hashlib, html, json, pathlib, re, sys, unicodedata
import urllib.request, xml.etree.ElementTree as ET
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime

RAIZ = pathlib.Path(__file__).resolve().parent.parent
CFG = json.loads((RAIZ / "config" / "rss.json").read_text(encoding="utf-8"))
CATS = json.loads((RAIZ / "config" / "categorias.json").read_text(encoding="utf-8"))
UA = json.loads((RAIZ / "config" / "fuentes.json").read_text(encoding="utf-8")).get("user_agent", "DramachispaNews/1.0")
TEMA = json.loads((RAIZ / "config" / "tema.json").read_text(encoding="utf-8"))
AHORA = datetime.now(timezone.utc)


def _contiene(texto, claves):
    for c in claves:  # clave con espacio final = palabra completa
        patron = r"(?<![a-z])" + re.escape(c.strip()) + (r"(?![a-z])" if c.endswith(" ") else "")
        if re.search(patron, texto):
            return True
    return False


def es_tema(titulo, resumen="", tipo="medio", feed=None):
    """Temática de Dramachispa (config/tema.json): EE. UU., inmigración, frontera y comunidad latina.
    Pasa si el título/resumen toca el núcleo temático (Trump, inmigración, ICE, frontera, latinos, ayudas, impuestos, empleo…);
    o si viene de un feed nacional de EE. UU. (política, economía, justicia, estados) y no es deporte/farándula/animales.
    Los feeds «mundo» solo pasan si el hecho tiene relación migratoria. Se excluyen deportes, celebridades, etc."""
    t = " " + (titulo + " " + (resumen or "")[:300]).lower() + " "
    nucleo = _contiene(t, TEMA["nucleo"])
    if _contiene(t, TEMA["excluir_si_contiene"]) and not _contiene(" " + titulo.lower() + " ", ["trump", "immigra", "migrant", "deport", "border"]):
        return False
    if nucleo:
        return True
    if feed is None or feed["id"] in TEMA["feeds_mundo_ids"]:
        return False
    return feed["categoria"] in TEMA["feeds_ee_uu_generales"]

VACIAS = set("""the a an and or of to in on at for with from by as is are was were be been it its this that these those
after before over under into out up down new says say said will would could should may might has have had not no more
than about amid against how why what who when where which their his her they them he she we you our your us u.s. us
trump news video watch live update updates report reports""".split())


def norm_tokens(s):
    s = unicodedata.normalize("NFKD", html.unescape(s or "").lower())
    s = "".join(c for c in s if not unicodedata.combining(c))
    return {w for w in re.findall(r"[a-z0-9]+", s) if len(w) > 2 and w not in VACIAS}


def limpiar(txt, n=420):
    t = re.sub(r"<[^>]+>", " ", html.unescape(txt or ""))
    t = re.sub(r"\s+", " ", t).strip()
    return t[:n]


def fecha(txt):
    if not txt:
        return None
    txt = txt.strip()
    try:
        d = parsedate_to_datetime(txt)
    except Exception:
        try:
            d = datetime.fromisoformat(txt.replace("Z", "+00:00"))
        except Exception:
            return None
    if d.tzinfo is None:
        d = d.replace(tzinfo=timezone.utc)
    return d.astimezone(timezone.utc)


def tag(el, *nombres):
    for h in el.iter():
        if h.tag.split("}")[-1] in nombres:
            return h
    return None


def parsear(xml_bytes, feed):
    raiz = ET.fromstring(xml_bytes)
    items = [e for e in raiz.iter() if e.tag.split("}")[-1] in ("item", "entry")]
    salida = []
    for it in items[: CFG.get("max_items_por_feed", 40)]:
        def t(*n):
            e = next((h for h in it if h.tag.split("}")[-1] in n), None)
            return (e.text or "").strip() if e is not None and e.text else ""
        titulo = limpiar(t("title"), 300)
        url = t("link")
        if not url:  # Atom: <link href="...">
            for h in it:
                if h.tag.split("}")[-1] == "link" and h.get("href"):
                    url = h.get("href"); break
        pub = fecha(t("pubDate", "published", "updated", "date"))
        resumen = limpiar(t("description", "summary", "content", "encoded"))
        if titulo.upper().startswith("APOD"):  # imagen astronómica del día: no es noticia
            continue
        if titulo and url and pub:
            salida.append({"titulo": titulo, "url": url.strip(), "publicado": pub, "resumen": resumen})
    return salida


def bajar(feed):
    """Prueba la URL principal y, si falla, las «alternativas» del feed (config/rss.json)."""
    ultimo = None
    for url in [feed["url"]] + feed.get("alternativas", []):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/rss+xml, application/atom+xml, application/xml, text/xml, */*"})
            with urllib.request.urlopen(req, timeout=25) as r:
                datos = r.read(3_000_000)
            ET.fromstring(datos)  # debe ser XML válido
            return datos
        except Exception as e:
            ultimo = e
    raise ultimo


def grupo_de(feed, it):
    base = (it["titulo"] + " " + it["resumen"][:200]).lower()
    if "associated press" in base or re.search(r"\(ap\)", base) or base.startswith("ap "):
        return "ap"
    if "reuters" in base[:200]:
        return "reuters"
    return feed["id"].split("-")[0]  # npr, cbs, abc, nbc, cnn, wapo, nyt, bbc ... un grupo por medio


def categoria_de(feed, it):
    texto = " " + (it["titulo"] + " " + it["resumen"][:160]).lower() + " "
    for cat, claves in CATS["palabras_clave"].items():
        for c in claves:  # la clave con espacio final exige palabra completa («ice » no coincide con «justice»)
            patron = r"(?<![a-z])" + re.escape(c.strip()) + (r"(?![a-z])" if c.endswith(" ") else "")
            if re.search(patron, texto):
                return cat
    return feed["categoria"]


def agrupar(items):
    """Agrupa por similitud de títulos (>=3 palabras clave en común y >=50 % del título más corto)."""
    clusters = []
    for it in sorted(items, key=lambda x: x["publicado"]):
        toks = it["_tok"]
        mejor = None
        for c in clusters:
            comun = len(toks & c["_tok"])
            if comun >= 3 and comun / max(1, min(len(toks), len(c["_tok"]))) >= 0.5:
                mejor = c; break
        if mejor:
            mejor["items"].append(it); mejor["_tok"] |= toks
        else:
            clusters.append({"items": [it], "_tok": set(toks)})
    return clusters


def ventana(horas):
    return "ultima_hora" if horas <= 12 else "24h" if horas <= 24 else "72h" if horas <= 72 else "7d" if horas <= 168 else "30d"


def construir(todos, urls_hist):
    limite = CFG.get("ventana_dias", 30) * 24
    out = []
    for c in agrupar(todos):
        its = c["items"]
        # una fuente por grupo independiente (el primero publicado)
        por_grupo = {}
        for it in its:
            por_grupo.setdefault(it["grupo"], it)
        fuentes = list(por_grupo.values())
        if any(f["url"] in urls_hist for f in its):
            continue
        primera = min(f["publicado"] for f in its)
        edad = (AHORA - primera).total_seconds() / 3600
        if edad > limite or edad < -1:
            continue
        oficial = any(f["tipo"] == "oficial" for f in fuentes)
        nivel = "oficial" if oficial else "2_fuentes" if len(fuentes) >= 2 else "1_fuente"
        ref = next((f for f in fuentes if f["tipo"] == "oficial"), fuentes[0])
        out.append({
            "id": hashlib.sha1(ref["url"].encode()).hexdigest()[:10],
            "titular_en": ref["titulo"],
            "categoria": ref["categoria"],
            "primera_publicacion": primera.isoformat(timespec="minutes"),
            "nivel": nivel,
            "verificada": nivel in ("oficial", "2_fuentes"),
            "fuentes": [{"medio": f["medio"], "grupo": f["grupo"], "tipo": f["tipo"], "url": f["url"], "titulo": f["titulo"],
                         "resumen": f["resumen"], "publicado": f["publicado"].isoformat(timespec="minutes")} for f in fuentes],
        })
    return out


def arrastrar(nuevas, previas, limite_h):
    """Conserva las noticias verificadas de ejecuciones anteriores (los feeds solo guardan unos días) hasta el límite de la ventana."""
    urls_nuevas = {f["url"] for n in nuevas for f in n["fuentes"]}
    ids = {n["id"] for n in nuevas}
    conservadas = []
    for n in previas:
        if not n.get("verificada") or n["id"] in ids or not es_tema(n.get("titular_en", ""), " ".join(f.get("resumen", "") for f in n["fuentes"]), "oficial" if n.get("nivel") == "oficial" else "medio", {"id": "x", "categoria": n.get("categoria", "")}) or any(f["url"] in urls_nuevas for f in n["fuentes"]):
            continue
        edad = (AHORA - datetime.fromisoformat(n["primera_publicacion"]).astimezone(timezone.utc)).total_seconds() / 3600
        if edad <= limite_h:
            conservadas.append(n)
    return conservadas


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--salida", default=str(RAIZ / "noticias" / "candidatas.json"))
    ap.add_argument("--local", help="carpeta con <id_feed>.xml (pruebas sin red)")
    a = ap.parse_args()
    hist = RAIZ / "historial" / "noticias.json"
    urls_hist = set()
    if hist.exists():
        for h in json.loads(hist.read_text(encoding="utf-8")):
            urls_hist.update(h.get("fuentes", []))

    estado, todos = {}, []

    def tarea(feed):
        try:
            datos = (pathlib.Path(a.local) / f"{feed['id']}.xml").read_bytes() if a.local else bajar(feed)
            return feed, parsear(datos, feed), None
        except Exception as e:  # feed caído, XML roto, 403...
            return feed, [], f"{type(e).__name__}: {str(e)[:90]}"

    with cf.ThreadPoolExecutor(max_workers=8) as ex:
        for feed, items, err in ex.map(tarea, CFG["feeds"]):
            estado[feed["id"]] = {"ok": err is None and bool(items), "items": len(items), "error": err}
            for it in items:
                if not es_tema(it["titulo"], it["resumen"], feed["tipo"], feed):
                    continue  # fuera de tema (deportes, farándula, extranjero sin relación migratoria…)
                it.update(medio=feed["medio"], tipo=feed["tipo"], grupo=grupo_de(feed, it), categoria=categoria_de(feed, it),
                          _tok=norm_tokens(it["titulo"]))
                todos.append(it)

    noticias = construir(todos, urls_hist)
    previo_f = pathlib.Path(a.salida)
    previas = json.loads(previo_f.read_text(encoding="utf-8")).get("noticias", []) if previo_f.exists() else []
    noticias += arrastrar(noticias, previas, CFG.get("ventana_dias", 30) * 24)
    # verificadas primero y, dentro de cada grupo, de la más reciente a la más antigua
    noticias.sort(key=lambda n: (not n["verificada"], -datetime.fromisoformat(n["primera_publicacion"]).timestamp()))
    resultado = {"generado": AHORA.isoformat(timespec="minutes"), "ventana_dias": CFG.get("ventana_dias", 30),
                 "feeds_ok": sum(v["ok"] for v in estado.values()), "feeds_total": len(estado),
                 "verificadas": sum(n["verificada"] for n in noticias), "noticias": noticias[:500]}
    salida = pathlib.Path(a.salida)
    salida.parent.mkdir(parents=True, exist_ok=True)
    # no reescribir si solo cambió la hora de generación (evita commits inútiles)
    previo = json.loads(salida.read_text(encoding="utf-8")) if salida.exists() else {}
    if {k: v for k, v in previo.items() if k not in ("generado",)} != {k: v for k, v in resultado.items() if k not in ("generado",)}:
        salida.write_text(json.dumps(resultado, ensure_ascii=False, indent=1), encoding="utf-8")
    ef = salida.parent / "estado_fuentes.json"
    prev_ef = json.loads(ef.read_text(encoding="utf-8")).get("feeds") if ef.exists() else None
    if prev_ef != estado:
        ef.write_text(json.dumps({"generado": resultado["generado"], "feeds": estado}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"feeds ok: {resultado['feeds_ok']}/{resultado['feeds_total']} · noticias: {len(noticias)} · verificadas: {resultado['verificadas']}")
    for k, v in estado.items():
        if not v["ok"]:
            print(f"  FALLA {k}: {v['error'] or 'sin items'}")
    if resultado["feeds_ok"] == 0 and not a.local:
        sys.exit(2)


if __name__ == "__main__":
    main()
