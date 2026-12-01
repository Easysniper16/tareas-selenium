"""HU-3: Listar y buscar tareas."""
from tests.helpers import crear_tarea, escribir, esperar, fila, nombre_unico, sufijo
from selenium.webdriver.common.by import By


def test_hu3_leer_camino_feliz_tarea_aparece_en_lista(sesion):
    titulo = nombre_unico("Leer")
    crear_tarea(sesion, titulo)
    sesion.get(f"{sesion.base_url}/tareas")
    assert fila(sesion, titulo).is_displayed()


def test_hu3_leer_negativo_busqueda_sin_resultados(sesion):
    escribir(sesion, "#buscar", nombre_unico("no-existe"))
    sesion.find_element(By.ID, "btn-buscar").click()
    assert "No hay tareas" in esperar(sesion, "#sin-resultados").text


def test_hu3_leer_limite_titulo_de_100_caracteres_se_muestra_completo(sesion):
    titulo = "P" * 92 + sufijo(8)
    assert len(titulo) == 100
    crear_tarea(sesion, titulo)
    esperar(sesion, "#mensaje-exito")
    texto = fila(sesion, titulo).find_element(By.CSS_SELECTOR, "td.titulo").text
    assert texto == titulo
