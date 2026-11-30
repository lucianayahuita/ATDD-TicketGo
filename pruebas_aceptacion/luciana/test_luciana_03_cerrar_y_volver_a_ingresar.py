"""
INTEGRANTE 3 — Luciana Cecilia Yahuita Lazarte: prueba de aceptación 3 de 5
FLUJO: Inicio y cierre de sesión (Promotor y Administrador) y registro de usuarios.

Ejecutar solo esta prueba:
    pytest pruebas_aceptacion/luciana/test_luciana_03_cerrar_y_volver_a_ingresar.py -v -s
"""
import time
import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from conftest import BASE_URL, CUENTAS

from utilidades_luciana import (
    PAUSA,
)


# PRUEBA DE ACEPTACIÓN 3
# Historia de Usuario: Como usuario autenticado quiero cerrar sesión y volver a
#                      ingresar con las mismas credenciales.
# Prueba de Aceptación / Caso de Prueba CP13 (RF-01): Verificar que es posible
#                      cerrar sesión y luego iniciar sesión con las mismas credenciales.
# pytest pruebas_aceptacion/luciana/test_luciana_03_cerrar_y_volver_a_ingresar.py -s
def cuandoUsuarioCierraSesionYVuelveAIngresar_debeEntrarNuevamenteAlDashboard(driver, wait):
    # 1) PREPARACIÓN DE LA PRUEBA 
    correo, contrasena = CUENTAS["promotor"]
    driver.get(f"{BASE_URL}/login")
    print("Esperando a la página de login.....")
    time.sleep(PAUSA)

    # ********* 2) LÓGICA DE LA PRUEBA *********
    # iniciar sesión como Promotor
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
    wait.until(EC.url_contains("/dashboard"))  
    time.sleep(PAUSA)

    # hacer clic en el botón "Salir"
    btn_salir = wait.until(EC.element_to_be_clickable((By.CLASS_NAME, "btn-logout")))
    btn_salir.click()
    wait.until(EC.url_contains("/login"))
    salio_del_dashboard = "/dashboard" not in driver.current_url
    print("URL después de salir: " + driver.current_url)
    time.sleep(PAUSA)

    # iniciar sesión nuevamente con el mismo correo y contraseña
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
    time.sleep(PAUSA)  
    volvio_al_dashboard = "/dashboard" in driver.current_url
    print("URL después de volver a ingresar: " + driver.current_url)
    assert salio_del_dashboard == True   
    assert volvio_al_dashboard == True 
