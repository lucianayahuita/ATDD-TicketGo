"""
INTEGRANTE 1 — Ariana: prueba de aceptación 2 de 5
FLUJO: Búsqueda, ordenamiento y filtrado de eventos (rol Comprador).

Ejecutar solo esta prueba:
    pytest pruebas_aceptacion/ariana/test_ariana_02_buscar_por_ciudad.py -v -s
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
# PRUEBA DE ACEPTACIÓN 2
# Historia de Usuario: Como comprador quiero buscar eventos por ciudad
#                      para ver solo los eventos que se realizan donde estoy.
# Prueba de Aceptación / Caso de Prueba 17: Buscar eventos por ciudad.
# Resultado Esperado: Solo se muestran los eventos que corresponden a la
#                     ciudad buscada ("La Paz").
#
# Ejecutar:  pytest pruebas_aceptacion/ariana/test_ariana_02_buscar_por_ciudad.py -s
# ******************************************************************************
def cuandoCompradorBuscaPorCiudadDebeMostrarEventosCoincidentes(driver, wait):
    # 1) PREPARACIÓN
    _iniciar_sesion(driver, wait, "comprador")
    driver.get(f"{BASE_URL}/dashboard/eventos")

    tarjetas = wait.until(
        EC.visibility_of_all_elements_located((By.CSS_SELECTOR, TARJETA_EVENTO))
    )
    assert tarjetas, "No hay eventos disponibles para buscar."

    # Ciudad del criterio de aceptación. Debe existir en eventos publicados.
    ciudad = "La Paz"
    assert any(ciudad.lower() in tarjeta.text.lower() for tarjeta in tarjetas), (
        f"No hay eventos publicados que muestren la ciudad '{ciudad}'."
    )

    # 2) LÓGICA
    busqueda = wait.until(
        EC.visibility_of_element_located(
            (
                By.CSS_SELECTOR,
                'input[placeholder="Nombre, ubicación o categoría..."]',
            )
        )
    )
    busqueda.clear()
    busqueda.send_keys(ciudad)

    def resultados_corresponden_a_ciudad(navegador):
        resultados = navegador.find_elements(
            By.CSS_SELECTOR, TARJETA_EVENTO
        )
        return resultados and all(
            ciudad.lower() in tarjeta.text.lower()
            for tarjeta in resultados
        )

    wait.until(resultados_corresponden_a_ciudad)

    # 3) VERIFICACIÓN
    resultados = driver.find_elements(By.CSS_SELECTOR, TARJETA_EVENTO)
    assert resultados, f"No se encontraron eventos para la ciudad '{ciudad}'."
    assert all(ciudad.lower() in tarjeta.text.lower() for tarjeta in resultados), (
        f"Se mostraron eventos que no corresponden a '{ciudad}'."
    )
