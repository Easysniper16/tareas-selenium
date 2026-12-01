"""Funciones auxiliares para las pruebas (acciones comunes sobre la interfaz)."""
import os
import time
import uuid

from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

USUARIO = "admin"
CLAVE = "Admin123!"
ESPERA = 6


def pausa(segundos=None):
    """Pausa opcional para que el video se vea con calma (variable SLOW)."""
    time.sleep(float(os.getenv("SLOW", "0")) if segundos is None else segundos)


def sufijo(largo=8):
    return uuid.uuid4().hex[:largo]


def nombre_unico(prefijo="Tarea"):
    return f"{prefijo} {sufijo()}"


def esperar(driver, css, visible=True):
    condicion = EC.visibility_of_element_located if visible else EC.presence_of_element_located
    return WebDriverWait(driver, ESPERA).until(condicion((By.CSS_SELECTOR, css)))


def escribir(driver, css, texto):
    campo = esperar(driver, css)
    campo.clear()
    campo.send_keys(texto)
    return campo


def hacer_login(driver, base_url, usuario=USUARIO, clave=CLAVE):
    driver.get(f"{base_url}/login")
    escribir(driver, "#usuario", usuario)
    escribir(driver, "#clave", clave)
    pausa()
    driver.find_element(By.ID, "btn-login").click()


def crear_tarea(driver, titulo, descripcion=""):
    escribir(driver, "#titulo", titulo)
    escribir(driver, "#descripcion", descripcion)
    pausa()
    driver.find_element(By.ID, "btn-agregar").click()


def filas_con_titulo(driver, titulo):
    return driver.find_elements(
        By.XPATH,
        f"//tr[@class='tarea'][td[@class='titulo' and normalize-space()='{titulo}']]",
    )


def fila(driver, titulo):
    WebDriverWait(driver, ESPERA).until(lambda d: len(filas_con_titulo(d, titulo)) > 0)
    return filas_con_titulo(driver, titulo)[0]


def esperar_sin_fila(driver, titulo):
    WebDriverWait(driver, ESPERA).until(lambda d: len(filas_con_titulo(d, titulo)) == 0)


def aceptar_confirmacion(driver):
    WebDriverWait(driver, ESPERA).until(EC.alert_is_present())
    driver.switch_to.alert.accept()


def cancelar_confirmacion(driver):
    WebDriverWait(driver, ESPERA).until(EC.alert_is_present())
    driver.switch_to.alert.dismiss()
