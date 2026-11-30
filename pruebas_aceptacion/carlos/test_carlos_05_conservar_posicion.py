"""
INTEGRANTE 5 — Carlos: prueba de aceptación 5 de 5
FLUJO: Cola virtual de compra y control de concurrencia (rol Comprador).

Ejecutar solo esta prueba:
    pytest pruebas_aceptacion/carlos/test_carlos_05_conservar_posicion.py -v -s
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


def cuandoElCompradorMinimizaYRegresaALaCola_debeConservarSuPosicion(driver, wait):
    datos = preparar_evento()

    try:
        # 1. PREPARACIÓN
        iniciar_sesion_comprador(driver, wait)

        driver.get(f"{BASE_URL}/dashboard/evento/{datos['event_id']}")

        boton_comprar = wait.until(
            EC.element_to_be_clickable((By.XPATH, "//button[contains(., 'Comprar')]"))
        )
        boton_comprar.click()

        wait.until(
            EC.visibility_of_element_located((By.CSS_SELECTOR, ".cola-espera-overlay"))
        )

        # Obtener la posición inicial desde el backend
        respuesta_inicial = requests.get(
            f"{QUEUE_URL}/api/v1/queue/{datos['event_id']}/position/",
            headers={"Authorization": f"Bearer {datos['buyer2_token']}"},
            timeout=10,
        )

        assert respuesta_inicial.status_code == 200
        posicion_inicial = respuesta_inicial.json()["position"]

        print(f"\nPosición inicial: {posicion_inicial}")

        # 2. LÓGICA
        boton_minimizar = wait.until(
            EC.element_to_be_clickable(
                (By.XPATH, "//button[contains(., 'Minimizar y navegar')]")
            )
        )
        boton_minimizar.click()

        # Comprobar que desapareció la pantalla de espera
        wait.until(
            EC.invisibility_of_element_located(
                (By.CSS_SELECTOR, ".cola-espera-overlay")
            )
        )

        # Comprobar que aparece el banner flotante
        banner = wait.until(
            EC.visibility_of_element_located(
                (By.XPATH, "//*[contains(text(), 'En cola de espera')]")
            )
        )

        assert banner.is_displayed()

        # Volver a abrir la cola desde el botón "Ver"
        boton_ver = wait.until(
            EC.element_to_be_clickable((By.XPATH, "//button[normalize-space()='Ver']"))
        )
        boton_ver.click()

        # 3. VERIFICACIÓN / ASSERT
        overlay = wait.until(
            EC.visibility_of_element_located((By.CSS_SELECTOR, ".cola-espera-overlay"))
        )

        assert overlay.is_displayed()

        respuesta_final = requests.get(
            f"{QUEUE_URL}/api/v1/queue/{datos['event_id']}/position/",
            headers={"Authorization": f"Bearer {datos['buyer2_token']}"},
            timeout=10,
        )

        assert respuesta_final.status_code == 200

        estado_final = respuesta_final.json()

        assert estado_final["queued"] is True
        assert estado_final["status"] == "waiting"
        assert estado_final["position"] <= posicion_inicial

        posicion_mostrada = wait.until(
            EC.visibility_of_element_located((By.CSS_SELECTOR, ".cola-posicion-numero"))
        )

        print(f"Posición después de regresar: {estado_final['position']}")
        print(f"Posición mostrada en pantalla: {posicion_mostrada.text}")
        print("El comprador conservó su estado en la cola.")

    finally:
        limpiar_entradas(datos["event_id"], datos)
