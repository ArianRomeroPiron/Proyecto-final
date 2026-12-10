"""BiblioGestor - Sistema web de gestión de biblioteca escolar (Release 1.0)."""
import csv
import io
import os
import sqlite3
from datetime import date, timedelta
from functools import wraps

from flask import (Flask, Response, flash, g, redirect, render_template,
                   request, session, url_for)
from werkzeug.security import check_password_hash, generate_password_hash

SCHEMA = """
CREATE TABLE IF NOT EXISTS usuarios (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    usuario TEXT UNIQUE NOT NULL,
    clave TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS libros (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    codigo TEXT UNIQUE NOT NULL,
    titulo TEXT NOT NULL,
    autor TEXT NOT NULL,
    categoria TEXT NOT NULL,
    ejemplares INTEGER NOT NULL,
    minimo INTEGER NOT NULL DEFAULT 1
);
CREATE TABLE IF NOT EXISTS prestamos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    libro_id INTEGER NOT NULL REFERENCES libros(id),
    lector TEXT NOT NULL,
    fecha_prestamo TEXT NOT NULL,
    fecha_devolucion TEXT NOT NULL,
    devuelto INTEGER NOT NULL DEFAULT 0
);
"""

DIAS_MAXIMOS = 30


# ---------- Reglas de negocio (funciones puras, probadas en tests/test_unit.py) ----------

def validar_libro(datos):
    """Devuelve (libro_limpio, errores)."""
    errores = []
    libro = {c: (datos.get(c) or "").strip() for c in ("codigo", "titulo", "autor", "categoria")}
    for campo, nombre in (("codigo", "código"), ("titulo", "título"), ("autor", "autor"), ("categoria", "categoría")):
        if not libro[campo]:
            errores.append(f"El {nombre} es obligatorio." if campo != "categoria" else "La categoría es obligatoria.")
    try:
        libro["ejemplares"] = int(datos.get("ejemplares", ""))
        if libro["ejemplares"] < 0:
            errores.append("Los ejemplares no pueden ser negativos.")
    except ValueError:
        libro["ejemplares"] = 0
        errores.append("Los ejemplares deben ser un número entero.")
    try:
        libro["minimo"] = int(datos.get("minimo") or 1)
        if libro["minimo"] < 0:
            errores.append("El mínimo no puede ser negativo.")
    except ValueError:
        libro["minimo"] = 1
        errores.append("El mínimo debe ser un número entero.")
    return libro, errores


def calcular_prestamo(disponibles, dias, hoy):
    """Devuelve (fecha_devolucion, error). Solo se presta si hay ejemplares y el plazo es de 1 a 30 días."""
    if not 1 <= dias <= DIAS_MAXIMOS:
        return None, f"El plazo debe ser de 1 a {DIAS_MAXIMOS} días."
    if disponibles <= 0:
        return None, "No hay ejemplares disponibles de este libro."
    return hoy + timedelta(days=dias), None


def pocos_ejemplares(ejemplares, minimo):
    return ejemplares <= minimo


def esta_vencido(fecha_devolucion, hoy):
    return fecha_devolucion < hoy


# ---------- Aplicación ----------

