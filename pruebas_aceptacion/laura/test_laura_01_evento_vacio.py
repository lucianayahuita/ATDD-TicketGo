"""
INTEGRANTE 4 — Laura: prueba de aceptación 1 de 5
FLUJO: Gestión de eventos y zonas (Promotor) y suspensión de usuarios (Administrador).

Ejecutar solo esta prueba:
    pytest pruebas_aceptacion/laura/test_laura_01_evento_vacio.py -v -s
"""
from datetime import date, timedelta
from uuid import uuid4
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select
from conftest import BASE_URL, CUENTAS

from utilidades_laura import (
    _iniciar_promotor,
    _iniciar_admin,
    _buscar_evento,
    _crear_evento,
)


# ══════════════════════════════════════════════════════════════════════════════
# PRUEBA DE ACEPTACIÓN 1
#   Caso 62 — LAU-RF22-02 — RF-22: Rechazar evento con campos vacíos.
# ══════════════════════════════════════════════════════════════════════════════
def cuandoPromotorIntentaCrearEventoVacio_debeMostrarValidacionesYNoCrearEvento(
    driver, wait
):
    # ********* 1) PREPARACIÓN DE LA PRUEBA *********
    _iniciar_promotor(driver, wait)
    driver.get(f"{BASE_URL}/dashboard/crear-evento")
    wait.until(EC.visibility_of_element_located((By.NAME, "nombre")))

    # ********* 2) LÓGICA DE LA PRUEBA *********
    driver.find_element(By.CSS_SELECTOR, "button.btn-guardar").click()
    mensajes = wait.until(
        EC.presence_of_all_elements_located((By.CSS_SELECTOR, ".error-mensaje"))
    )
    errores = [mensaje.text for mensaje in mensajes if mensaje.text]
    url_actual = driver.current_url

    # ********* 3) VERIFICACIÓN DEL RESULTADO ESPERADO - ASSERT *********
    assert url_actual.endswith("/dashboard/crear-evento")
    assert len(errores) >= 9
    assert any("nombre" in error.lower() for error in errores)
    assert any("descripción" in error.lower() for error in errores)
    assert any("capacidad" in error.lower() for error in errores)
