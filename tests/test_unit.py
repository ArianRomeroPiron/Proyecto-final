"""Pruebas unitarias de las reglas de negocio (sin base de datos ni navegador)."""
from datetime import date

from app import calcular_prestamo, esta_vencido, pocos_ejemplares, validar_libro

VALIDO = dict(codigo="978-1", titulo="Don Quijote", autor="Cervantes", categoria="Clásico", ejemplares="3", minimo="1")
HOY = date(2026, 12, 1)


def test_libro_valido_no_tiene_errores():
    libro, errores = validar_libro(VALIDO)
    assert errores == []
    assert libro["ejemplares"] == 3 and libro["titulo"] == "Don Quijote"


def test_libro_sin_campos_obligatorios():
    _, errores = validar_libro({"ejemplares": "1"})
    assert len(errores) == 4


def test_ejemplares_negativos_o_texto_son_rechazados():
    assert validar_libro({**VALIDO, "ejemplares": "-1"})[1] == ["Los ejemplares no pueden ser negativos."]
    assert validar_libro({**VALIDO, "ejemplares": "abc"})[1] == ["Los ejemplares deben ser un número entero."]


def test_minimo_por_defecto_es_1():
    libro, _ = validar_libro({**VALIDO, "minimo": ""})
    assert libro["minimo"] == 1


def test_prestamo_calcula_fecha_de_devolucion():
    assert calcular_prestamo(2, 7, HOY) == (date(2026, 12, 8), None)


def test_prestamo_sin_ejemplares():
    fecha, error = calcular_prestamo(0, 7, HOY)
    assert fecha is None and "No hay ejemplares" in error


def test_prestamo_con_plazo_invalido():
    assert calcular_prestamo(2, 0, HOY)[1] == "El plazo debe ser de 1 a 30 días."
    assert calcular_prestamo(2, 31, HOY)[1] == "El plazo debe ser de 1 a 30 días."


def test_pocos_ejemplares():
    assert pocos_ejemplares(1, 1) is True
    assert pocos_ejemplares(2, 1) is False


def test_prestamo_vencido():
    assert esta_vencido(date(2026, 11, 30), HOY) is True
    assert esta_vencido(HOY, HOY) is False
