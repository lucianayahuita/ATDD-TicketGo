"""
INTEGRANTE 2 — Marcia: prueba de aceptación 2 de 5
FLUJO: Exploración de eventos, historial de compras y selección de asientos (rol Comprador).

Ejecutar solo esta prueba:
    pytest pruebas_aceptacion/marcia/test_marcia_02_catalogo.py -v -s
"""
from selenium.webdriver.common.by import By
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait
from conftest import BASE_URL


# ══════════════════════════════════════════════════════════════════════════════
# PRUEBA DE ACEPTACIÓN 2
#   Caso de prueba (Entregable #2): Caso 32 — Catálogo de eventos
# ══════════════════════════════════════════════════════════════════════════════
def cuandoCompradorConsultaElCatalogo_debeMostrarLosEventosRealesDisponibles(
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
    titulos = [
        tarjeta.find_element(By.CSS_SELECTOR, ".card-title").text.strip()
        for tarjeta in tarjetas
    ]
    enlaces = [
        tarjeta.find_element(By.CSS_SELECTOR, "a.btn-detalle").get_attribute("href")
        for tarjeta in tarjetas
    ]
    mensaje_vacio = ""
    if not tarjetas:
        mensaje_vacio = driver.find_element(
            By.CSS_SELECTOR, ".empty-state h3"
        ).text.strip()

    # ********* 3) VERIFICACIÓN DEL RESULTADO ESPERADO - ASSERT *********
    assert (bool(tarjetas) and all(titulos) and all(enlaces)) or (
        not tarjetas and bool(mensaje_vacio)
    )
