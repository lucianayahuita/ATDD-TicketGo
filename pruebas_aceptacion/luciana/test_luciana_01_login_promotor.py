"""
INTEGRANTE 3 — Luciana Cecilia Yahuita Lazarte: prueba de aceptación 1 de 5
FLUJO: Inicio y cierre de sesión (Promotor y Administrador) y registro de usuarios.

Ejecutar solo esta prueba:
    pytest pruebas_aceptacion/luciana/test_luciana_01_login_promotor.py -v -s
"""
import time
import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from conftest import BASE_URL, CUENTAS

from utilidades_luciana import (
    PAUSA,
)


# PRUEBA DE ACEPTACIÓN 1
# Historia de Usuario: Como Promotor registrado quiero iniciar sesión con mi
#                      correo y contraseña para gestionar mis eventos.
# Prueba de Aceptación / Caso de Prueba CP1 (RF-01): Verificar que es posible
#                      ingresar al sistema con correo electrónico y contraseña.
#pytest pruebas_aceptacion/luciana/test_luciana_01_login_promotor.py -s
def cuandoPromotorIngresaCredencialesValidas_debeIngresarASuDashboard(driver, wait):
    # 1) PREPARACIÓN DE LA PRUEBA 
    correo, contrasena = CUENTAS["promotor"]
    driver.get(f"{BASE_URL}/login")
    print("Esperando a la página de login.....")
    time.sleep(PAUSA)

    # 2) LÓGICA DE LA PRUEBA
    tarjeta_promotor = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, ".role-card.promotor")))
    tarjeta_promotor.click()
    time.sleep(PAUSA)

    campo_correo = driver.find_element(By.NAME, "email")
    campo_correo.clear()
    campo_correo.send_keys(correo)
    time.sleep(PAUSA)
    
    campo_contrasena = driver.find_element(By.NAME, "password")
    campo_contrasena.clear()
    campo_contrasena.send_keys(contrasena)
    time.sleep(PAUSA)

    boton_iniciar = driver.find_element(By.CSS_SELECTOR, "button[type='submit']")
    print("Se muestra el texto del botón: " + boton_iniciar.text)
    boton_iniciar.click()

    # 3) VERIFICACIÓN DE LA SITUACIÓN ESPERADA - ASSERT
    wait.until(EC.url_contains("/dashboard"))
    time.sleep(PAUSA)  # para ver el dashboard antes de que se cierre Chrome
    esta_en_dashboard = "/dashboard" in driver.current_url
    print("URL actual: " + driver.current_url)
    assert esta_en_dashboard == True
