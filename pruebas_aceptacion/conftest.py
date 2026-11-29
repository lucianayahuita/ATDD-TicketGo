"""
Configuración compartida de las pruebas de aceptación (ATDD) de TicketGo.

pytest carga este archivo automáticamente. Equivale a @BeforeTest / @AfterTest
del ejemplo en Java del docente: abre Chrome antes de cada prueba y lo cierra al final.

Variables de entorno opcionales:
  BASE_URL  -> URL del frontend (por defecto http://localhost:3000)
  HEADLESS  -> "1" para ejecutar Chrome sin ventana
"""
import os

import pytest
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

BASE_URL = os.getenv("BASE_URL", "http://localhost:3000").rstrip("/")
TIEMPO_ESPERA = 10  # segundos máximos para esperar un elemento

# Cuentas de prueba creadas por `seed_users.py` en el proyecto TicketGo
CUENTAS = {
    "superadmin": ("admin@ticketproject.com", "Admin1234!"),
    "admin": ("admin2@ticketproject.com", "Admin1234!"),
    "promotor": ("promotor@ticketproject.com", "Promotor1234!"),
    "comprador": ("comprador@ticketproject.com", "Comprador1234!"),
}


# ──────────────────────────────────────────────────────────────────────────────
# Fixtures (se reciben como parámetro en cada prueba)
# ──────────────────────────────────────────────────────────────────────────────
@pytest.fixture
def driver():
    """Abre Chrome antes de la prueba y lo cierra al terminar."""
    opciones = webdriver.ChromeOptions()
    if os.getenv("HEADLESS") == "1":
        opciones.add_argument("--headless=new")
    opciones.add_argument("--window-size=1366,900")

    # Selenium 4 descarga y configura ChromeDriver automáticamente
    navegador = webdriver.Chrome(options=opciones)
    yield navegador
    navegador.quit()


@pytest.fixture
def wait(driver):
    """Espera explícita: evita usar sleep(), espera solo lo necesario."""
    return WebDriverWait(driver, TIEMPO_ESPERA)


@pytest.fixture
def iniciar_sesion(driver, wait):
    """
    Atajo para la PREPARACIÓN de las pruebas que necesitan un usuario logueado.
    Uso:  iniciar_sesion("comprador")
    """
    def _iniciar_sesion(rol):
        email, password = CUENTAS[rol]
        driver.get(f"{BASE_URL}/login")
        wait.until(EC.visibility_of_element_located((By.NAME, "email"))).send_keys(email)
        driver.find_element(By.NAME, "password").send_keys(password)
        driver.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
        wait.until(EC.url_contains("/dashboard"))

    return _iniciar_sesion
