"""
Utilidades compartidas por las 5 pruebas de aceptación de Ariana (Integrante 1).
No es un archivo de pruebas: pytest no lo ejecuta.
"""
import re
import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select
from conftest import BASE_URL, CUENTAS


TARJETA_EVENTO = "article.evento-card-comprador"
TARJETA_RECOMENDACION = "article.evento-card-recomendaciones"


def _iniciar_sesion(driver, wait, rol):
    email, password = CUENTAS[rol]
    driver.get(f"{BASE_URL}/login")

    wait.until(
        EC.visibility_of_element_located((By.NAME, "email"))
    ).send_keys(email)
    driver.find_element(By.NAME, "password").send_keys(password)
    driver.find_element(By.CSS_SELECTOR, "button[type='submit']").click()

    wait.until(EC.url_contains("/dashboard"))
    assert "/dashboard" in driver.current_url


def _nombres_eventos(driver):
    return [
        tarjeta.find_element(By.CSS_SELECTOR, ".card-title").text.strip()
        for tarjeta in driver.find_elements(By.CSS_SELECTOR, TARJETA_EVENTO)
    ]


def _precios_eventos(driver):
    precios = []

    for tarjeta in driver.find_elements(By.CSS_SELECTOR, TARJETA_EVENTO):
        elementos = tarjeta.find_elements(By.CSS_SELECTOR, ".precio strong")
        if elementos:
            coincidencia = re.search(r"\d+(?:[.,]\d+)?", elementos[0].text)
            if coincidencia:
                precios.append(float(coincidencia.group(0).replace(",", ".")))

    return precios
