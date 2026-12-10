"""Pruebas de integración: rutas HTTP + base de datos SQLite temporal. Una sección por historia de usuario."""
import sqlite3

from conftest import crear_libro


def prestar(client, libro_id="1", lector="Ana Pérez", dias="7"):
    return client.post("/prestamos/nuevo", data={"libro_id": libro_id, "lector": lector, "dias": dias},
                       follow_redirects=True)


# HU-01 Registro de usuario
def test_hu01_registro_exitoso(client):
    r = client.post("/registro", data={"usuario": "ana", "clave": "123456"}, follow_redirects=True)
    assert "Usuario registrado" in r.get_data(as_text=True)


def test_hu01_usuario_duplicado(client):
    client.post("/registro", data={"usuario": "ana", "clave": "123456"})
    r = client.post("/registro", data={"usuario": "ana", "clave": "123456"})
    assert "Ese usuario ya existe" in r.get_data(as_text=True)


def test_hu01_clave_corta(client):
    r = client.post("/registro", data={"usuario": "ana", "clave": "123"})
    assert "contraseña mínimo 6" in r.get_data(as_text=True)


# HU-02 Inicio y cierre de sesión
def test_hu02_login_correcto(auth):
    assert "Usuario: biblio" in auth.get("/libros").get_data(as_text=True)


def test_hu02_login_incorrecto(client):
    client.post("/registro", data={"usuario": "ana", "clave": "123456"})
    r = client.post("/login", data={"usuario": "ana", "clave": "malaclave"})
    assert "Usuario o contraseña incorrectos" in r.get_data(as_text=True)


def test_hu02_rutas_protegidas_sin_sesion(client):
    r = client.get("/libros")
    assert r.status_code == 302 and "/login" in r.headers["Location"]


def test_hu02_logout(auth):
    auth.get("/logout")
    assert auth.get("/libros").status_code == 302


# HU-03 Registrar libro
def test_hu03_registrar_libro(auth):
    html = crear_libro(auth).get_data(as_text=True)
    assert "Libro registrado" in html and "Cien años de soledad" in html


def test_hu03_codigo_duplicado(auth):
    crear_libro(auth)
    r = crear_libro(auth, titulo="Otro")
    assert "Ya existe un libro con ese código" in r.get_data(as_text=True)


def test_hu03_datos_invalidos(auth):
    r = crear_libro(auth, ejemplares="-2", autor="")
    html = r.get_data(as_text=True)
    assert "Los ejemplares no pueden ser negativos" in html and "El autor es obligatorio" in html


# HU-04 Editar libro
def test_hu04_editar_libro(auth):
    crear_libro(auth)
    r = auth.post("/libros/1/editar", data=dict(codigo="L001", titulo="Cien años de soledad (Ed. 2017)",
                                               autor="Gabriel García Márquez", categoria="Novela",
                                               ejemplares="5", minimo="1"), follow_redirects=True)
    html = r.get_data(as_text=True)
    assert "Libro actualizado" in html and "(Ed. 2017)" in html


# HU-05 Eliminar libro
def test_hu05_eliminar_libro(auth):
    crear_libro(auth)
    html = auth.post("/libros/1/eliminar", follow_redirects=True).get_data(as_text=True)
    assert "Libro eliminado" in html and "Cien años de soledad" not in html


def test_hu05_no_elimina_libro_con_prestamos(auth):
    crear_libro(auth)
    prestar(auth)
    r = auth.post("/libros/1/eliminar", follow_redirects=True)
    assert "tiene préstamos registrados" in r.get_data(as_text=True)


# HU-06 Buscar libros
def test_hu06_buscar_por_autor(auth):
    crear_libro(auth)
    crear_libro(auth, codigo="L002", titulo="La fiesta del chivo", autor="Mario Vargas Llosa")
    html = auth.get("/libros?q=vargas").get_data(as_text=True)
    assert "La fiesta del chivo" in html and "Cien años de soledad" not in html


