"""
INTEGRANTE 3 — Luciana Cecilia Yahuita Lazarte: prueba de aceptación 2 de 5
FLUJO: Inicio y cierre de sesión (Promotor y Administrador) y registro de usuarios.

Ejecutar solo esta prueba:
    pytest pruebas_aceptacion/luciana/test_luciana_02_contrasena_incorrecta.py -v -s
"""
import time
import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from conftest import BASE_URL, CUENTAS

from utilidades_luciana import (
    PAUSA,
)


# PRUEBA DE ACEPTACIÓN 2
# Historia de Usuario: Como usuario registrado quiero que el sistema rechace
#                      credenciales incorrectas para proteger mi cuenta.
# Prueba de Aceptación / Caso de Prueba CP14 (RF-01): Verificar que no es posible
#                      ingresar al sistema con credenciales inválidas.
# pytest pruebas_aceptacion/luciana/test_luciana_02_contrasena_incorrecta.py -s
def cuandoContrasenaEsIncorrecta_debeMostrarErrorYNoIngresar(driver, wait):
    # 1) PREPARACIÓN DE LA PRUEBA
    correo, _ = CUENTAS["promotor"]           
    contrasena_incorrecta = "ContraIncorrectaa999"  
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
    campo_contrasena.send_keys(contrasena_incorrecta)
    time.sleep(PAUSA)

    boton_iniciar = driver.find_element(By.CSS_SELECTOR, "button[type='submit']")
    boton_iniciar.click()

    # 3) VERIFICACIÓN DE LA SITUACIÓN ESPERADA - ASSERT
    mensaje_error = wait.until(EC.visibility_of_element_located((By.CLASS_NAME, "login-error")))
    time.sleep(PAUSA)  
    texto_error = mensaje_error.find_element(By.TAG_NAME, "p").text
    print("Mensaje mostrado: " + texto_error)

    se_muestra_error = mensaje_error.is_displayed()
    no_entro_al_dashboard = "/dashboard" not in driver.current_url
    assert se_muestra_error == True
    assert no_entro_al_dashboard == True
