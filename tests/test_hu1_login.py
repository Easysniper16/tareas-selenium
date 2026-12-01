"""HU-1: Inicio de sesión."""
from selenium.webdriver.common.by import By

from tests.helpers import esperar, hacer_login


def test_hu1_login_camino_feliz(driver, base_url):
    hacer_login(driver, base_url)
    assert esperar(driver, "#titulo-pagina").text == "Mis tareas"
    assert driver.current_url.endswith("/tareas")


def test_hu1_login_negativo_clave_incorrecta(driver, base_url):
    hacer_login(driver, base_url, clave="clave-equivocada")
    assert "Credenciales inválidas" in esperar(driver, "#mensaje-error").text
    assert driver.current_url.endswith("/login")


def test_hu1_login_limite_usuario_muy_largo(driver, base_url):
    hacer_login(driver, base_url, usuario="a" * 256)
    assert "Credenciales inválidas" in esperar(driver, "#mensaje-error").text
    assert driver.find_elements(By.ID, "btn-login")  # sigue en el formulario, sin errores
