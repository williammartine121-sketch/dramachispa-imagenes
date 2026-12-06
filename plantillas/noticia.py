import json, pathlib, subprocess, sys
RAIZ = pathlib.Path(__file__).resolve().parent.parent
L = RAIZ / 'node_modules'; OUT = RAIZ / 'publicaciones'
F = lambda p: f"file://{L}/@fontsource/{p}"
CSS = f"""
@font-face{{font-family:'OswaldW';font-weight:700;src:url({F('oswald/files/oswald-latin-700-normal.woff2')})}}
*{{box-sizing:border-box;margin:0;padding:0}} html,body{{width:1080px;height:1350px;overflow:hidden;background:#05070d}}
body{{font-family:Inter,sans-serif;color:#fff;position:relative;-webkit-font-smoothing:antialiased}}
.photo{{position:absolute;top:0;left:0;width:1080px;height:{{PH}}px;background:#222 center/cover no-repeat;background-image:url('{{IMG}}');background-position:{{POS}}}}
.fade{{position:absolute;left:0;right:0;top:0;height:1350px;background:linear-gradient(180deg,rgba(5,7,13,.55) 0%,rgba(5,7,13,0) 14%,rgba(5,7,13,0) 42%,rgba(5,7,13,.75) 62%,#05070d 76%)}}
.brand{{position:absolute;top:40px;left:44px;display:flex;align-items:center;gap:12px;font-family:'Archivo Black';font-size:30px;letter-spacing:1px;text-shadow:0 2px 10px rgba(0,0,0,.6)}}
.brand i{{width:16px;height:16px;border-radius:50%;background:#ffd400;box-shadow:0 0 0 6px rgba(255,212,0,.25)}}
.arch{{position:absolute;top:44px;right:44px;background:rgba(0,0,0,.55);border:1px solid rgba(255,255,255,.35);font-weight:700;font-size:20px;letter-spacing:3px;padding:8px 14px;border-radius:6px}}
.credit{{position:absolute;right:30px;top:{{CT}}px;font-size:17px;color:rgba(255,255,255,.75);text-shadow:0 1px 4px #000}}
.txt{{position:absolute;left:52px;right:52px;bottom:118px}}
.breaking{{display:inline-flex;align-items:center;gap:14px;background:#e10600;font-family:'Archivo Black';font-size:34px;letter-spacing:2px;padding:10px 22px 10px 18px;margin-bottom:22px;box-shadow:0 8px 24px rgba(225,6,0,.35)}}
.breaking b{{width:14px;height:14px;border-radius:50%;background:#fff}}
.kick{{display:inline-block;color:#ffd400;font-weight:800;font-size:28px;letter-spacing:3px;margin-bottom:16px}}
h1{{font-family:'OswaldW';font-weight:700;font-size:{{FS}}px;line-height:1.02;text-transform:uppercase;letter-spacing:-.5px;text-shadow:0 4px 24px rgba(0,0,0,.6)}}
h1 em{{font-style:normal;color:#ffd400}}
.foot{{position:absolute;left:52px;right:52px;bottom:44px;display:flex;align-items:center;gap:16px;font-size:24px;color:#c9ced8;border-top:1px solid rgba(255,255,255,.18);padding-top:20px}}
.foot b{{color:#fff}} .foot span{{margin-left:auto}}
"""
def page(d):
    css = CSS.replace('{PH}',str(d.get('ph',980))).replace('{IMG}',d['img']).replace('{POS}',d.get('pos','center')).replace('{FS}',str(d.get('fs',96))).replace('{CT}',str(d.get('ct',600)))
    br = '<div class=breaking><b></b>ÚLTIMA HORA</div><br>' if d.get('breaking') else ''
    arch = '<div class=arch>FOTO DE ARCHIVO</div>' if d.get('archivo') else ''
    return f"""<!doctype html><meta charset=utf-8><style>{css}</style>
<div class=photo></div><div class=fade></div><div class=brand><i></i>DRAMACHISPA</div>{arch}
<div class=credit>{d['credit']}</div>
<div class=txt>{br}<div class=kick>{d['kick']}</div><h1>{d['h']}</h1></div>
<div class=foot><b>Fuente:</b> {d['src']}<span>6 dic. 2026</span></div>"""
if __name__=='__main__':
    posts=json.load(open(OUT/'posts2.json'))
    for i,p in enumerate(posts,1):
        h=OUT/f'q{i}.html'; h.write_text(page(p)); png=OUT/f"{p['file']}.png"
        subprocess.run(['google-chrome','--headless=new','--no-sandbox','--disable-gpu','--hide-scrollbars','--allow-file-access-from-files','--force-device-scale-factor=1','--window-size=1080,1350','--virtual-time-budget=4000',f'--screenshot={png}',f'file://{h}'],capture_output=True)
        print(png.name, png.exists())
