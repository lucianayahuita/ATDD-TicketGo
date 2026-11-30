"""
INTEGRANTE 2 — Marcia: prueba de aceptación 3 de 5
FLUJO: Exploración de eventos, historial de compras y selección de asientos (rol Comprador).

Ejecutar solo esta prueba:
    pytest pruebas_aceptacion/marcia/test_marcia_03_historial_con_compras.py -v -s
"""
from selenium.webdriver.common.by import By
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait
from conftest import BASE_URL


# ══════════════════════════════════════════════════════════════════════════════
# PRUEBA DE ACEPTACIÓN 3
#   Caso de prueba (Entregable #2): Caso 33 — Consultar historial de compras
#   Pasos:
#     1. Iniciar sesión con la cuenta real de Comprador.
#     2. Abrir el historial y seleccionar una compra existente.
#     3. Verificar el detalle y cerrar para regresar al historial.
#   Resultado esperado: El detalle corresponde a la compra seleccionada y el
#   listado vuelve a quedar visible al cerrar el detalle.
# ══════════════════════════════════════════════════════════════════════════════
def cuandoCompradorTieneCompras_debeConsultarSuHistorialYDetalles(
    driver, wait, iniciar_sesion_real
):
    # ********* 1) PREPARACIÓN: iniciar sesión con un comprador real *********
    iniciar_sesion_real()

    # ********* 2) LÓGICA: abrir una compra real y regresar al historial *********
    driver.get(f"{BASE_URL}/dashboard/mis-compras")
    compra = wait.until(
        EC.visibility_of_element_located((By.CSS_SELECTOR, ".compra-card"))
    )
    nombre_compra = compra.find_element(
        By.CSS_SELECTOR, ".compra-title"
    ).text
    importe_compra = compra.find_element(
        By.CSS_SELECTOR, ".compra-amount"
    ).text
    compra.click()
    detalle = wait.until(
        EC.visibility_of_element_located((By.CSS_SELECTOR, ".detalle-content"))
    )
    nombre_evento_detalle = detalle.find_element(
        By.CSS_SELECTOR, ".detalle-evento-nombre"
    ).text
    texto_detalle = detalle.text
    detalle.find_element(
        By.XPATH, ".//button[normalize-space()='Cerrar']"
    ).click()
    placeholder = wait.until(
        EC.visibility_of_element_located((By.CSS_SELECTOR, ".detalle-placeholder"))
    )
    historial_visible = bool(
        driver.find_elements(By.CSS_SELECTOR, ".compra-card")
    )

    # ********* 3) ASSERT: verificar el detalle y el regreso al historial *********
    assert nombre_compra.strip()
    assert nombre_evento_detalle == nombre_compra
    assert importe_compra in texto_detalle
    assert "Tipo:" in texto_detalle
    assert "Total pagado:" in texto_detalle
    assert placeholder.is_displayed()
    assert historial_visible