# HU-07 Agregar ejemplares
def test_hu07_agregar_ejemplares(auth):
    crear_libro(auth, ejemplares="2")
    html = auth.post("/libros/1/ejemplares", data={"cantidad": "3"}, follow_redirects=True).get_data(as_text=True)
    assert "Ejemplares agregados: +3" in html and '<td class="ejemplares">5</td>' in html


def test_hu07_cantidad_invalida(auth):
    crear_libro(auth)
    r = auth.post("/libros/1/ejemplares", data={"cantidad": "0"}, follow_redirects=True)
    assert "debe ser mayor que 0" in r.get_data(as_text=True)


# HU-08 Registrar préstamo
def test_hu08_prestamo_descuenta_ejemplar(auth):
    crear_libro(auth, ejemplares="3")
    html = prestar(auth).get_data(as_text=True)
    assert "Préstamo registrado" in html and "Ana Pérez" in html
    assert '<td class="ejemplares">2</td>' in auth.get("/libros").get_data(as_text=True)


def test_hu08_prestamo_sin_ejemplares(auth):
    crear_libro(auth, ejemplares="0")
    html = prestar(auth).get_data(as_text=True)
    assert "No hay ejemplares disponibles" in html
    assert '<td class="ejemplares">0</td>' in auth.get("/libros").get_data(as_text=True)


def test_hu08_prestamo_plazo_invalido(auth):
    crear_libro(auth)
    assert "El plazo debe ser de 1 a 30 días" in prestar(auth, dias="45").get_data(as_text=True)


# HU-09 Alerta de pocos ejemplares
def test_hu09_alerta_pocos_ejemplares(auth):
    crear_libro(auth, ejemplares="1", minimo="1")
    html = auth.get("/libros").get_data(as_text=True)
    assert 'id="alerta-ejemplares"' in html and "Cien años de soledad (1)" in html


def test_hu09_sin_alerta_con_ejemplares_suficientes(auth):
    crear_libro(auth, ejemplares="10")
    assert 'id="alerta-ejemplares"' not in auth.get("/libros").get_data(as_text=True)


# HU-10 Préstamos activos y devolución
def test_hu10_listado_y_vencidos(auth, app):
    crear_libro(auth)
    prestar(auth, lector="Ana Pérez")
    prestar(auth, lector="Luis Gómez")
    with sqlite3.connect(app.config["DATABASE"]) as con:  # simula un préstamo ya vencido
        con.execute("UPDATE prestamos SET fecha_devolucion = '2000-01-01' WHERE lector = 'Luis Gómez'")
    html = auth.get("/prestamos").get_data(as_text=True)
    assert '<span id="total-activos">2</span>' in html and '<span id="total-vencidos">1</span>' in html


def test_hu10_devolucion_suma_ejemplar(auth):
    crear_libro(auth, ejemplares="3")
    prestar(auth)
    html = auth.post("/prestamos/1/devolver", follow_redirects=True).get_data(as_text=True)
    assert "Devolución registrada" in html and "No hay préstamos activos" in html
    assert '<td class="ejemplares">3</td>' in auth.get("/libros").get_data(as_text=True)


def test_hu10_no_devuelve_dos_veces(auth):
    crear_libro(auth)
    prestar(auth)
    auth.post("/prestamos/1/devolver")
    r = auth.post("/prestamos/1/devolver", follow_redirects=True)
    assert "ya fue devuelto" in r.get_data(as_text=True)


# HU-11 Exportar catálogo a CSV
def test_hu11_exportar_csv(auth):
    crear_libro(auth)
    r = auth.get("/libros/exportar")
    assert r.mimetype == "text/csv"
    texto = r.get_data(as_text=True)
    assert "codigo,titulo,autor" in texto and "L001,Cien años de soledad,Gabriel García Márquez,Novela,5,1" in texto
