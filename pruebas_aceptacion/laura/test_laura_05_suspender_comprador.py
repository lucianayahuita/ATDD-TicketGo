"""
INTEGRANTE 4 — Laura: prueba de aceptación 5 de 5
FLUJO: Gestión de eventos y zonas (Promotor) y suspensión de usuarios (Administrador).

Ejecutar solo esta prueba:
    pytest pruebas_aceptacion/laura/test_laura_05_suspender_comprador.py -v -s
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
# PRUEBA DE ACEPTACIÓN 5
#   Caso 75 — LAU-RF30-01 — RF-30: Suspender y reactivar un comprador.
# ══════════════════════════════════════════════════════════════════════════════
def cuandoAdministradorSuspendeYReactivaComprador_debeDejarloActivo(driver, wait):
    # ********* 1) PREPARACIÓN DE LA PRUEBA *********
    email_comprador, _ = CUENTAS["comprador"]
    _iniciar_admin(driver, wait)

    wait.until(
        EC.element_to_be_clickable((By.XPATH, "//button[contains(.,'Compradores')]"))
    ).click()
    buscador = wait.until(
        EC.visibility_of_element_located(
            (By.CSS_SELECTOR, "input[placeholder='Buscar por email o nombre...']")
        )
    )
    buscador.send_keys(email_comprador)
    fila = wait.until(
        EC.visibility_of_element_located(
            (By.XPATH, f"//tr[.//td[contains(.,'{email_comprador}')]]")
        )
    )

    if "Suspendido" in fila.text:
        fila.find_element(By.XPATH, ".//button[contains(.,'Reactivar')]").click()
        wait.until(EC.alert_is_present()).accept()
        fila = wait.until(
            EC.visibility_of_element_located(
                (
                    By.XPATH,
                    f"//tr[.//td[contains(.,'{email_comprador}')]][contains(.,'Activo')]",
                )
            )
        )
    estado_inicial = fila.text

    # ********* 2) LÓGICA DE LA PRUEBA *********
    fila.find_element(By.XPATH, ".//button[contains(.,'Suspender')]").click()
    wait.until(EC.visibility_of_element_located((By.ID, "motivo"))).send_keys(
        "Suspensión controlada para prueba ATDD de Laura"
    )
    driver.find_element(By.XPATH, "//button[normalize-space()='Suspender']").click()

    fila_suspendida = wait.until(
        EC.visibility_of_element_located(
            (
                By.XPATH,
                f"//tr[.//td[contains(.,'{email_comprador}')]][contains(.,'Suspendido')]",
            )
        )
    )
    estado_suspendido = fila_suspendida.text
    fila_suspendida.find_element(By.XPATH, ".//button[contains(.,'Reactivar')]").click()
    wait.until(EC.alert_is_present()).accept()
    fila_activa = wait.until(
        EC.visibility_of_element_located(
            (
                By.XPATH,
                f"//tr[.//td[contains(.,'{email_comprador}')]][contains(.,'Activo')]",
            )
        )
    )
    estado_final = fila_activa.text

    # ********* 3) VERIFICACIÓN DEL RESULTADO ESPERADO - ASSERT *********
    assert "Activo" in estado_inicial
    assert "Suspendido" in estado_suspendido
    assert "Activo" in estado_final
