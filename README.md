# BiblioGestor

Sistema web de gestión de biblioteca escolar: catálogo de libros, ejemplares, préstamos y devoluciones.
Proyecto final de Programación III (metodología Agile-Scrum) — Release 1.0.

## Funcionalidades del primer release

| Historia | Funcionalidad |
|---|---|
| HU-01 | Registro de usuarios (contraseña cifrada) |
| HU-02 | Inicio y cierre de sesión, rutas protegidas |
| HU-03 | Registrar libros con validaciones |
| HU-04 | Editar libros |
| HU-05 | Eliminar libros (no permite borrar libros con préstamos) |
| HU-06 | Buscar por título, autor, código o categoría |
| HU-07 | Agregar ejemplares |
| HU-08 | Registrar préstamos (plazo de 1 a 30 días, descuenta ejemplar) |
| HU-09 | Alerta de pocos ejemplares |
| HU-10 | Préstamos activos, vencidos y devolución |
| HU-11 | Exportar catálogo a CSV |

## Tecnología

Python 3.13, Flask 3, SQLite, HTML/CSS (Jinja2). Pruebas: pytest, Playwright, pytest-html, GitHub Actions.

## Cómo ejecutar

```powershell
pip install -r requirements.txt
python app.py
```

Abrir http://127.0.0.1:5000, registrarse e iniciar sesión.
Para cargar libros de ejemplo: `python docs/datos_demo.py`.

## Pruebas automatizadas

```powershell
python -m pytest -v                                         # todas (unitarias + integración + E2E)
python -m pytest tests/test_e2e.py --headed --slowmo 600    # E2E con el navegador visible
python -m pytest --html=reporte-pruebas.html --self-contained-html   # reporte HTML
```

- `tests/test_unit.py` — reglas de negocio (validación, plazo de préstamo, pocos ejemplares, vencimiento).
- `tests/test_app.py` — integración por historia de usuario (rutas + base de datos).
- `tests/test_e2e.py` — flujo completo en un navegador real con Playwright.

En Windows la prueba E2E usa Microsoft Edge instalado. En otro sistema, ejecutar antes `python -m playwright install chromium`.
Cada `push` ejecuta todas las pruebas en GitHub Actions (`.github/workflows/pruebas.yml`).