def create_app(db_path=None):
    app = Flask(__name__)
    app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "dev-bibliogestor")
    app.config["DATABASE"] = db_path or os.environ.get("DATABASE", "bibliogestor.db")

    def db():
        if "db" not in g:
            g.db = sqlite3.connect(app.config["DATABASE"])
            g.db.row_factory = sqlite3.Row
        return g.db

    @app.teardown_appcontext
    def cerrar_db(_exc):
        conn = g.pop("db", None)
        if conn is not None:
            conn.close()

    with app.app_context():
        db().executescript(SCHEMA)

    def login_requerido(vista):
        @wraps(vista)
        def envoltura(*args, **kwargs):
            if "usuario" not in session:
                flash("Debe iniciar sesión.", "error")
                return redirect(url_for("login"))
            return vista(*args, **kwargs)
        return envoltura

    def entero(valor):
        try:
            return int(valor)
        except (TypeError, ValueError):
            return 0

    # HU-01 Registro de usuario
    @app.route("/registro", methods=["GET", "POST"])
    def registro():
        if request.method == "POST":
            usuario = request.form.get("usuario", "").strip()
            clave = request.form.get("clave", "")
            if len(usuario) < 3 or len(clave) < 6:
                flash("Usuario mínimo 3 caracteres y contraseña mínimo 6.", "error")
            else:
                try:
                    db().execute("INSERT INTO usuarios (usuario, clave) VALUES (?, ?)",
                                 (usuario, generate_password_hash(clave)))
                    db().commit()
                    flash("Usuario registrado. Ya puede iniciar sesión.", "ok")
                    return redirect(url_for("login"))
                except sqlite3.IntegrityError:
                    flash("Ese usuario ya existe.", "error")
        return render_template("registro.html")

    # HU-02 Inicio y cierre de sesión
    @app.route("/login", methods=["GET", "POST"])
    def login():
        if request.method == "POST":
            fila = db().execute("SELECT * FROM usuarios WHERE usuario = ?",
                                (request.form.get("usuario", "").strip(),)).fetchone()
            if fila and check_password_hash(fila["clave"], request.form.get("clave", "")):
                session["usuario"] = fila["usuario"]
                return redirect(url_for("libros"))
            flash("Usuario o contraseña incorrectos.", "error")
        return render_template("login.html")

    @app.route("/logout")
    def logout():
        session.clear()
        flash("Sesión cerrada.", "ok")
        return redirect(url_for("login"))

    @app.route("/")
    def inicio():
        return redirect(url_for("libros"))

    # HU-06 Buscar libros + HU-09 alerta de pocos ejemplares
    @app.route("/libros")
    @login_requerido
    def libros():
        q = request.args.get("q", "").strip()
        filas = db().execute(
            "SELECT * FROM libros WHERE titulo LIKE ? OR autor LIKE ? OR codigo LIKE ? OR categoria LIKE ? "
            "ORDER BY titulo", (f"%{q}%",) * 4).fetchall()
        pocos = [l for l in filas if pocos_ejemplares(l["ejemplares"], l["minimo"])]
        return render_template("libros.html", libros=filas, q=q, pocos=pocos)

    # HU-03 Registrar libro / HU-04 Editar libro
    @app.route("/libros/nuevo", methods=["GET", "POST"])
    @app.route("/libros/<int:lid>/editar", methods=["GET", "POST"])
    @login_requerido
    def libro_form(lid=None):
        libro = None
        if lid is not None:
            libro = db().execute("SELECT * FROM libros WHERE id = ?", (lid,)).fetchone()
            if libro is None:
                flash("Libro no encontrado.", "error")
                return redirect(url_for("libros"))
        if request.method == "POST":
            datos, errores = validar_libro(request.form)
            if not errores:
                try:
                    if lid is None:
                        db().execute(
                            "INSERT INTO libros (codigo, titulo, autor, categoria, ejemplares, minimo) "
                            "VALUES (:codigo, :titulo, :autor, :categoria, :ejemplares, :minimo)", datos)
                        flash("Libro registrado.", "ok")
                    else:
                        db().execute(
                            "UPDATE libros SET codigo=:codigo, titulo=:titulo, autor=:autor, categoria=:categoria, "
                            "ejemplares=:ejemplares, minimo=:minimo WHERE id=:id", {**datos, "id": lid})
                        flash("Libro actualizado.", "ok")
                    db().commit()
                    return redirect(url_for("libros"))
                except sqlite3.IntegrityError:
                    errores.append("Ya existe un libro con ese código.")
            for e in errores:
                flash(e, "error")
            libro = request.form
        return render_template("libro_form.html", libro=libro, lid=lid)

    # HU-05 Eliminar libro
    @app.route("/libros/<int:lid>/eliminar", methods=["POST"])
    @login_requerido
    def libro_eliminar(lid):
        if db().execute("SELECT 1 FROM prestamos WHERE libro_id = ?", (lid,)).fetchone():
            flash("No se puede eliminar: el libro tiene préstamos registrados.", "error")
        else:
            db().execute("DELETE FROM libros WHERE id = ?", (lid,))
            db().commit()
            flash("Libro eliminado.", "ok")
        return redirect(url_for("libros"))

    # HU-07 Agregar ejemplares
    @app.route("/libros/<int:lid>/ejemplares", methods=["POST"])
    @login_requerido
    def libro_ejemplares(lid):
        cantidad = entero(request.form.get("cantidad"))
        if cantidad <= 0:
            flash("La cantidad de ejemplares debe ser mayor que 0.", "error")
        else:
            db().execute("UPDATE libros SET ejemplares = ejemplares + ? WHERE id = ?", (cantidad, lid))
            db().commit()
            flash(f"Ejemplares agregados: +{cantidad}.", "ok")
        return redirect(url_for("libros"))

    # HU-08 Registrar préstamo
    @app.route("/prestamos/nuevo", methods=["GET", "POST"])
    @login_requerido
    def prestamo():
        if request.method == "POST":
            libro = db().execute("SELECT * FROM libros WHERE id = ?", (request.form.get("libro_id"),)).fetchone()
            lector = request.form.get("lector", "").strip()
            if libro is None:
                flash("Seleccione un libro.", "error")
            elif not lector:
                flash("El nombre del lector es obligatorio.", "error")
            else:
                hoy = date.today()
                devolucion, error = calcular_prestamo(libro["ejemplares"], entero(request.form.get("dias")), hoy)
                if error:
                    flash(error, "error")
                else:
                    db().execute("INSERT INTO prestamos (libro_id, lector, fecha_prestamo, fecha_devolucion) "
                                 "VALUES (?, ?, ?, ?)", (libro["id"], lector, hoy.isoformat(), devolucion.isoformat()))
                    db().execute("UPDATE libros SET ejemplares = ejemplares - 1 WHERE id = ?", (libro["id"],))
                    db().commit()
                    flash(f"Préstamo registrado: “{libro['titulo']}” a {lector}. "
                          f"Devolver el {devolucion.strftime('%d/%m/%Y')}.", "ok")
                    return redirect(url_for("prestamo"))
        filas = db().execute("SELECT * FROM libros WHERE ejemplares > 0 ORDER BY titulo").fetchall()
        return render_template("prestamo.html", libros=filas, dias_max=DIAS_MAXIMOS)

    # HU-10 Préstamos activos y devolución
    @app.route("/prestamos")
    @login_requerido
    def prestamos_activos():
        hoy = date.today()
        filas = db().execute(
            "SELECT p.*, l.titulo FROM prestamos p JOIN libros l ON l.id = p.libro_id "
            "WHERE p.devuelto = 0 ORDER BY p.fecha_devolucion").fetchall()
        vencidos = {p["id"] for p in filas if esta_vencido(date.fromisoformat(p["fecha_devolucion"]), hoy)}
        return render_template("prestamos.html", prestamos=filas, vencidos=vencidos)

    @app.route("/prestamos/<int:pid>/devolver", methods=["POST"])
    @login_requerido
    def prestamo_devolver(pid):
        p = db().execute("SELECT * FROM prestamos WHERE id = ? AND devuelto = 0", (pid,)).fetchone()
        if p is None:
            flash("El préstamo no existe o ya fue devuelto.", "error")
        else:
            db().execute("UPDATE prestamos SET devuelto = 1 WHERE id = ?", (pid,))
            db().execute("UPDATE libros SET ejemplares = ejemplares + 1 WHERE id = ?", (p["libro_id"],))
            db().commit()
            flash("Devolución registrada.", "ok")
        return redirect(url_for("prestamos_activos"))

    # HU-11 Exportar catálogo a CSV
    @app.route("/libros/exportar")
    @login_requerido
    def exportar():
        salida = io.StringIO()
        w = csv.writer(salida)
        w.writerow(["codigo", "titulo", "autor", "categoria", "ejemplares", "minimo"])
        for l in db().execute("SELECT * FROM libros ORDER BY titulo"):
            w.writerow([l["codigo"], l["titulo"], l["autor"], l["categoria"], l["ejemplares"], l["minimo"]])
        return Response("﻿" + salida.getvalue(), mimetype="text/csv",
                        headers={"Content-Disposition": "attachment; filename=catalogo.csv"})

    return app


if __name__ == "__main__":
    create_app().run(debug=True)
