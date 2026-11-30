"""
INTEGRANTE 2 — Marcia: prueba de aceptación 4 de 5
FLUJO: Exploración de eventos, historial de compras y selección de asientos (rol Comprador).

Ejecutar solo esta prueba:
    pytest pruebas_aceptacion/marcia/test_marcia_04_estado_historial.py -v -s
"""
from selenium.webdriver.common.by import By
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait
from conftest import BASE_URL


# ══════════════════════════════════════════════════════════════════════════════
# PRUEBA DE ACEPTACIÓN 4
#   Caso de prueba (Entregable #2): Caso 34 — Historial de compras
# ══════════════════════════════════════════════════════════════════════════════
def cuandoCompradorAbreSuHistorial_debeMostrarElEstadoRealDeSusCompras(
    driver, wait, iniciar_sesion_real
):
    # ********* 1) PREPARACIÓN DE LA PRUEBA *********
    iniciar_sesion_real()

    # ********* 2) LÓGICA DE LA PRUEBA *********
    driver.get(f"{BASE_URL}/dashboard/mis-compras")
    wait.until(
        lambda pagina: pagina.find_elements(By.CSS_SELECTOR, ".compra-card")
        or pagina.find_elements(By.CSS_SELECTOR, ".compras-empty h3")
    )
    compras = driver.find_elements(By.CSS_SELECTOR, ".compra-card")
    mensaje_vacio = driver.find_elements(
        By.CSS_SELECTOR, ".compras-empty h3"
    )
    conteo_compras = len(compras)
    estado_vacio_visible = bool(mensaje_vacio) and mensaje_vacio[0].is_displayed()
    primera_compra_visible = bool(compras) and compras[0].is_displayed()

    # ********* 3) VERIFICACIÓN DEL RESULTADO ESPERADO - ASSERT *********
    assert (
        conteo_compras > 0
        and primera_compra_visible
        and not estado_vacio_visible
    ) or (conteo_compras == 0 and estado_vacio_visible)
