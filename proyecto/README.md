# Infografías de carreras · INDESGUA

Una carrera nueva = **una carpeta + un data.json + una foto**. El diseño es el mismo para todas.

## Crear una carrera nueva
1. Copia `careers/_plantilla/` a `careers/<nombre-de-la-carrera>/` (usa minúsculas y guiones).
2. Pon la foto principal como `hero.jpg` (horizontal, sin texto encima; ideal 1400×900 o más).
3. Rellena `data.json` con el contenido del documento Word (mismo orden que la ficha).
   - `**texto**` = negrita resaltada. Los títulos de cada sección se generan solos con `nombre`, `articulo` y `profesional`.
   - Íconos: usa nombres de `assets/icons/` (se pueden añadir más desde lucide.dev/icons, descargando el .svg a esa carpeta).
4. Ejecuta: `python build.py <nombre-de-la-carrera>` (o `python build.py` para todas).

## Qué sale en `dist/<carrera>/`
- `index.html` → para la web (se adapta a celular). Se puede subir tal cual o poner en un `<iframe>`.
- `infografia.png` (2400 px de ancho) y `infografia.pdf` (una página larga) → para exportar/compartir.
- `<carrera>.html` (con `--single`) → un solo archivo con todo embebido.
- `dist/index.html` → galería con todas las carreras.

## Cambiar el diseño de TODAS a la vez
- Colores y tipografías: `template/theme.css`
- Estructura: `template/infografia.html.j2` · estilos: `template/infografia.css`
- Aviso legal y créditos (iguales para todas): `brand.json`

Requisitos: Python 3, `pip install jinja2 playwright` y `playwright install chromium`.
