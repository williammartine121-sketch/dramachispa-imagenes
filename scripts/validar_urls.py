#!/usr/bin/env python3
"""Comprueba que las URL de fuentes de config/evergreen.json y config/contexto.json existan (200; 401/403/429 = bloquea bots, se da por buena).

Resultado: noticias/estado_urls.json. Una URL rota no debe citarse en publicaciones: el agente consulta
`python3 scripts/utilidades.py urls` y evita las marcadas como rotas (o la sustituye tras verificarla).
"""
import json, pathlib, sys, urllib.request, concurrent.futures as cf
from datetime import datetime, timezone

RAIZ = pathlib.Path(__file__).resolve().parent.parent
UA = json.loads((RAIZ / "config" / "fuentes.json").read_text(encoding="utf-8")).get("user_agent", "DramachispaNews/1.0")


def urls():
    out = {}
    for g in json.loads((RAIZ / "config" / "evergreen.json").read_text(encoding="utf-8"))["guias"]:
        out[g["url"]] = "guia:" + g["id"]
    for t in json.loads((RAIZ / "config" / "contexto.json").read_text(encoding="utf-8"))["temas"]:
        out[t["url"]] = "contexto:" + t["id"]
    return out


def probar(u):
    for metodo in ("HEAD", "GET"):
        try:
            req = urllib.request.Request(u, method=metodo, headers={"User-Agent": "Mozilla/5.0 " + UA})
            with urllib.request.urlopen(req, timeout=25) as r:
                return u, r.status, None
        except Exception as e:
            err = f"{type(e).__name__}: {str(e)[:80]}"
            codigo = getattr(e, "code", None)
            if metodo == "GET":
                return u, codigo, err


def main():
    todas = urls()
    with cf.ThreadPoolExecutor(max_workers=6) as ex:
        res = list(ex.map(probar, todas))
    # 403/401/429 = el sitio oficial bloquea bots de centros de datos: la página existe, no se puede comprobar desde aquí
    estado = {u: {"id": todas[u], "ok": c in (200, 401, 403, 429), "codigo": c, "error": e, "verificada_200": c == 200} for u, c, e in res}
    salida = RAIZ / "noticias" / "estado_urls.json"
    salida.parent.mkdir(exist_ok=True)
    previo = json.loads(salida.read_text(encoding="utf-8")).get("urls") if salida.exists() else None
    if previo != estado:
        salida.write_text(json.dumps({"generado": datetime.now(timezone.utc).isoformat(timespec="minutes"), "urls": estado}, ensure_ascii=False, indent=1), encoding="utf-8")
    rotas = [u for u, v in estado.items() if not v["ok"]]
    print(f"URLs ok: {len(estado) - len(rotas)}/{len(estado)} (200 confirmado: {sum(v['verificada_200'] for v in estado.values())})")
    for u in rotas:
        print("  ROTA", u, estado[u]["codigo"], estado[u]["error"])


if __name__ == "__main__":
    main()
