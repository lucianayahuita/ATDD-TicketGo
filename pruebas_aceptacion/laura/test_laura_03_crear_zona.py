"""
INTEGRANTE 4 — Laura: prueba de aceptación 3 de 5
FLUJO: Gestión de eventos y zonas (Promotor) y suspensión de usuarios (Administrador).

Ejecutar solo esta prueba:
    pytest pruebas_aceptacion/laura/test_laura_03_crear_zona.py -v -s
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
# PRUEBA DE ACEPTACIÓN 3
#   Caso 68 — LAU-RF24-01 — RF-24: Crear zona con 2 filas y 5 asientos.
# ══════════════════════════════════════════════════════════════════════════════
def cuandoPromotorCreaTipoEntradaValido_debeMostrarZonaYCupoConfigurado(
    driver, wait
):
    # ********* 1) PREPARACIÓN DE LA PRUEBA *********
    _iniciar_promotor(driver, wait)
    nombre_evento = f"ATDD Laura Entradas {uuid4().hex[:8]}"
    nombre_zona = f"Balcon ATDD {uuid4().hex[:8]}"
    mensaje_creacion, tarjeta = _crear_evento(driver, wait, nombre_evento)

    tarjeta.find_element(By.CSS_SELECTOR, "a[title='Editar']").click()
    wait.until(
        lambda pagina: pagina.find_element(By.NAME, "nombre").get_attribute("value")
        == nombre_evento
    )

    # ********* 2) LÓGICA DE LA PRUEBA *********
    driver.find_element(By.XPATH, "//button[contains(.,'Zonas y entradas')]").click()
    wait.until(
        EC.element_to_be_clickable((By.XPATH, "//button[contains(.,'Agregar Zona')]"))
    ).click()

    formulario = wait.until(
        EC.visibility_of_element_located((By.CSS_SELECTOR, ".modal-formulario form"))
    )
    formulario.find_element(By.NAME, "nombre").send_keys(nombre_zona)
    Select(formulario.find_element(By.NAME, "tipoZona")).select_by_value("general")
    formulario.find_element(By.NAME, "descripcion").send_keys("Tipo adicional RF-24")
    formulario.find_element(By.NAME, "precio").send_keys("70")
    formulario.find_element(By.NAME, "filas").send_keys("2")
    formulario.find_element(By.NAME, "asientosPorFila").send_keys("5")
    formulario.find_element(By.CSS_SELECTOR, "button.btn-guardar").click()

    zona = wait.until(
        EC.visibility_of_element_located(
            (By.XPATH, f"//*[.//h4[normalize-space()=\"{nombre_zona}\"]]")
        )
    )
    texto_zona = zona.text

    # ********* 3) VERIFICACIÓN DEL RESULTADO ESPERADO - ASSERT *********
    assert "creado exitosamente" in mensaje_creacion.lower()
    assert nombre_zona in texto_zona
    assert "2 filas" in texto_zona
    assert "5 asientos/fila" in texto_zona
    assert "10 asientos" in texto_zona
