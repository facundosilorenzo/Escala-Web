# Escala Web

Web de Escala Web, servicio de diseño web de Facundo Di Lorenzo en Málaga (ES / EN / IT).

Las páginas HTML se generan con `build.py` (cabecera y pie compartidos). La web se publica con GitHub Pages desde la rama `main`, carpeta raíz.

Dominio propio: `escalaweb.org` (archivo `CNAME`). `build.py` también genera `sitemap.xml`, `robots.txt` y `CNAME`; si cambia el dominio, edita `SITE` en `build.py` y vuelve a ejecutar `python3 build.py .`.
