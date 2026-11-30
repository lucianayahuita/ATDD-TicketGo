"""
INTEGRANTE 3 — Luciana Cecilia Yahuita Lazarte: prueba de aceptación 4 de 5
FLUJO: Inicio y cierre de sesión (Promotor y Administrador) y registro de usuarios.

Ejecutar solo esta prueba:
    pytest pruebas_aceptacion/luciana/test_luciana_04_login_administrador.py -v -s
"""
import time
import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from conftest import BASE_URL, CUENTAS

from utilidades_luciana import (
    PAUSA,
)


# PRUEBA DE ACEPTACIÓN 4
# Historia de Usuario: Como Administrador quiero iniciar sesión con las
#                      credenciales asignadas para acceder al panel de administración.
# Prueba de Aceptación / Caso de Prueba CP15 (RF-29): Verificar que el
#                      Administrador puede iniciar sesión con credenciales asignadas.
# pytest pruebas_aceptacion/luciana/test_luciana_04_login_administrador.py -s
def cuandoAdministradorIngresaCredencialesAsignadas_debeIngresarAlPanelAdmin(driver, wait):
    # 1) PREPARACIÓN DE LA PRUEBA
    correo, contrasena = CUENTAS["admin"]   
    driver.get(f"{BASE_URL}/admin/login")
    print("Esperando a la página de login del administrador.....")
    time.sleep(PAUSA)

    # 2) LÓGICA DE LA PRUEBA
    campo_correo = wait.until(EC.visibility_of_element_located((By.NAME, "email")))
    campo_correo.clear()
    campo_correo.send_keys(correo)
    time.sleep(PAUSA)

    campo_contrasena = driver.find_element(By.NAME, "password")
    campo_contrasena.clear()
    campo_contrasena.send_keys(contrasena)
    time.sleep(PAUSA)

    boton_iniciar_sesion_admin = driver.find_element(By.CLASS_NAME, "admin-login-btn")
    print("Se muestra el texto del botón: " + boton_iniciar_sesion_admin.text)
    boton_iniciar_sesion_admin.click()

    # 3) VERIFICACIÓN DE LA SITUACIÓN ESPERADA - ASSERT
    wait.until(EC.url_contains("/admin/dashboard"))
    time.sleep(PAUSA)
    esta_en_dashboard = "/admin/dashboard" in driver.current_url
    print("URL actual: " + driver.current_url)
    assert esta_en_dashboard == True
