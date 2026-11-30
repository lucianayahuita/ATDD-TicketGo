"""
INTEGRANTE 2 — Marcia: prueba de aceptación 1 de 5
FLUJO: Exploración de eventos, historial de compras y selección de asientos (rol Comprador).

Ejecutar solo esta prueba:
    pytest pruebas_aceptacion/marcia/test_marcia_01_eventos_disponibles.py -v -s
"""
from selenium.webdriver.common.by import By
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait
from conftest import BASE_URL


# ══════════════════════════════════════════════════════════════════════════════
# PRUEBA DE ACEPTACIÓN 1
#   Caso de prueba (Entregable #2): Caso 31 — Visualizar eventos disponibles
# ══════════════════════════════════════════════════════════════════════════════
def cuandoCompradorConsultaEventosDisponibles_debeVerSuInformacion(
    driver, wait, iniciar_sesion_real
):
    # ********* 1) PREPARACIÓN DE LA PRUEBA *********
    iniciar_sesion_real()

    # ********* 2) LÓGICA DE LA PRUEBA *********
    driver.get(f"{BASE_URL}/dashboard/eventos")
    wait.until(
        lambda pagina: pagina.find_elements(By.CSS_SELECTOR, ".evento-card")
        or pagina.find_elements(By.CSS_SELECTOR, ".empty-state h3")
    )
    tarjetas = driver.find_elements(By.CSS_SELECTOR, ".evento-card")
    hay_eventos = bool(tarjetas)
    mensaje_vacio = ""
    nombre_evento = ""
    nombre_detalle = ""

    if hay_eventos:
        tarjeta = tarjetas[0]
        nombre_evento = tarjeta.find_element(
            By.CSS_SELECTOR, ".card-title"
        ).text.strip()
        tarjeta.find_element(By.CSS_SELECTOR, "a.btn-detalle").click()
        wait.until(EC.url_contains("/dashboard/evento/"))
        detalle = wait.until(
            EC.visibility_of_element_located(
                (By.CSS_SELECTOR, ".detalle-contenido")
            )
        )
        nombre_detalle = detalle.find_element(By.TAG_NAME, "h2").text.strip()
    else:
        mensaje_vacio = driver.find_element(
            By.CSS_SELECTOR, ".empty-state h3"
        ).text.strip()

    # ********* 3) VERIFICACIÓN DEL RESULTADO ESPERADO - ASSERT *********
    assert (hay_eventos and bool(nombre_evento) and nombre_detalle == nombre_evento) or (
        not hay_eventos and bool(mensaje_vacio)
    )
