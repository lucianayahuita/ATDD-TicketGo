"""
INTEGRANTE 4 — Laura: prueba de aceptación 4 de 5
FLUJO: Gestión de eventos y zonas (Promotor) y suspensión de usuarios (Administrador).

Ejecutar solo esta prueba:
    pytest pruebas_aceptacion/laura/test_laura_04_editar_evento_ajeno.py -v -s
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
# PRUEBA DE ACEPTACIÓN 4
#   Caso 64 — LAU-RF22-04 — RF-22: Impedir editar un evento ajeno.
# ══════════════════════════════════════════════════════════════════════════════
def cuandoPromotorIntentaEditarEventoAjeno_debeRecibirAccesoDenegado(driver, wait):
    # ********* 1) PREPARACIÓN DE LA PRUEBA *********
    _iniciar_promotor(driver, wait)
    nombre_evento = f"ATDD Laura Propietario {uuid4().hex[:8]}"
    mensaje_creacion, tarjeta = _crear_evento(driver, wait, nombre_evento)
    url_edicion = tarjeta.find_element(By.CSS_SELECTOR, "a[title='Editar']").get_attribute(
        "href"
    )
    driver.get(f"{BASE_URL}/dashboard")
    wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, ".btn-logout"))).click()
    wait.until(EC.url_contains("/login"))

    email_ajeno = f"laura.atdd.promotorb.{uuid4().hex[:8]}@example.test"
    password_ajeno = "LauraATDD1234!"
    _iniciar_admin(driver, wait)
    wait.until(
        EC.element_to_be_clickable((By.XPATH, "//button[contains(.,'Promotores')]") )
    ).click()
    wait.until(
        EC.element_to_be_clickable((By.XPATH, "//button[contains(.,'Crear Promotor')]") )
    ).click()

    modal = wait.until(
        EC.visibility_of_element_located((By.CSS_SELECTOR, ".create-user-modal"))
    )
    modal.find_element(By.CSS_SELECTOR, "input[type='email']").send_keys(email_ajeno)
    passwords = modal.find_elements(By.CSS_SELECTOR, "input[type='password']")
    passwords[0].send_keys(password_ajeno)
    passwords[1].send_keys(password_ajeno)
    modal.find_element(By.CSS_SELECTOR, "input[placeholder='Nombre']").send_keys("Laura")
    modal.find_element(By.CSS_SELECTOR, "input[placeholder='Apellido']").send_keys(
        "Promotor B"
    )
    modal.find_element(By.CSS_SELECTOR, "input[placeholder='Nombre de la empresa']").send_keys(
        "Empresa ATDD Laura"
    )
    modal.find_element(By.CSS_SELECTOR, "input[placeholder='NIT']").send_keys("123456789")
    modal.find_element(By.CSS_SELECTOR, "input[placeholder='Número de cuenta']").send_keys(
        "100200300"
    )
    modal.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
    cuenta_creada = wait.until(
        EC.invisibility_of_element_located((By.CSS_SELECTOR, ".create-user-modal"))
    )
    driver.find_element(By.CSS_SELECTOR, ".logout-btn").click()
    wait.until(EC.url_contains("/login"))

    # ********* 2) LÓGICA DE LA PRUEBA *********
    _iniciar_promotor(driver, wait, email_ajeno, password_ajeno)
    driver.get(url_edicion)
    campo_nombre = wait.until(EC.visibility_of_element_located((By.NAME, "nombre")))
    wait.until(lambda pagina: campo_nombre.get_attribute("value") == nombre_evento)
    campo_nombre.clear()
    campo_nombre.send_keys("ALTERACION NO AUTORIZADA")
    driver.find_element(By.CSS_SELECTOR, "button.btn-guardar").click()

    alerta = wait.until(EC.alert_is_present())
    mensaje_rechazo = alerta.text
    alerta.accept()
    driver.get(f"{BASE_URL}/dashboard")
    wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, ".btn-logout"))).click()
    wait.until(EC.url_contains("/login"))

    _iniciar_promotor(driver, wait)
    texto_persistido = _buscar_evento(driver, wait, nombre_evento).text

    # ********* 3) VERIFICACIÓN DEL RESULTADO ESPERADO - ASSERT *********
    assert "creado exitosamente" in mensaje_creacion.lower()
    assert cuenta_creada is True
    assert "no tienes permisos" in mensaje_rechazo.lower()
    assert "solo el promotor" in mensaje_rechazo.lower()
    assert nombre_evento in texto_persistido
    assert "ALTERACION NO AUTORIZADA" not in texto_persistido
