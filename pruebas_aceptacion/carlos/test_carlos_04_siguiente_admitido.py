"""
INTEGRANTE 5 — Carlos: prueba de aceptación 4 de 5
FLUJO: Cola virtual de compra y control de concurrencia (rol Comprador).

Ejecutar solo esta prueba:
    pytest pruebas_aceptacion/carlos/test_carlos_04_siguiente_admitido.py -v -s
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


def cuandoSeLiberaUnCupo_elSiguienteCompradorEsAdmitido(driver, wait):
    # ********* 1) PREPARACIÓN *********

    datos = preparar_evento()

    try:
        # Iniciar sesión con el segundo comprador
        iniciar_sesion_comprador(driver, wait)

        # Abrir el detalle del evento
        driver.get(f"{BASE_URL}/dashboard/evento/{datos['event_id']}")

        # ********* 2) LÓGICA DE LA PRUEBA *********

        # El segundo comprador intenta comprar e ingresa a la cola
        boton_comprar = wait.until(
            EC.element_to_be_clickable(
                (By.XPATH, "//button[normalize-space()='Comprar']")
            )
        )
        boton_comprar.click()

        # Confirmar que el segundo comprador está esperando
        wait.until(
            EC.visibility_of_element_located((By.CSS_SELECTOR, ".cola-espera-overlay"))
        )

        # Liberar el cupo del primer comprador mediante el endpoint real
        respuesta_salida = requests.delete(
            f"{QUEUE_URL}/api/v1/queue/{datos['event_id']}/leave/",
            headers={"Authorization": f"Bearer {datos['buyer1_token']}"},
            timeout=10,
        )

        assert (
            respuesta_salida.status_code == 200
        ), f"No se pudo liberar el cupo: {respuesta_salida.text}"

        # Consultar el estado del segundo comprador
        respuesta_posicion = requests.get(
            f"{QUEUE_URL}/api/v1/queue/{datos['event_id']}/position/",
            headers={"Authorization": f"Bearer {datos['buyer2_token']}"},
            timeout=10,
        )

        resultado = respuesta_posicion.json()

        # ********* 3) VERIFICACIÓN / ASSERT *********

        assert (
            respuesta_posicion.status_code == 200
        ), f"Error consultando la posición: {respuesta_posicion.text}"

        assert (
            resultado.get("queued") is False
        ), "El segundo comprador continúa en espera."

        assert resultado.get("status") == "admitted", (
            f"Se esperaba 'admitted', pero se obtuvo: " f"{resultado.get('status')}"
        )

        # El frontend debe detectar la admisión mediante su polling
        wait.until(
            EC.invisibility_of_element_located(
                (By.CSS_SELECTOR, ".cola-espera-overlay")
            )
        )

        print("\n========== RESULTADO CASO 4 ==========")
        print("El primer comprador liberó su cupo.")
        print("El segundo comprador fue admitido automáticamente.")
        print("Estado en backend:", resultado.get("status"))
        print("======================================\n")

    finally:
        # Limpiar las entradas de ambos compradores
        limpiar_entradas(datos["event_id"], datos)
