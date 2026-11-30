"""
INTEGRANTE 3 — Luciana Cecilia Yahuita Lazarte: prueba de aceptación 5 de 5
FLUJO: Inicio y cierre de sesión (Promotor y Administrador) y registro de usuarios.

Ejecutar solo esta prueba:
    pytest pruebas_aceptacion/luciana/test_luciana_05_registro_contrasenas_distintas.py -v -s
"""
import time
import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from conftest import BASE_URL, CUENTAS

from utilidades_luciana import (
    PAUSA,
)


# PRUEBA DE ACEPTACIÓN 5
# Historia de Usuario: Como nuevo Comprador quiero registrarme en TicketGo y que
#                      el sistema me avise si la confirmación de mi contraseña no
#                      coincide, para no crear una cuenta con una clave equivocada.
# Prueba de Aceptación / Caso de Prueba CP12 (RF-05): Verificar que no es posible
#                      registrarse si la confirmación de contraseña no es igual a
#                      la contraseña inicial del formulario de registro.
def cuandoConfirmacionDeContrasenaNoCoincide_noDebePermitirElRegistro(driver, wait):
    # 1) PREPARACIÓN DE LA PRUEBA
    nombre = "Usuario Prueba ATDD"
    correo = "nuevo.comprador.atdd@ticketgo.com"
    contrasena = "Segura1234!"
    confirmacion_distinta = "Distinta1234!"  
    driver.get(f"{BASE_URL}/registro")
    print("Esperando a la página de registro.....")
    time.sleep(PAUSA)

    # 2) LÓGICA DE LA PRUEBA
    opcion_comprador = wait.until(EC.element_to_be_clickable(
        (By.XPATH, "//input[@name='tipoUsuario' and @value='comprador']/parent::label")))
    opcion_comprador.click()
    time.sleep(PAUSA)

    driver.find_element(By.NAME, "nombre").send_keys(nombre)
    driver.find_element(By.NAME, "email").send_keys(correo)
    time.sleep(PAUSA)

    driver.find_element(By.NAME, "password").send_keys(contrasena)
    driver.find_element(By.NAME, "confirmPassword").send_keys(confirmacion_distinta)
    time.sleep(PAUSA)

    boton_registro = driver.find_element(By.CLASS_NAME, "btn-registro")
    print("Se muestra el texto del botón: " + boton_registro.text)
    boton_registro.click()

    # 3) VERIFICACIÓN DE LA SITUACIÓN ESPERADA - ASSERT
    mensaje_error = wait.until(EC.visibility_of_element_located(
        (By.XPATH, "//span[contains(@class,'error-mensaje') and contains(., 'no coinciden')]")))
    time.sleep(PAUSA) 
    print("Mensaje mostrado: " + mensaje_error.text)

    se_muestra_error = "Las contraseñas no coinciden" in mensaje_error.text
    sigue_en_registro = "/registro" in driver.current_url
    assert se_muestra_error == True
    assert sigue_en_registro == True
