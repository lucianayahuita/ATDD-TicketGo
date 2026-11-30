"""
INTEGRANTE 5 — Carlos: prueba de aceptación 1 de 5
FLUJO: Cola virtual de compra y control de concurrencia (rol Comprador).

Ejecutar solo esta prueba:
    pytest pruebas_aceptacion/carlos/test_carlos_01_cupo_ocupado_entra_en_cola.py -v -s
"""
import os
import time
import uuid
from datetime import date, timedelta
import pytest
import requests
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from conftest import BASE_URL

from utilidades_carlos import (
    AUTH_URL,
    EVENTS_URL,
    QUEUE_URL,
    ADMIN,
    PROMOTOR,
    COMPRADOR_1,
    COMPRADOR_2,
    iniciar_sesion_api,
    crear_segundo_comprador,
    preparar_evento,
    iniciar_sesion_comprador,
    limpiar_entradas,
)


# ═════════════════════════════════════════════════════════════
# PRUEBA DE ACEPTACIÓN 1
# ═════════════════════════════════════════════════════════════


def cuandoElCupoConcurrenteEstaOcupado_elSegundoCompradorEntraEnCola(driver, wait):
    datos = None

    try:
        # ********* 1) PREPARACIÓN DE LA PRUEBA *********

        datos = preparar_evento()

        # ********* 2) LÓGICA DE LA PRUEBA *********

        iniciar_sesion_comprador(driver, wait)

        driver.get(f"{BASE_URL}/dashboard/evento/{datos['event_id']}")

        boton_comprar = wait.until(
            EC.element_to_be_clickable(
                (By.XPATH, "//button[normalize-space()='Comprar']")
            )
        )

        boton_comprar.click()

        # ********* 3) VERIFICACIÓN DEL RESULTADO ESPERADO *********

        cola_visible = wait.until(
            EC.visibility_of_element_located((By.CSS_SELECTOR, ".cola-espera-overlay"))
        )

        assert cola_visible.is_displayed()

        assert "Estás en la cola de espera" in cola_visible.text

        posicion = cola_visible.find_element(
            By.CSS_SELECTOR, ".cola-posicion-numero"
        ).text

        assert (
            posicion == "#1"
        ), f"Se esperaba la posición #1, pero se obtuvo {posicion}"

    finally:
        if datos:
            limpiar_entradas(datos["event_id"], datos)
