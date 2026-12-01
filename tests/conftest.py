import base64
import os
import re
import threading
import time
from pathlib import Path

import pytest
from pytest_html import extras
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.remote.webdriver import WebDriver
from werkzeug.serving import make_server

from app.app import create_app
from tests.helpers import hacer_login, pausa, esperar

RAIZ = Path(__file__).resolve().parent.parent
CAPTURAS = RAIZ / "reports" / "screenshots"


@pytest.fixture(scope="session")
def base_url(tmp_path_factory):
    """Levanta la aplicación con una base de datos temporal para las pruebas."""
    db = tmp_path_factory.mktemp("db") / "pruebas.db"
    servidor = make_server("127.0.0.1", 0, create_app(str(db)), threaded=True)
    hilo = threading.Thread(target=servidor.serve_forever, daemon=True)
    hilo.start()
    yield f"http://127.0.0.1:{servidor.server_port}"
    servidor.shutdown()


@pytest.fixture
def driver():
    """Un navegador Chrome nuevo por prueba. HEADLESS=1 lo oculta."""
    opciones = Options()
    opciones.add_argument("--window-size=1280,900")
    if os.getenv("HEADLESS") == "1":
        opciones.add_argument("--headless=new")
    navegador = webdriver.Chrome(options=opciones)
    yield navegador
    pausa(float(os.getenv("SLOW", "0")) * 2)
    navegador.quit()


@pytest.fixture
def sesion(driver, base_url):
    """Navegador con la sesión ya iniciada, parado en la lista de tareas."""
    hacer_login(driver, base_url)
    esperar(driver, "#titulo-pagina")
    driver.base_url = base_url
    return driver


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """Toma una captura automática al terminar cada prueba y la agrega al reporte HTML."""
    resultado = yield
    reporte = resultado.get_result()
    if reporte.when != "call":
        return
    navegador = next((v for v in item.funcargs.values() if isinstance(v, WebDriver)), None)
    if navegador is None:
        return
    try:
        CAPTURAS.mkdir(parents=True, exist_ok=True)
        estado = "PASO" if reporte.passed else "FALLO"
        nombre = re.sub(r"[^\w\-]+", "_", item.name)
        ruta = CAPTURAS / f"{estado}_{nombre}.png"
        navegador.save_screenshot(str(ruta))
        contenido = base64.b64encode(ruta.read_bytes()).decode()
        reporte.extras = getattr(reporte, "extras", []) + [extras.png(contenido, name=ruta.name)]
    except Exception as error:  # la captura nunca debe romper la prueba
        print(f"No se pudo tomar la captura: {error}")
