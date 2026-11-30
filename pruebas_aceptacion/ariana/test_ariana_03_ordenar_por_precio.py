"""
INTEGRANTE 1 — Ariana: prueba de aceptación 3 de 5
FLUJO: Búsqueda, ordenamiento y filtrado de eventos (rol Comprador).

Ejecutar solo esta prueba:
    pytest pruebas_aceptacion/ariana/test_ariana_03_ordenar_por_precio.py -v -s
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
# PRUEBA DE ACEPTACIÓN 3
# Historia de Usuario: Como comprador quiero ordenar los eventos por precio
#                      para comparar opciones según mi presupuesto.
# Prueba de Aceptación / Caso de Prueba 19: Ordenar eventos por precio ascendente y descendente.
# Resultado Esperado: Los eventos se muestran de menor a mayor precio y luego
#                     de mayor a menor precio.
#
# Ejecutar:  pytest pruebas_aceptacion/ariana/test_ariana_03_ordenar_por_precio.py -s
# ******************************************************************************
def cuandoCompradorOrdenaPorPrecioDebeVerAmbosOrdenes(driver, wait):
    # 1) PREPARACIÓN
    _iniciar_sesion(driver, wait, "comprador")
    driver.get(f"{BASE_URL}/dashboard/eventos")

    wait.until(
        EC.visibility_of_all_elements_located((By.CSS_SELECTOR, TARJETA_EVENTO))
    )

    selector_css = ".explorar-filtros .filtro-grupo:nth-child(3) select"

    # 2) LÓGICA — menor a mayor
    Select(wait.until(
        EC.visibility_of_element_located((By.CSS_SELECTOR, selector_css))
    )).select_by_value("precio_asc")

    wait.until(
        lambda navegador: Select(
            navegador.find_element(By.CSS_SELECTOR, selector_css)
        ).first_selected_option.get_attribute("value") == "precio_asc"
    )
    precios_asc = _precios_eventos(driver)

    # 2) LÓGICA — mayor a menor
    Select(wait.until(
        EC.visibility_of_element_located((By.CSS_SELECTOR, selector_css))
    )).select_by_value("precio_desc")

    wait.until(
        lambda navegador: Select(
            navegador.find_element(By.CSS_SELECTOR, selector_css)
        ).first_selected_option.get_attribute("value") == "precio_desc"
    )
    precios_desc = _precios_eventos(driver)

    # 3) VERIFICACIÓN
    assert len(precios_asc) >= 2, "Se necesitan al menos dos eventos con precio."
    assert precios_asc == sorted(precios_asc), (
        f"Orden ascendente incorrecto: {precios_asc}"
    )

    assert len(precios_desc) >= 2, "Se necesitan al menos dos eventos con precio."
    assert precios_desc == sorted(precios_desc, reverse=True), (
        f"Orden descendente incorrecto: {precios_desc}"
    )
