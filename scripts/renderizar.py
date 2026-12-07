#!/usr/bin/env python3
"""Genera las imágenes de Dramachispa (1080 × 1350) a partir de un lote JSON.

Uso: python3 scripts/renderizar.py lotes/AAAA-MM-DD-HHMM.json

Cada elemento del lote:
  slug, variante (1-4), foto (ruta en fotos/), pos (encuadre CSS), kick, h (titular,
  <em>palabra</em> en amarillo), fuente, fecha, breaking (bool), archivo (bool)
  foto2 (opcional) + pos2: segunda persona; composición de dos fotos con divisor amarillo (sin insinuar que estuvieron juntas).
  TEMA EXCLUSIVO TRUMP: `foto` debe estar en fotos/trump/ (biblioteca de fotos de Trump con licencia verificada); si no, el
  renderizador se niega (salvo `muestra: true`, solo para pruebas de diseño). El crédito de la foto NO va en la imagen.
  Revisión automática: tras renderizar comprueba 1080×1350, titular sin cortes (si no cabe, baja el tamaño y repite) y resolución de la foto.

Las fuentes están en assets/fonts (licencia OFL). El titular se reduce solo hasta caber.
"""
import json, sys, html, pathlib, subprocess, tempfile
from PIL import Image

RAIZ = pathlib.Path(__file__).resolve().parent.parent
FONTS = RAIZ / "assets" / "fonts"


def ff(nombre, archivo, peso=400):
    return f"@font-face{{font-family:'{nombre}';font-weight:{peso};src:url('file://{FONTS / archivo}')}}"


BASE = "".join([
    ff("Osw", "oswald-latin-700-normal.woff2", 700), ff("Osw", "oswald-latin-ext-700-normal.woff2", 700),
    ff("Arch", "archivo-black-latin-400-normal.woff2"),
    ff("Int", "inter-latin-400-normal.woff2", 400), ff("Int", "inter-latin-600-normal.woff2", 600),
    ff("Int", "inter-latin-700-normal.woff2", 700), ff("Int", "inter-latin-800-normal.woff2", 800),
]) + """
*{box-sizing:border-box;margin:0;padding:0}
html,body{width:1080px;height:1350px;overflow:hidden;background:#05070d}
body{font-family:'Int',sans-serif;color:#fff;position:relative;-webkit-font-smoothing:antialiased}
.photo{position:absolute;left:0;width:1080px;background:#1a1d24}
.photo i{position:absolute;top:0;bottom:0;background-color:#1a1d24;background-repeat:no-repeat;background-size:cover}
.photo.uno i{left:0;right:0}
.photo.duo .pa{left:0;width:540px} .photo.duo .pb{right:0;width:540px}
.photo.duo::after{content:'';position:absolute;top:0;bottom:0;left:538px;width:4px;background:#ffd400;z-index:2}
body.ovf::after{content:'';position:absolute;left:0;top:0;width:8px;height:8px;background:#ff00ff;z-index:99}
.brand{position:absolute;top:40px;left:44px;display:flex;align-items:center;gap:12px;font-family:'Arch';font-size:30px;letter-spacing:1px;text-shadow:0 2px 10px rgba(0,0,0,.7);z-index:5}
.brand i{width:44px;height:44px;border-radius:50%;background:#ffd400;color:#05070d;font-style:normal;display:flex;align-items:center;justify-content:center;font-size:27px;box-shadow:0 0 0 5px rgba(255,212,0,.28)}
.brand b{font-weight:400;color:#fff} .brand b u{text-decoration:none;color:#ffd400}
.arch{position:absolute;top:44px;right:44px;background:rgba(0,0,0,.6);border:1px solid rgba(255,255,255,.35);font-weight:700;font-size:20px;letter-spacing:3px;padding:8px 14px;border-radius:6px;z-index:5}
.credit{position:absolute;right:30px;top:100px;font-size:17px;color:rgba(255,255,255,.8);text-shadow:0 1px 4px #000;z-index:5;max-width:900px;text-align:right}
.breaking{display:inline-flex;align-items:center;gap:14px;background:#e10600;font-family:'Arch';font-size:34px;letter-spacing:2px;padding:10px 22px 10px 18px;margin-bottom:22px;box-shadow:0 8px 24px rgba(225,6,0,.35)}
.breaking b{width:14px;height:14px;border-radius:50%;background:#fff}
.kick{color:#ffd400;font-weight:800;font-size:28px;letter-spacing:3px;margin-bottom:16px;text-transform:uppercase}
h1{font-family:'Osw';font-weight:700;line-height:1.02;text-transform:uppercase;letter-spacing:-.5px;text-shadow:0 4px 24px rgba(0,0,0,.6)}
h1 em{font-style:normal;color:#ffd400}
.foot{position:absolute;left:52px;right:52px;bottom:44px;display:flex;align-items:center;gap:16px;font-size:24px;color:#c9ced8;border-top:1px solid rgba(255,255,255,.18);padding-top:20px;z-index:5}
.foot b{color:#fff} .foot span{margin-left:auto}
"""

