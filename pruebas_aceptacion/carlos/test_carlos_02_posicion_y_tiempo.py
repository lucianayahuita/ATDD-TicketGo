"""
INTEGRANTE 5 — Carlos: prueba de aceptación 2 de 5
FLUJO: Cola virtual de compra y control de concurrencia (rol Comprador).

Ejecutar solo esta prueba:
    pytest pruebas_aceptacion/carlos/test_carlos_02_posicion_y_tiempo.py -v -s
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


def cuandoElCompradorConsultaSuPosicionYTiempoEstimado_debeVerDatosActualizados(
    driver, wait
):
    # ********* 1) PREPARACIÓN *********

    datos = preparar_evento()

    try:
        # Iniciar sesión con el segundo comprador
        iniciar_sesion_comprador(driver, wait)

        # Abrir el detalle del evento
        driver.get(f"{BASE_URL}/dashboard/evento/{datos['event_id']}")

        # ********* 2) LÓGICA DE LA PRUEBA *********

        # Intentar comprar para ingresar a la cola
        boton_comprar = wait.until(
            EC.element_to_be_clickable(
                (By.XPATH, "//button[normalize-space()='Comprar']")
            )
        )
        boton_comprar.click()

        # Esperar a que aparezca la interfaz de cola
        wait.until(
            EC.visibility_of_element_located((By.CSS_SELECTOR, ".cola-espera-overlay"))
        )

        # Consultar la posición y ETA directamente en el servicio real
        respuesta = requests.get(
            f"{QUEUE_URL}/api/v1/queue/{datos['event_id']}/position/",
            headers={"Authorization": f"Bearer {datos['buyer2_token']}"},
            timeout=10,
        )

        resultado = respuesta.json()

        # ********* 3) VERIFICACIÓN / ASSERT *********

        assert (
            respuesta.status_code == 200
        ), f"Error al consultar posición: {respuesta.text}"

        assert (
            resultado.get("queued") is True
        ), "El comprador debería continuar esperando en la cola."

        assert (
            resultado.get("status") == "waiting"
        ), f"Estado inesperado: {resultado.get('status')}"

        assert isinstance(
            resultado.get("position"), int
        ), "La posición debe ser un número entero."

        assert resultado["position"] == 1, (
            f"Se esperaba la posición 1, " f"pero se obtuvo {resultado['position']}."
        )

        assert isinstance(
            resultado.get("estimated_wait_seconds"), int
        ), "El tiempo estimado en segundos debe ser un número entero."

        assert (
            resultado["estimated_wait_seconds"] >= 0
        ), "El tiempo estimado no puede ser negativo."

        assert isinstance(
            resultado.get("estimated_wait_minutes"), int
        ), "El tiempo estimado en minutos debe ser un número entero."

        # Verificar que la interfaz muestre la posición
        posicion_ui = wait.until(
            EC.visibility_of_element_located((By.CSS_SELECTOR, ".cola-posicion-numero"))
        )

        assert (
            posicion_ui.text == "#1"
        ), f"Posición incorrecta en pantalla: {posicion_ui.text}"

        # Verificar que la interfaz muestre el tiempo estimado
        eta_ui = wait.until(
            EC.visibility_of_element_located((By.CSS_SELECTOR, ".cola-eta strong"))
        )

        assert eta_ui.text.strip() != "", "No se muestra el tiempo estimado de espera."

        print("\n========== RESULTADO CASO 2 ==========")
        print("Posición:", resultado["position"])
        print("Espera estimada (segundos):", resultado["estimated_wait_seconds"])
        print("Espera estimada (minutos):", resultado["estimated_wait_minutes"])
        print("Tiempo mostrado en pantalla:", eta_ui.text)
        print("======================================\n")

    finally:
        # Limpiar las entradas de ambos compradores
        limpiar_entradas(datos["event_id"], datos)
