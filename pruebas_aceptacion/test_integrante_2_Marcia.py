"""
INTEGRANTE 2 — Marcia: pruebas de aceptación (ATDD) — 5 pruebas

FLUJO / PROCESO PROBADO: Consulta de eventos y compras, y control del límite
de entradas por comprador.

HISTORIA DE USUARIO:
  Como comprador, quiero consultar los eventos disponibles y mi historial de
  compras, y adquirir entradas respetando el límite permitido, para encontrar
  eventos y gestionar mis compras desde la plataforma.

Todas las pruebas siguen las 3 partes:
  1) PREPARACIÓN  2) LÓGICA  3) VERIFICACIÓN (Assert)

Casos de prueba de origen: 31, 32, 33, 34 y 35 (RF-07, RF-08 y RF-09).
Las respuestas de autenticación, eventos y compras se simulan en el navegador
para aislar cada precondición sin modificar la base de datos compartida.
"""
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC

from conftest import BASE_URL, EVENT_ID, EVENT_NAME


# ══════════════════════════════════════════════════════════════════════════════
# PRUEBA DE ACEPTACIÓN 1
#   Caso de prueba (Entregable #2): Caso 31 — Visualizar eventos disponibles
# ══════════════════════════════════════════════════════════════════════════════
def cuandoCompradorConsultaEventosDisponibles_debeVerSuInformacion(
    driver, wait, mockear_api, iniciar_sesion
):
    mockear_api("events")
    iniciar_sesion("comprador")

    driver.get(f"{BASE_URL}/dashboard/eventos")
    tarjeta = wait.until(
        EC.visibility_of_element_located((By.CSS_SELECTOR, ".evento-card"))
    )
    tarjeta_texto = tarjeta.text
    nombre_evento = tarjeta.find_element(By.CSS_SELECTOR, ".card-title").text
    tarjeta.find_element(By.CSS_SELECTOR, "a.btn-detalle").click()

    wait.until(EC.url_contains(f"/dashboard/evento/{EVENT_ID}"))
    detalle = wait.until(
        EC.visibility_of_element_located((By.CSS_SELECTOR, ".detalle-contenido"))
    )
    assert nombre_evento == EVENT_NAME
    assert "2027" in tarjeta_texto
    assert "La Paz" in tarjeta_texto
    assert "80" in tarjeta_texto
    assert detalle.find_element(By.TAG_NAME, "h2").text == EVENT_NAME
    assert "General" in detalle.text
    assert "100 disponibles" in detalle.text


# ══════════════════════════════════════════════════════════════════════════════
# PRUEBA DE ACEPTACIÓN 2
#   Caso de prueba (Entregable #2): Caso 32 — Catálogo sin eventos disponibles
# ══════════════════════════════════════════════════════════════════════════════
def cuandoNoHayEventosDisponibles_debeMostrarMensajeInformativo(
    driver, wait, mockear_api, iniciar_sesion
):
    mockear_api("events-empty")
    iniciar_sesion("comprador")

    driver.get(f"{BASE_URL}/dashboard/eventos")
    mensaje = wait.until(
        EC.visibility_of_element_located((By.CSS_SELECTOR, ".empty-state h3"))
    )

    assert mensaje.text == "No hay eventos disponibles en este momento"
    assert not driver.find_elements(By.CSS_SELECTOR, ".evento-card")


# ══════════════════════════════════════════════════════════════════════════════
# PRUEBA DE ACEPTACIÓN 3
#   Caso de prueba (Entregable #2): Caso 33 — Consultar historial de compras
# ══════════════════════════════════════════════════════════════════════════════
def cuandoCompradorTieneCompras_debeConsultarSuHistorialYDetalles(
    driver, wait, mockear_api, iniciar_sesion
):
    mockear_api("purchase-history")
    iniciar_sesion("comprador")

    driver.get(f"{BASE_URL}/dashboard/mis-compras")
    compra = wait.until(
        EC.visibility_of_element_located((By.CSS_SELECTOR, ".compra-card"))
    )
    nombre_compra = compra.find_element(By.CSS_SELECTOR, ".compra-title").text
    compra.click()
    detalle = wait.until(
        EC.visibility_of_element_located((By.CSS_SELECTOR, ".detalle-content"))
    )

    assert nombre_compra == EVENT_NAME
    assert EVENT_NAME in detalle.find_element(
        By.CSS_SELECTOR, ".detalle-evento-nombre"
    ).text
    assert "General" in detalle.text
    assert "80.00" in detalle.text

    detalle.find_element(
        By.XPATH, ".//button[normalize-space()='Cerrar']"
    ).click()
    wait.until(
        EC.visibility_of_element_located((By.CSS_SELECTOR, ".detalle-placeholder"))
    )
    assert driver.find_elements(By.CSS_SELECTOR, ".compra-card")


# ══════════════════════════════════════════════════════════════════════════════
# PRUEBA DE ACEPTACIÓN 4
#   Caso de prueba (Entregable #2): Caso 34 — Historial sin compras registradas
# ══════════════════════════════════════════════════════════════════════════════
def cuandoCompradorNoTieneCompras_debeMostrarMensajeInformativo(
    driver, wait, mockear_api, iniciar_sesion
):
    mockear_api("no-purchases")
    iniciar_sesion("comprador")

    driver.get(f"{BASE_URL}/dashboard/mis-compras")
    mensaje = wait.until(
        EC.visibility_of_element_located((By.CSS_SELECTOR, ".compras-empty h3"))
    )

    assert mensaje.text == "No tienes compras registradas"
    assert not driver.find_elements(By.CSS_SELECTOR, ".compra-card")


# ══════════════════════════════════════════════════════════════════════════════
# PRUEBA DE ACEPTACIÓN 5
#   Caso de prueba (Entregable #2): Caso 35 — Aplicar el límite de entradas
# ══════════════════════════════════════════════════════════════════════════════
def cuandoCompradorSuperaElLimiteDeEntradas_debeImpedirContinuar(
    driver, wait, mockear_api, iniciar_sesion
):
    mockear_api("already-purchased")
    iniciar_sesion("comprador")
    driver.execute_script("localStorage.setItem('token', 'atdd-access-token');")

    driver.get(f"{BASE_URL}/dashboard/evento/{EVENT_ID}")
    boton_compra = wait.until(
        EC.visibility_of_element_located(
            (By.XPATH, "//button[normalize-space()='Ya compraste entrada']")
        )
    )

    assert not boton_compra.is_enabled()
    assert "Solo se permite una entrada por persona" in driver.find_element(
        By.CSS_SELECTOR, ".tipos-entrada"
    ).text or "Ya compraste entrada" in boton_compra.text