VARIANTES = {
 # 1 · Clásica: foto arriba (74 %), degradado y titular abajo.
 1: """.photo{top:0;height:1000px}
.fade{position:absolute;inset:0;background:linear-gradient(180deg,rgba(5,7,13,.55) 0%,rgba(5,7,13,0) 14%,rgba(5,7,13,0) 42%,rgba(5,7,13,.75) 62%,#05070d 76%)}
.txt{position:absolute;left:52px;right:52px;bottom:118px}""",
 # 2 · Banda: foto arriba (70 %), etiqueta amarilla y panel negro con barra lateral.
 2: """.photo{top:0;height:950px}
.fade{position:absolute;inset:0;background:linear-gradient(180deg,rgba(5,7,13,.5) 0%,rgba(5,7,13,0) 15%,rgba(5,7,13,0) 58%,#05070d 71%)}
.txt{position:absolute;left:52px;right:52px;bottom:118px;padding-left:30px;border-left:12px solid #ffd400}
.kick{display:inline-block;background:#ffd400;color:#05070d;padding:8px 16px;letter-spacing:2px}""",
 # 3 · Titular arriba: titular sobre fondo oscuro y foto abajo (72 %).
 3: """.photo{top:380px;height:970px}
.fade{position:absolute;inset:0;background:linear-gradient(180deg,#05070d 0%,#05070d 26%,rgba(5,7,13,.2) 42%,rgba(5,7,13,0) 60%,rgba(5,7,13,.85) 94%)}
.txt{position:absolute;left:52px;right:52px;top:118px}
.credit{top:auto;bottom:118px}""",
 # 4 · Marco: foto a sangre (100 %) y titular en recuadro con borde amarillo.
 4: """.photo{top:0;height:1350px}
.fade{position:absolute;inset:0;background:linear-gradient(180deg,rgba(5,7,13,.55) 0%,rgba(5,7,13,0) 16%,rgba(5,7,13,0) 50%,rgba(5,7,13,.6) 100%)}
.txt{position:absolute;left:40px;right:40px;bottom:130px;background:rgba(5,7,13,.82);border-top:8px solid #ffd400;padding:30px 34px 34px}
.foot{background:transparent}""",
}

AJUSTE = """<script>
const h=document.querySelector('h1'), lim=%d; let fs=%d;
h.style.fontSize=fs+'px';
document.fonts.ready.then(()=>{while(h.offsetHeight>lim && fs>56){fs-=3;h.style.fontSize=fs+'px';}
 if(h.offsetHeight>lim || h.scrollWidth>h.clientWidth+2) document.body.classList.add('ovf');});
</script>"""


