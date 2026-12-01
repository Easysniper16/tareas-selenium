"""HU-4: Editar tareas."""
from selenium.webdriver.common.by import By

from tests.helpers import (crear_tarea, escribir, esperar, esperar_sin_fila, fila,
                           nombre_unico, sufijo)


def _abrir_edicion(sesion, titulo):
    fila(sesion, titulo).find_element(By.CSS_SELECTOR, ".btn-editar").click()
    esperar(sesion, "#btn-guardar")


def _crear_y_editar(sesion, prefijo):
    titulo = nombre_unico(prefijo)
    crear_tarea(sesion, titulo)
    esperar(sesion, "#mensaje-exito")
    _abrir_edicion(sesion, titulo)
    return titulo


def test_hu4_editar_camino_feliz(sesion):
    original = _crear_y_editar(sesion, "Editar")
    nuevo = nombre_unico("Editada")
    escribir(sesion, "#titulo", nuevo)
    sesion.find_element(By.ID, "btn-guardar").click()
    assert "actualizada correctamente" in esperar(sesion, "#mensaje-exito").text
    assert fila(sesion, nuevo).is_displayed()
    esperar_sin_fila(sesion, original)


def test_hu4_editar_negativo_titulo_vacio(sesion):
    _crear_y_editar(sesion, "EditarVacio")
    escribir(sesion, "#titulo", "")
    sesion.find_element(By.ID, "btn-guardar").click()
    assert "obligatorio" in esperar(sesion, "#mensaje-error").text


def test_hu4_editar_limite_titulo_101_y_100_caracteres(sesion):
    _crear_y_editar(sesion, "EditarLimite")
    escribir(sesion, "#titulo", "Q" * 101)
    sesion.find_element(By.ID, "btn-guardar").click()
    assert "100 caracteres" in esperar(sesion, "#mensaje-error").text

    titulo_100 = "R" * 92 + sufijo(8)
    escribir(sesion, "#titulo", titulo_100)
    sesion.find_element(By.ID, "btn-guardar").click()
    assert "actualizada correctamente" in esperar(sesion, "#mensaje-exito").text
    assert fila(sesion, titulo_100).is_displayed()
