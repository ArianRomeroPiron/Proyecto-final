import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from app import create_app  # noqa: E402


@pytest.fixture
def app(tmp_path):
    return create_app(str(tmp_path / "test.db"))


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def auth(client):
    """Cliente con un usuario (bibliotecario) registrado y con sesión iniciada."""
    client.post("/registro", data={"usuario": "biblio", "clave": "secreta123"})
    client.post("/login", data={"usuario": "biblio", "clave": "secreta123"})
    return client


def crear_libro(client, **cambios):
    datos = dict(codigo="L001", titulo="Cien años de soledad", autor="Gabriel García Márquez",
                 categoria="Novela", ejemplares="5", minimo="1")
    datos.update(cambios)
    return client.post("/libros/nuevo", data=datos, follow_redirects=True)
