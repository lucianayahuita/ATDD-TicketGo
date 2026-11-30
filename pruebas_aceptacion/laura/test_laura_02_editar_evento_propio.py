"""
INTEGRANTE 4 — Laura: prueba de aceptación 2 de 5
FLUJO: Gestión de eventos y zonas (Promotor) y suspensión de usuarios (Administrador).

Ejecutar solo esta prueba:
    pytest pruebas_aceptacion/laura/test_laura_02_editar_evento_propio.py -v -s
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
# PRUEBA DE ACEPTACIÓN 2
#   Caso 63 — LAU-RF22-03 — RF-22: Crear y editar un evento propio.
# ══════════════════════════════════════════════════════════════════════════════
def cuandoPromotorEditaEventoPropio_debePersistirNombreYUbicacion(
    driver, wait
):
    # ********* 1) PREPARACIÓN DE LA PRUEBA *********
    _iniciar_promotor(driver, wait)
    nombre_original = f"ATDD Laura Editar {uuid4().hex[:8]}"
    nombre_nuevo = f"{nombre_original} Actualizado"
    ubicacion_nueva = "Teatro Municipal ATDD Sala B"
    mensaje_creacion, tarjeta = _crear_evento(driver, wait, nombre_original)

    tarjeta.find_element(By.CSS_SELECTOR, "a[title='Editar']").click()
    wait.until(
        lambda pagina: pagina.find_element(By.NAME, "nombre").get_attribute("value")
        == nombre_original
    )

    # ********* 2) LÓGICA DE LA PRUEBA *********
    campo_nombre = driver.find_element(By.NAME, "nombre")
    campo_nombre.clear()
    campo_nombre.send_keys(nombre_nuevo)

    campo_ubicacion = driver.find_element(By.NAME, "ubicacion")
    campo_ubicacion.clear()
    campo_ubicacion.send_keys(ubicacion_nueva)
    driver.find_element(By.CSS_SELECTOR, "button.btn-guardar").click()

    alerta = wait.until(EC.alert_is_present())
    mensaje_edicion = alerta.text
    alerta.accept()
    texto_evento = _buscar_evento(driver, wait, nombre_nuevo).text

    # ********* 3) VERIFICACIÓN DEL RESULTADO ESPERADO - ASSERT *********
    assert "creado exitosamente" in mensaje_creacion.lower()
    assert "actualizado exitosamente" in mensaje_edicion.lower()
    assert nombre_nuevo in texto_evento
    assert ubicacion_nueva in texto_evento
