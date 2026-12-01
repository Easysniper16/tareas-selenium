"""HU-2: Crear tareas."""
from tests.helpers import crear_tarea, esperar, fila, nombre_unico, sufijo


def test_hu2_crear_camino_feliz(sesion):
    titulo = nombre_unico("Crear")
    crear_tarea(sesion, titulo, "Descripción de prueba")
    assert "creada correctamente" in esperar(sesion, "#mensaje-exito").text
    assert fila(sesion, titulo).is_displayed()


def test_hu2_crear_negativo_titulo_vacio(sesion):
    crear_tarea(sesion, "   ")
    assert "obligatorio" in esperar(sesion, "#mensaje-error").text


def test_hu2_crear_limite_titulo_100_y_101_caracteres(sesion):
    titulo_100 = "L" * 92 + sufijo(8)
    assert len(titulo_100) == 100
    crear_tarea(sesion, titulo_100)
    assert "creada correctamente" in esperar(sesion, "#mensaje-exito").text
    assert fila(sesion, titulo_100).is_displayed()

    crear_tarea(sesion, "M" * 101)
    assert "100 caracteres" in esperar(sesion, "#mensaje-error").text
