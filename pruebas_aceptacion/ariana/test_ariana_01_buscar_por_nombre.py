"""
INTEGRANTE 1 — Ariana: prueba de aceptación 1 de 5
FLUJO: Búsqueda, ordenamiento y filtrado de eventos (rol Comprador).

Ejecutar solo esta prueba:
    pytest pruebas_aceptacion/ariana/test_ariana_01_buscar_por_nombre.py -v -s
"""
import re
import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select
from conftest import BASE_URL, CUENTAS

from utilidades_ariana import (
    TARJETA_EVENTO,
    TARJETA_RECOMENDACION,
    _iniciar_sesion,
    _nombres_eventos,
    _precios_eventos,
)


# ******************************************************************************
# PRUEBA DE ACEPTACIÓN 1
# Historia de Usuario: Como comprador quiero buscar eventos por su nombre
#                      para encontrar rápidamente el evento que me interesa.
# Prueba de Aceptación / Caso de Prueba 16: Buscar eventos por nombre.
# Resultado Esperado: Solo se muestran los eventos cuyo nombre contiene
#                     el texto buscado.
#
# Ejecutar:  pytest pruebas_aceptacion/ariana/test_ariana_01_buscar_por_nombre.py -s
# ******************************************************************************
def cuandoCompradorBuscaPorNombreDebeMostrarEventosCoincidentes(driver, wait):
    # 1) PREPARACIÓN
    _iniciar_sesion(driver, wait, "comprador")
    driver.get(f"{BASE_URL}/dashboard/eventos")

    tarjetas = wait.until(
        EC.visibility_of_all_elements_located((By.CSS_SELECTOR, TARJETA_EVENTO))
    )
    assert tarjetas, "No hay eventos disponibles para buscar."

    nombre = tarjetas[0].find_element(
        By.CSS_SELECTOR, ".card-title"
    ).text.strip()
    assert nombre, "El primer evento no tiene nombre visible."

    # 2) LÓGICA
    busqueda = wait.until(
        EC.visibility_of_element_located(
            (
                By.CSS_SELECTOR,
                'input[placeholder="Nombre, ubicación o categoría..."]',
            )
        )
    )
    busqueda.send_keys(nombre)

    wait.until(
        lambda navegador: (
            _nombres_eventos(navegador)
            and all(nombre.lower() in resultado.lower()
                    for resultado in _nombres_eventos(navegador))
        )
    )

    # 3) VERIFICACIÓN
    resultados = _nombres_eventos(driver)
    assert resultados, "La búsqueda no mostró eventos."
    assert all(nombre.lower() in resultado.lower() for resultado in resultados)
