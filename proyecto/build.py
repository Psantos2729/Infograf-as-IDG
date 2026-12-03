#!/usr/bin/env python3
"""
Generador de infografías de carreras (INDESGUA).

  python build.py                       # construye TODAS las carreras en careers/
  python build.py quimica-farmaceutica  # solo una
  python build.py --no-export           # solo HTML (sin PNG/PDF)
  python build.py --single              # además, un HTML autocontenido (imágenes embebidas)

Salida por carrera en dist/<slug>/:
  index.html      -> para la página web (responsive)
  infografia.png  -> imagen larga (2x) para redes / descargas
  infografia.pdf  -> una sola página larga
  <slug>.html     -> (con --single) un único archivo sin dependencias
Además dist/index.html (galería con todas las carreras).
"""
import base64, html, json, mimetypes, re, shutil, sys
from pathlib import Path
from jinja2 import Environment, FileSystemLoader, ChainableUndefined

ROOT = Path(__file__).parent
DIST = ROOT / "dist"
ICONS = ROOT / "assets" / "icons"
LOGO = ROOT / "assets" / "logo-indesgua.png"
brand = json.loads((ROOT / "brand.json").read_text(encoding="utf-8"))

_icon_cache = {}
def icon(name):
    if name not in _icon_cache:
        f = ICONS / f"{name}.svg"
        if not f.exists():
            raise SystemExit(f"✗ Icono '{name}' no existe en assets/icons/ (agrégalo: lucide.dev/icons)")
        s = f.read_text(encoding="utf-8")
        s = re.sub(r"<!--.*?-->", "", s, flags=re.S)
        s = re.sub(r"<svg[^>]*>", lambda m: re.sub(r'\s(width|height|class)="[^"]*"', "", m.group(0)), s, count=1)
        _icon_cache[name] = s.replace("<svg", '<svg class="ico" aria-hidden="true"', 1).strip()
    return _icon_cache[name]

def md(text):  # **negrita** -> <b>
    return re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", html.escape(text))

env = Environment(loader=FileSystemLoader(ROOT / "template"), autoescape=True, undefined=ChainableUndefined)
env.filters["md"] = lambda t: __import__("markupsafe").Markup(md(t))
env.globals["icon"] = lambda n: __import__("markupsafe").Markup(icon(n))

REQUIRED = ["grado","nombre","articulo","profesional","icono","imagen","definicion","habilidades","perfil",
            "estudia","hace","roles","donde","especializacion","por_que"]

def titles(c):
    n, a = c["nombre"], c["articulo"]
    t = {
        "pill": brand["textos"]["pill"],
        "que_es_pre": f"¿Qué es {a}",
        "habilidades": f"Habilidades clave para {n}",
        "perfil": "¿Qué tipo de personas estudian esta carrera?",
        "estudia": f"¿Qué se estudia en {n}?",
        "hace": f"¿Qué hace un profesional en {n}?",
        "roles": f"Funciones y roles que puede desempeñar un {c['profesional']}",
        "donde": "¿Dónde puedes trabajar?",
        "especializacion": f"Áreas de especialización en {n}",
        "por_que": f"¿Por qué elegir {n}?",
    }
    t.update(c.get("titulos", {}))
    return t

def render(c, folder, mode):
    """mode: 'web' | 'export' | 'single'"""
    hero = folder / c["imagen"]
    why = folder / c["imagen_porque"] if c.get("imagen_porque") else hero
    def img(which):
        p = LOGO if which == "logo" else (why if which == "why" else hero)
        if mode == "single":
            mime = mimetypes.guess_type(p.name)[0] or "image/jpeg"
            return f"data:{mime};base64,{base64.b64encode(p.read_bytes()).decode()}"
        return "logo.png" if which == "logo" else (f"why{why.suffix}" if which == "why" and why != hero else f"hero{hero.suffix}")
    css = (ROOT/"template"/"theme.css").read_text(encoding="utf-8") + (ROOT/"template"/"infografia.css").read_text(encoding="utf-8")
    c = dict(c); c["creditos"] = c.get("creditos") or brand["creditos"]
    return env.get_template("infografia.html.j2").render(
        c=c, T=titles(c), brand=brand, css=css, img=img, web=(mode == "web"))

def build(slug, export=True, single=False):
    folder = ROOT / "careers" / slug
    c = json.loads((folder / "data.json").read_text(encoding="utf-8"))
    missing = [k for k in REQUIRED if k not in c]
    if missing: raise SystemExit(f"✗ {slug}: faltan campos en data.json: {missing}")
    out = DIST / slug; out.mkdir(parents=True, exist_ok=True)
    hero = folder / c["imagen"]
    shutil.copy(hero, out / f"hero{hero.suffix}"); shutil.copy(LOGO, out / "logo.png")
    if c.get("imagen_porque"): shutil.copy(folder / c["imagen_porque"], out / f"why{Path(c['imagen_porque']).suffix}")
    (out / "index.html").write_text(render(c, folder, "web"), encoding="utf-8")
    if single:
        (out / f"{slug}.html").write_text(render(c, folder, "single"), encoding="utf-8")
    if export:
        tmp = out / "_export.html"
        tmp.write_text(render(c, folder, "export"), encoding="utf-8")
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            b = p.chromium.launch(); pg = b.new_page(viewport={"width": 1200, "height": 900}, device_scale_factor=2)
            pg.goto(tmp.as_uri()); pg.wait_for_load_state("load"); pg.evaluate("document.fonts.ready")
            h = pg.evaluate("document.getElementById('infografia').getBoundingClientRect().height")
            pg.locator("#infografia").screenshot(path=str(out / "infografia.png"))
            pg.pdf(path=str(out / "infografia.pdf"), width="1200px", height=f"{int(h)+2}px", print_background=True,
                   margin={"top":"0","right":"0","bottom":"0","left":"0"})
            b.close()
        tmp.unlink()
    print(f"✓ {slug}  →  dist/{slug}/")
    return {"slug": slug, "orden": c.get("orden", 999), "grado": c["grado"], "nombre": c["nombre"], "icono": c["icono"], "img": f"{slug}/hero{hero.suffix}"}

def gallery(items):
    page = (ROOT/"template"/"galeria.html.j2").read_text(encoding="utf-8")
    shutil.copy(LOGO, DIST / "logo.png")
    (DIST / "index.html").write_text(env.from_string(page).render(items=items, brand=brand), encoding="utf-8")

if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    slugs = args or sorted(p.name for p in (ROOT/"careers").iterdir() if p.is_dir() and not p.name.startswith("_"))
    items = [build(s, export="--no-export" not in sys.argv, single="--single" in sys.argv) for s in slugs]
    if not args: gallery(sorted(items, key=lambda i: i["orden"]))
