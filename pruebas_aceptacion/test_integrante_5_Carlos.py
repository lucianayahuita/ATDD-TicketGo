"""
INTEGRANTE 5 — ATDD
Flujo: Cola virtual de TicketGo.

Caso 1:
Cuando un comprador ocupa el único espacio concurrente,
un segundo comprador debe ingresar a la cola de espera.

Preparación: API real de TicketGo.
Lógica: Selenium sobre el frontend real.
Verificación: estado visible de la cola.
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

# ─────────────────────────────────────────────────────────────
# CONFIGURACIÓN
# ─────────────────────────────────────────────────────────────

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