def pagina(p, fs_menos=0):
    v = int(p.get("variante", 1))
    foto = (RAIZ / p["foto"]).resolve()
    duo = bool(p.get("foto2"))
    foto2 = (RAIZ / p["foto2"]).resolve() if duo else None
    br = '<div class=breaking><b></b>ÚLTIMA HORA</div><br>' if p.get("breaking") else ""
    ar = '<div class=arch>FOTO DE ARCHIVO</div>' if p.get("archivo") else ""
    limite = {1: 420, 2: 420, 3: 320, 4: 330}[v]
    return f"""<!doctype html><meta charset=utf-8><style>{BASE}{VARIANTES[v]}
.photo .pa{{background-image:url('file://{foto}');background-position:{p.get('pos','center')}}}
{f".photo .pb{{background-image:url('file://{foto2}');background-position:{p.get('pos2','center')}}}" if duo else ""}</style>
<div class="photo {'duo' if duo else 'uno'}"><i class=pa></i>{'<i class=pb></i>' if duo else ''}</div><div class=fade></div><div class=brand><i>D</i><b>DRAMA<u>CHISPA</u></b></div>{ar}
<div class=txt>{br}<div class=kick>{html.escape(p['kick'])}</div><h1>{p['h']}</h1></div>
<div class=foot><b>Fuente:</b> {html.escape(p['fuente'])}<span>{html.escape(p.get('fecha',''))}</span></div>
{AJUSTE % (limite, max(56, int(p.get('fs', 100)) - fs_menos))}"""


def revisar_png(png, p):
    """Revisión automática: tamaño, titular sin cortes y resolución de la foto. Devuelve lista de errores."""
    errs = []
    im = Image.open(png).convert("RGB")
    if im.size != (1080, 1350):
        errs.append(f"tamaño {im.size} (debe ser 1080x1350)")
    if im.getpixel((2, 2)) == (255, 0, 255):
        errs.append("titular cortado o desbordado")
    for k in ("foto", "foto2"):
        if p.get(k):
            w, h = Image.open(RAIZ / p[k]).size
            minimo = 540 if k == "foto2" else 900  # la foto principal ocupa todo el ancho
            if w < minimo and not p.get("muestra"):
                errs.append(f"{k}: resolución baja ({w}px de ancho, mínimo {minimo})")
    return errs


def comprobar_tema(p):
    if p.get("muestra"):
        return
    for k in ("foto", "foto2"):
        if p.get(k) and not p[k].startswith("fotos/trump/"):
            if k == "foto":
                raise SystemExit(f"{p['slug']}: la foto principal debe ser de Trump y estar en fotos/trump/ (tema exclusivo)")


def main(lote):
    datos = json.loads(pathlib.Path(lote).read_text(encoding="utf-8"))
    salida_dir = RAIZ / "publicaciones" / pathlib.Path(lote).stem
    salida_dir.mkdir(parents=True, exist_ok=True)
    malas = 0
    for p in datos:
        comprobar_tema(p)
        png = salida_dir / f"{p['slug']}.png"
        for intento in range(4):  # si el titular no cabe, baja el tamaño y repite (corrección automática)
            with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False, encoding="utf-8") as f:
                f.write(pagina(p, fs_menos=intento * 10))
            if png.exists():
                png.unlink()
            subprocess.run(["google-chrome", "--headless=new", "--no-sandbox", "--disable-gpu", "--hide-scrollbars",
                            "--allow-file-access-from-files", "--force-device-scale-factor=1", "--window-size=1080,1350",
                            "--virtual-time-budget=5000", f"--screenshot={png}", f"file://{f.name}"],
                           capture_output=True, timeout=120)
            errs = revisar_png(png, p) if png.exists() else ["no se generó el PNG"]
            if not errs or all("titular" not in e for e in errs):
                break
        print(png.relative_to(RAIZ), "OK" if not errs else "REVISAR: " + "; ".join(errs))
        malas += bool(errs)
    if malas:
        sys.exit(1)


if __name__ == "__main__":
    main(sys.argv[1])
