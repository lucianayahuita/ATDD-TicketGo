"""
INTEGRANTE 3 — Luciana Cecilia Yahuita Lazarte: pruebas de aceptación (ATDD) — 5 pruebas

FLUJO / PROCESO PROBADO: Inicio y cierre de sesión (autenticación por rol)
Requisitos: RF-01, RF-02, RF-29

Ejecutar solo este archivo:
    pytest pruebas_aceptacion/test_integrante_3_Luciana.py -s
"""
import time

import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC

from conftest import BASE_URL, CUENTAS

PAUSA = 2


# PRUEBA DE ACEPTACIÓN 1
# Historia de Usuario: Como Promotor registrado quiero iniciar sesión con mi
#                      correo y contraseña para gestionar mis eventos.
# Prueba de Aceptación / Caso de Prueba CP1 (RF-01): Verificar que es posible
#                      ingresar al sistema con correo electrónico y contraseña.
#pytest pruebas_aceptacion/test_integrante_3_Luciana.py -k Promotor -s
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


# PRUEBA DE ACEPTACIÓN 2
# Historia de Usuario: Como usuario registrado quiero que el sistema rechace
#                      credenciales incorrectas para proteger mi cuenta.
# Prueba de Aceptación / Caso de Prueba CP14 (RF-01): Verificar que no es posible
#                      ingresar al sistema con credenciales inválidas.
# pytest pruebas_aceptacion/test_integrante_3_Luciana.py -k ContrasenaEsIncorrecta -s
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


# PRUEBA DE ACEPTACIÓN 3
# Historia de Usuario: Como usuario autenticado quiero cerrar sesión y volver a
#                      ingresar con las mismas credenciales.
# Prueba de Aceptación / Caso de Prueba CP13 (RF-01): Verificar que es posible
#                      cerrar sesión y luego iniciar sesión con las mismas credenciales.
# pytest pruebas_aceptacion/test_integrante_3_Luciana.py -k CierraSesion -s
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


# PRUEBA DE ACEPTACIÓN 4
# Historia de Usuario: Como Administrador quiero iniciar sesión con las
#                      credenciales asignadas para acceder al panel de administración.
# Prueba de Aceptación / Caso de Prueba CP15 (RF-29): Verificar que el
#                      Administrador puede iniciar sesión con credenciales asignadas.
# pytest pruebas_aceptacion/test_integrante_3_Luciana.py -k Administrador -s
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
