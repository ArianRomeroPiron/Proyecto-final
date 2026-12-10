"""Pruebas E2E con Playwright: abre un navegador real y recorre el flujo del primer release.

Ejecutar con navegador visible (para el video):  pytest tests/test_e2e.py --headed --slowmo 600
"""
import os
import threading
from pathlib import Path

import pytest
from werkzeug.serving import make_server

from app import create_app

pytestmark = pytest.mark.e2e

CAPTURAS = Path(__file__).resolve().parent.parent / "docs" / "evidencias" / "e2e"


def foto(page, nombre):
    """Guarda la evidencia de cada paso."""
    page.screenshot(path=CAPTURAS / f"{nombre}.png")


@pytest.fixture(scope="module")
def servidor(tmp_path_factory):
    app = create_app(str(tmp_path_factory.mktemp("e2e") / "e2e.db"))
    srv = make_server("127.0.0.1", 5055, app)
    hilo = threading.Thread(target=srv.serve_forever, daemon=True)
    hilo.start()
    yield "http://127.0.0.1:5055"
    srv.shutdown()


@pytest.fixture(scope="session")
def browser_type_launch_args(browser_type_launch_args):
    # Usa Microsoft Edge instalado en Windows; en CI (Linux) se usa el Chromium de Playwright.
    canal = os.environ.get("PW_CHANNEL", "msedge" if os.name == "nt" else None)
    return {**browser_type_launch_args, **({"channel": canal} if canal else {})}


def test_flujo_completo(servidor, page):
    # HU-01 Registro
    page.goto(f"{servidor}/registro")
    page.fill("#usuario", "demo")
    page.fill("#clave", "demo1234")
    page.click("button[type=submit]")
    page.wait_for_selector("text=Usuario registrado")
    foto(page, "01_HU01_registro")

    # HU-02 Login
    page.fill("#usuario", "demo")
    page.fill("#clave", "demo1234")
    page.click("button[type=submit]")
    page.wait_for_selector("text=Usuario: demo")
    foto(page, "02_HU02_sesion_iniciada")

    # HU-03 Registrar libros
    for codigo, titulo, autor, cat, ejemplares in [("L01", "Cien años de soledad", "Gabriel García Márquez", "Novela", "3"),
                                                    ("L02", "El principito", "Antoine de Saint-Exupéry", "Infantil", "1")]:
        page.click("#nuevo-libro")
        page.fill("#codigo", codigo)
        page.fill("#titulo", titulo)
        page.fill("#autor", autor)
        page.fill("#categoria", cat)
        page.fill("#ejemplares", ejemplares)
        page.click("button[type=submit]")
        page.wait_for_selector("text=Libro registrado")

    # HU-09 Alerta de pocos ejemplares (El principito tiene 1 y el mínimo es 1)
    assert "El principito (1)" in page.inner_text("#alerta-ejemplares")
    foto(page, "03_HU03_HU09_libros_y_alerta")

    # HU-07 Agregar ejemplares a El principito
    fila = page.locator("tr[data-codigo=L02]")
    fila.locator(".cant-ejemplares").fill("4")
    fila.locator("text=Agregar").click()
    page.wait_for_selector("text=Ejemplares agregados: +4")
    assert page.locator("tr[data-codigo=L02] .ejemplares").inner_text() == "5"
    foto(page, "04_HU07_ejemplares_agregados")

    # HU-06 Búsqueda por autor
    page.fill("#buscar", "garcía")
    page.click("text=Buscar")
    assert page.locator("tbody tr").count() == 1
    foto(page, "05_HU06_busqueda")

    # HU-08 Préstamo
    page.click("text=Nuevo préstamo")
    page.select_option("#libro_id", label="Cien años de soledad — Gabriel García Márquez (disp. 3)")
    page.fill("#lector", "Ana Pérez")
    page.fill("#dias", "7")
    page.click("button[type=submit]")
    page.wait_for_selector("text=Préstamo registrado")
    foto(page, "06_HU08_prestamo")

    # HU-08 Préstamo rechazado por plazo inválido
    page.select_option("#libro_id", index=1)
    page.fill("#lector", "Luis Gómez")
    page.fill("#dias", "60")
    page.click("button[type=submit]")
    page.wait_for_selector("text=El plazo debe ser de 1 a 30 días")
    foto(page, "07_HU08_plazo_rechazado")

    # HU-10 Préstamos activos y devolución
    page.click("text=Préstamos activos")
    assert page.inner_text("#total-activos") == "1"
    foto(page, "08_HU10_prestamos_activos")
    page.locator("tr[data-lector='Ana Pérez'] >> text=Devolver").click()
    page.wait_for_selector("text=Devolución registrada")
    assert page.inner_text("#total-activos") == "0"
    foto(page, "09_HU10_devolucion")

    # HU-02 Cerrar sesión
    page.click("#logout")
    page.wait_for_selector("text=Sesión cerrada")
    foto(page, "10_HU02_sesion_cerrada")
