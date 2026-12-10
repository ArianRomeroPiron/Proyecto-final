"""Genera las capturas de evidencia usadas en el documento (docs/evidencias/*.png).

Uso:  python docs/capturas.py
"""
import html
import os
import subprocess
import sys
import tempfile
import threading
from pathlib import Path

from playwright.sync_api import sync_playwright
from werkzeug.serving import make_server

RAIZ = Path(__file__).resolve().parent.parent
SALIDA = RAIZ / "docs" / "evidencias"
sys.path.insert(0, str(RAIZ))
from app import create_app  # noqa: E402

LIBROS = [("L01", "Cien años de soledad", "Gabriel García Márquez", "Novela", "4"),
          ("L02", "La fiesta del chivo", "Mario Vargas Llosa", "Novela", "3"),
          ("L03", "El principito", "Antoine de Saint-Exupéry", "Infantil", "1"),
          ("L04", "Cálculo de una variable", "James Stewart", "Matemáticas", "6"),
          ("L05", "Python Crash Course", "Eric Matthes", "Programación", "2")]


def main():
    SALIDA.mkdir(exist_ok=True)
    # 1) Ejecutar las pruebas y guardar reporte HTML + salida de consola
    r = subprocess.run([sys.executable, "-m", "pytest", "-v", "-p", "no:cacheprovider",
                        "--html=docs/evidencias/reporte-pruebas.html", "--self-contained-html"],
                       cwd=RAIZ, capture_output=True, text=True, encoding="utf-8")
    consola = SALIDA / "consola.html"
    consola.write_text("<body style='background:#0c0c0c;color:#e5e5e5;font:15px Consolas;padding:16px'>"
                       f"<pre style='white-space:pre-wrap'>PS&gt; python -m pytest -v\n{html.escape(r.stdout)}</pre></body>", encoding="utf-8")

    # 2) Servidor con datos de ejemplo
    app = create_app(os.path.join(tempfile.mkdtemp(), "demo.db"))
    srv = make_server("127.0.0.1", 5056, app)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    base = "http://127.0.0.1:5056"

    with sync_playwright() as p:
        nav = p.chromium.launch(channel="msedge" if os.name == "nt" else None)
        pg = nav.new_page(viewport={"width": 1200, "height": 720})
        pg.goto(base + "/login")
        pg.screenshot(path=SALIDA / "01-login.png")
        pg.goto(base + "/registro")
        pg.fill("#usuario", "admin"); pg.fill("#clave", "admin123"); pg.click("button[type=submit]")
        pg.fill("#usuario", "admin"); pg.fill("#clave", "admin123"); pg.click("button[type=submit]")
        for c, t, au, cat, ej in LIBROS:
            pg.goto(base + "/libros/nuevo")
            for campo, valor in zip(["codigo", "titulo", "autor", "categoria", "ejemplares"], [c, t, au, cat, ej]):
                pg.fill("#" + campo, valor)
            pg.click("button[type=submit]")
        pg.screenshot(path=SALIDA / "02-catalogo.png", full_page=True)
        pg.goto(base + "/libros/nuevo")
        pg.screenshot(path=SALIDA / "03-nuevo-libro.png")
        pg.goto(base + "/prestamos/nuevo")
        for i, lector in [(1, "Ana Pérez"), (3, "Luis Gómez")]:
            pg.select_option("#libro_id", index=i); pg.fill("#lector", lector); pg.click("button[type=submit]")
        pg.screenshot(path=SALIDA / "04-prestamo.png")
        pg.goto(base + "/prestamos")
        pg.screenshot(path=SALIDA / "05-prestamos-activos.png")
        pg.set_viewport_size({"width": 860, "height": 720})
        pg.goto(consola.as_uri())
        pg.screenshot(path=SALIDA / "06-pruebas-consola.png", full_page=True)
        pg.set_viewport_size({"width": 1200, "height": 720})
        pg.goto((SALIDA / "reporte-pruebas.html").as_uri())
        pg.wait_for_timeout(1000)
        pg.screenshot(path=SALIDA / "07-reporte-html.png")
        nav.close()
    srv.shutdown()
    consola.unlink()
    print("Pruebas:", r.stdout.strip().splitlines()[-1])
    print("Capturas en", SALIDA)


if __name__ == "__main__":
    main()
