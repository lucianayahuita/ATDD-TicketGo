"""
INTEGRANTE 5 — Carlos: prueba de aceptación 3 de 5
FLUJO: Cola virtual de compra y control de concurrencia (rol Comprador).

Ejecutar solo esta prueba:
    pytest pruebas_aceptacion/carlos/test_carlos_03_abandonar_cola.py -v -s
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


def cuandoElCompradorAbandonaLaCola_debeLiberarSuPosicion(driver, wait):
    # ********* 1) PREPARACIÓN *********

    datos = preparar_evento()

    try:
        # Iniciar sesión con el segundo comprador
        iniciar_sesion_comprador(driver, wait)

        # Abrir el detalle del evento
        driver.get(f"{BASE_URL}/dashboard/evento/{datos['event_id']}")

        # ********* 2) LÓGICA DE LA PRUEBA *********

        # Comprar para ingresar a la cola de espera
        boton_comprar = wait.until(
            EC.element_to_be_clickable(
                (By.XPATH, "//button[normalize-space()='Comprar']")
            )
        )
        boton_comprar.click()

        # Esperar a que aparezca la cola
        wait.until(
            EC.visibility_of_element_located((By.CSS_SELECTOR, ".cola-espera-overlay"))
        )

        # Presionar el botón para abandonar la cola
        boton_salir = wait.until(
            EC.element_to_be_clickable(
                (By.XPATH, "//button[contains(., 'Salir de la cola')]")
            )
        )
        boton_salir.click()

        # Aceptar la confirmación del navegador
        alerta = wait.until(EC.alert_is_present())
        alerta.accept()

        # Esperar a que desaparezca la interfaz de cola
        wait.until(
            EC.invisibility_of_element_located(
                (By.CSS_SELECTOR, ".cola-espera-overlay")
            )
        )

        # Consultar el estado real del comprador en el backend.
        # La pantalla de cola se oculta antes de que el servidor termine de
        # procesar la salida, por eso se consulta varias veces (hasta ~15 s)
        # hasta que el backend confirme que el comprador ya no está en cola.
        for _intento in range(15):
            respuesta = requests.get(
                f"{QUEUE_URL}/api/v1/queue/{datos['event_id']}/position/",
                headers={"Authorization": f"Bearer {datos['buyer2_token']}"},
                timeout=10,
            )
            resultado = respuesta.json()
            if respuesta.status_code != 200 or resultado.get("queued") is False:
                break
            time.sleep(1)

        # ********* 3) VERIFICACIÓN / ASSERT *********

        assert (
            respuesta.status_code == 200
        ), f"Error consultando el estado: {respuesta.text}"

        assert (
            resultado.get("queued") is False
        ), "El comprador continúa apareciendo como parte de la cola."

        assert resultado.get("status") == "left", (
            f"Se esperaba el estado 'left', "
            f"pero se obtuvo: {resultado.get('status')}"
        )

        # Verificar que la interfaz ya no muestre la cola
        assert (
            len(driver.find_elements(By.CSS_SELECTOR, ".cola-espera-overlay")) == 0
        ), "La pantalla de cola continúa visible."

        print("\n========== RESULTADO CASO 3 ==========")
        print("El comprador abandonó la cola correctamente.")
        print("Estado en backend:", resultado.get("status"))
        print("La pantalla de espera desapareció.")
        print("======================================\n")

    finally:
        # Limpiar las entradas de ambos compradores
        limpiar_entradas(datos["event_id"], datos)
