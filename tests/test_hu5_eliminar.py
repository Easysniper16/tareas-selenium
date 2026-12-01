"""HU-5: Eliminar tareas. (Va al final porque una prueba vacía la lista.)"""
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait

from tests.helpers import (aceptar_confirmacion, cancelar_confirmacion, crear_tarea,
                           esperar, esperar_sin_fila, fila, nombre_unico)


def test_hu5_eliminar_camino_feliz(sesion):
    titulo = nombre_unico("Eliminar")
    crear_tarea(sesion, titulo)
    esperar(sesion, "#mensaje-exito")
    fila(sesion, titulo).find_element(By.CSS_SELECTOR, ".btn-eliminar").click()
    aceptar_confirmacion(sesion)
    assert "eliminada correctamente" in esperar(sesion, "#mensaje-exito").text
    esperar_sin_fila(sesion, titulo)


def test_hu5_eliminar_negativo_cancelar_confirmacion(sesion):
    titulo = nombre_unico("NoEliminar")
    crear_tarea(sesion, titulo)
    esperar(sesion, "#mensaje-exito")
    fila(sesion, titulo).find_element(By.CSS_SELECTOR, ".btn-eliminar").click()
    cancelar_confirmacion(sesion)
    assert fila(sesion, titulo).is_displayed()  # la tarea sigue ahí


def test_hu5_eliminar_limite_borrar_todas_deja_lista_vacia(sesion):
    crear_tarea(sesion, nombre_unico("Ultima"))
    esperar(sesion, "#mensaje-exito")
    while sesion.find_elements(By.CSS_SELECTOR, "tr.tarea"):
        cantidad = len(sesion.find_elements(By.CSS_SELECTOR, "tr.tarea"))
        sesion.find_element(By.CSS_SELECTOR, "tr.tarea .btn-eliminar").click()
        aceptar_confirmacion(sesion)
        WebDriverWait(sesion, 6).until(
            lambda d: len(d.find_elements(By.CSS_SELECTOR, "tr.tarea")) < cantidad
        )
    assert "No hay tareas" in esperar(sesion, "#sin-resultados").text
