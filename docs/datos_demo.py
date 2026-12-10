"""Deja la base de datos lista para grabar el video: borra bibliogestor.db y carga libros de ejemplo.
Incluye un préstamo vencido. No crea usuarios (el registro se muestra en vivo).   Uso:  python docs/datos_demo.py
"""
import sqlite3
import sys
from datetime import date, timedelta
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
from app import create_app  # noqa: E402

db = RAIZ / "bibliogestor.db"
db.unlink(missing_ok=True)
create_app(str(db))  # crea las tablas
con = sqlite3.connect(db)
con.executemany("INSERT INTO libros (codigo, titulo, autor, categoria, ejemplares, minimo) VALUES (?,?,?,?,?,?)", [
    ("L01", "Cien años de soledad", "Gabriel García Márquez", "Novela", 4, 1),
    ("L02", "La fiesta del chivo", "Mario Vargas Llosa", "Novela", 3, 1),
    ("L03", "El principito", "Antoine de Saint-Exupéry", "Infantil", 1, 1),
    ("L04", "Cálculo de una variable", "James Stewart", "Matemáticas", 6, 2),
    ("L05", "Python Crash Course", "Eric Matthes", "Programación", 2, 1),
    ("L06", "Cuentos escritos en el exilio", "Juan Bosch", "Cuento", 0, 1),
])
hoy = date.today()  # un préstamo vencido para mostrar la alerta en "Préstamos activos"
con.execute("INSERT INTO prestamos (libro_id, lector, fecha_prestamo, fecha_devolucion) VALUES (6, ?, ?, ?)",
            ("Carlos Díaz", (hoy - timedelta(days=20)).isoformat(), (hoy - timedelta(days=6)).isoformat()))
con.commit()
con.close()
print("Base de datos de demostración lista:", db)
