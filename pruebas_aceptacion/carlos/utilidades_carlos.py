"""
Utilidades compartidas por las 5 pruebas de aceptación de Carlos (Integrante 5).
No es un archivo de pruebas: pytest no lo ejecuta.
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


AUTH_URL = os.getenv("AUTH_URL", "http://localhost:8000")
EVENTS_URL = os.getenv("EVENTS_URL", "http://localhost:8002")
QUEUE_URL = os.getenv("QUEUE_URL", "http://localhost:8003")

ADMIN = ("admin2@ticketproject.com", "Admin1234!")
PROMOTOR = ("promotor@ticketproject.com", "Promotor1234!")
COMPRADOR_1 = ("comprador@ticketproject.com", "Comprador1234!")

# Segundo comprador exclusivo para estas pruebas.
COMPRADOR_2 = ("comprador.atdd.cola@ticketproject.com", "CompradorATDD123!")


# ─────────────────────────────────────────────────────────────
# FUNCIONES AUXILIARES
# ─────────────────────────────────────────────────────────────


def iniciar_sesion_api(url, cuenta):
    respuesta = requests.post(
        f"{url}/api/v1/users/login/",
        json={"email": cuenta[0], "password": cuenta[1]},
        timeout=15,
    )

    assert respuesta.status_code == 200, (
        f"No se pudo iniciar sesión con {cuenta[0]}: " f"{respuesta.text}"
    )

    return respuesta.json()


def crear_segundo_comprador():
    admin = iniciar_sesion_api(AUTH_URL, ADMIN)

    respuesta = requests.post(
        f"{AUTH_URL}/api/v1/users/",
        headers={"Authorization": f"Bearer {admin['access']}"},
        json={"email": COMPRADOR_2[0], "password": COMPRADOR_2[1], "role": "Comprador"},
        timeout=15,
    )

    # Si ya existe, comprobamos que sus credenciales sean válidas.
    if respuesta.status_code not in (200, 201):
        iniciar_sesion_api(AUTH_URL, COMPRADOR_2)


def preparar_evento():
    """
    Crea automáticamente:
      - Evento publicado.
      - Tipo de entrada.
      - Configuración de cola con un usuario concurrente.
      - Primera entrada admitida para el comprador 1.
    """

    crear_segundo_comprador()

    promotor = iniciar_sesion_api(AUTH_URL, PROMOTOR)
    comprador = iniciar_sesion_api(AUTH_URL, COMPRADOR_1)

    headers_promotor = {"Authorization": f"Bearer {promotor['access']}"}

    headers_comprador = {"Authorization": f"Bearer {comprador['access']}"}

    identificador = uuid.uuid4().hex[:8]
    nombre_evento = f"ATDD Cola Virtual {identificador}"

    # 1. CREAR EVENTO
    respuesta_evento = requests.post(
        f"{EVENTS_URL}/api/v1/events/",
        headers=headers_promotor,
        json={
            "promoter_id": promotor["id"],
            "name": nombre_evento,
            "description": "Evento automático para pruebas ATDD.",
            "event_date": (date.today() + timedelta(days=30)).isoformat(),
            "event_time": "20:00:00",
            "location": "La Paz",
            "capacity": 10,
            "status": "published",
            "category": None,
        },
        timeout=20,
    )

    assert respuesta_evento.status_code == 201, (
        "No se pudo crear el evento: " + respuesta_evento.text
    )

    event_id = respuesta_evento.json()["id"]

    # 2. CREAR TIPO DE ENTRADA
    respuesta_ticket = requests.post(
        f"{EVENTS_URL}/api/v1/ticket-types/",
        headers=headers_promotor,
        json={
            "event": event_id,
            "name": "General",
            "description": "Entrada para pruebas ATDD.",
            "price": "50.00",
            "max_capacity": 10,
            "zone_type": "general",
            "status": "active",
        },
        timeout=20,
    )

    assert respuesta_ticket.status_code == 201, (
        "No se pudo crear el tipo de entrada: " + respuesta_ticket.text
    )

    # 3. CONFIGURAR COLA: 1% de 10 = 1 usuario concurrente.
    respuesta_config = requests.post(
        f"{EVENTS_URL}/api/v1/queue-config/{event_id}/",
        headers=headers_promotor,
        json={"waitlist_threshold": 1, "payment_timeout_minutes": 15},
        timeout=20,
    )

    assert respuesta_config.status_code == 200, (
        "No se pudo configurar la cola: " + respuesta_config.text
    )

    # 4. EL PRIMER COMPRADOR OCUPA EL ESPACIO DISPONIBLE.
    respuesta_entrada = requests.post(
        f"{QUEUE_URL}/api/v1/queue/{event_id}/enter/",
        headers=headers_comprador,
        timeout=20,
    )

    assert respuesta_entrada.status_code == 200, (
        "No se pudo registrar al primer comprador: " + respuesta_entrada.text
    )

    assert (
        respuesta_entrada.json().get("queued") is False
    ), "El primer comprador debería haber sido admitido."

    return {
        "event_id": event_id,
        "event_name": nombre_evento,
        "buyer1_token": comprador["access"],
        "buyer2_token": iniciar_sesion_api(AUTH_URL, COMPRADOR_2)["access"],
    }


def iniciar_sesion_comprador(driver, wait):
    driver.get(f"{BASE_URL}/login")

    wait.until(EC.visibility_of_element_located((By.NAME, "email"))).send_keys(
        COMPRADOR_2[0]
    )

    driver.find_element(By.NAME, "password").send_keys(COMPRADOR_2[1])

    driver.find_element(By.CSS_SELECTOR, "button[type='submit']").click()

    wait.until(EC.url_contains("/dashboard"))


def limpiar_entradas(event_id, datos):
    """Libera los espacios ocupados al finalizar la prueba."""

    for token in (datos["buyer1_token"], datos["buyer2_token"]):
        try:
            requests.delete(
                f"{QUEUE_URL}/api/v1/queue/{event_id}/leave/",
                headers={"Authorization": f"Bearer {token}"},
                timeout=10,
            )
        except requests.RequestException:
            pass
